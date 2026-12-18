"""Automated ASGI & Security Tests for Scenario 2 (Tea-Shop Order Queue)."""

from __future__ import annotations

import asyncio
import base64
import importlib.util
import json
import sys
from pathlib import Path

from httpx import ASGITransport, AsyncClient


def _load(name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(name, file_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


async def run_tests() -> None:
    base = Path(__file__).resolve().parent
    web_mod = _load("order_web_main", base / "order_web" / "main.py")
    worker_mod = _load("kitchen_worker_main", base / "kitchen_worker" / "main.py")

    # 1. Test public order-web intake & validation
    async with AsyncClient(transport=ASGITransport(app=web_mod.app), base_url="http://127.0.0.1") as c:
        r_ok = await c.post("/api/orders", json={"customer_name": "Asha", "drink": "Masala Chai", "quantity": 2})
        assert r_ok.status_code == 200
        order_id = r_ok.json()["order"]["order_id"]

        r_bad = await c.post("/api/orders", json={"customer_name": "Asha", "drink": "Unknown Drink", "quantity": 1})
        assert r_bad.status_code == 422

    # 2. Test private kitchen-worker OIDC 403 boundary & valid Pub/Sub push decoding
    payload = base64.b64encode(json.dumps({"order_id": order_id, "drink": "Masala Chai"}).encode()).decode()
    envelope = {"message": {"data": payload, "messageId": "msg-1"}}

    async with AsyncClient(transport=ASGITransport(app=worker_mod.app), base_url="http://127.0.0.1") as c:
        r_unauth = await c.post("/pubsub/push", json=envelope)
        assert r_unauth.status_code == 403, f"Expected 403 without Bearer token, got {r_unauth.status_code}"

        r_auth = await c.post(
            "/pubsub/push",
            headers={"Authorization": "Bearer simulated-pubsub-oidc-token"},
            json=envelope,
        )
        assert r_auth.status_code == 200
        assert r_auth.json()["status"] == "order_ready"
        assert r_auth.json()["order_id"] == order_id

    print("SCENARIO 2 TESTS PASSED: Order intake, schema validation, 403 OIDC gate, and Pub/Sub push decode verified.")


if __name__ == "__main__":
    asyncio.run(run_tests())
