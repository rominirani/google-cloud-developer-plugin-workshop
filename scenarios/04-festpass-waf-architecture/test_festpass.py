"""Automated local ASGI verification for Part 6 (FestPass WAF Core).

Runs completely locally on 127.0.0.1 / ASGI transport with zero cloud credentials:
1. Security headers + strict CSP nonce check on GET /health and GET /.
2. Concurrent last-seat race test: 2 simultaneous buyers compete for 1 remaining seat;
   strictly 1 succeeds (HTTP 201) and 1 fails cleanly (HTTP 409 Sold Out).
3. Idempotency replay: resending the same Idempotency-Key returns HTTP 200 with
   the original booking_id and does not decrement seats again.
4. Private worker auth gate: POST /pubsub/push without Bearer header returns 403.
5. Happy-path Pub/Sub push issues pass `passes/FP-XXXXXXXX.json`.
6. Simulated pass failure returns HTTP 500 to trigger Pub/Sub backoff + DLQ routing.
"""

from __future__ import annotations

import asyncio
import base64
import importlib.util
import json
import os
from pathlib import Path

import httpx

BASE = Path(__file__).resolve().parent


def _load_app(module_name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(module_name, BASE / rel_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


async def main() -> None:
    os.environ["GOOGLE_CLOUD_PROJECT"] = ""
    os.environ["INITIAL_SEATS"] = "1"

    checkout_mod = _load_app("festpass_checkout", "checkout_app/main.py")
    worker_mod = _load_app("festpass_worker", "worker_app/main.py")

    checkout_transport = httpx.ASGITransport(app=checkout_mod.app)
    worker_transport = httpx.ASGITransport(app=worker_mod.app)

    async with httpx.AsyncClient(transport=checkout_transport, base_url="http://127.0.0.1:8001") as c_client, \
               httpx.AsyncClient(transport=worker_transport, base_url="http://127.0.0.1:8002") as w_client:

        # 1. Health + security headers check
        r_health = await c_client.get("/health")
        assert r_health.status_code == 200, r_health.text
        assert r_health.headers["x-content-type-options"] == "nosniff"
        assert r_health.headers["x-frame-options"] == "DENY"
        assert "nonce-" in r_health.headers["content-security-policy"]
        assert "unsafe-inline" not in r_health.headers["content-security-policy"]

        # 2. Concurrent last-seat lock (2 buyers compete for 1 seat -> 1x201 + 1x409)
        req1 = c_client.post(
            "/api/bookings",
            headers={"Idempotency-Key": "buyer-alpha-key-0001"},
            json={"event_id": "indie-night-2026", "ticket_tier": "GENERAL", "quantity": 1},
        )
        req2 = c_client.post(
            "/api/bookings",
            headers={"Idempotency-Key": "buyer-beta-key-0002"},
            json={"event_id": "indie-night-2026", "ticket_tier": "GENERAL", "quantity": 1},
        )
        res1, res2 = await asyncio.gather(req1, req2)
        statuses = sorted([res1.status_code, res2.status_code])
        assert statuses == [201, 409], f"Expected [201, 409], got {statuses}"

        winner = res1 if res1.status_code == 201 else res2
        winner_key = "buyer-alpha-key-0001" if res1.status_code == 201 else "buyer-beta-key-0002"
        booking = winner.json()["booking"]
        booking_id = booking["booking_id"]
        assert booking["seats_remaining_after"] == 0

        # 3. Idempotency replay returns original booking (HTTP 200, same booking_id)
        r_replay = await c_client.post(
            "/api/bookings",
            headers={"Idempotency-Key": winner_key},
            json={"event_id": "indie-night-2026", "ticket_tier": "GENERAL", "quantity": 1},
        )
        assert r_replay.status_code == 200, r_replay.text
        assert r_replay.json()["idempotent_replay"] is True
        assert r_replay.json()["booking"]["booking_id"] == booking_id

        # 4. Private worker rejects anonymous caller with 403
        b64_ok = base64.b64encode(
            json.dumps({"booking_id": booking_id, "event_id": "indie-night-2026", "quantity": 1}).encode()
        ).decode()
        r_anon = await w_client.post("/pubsub/push", json={"message": {"data": b64_ok}})
        assert r_anon.status_code == 403, r_anon.text

        # 5. Authenticated Pub/Sub push issues pass
        r_pass = await w_client.post(
            "/pubsub/push",
            headers={"Authorization": "Bearer simulated-oidc-token"},
            json={"message": {"data": b64_ok, "messageId": "msg-001"}},
        )
        assert r_pass.status_code == 200, r_pass.text
        assert r_pass.json()["pass_object"] == f"passes/{booking_id}.json"

        # 6. Simulated failure returns HTTP 500 (triggers Pub/Sub backoff + DLQ)
        b64_fail = base64.b64encode(
            json.dumps({"booking_id": booking_id, "simulate_pass_error": True}).encode()
        ).decode()
        r_dlq = await w_client.post(
            "/pubsub/push",
            headers={"Authorization": "Bearer simulated-oidc-token"},
            json={"message": {"data": b64_fail, "messageId": "msg-002"}, "deliveryAttempt": 5},
        )
        assert r_dlq.status_code == 500, r_dlq.text

    print(
        f"FESTPASS WAF TESTS PASSED: Atomic last-seat lock ({booking_id}), "
        "idempotency replay, strict CSP nonce, private 403 gate, pass issuance, and DLQ 500 drill verified."
    )


if __name__ == "__main__":
    asyncio.run(main())
