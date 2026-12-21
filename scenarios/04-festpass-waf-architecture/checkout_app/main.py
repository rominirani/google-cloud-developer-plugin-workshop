"""Part 6 (Optional) FestPass Checkout API (`festpass-checkout`).

Demonstrates Well-Architected Framework (WAF) design choices in real code:
- Reliability: Atomic Firestore seat-lock transaction (zero overselling) +
  Idempotency-Key deduplication so client retries never double-book.
- Security: Strict Pydantic input validation, strict CSP with per-request nonce,
  zero static JSON keys, and zero raw PII written to stdout logs.
- Operational Excellence: Structured JSON logs carrying `booking_id` for
  cross-service correlation in Cloud Logging.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import secrets
import sys
import threading
import time
import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Request, Response
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, ConfigDict, Field

logging.basicConfig(stream=sys.stdout, level=logging.INFO, format="%(message)s")
logger = logging.getLogger("festpass-checkout")

app = FastAPI(title="FestPass Checkout API (WAF Core)", version="1.0.0", redoc_url=None)

EVENT_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{2,40}$")
IDEMPOTENCY_RE = re.compile(r"^[A-Za-z0-9._-]{8,64}$")

# Local thread-safe in-memory state used ONLY when GOOGLE_CLOUD_PROJECT is unset
_LOCAL_LOCK = threading.Lock()
LOCAL_EVENTS: dict[str, dict[str, Any]] = {}
LOCAL_BOOKINGS: dict[str, dict[str, Any]] = {}
LOCAL_IDEMPOTENCY: dict[str, str] = {}
LOCAL_PUBLISHED: list[dict[str, Any]] = []


def _cloud_project() -> str:
    proj = os.environ.get("GOOGLE_CLOUD_PROJECT", "").strip()
    return "" if proj in ("", "YOUR_PROJECT_ID", "PROJECT_ID") else proj


def _initial_seats() -> int:
    try:
        val = int(os.environ.get("INITIAL_SEATS", "1"))
        return max(1, min(val, 10000))
    except ValueError:
        return 1


def _log_json(severity: str, message: str, **fields: Any) -> None:
    payload = {
        "severity": severity,
        "service": "festpass-checkout",
        "message": message,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        **fields,
    }
    logger.info(json.dumps(payload))


@app.middleware("http")
async def security_headers(request: Request, call_next: Any) -> Response:
    nonce = secrets.token_urlsafe(16)
    request.state.csp_nonce = nonce
    start = time.monotonic()
    response: Response = await call_next(request)
    elapsed_ms = round((time.monotonic() - start) * 1000, 1)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Content-Security-Policy"] = (
        f"default-src 'self'; script-src 'nonce-{nonce}'; style-src 'nonce-{nonce}'; "
        "object-src 'none'; frame-ancestors 'none'"
    )
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Response-Time-Ms"] = str(elapsed_ms)
    return response


class BookingRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: str = Field(default="indie-night-2026", min_length=3, max_length=41)
    ticket_tier: str = Field(default="GENERAL", pattern=r"^(GENERAL|VIP)$")
    quantity: int = Field(default=1, ge=1, le=4)
    simulate_pass_error: bool = Field(default=False)


def _book_local_atomic(req: BookingRequest, idempotency_key: str) -> tuple[dict[str, Any], bool]:
    """Thread-safe local equivalent of the Firestore atomic transaction."""
    with _LOCAL_LOCK:
        if idempotency_key in LOCAL_IDEMPOTENCY:
            existing_id = LOCAL_IDEMPOTENCY[idempotency_key]
            return LOCAL_BOOKINGS[existing_id], True

        event = LOCAL_EVENTS.setdefault(
            req.event_id,
            {"event_id": req.event_id, "seats_remaining": _initial_seats()},
        )
        if event["seats_remaining"] < req.quantity:
            raise HTTPException(status_code=409, detail="Sold Out: insufficient seats remaining.")

        event["seats_remaining"] -= req.quantity
        booking_id = f"FP-{uuid.uuid4().hex[:8].upper()}"
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        booking = {
            "booking_id": booking_id,
            "event_id": req.event_id,
            "ticket_tier": req.ticket_tier,
            "quantity": req.quantity,
            "status": "CONFIRMED_PENDING_PASS",
            "seats_remaining_after": event["seats_remaining"],
            "created_at": now,
            "updated_at": now,
        }
        LOCAL_BOOKINGS[booking_id] = booking
        LOCAL_IDEMPOTENCY[idempotency_key] = booking_id
        LOCAL_PUBLISHED.append(
            {
                "booking_id": booking_id,
                "event_id": req.event_id,
                "ticket_tier": req.ticket_tier,
                "quantity": req.quantity,
                "simulate_pass_error": req.simulate_pass_error,
            }
        )
        return booking, False


def _book_firestore_atomic(
    project_id: str, req: BookingRequest, idempotency_key: str
) -> tuple[dict[str, Any], bool]:
    """Atomic Firestore transaction guaranteeing zero overselling + idempotent retries."""
    from google.cloud import firestore

    db = firestore.Client(project=project_id)
    event_ref = db.collection("festpass_events").document(req.event_id)
    idem_ref = db.collection("festpass_idempotency").document(idempotency_key)
    bookings_col = db.collection("festpass_bookings")

    @firestore.transactional
    def _txn(transaction: firestore.Transaction) -> tuple[dict[str, Any], bool]:
        idem_snap = idem_ref.get(transaction=transaction)
        if idem_snap.exists:
            existing_id = idem_snap.to_dict()["booking_id"]
            existing_snap = bookings_col.document(existing_id).get(transaction=transaction)
            return existing_snap.to_dict(), True

        event_snap = event_ref.get(transaction=transaction)
        if event_snap.exists:
            seats = int(event_snap.to_dict().get("seats_remaining", 0))
        else:
            seats = _initial_seats()

        if seats < req.quantity:
            raise HTTPException(status_code=409, detail="Sold Out: insufficient seats remaining.")

        remaining = seats - req.quantity
        booking_id = f"FP-{uuid.uuid4().hex[:8].upper()}"
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        booking = {
            "booking_id": booking_id,
            "event_id": req.event_id,
            "ticket_tier": req.ticket_tier,
            "quantity": req.quantity,
            "status": "CONFIRMED_PENDING_PASS",
            "seats_remaining_after": remaining,
            "created_at": now,
            "updated_at": now,
        }
        transaction.set(event_ref, {"event_id": req.event_id, "seats_remaining": remaining}, merge=True)
        transaction.set(bookings_col.document(booking_id), booking)
        transaction.set(idem_ref, {"booking_id": booking_id, "created_at": now})
        return booking, False

    transaction = db.transaction()
    return _txn(transaction)


@app.get("/health")
async def health() -> dict[str, str]:
    mode = "gcp" if _cloud_project() else "local_dry_run"
    return {"status": "ok", "service": "festpass-checkout", "mode": mode}


@app.get("/api/events/{event_id}")
async def get_event(event_id: str) -> dict[str, Any]:
    if not EVENT_ID_RE.match(event_id):
        raise HTTPException(status_code=400, detail="Invalid event_id format.")
    proj = _cloud_project()
    if proj:
        from google.cloud import firestore

        db = firestore.Client(project=proj)
        snap = db.collection("festpass_events").document(event_id).get()
        if snap.exists:
            return snap.to_dict()
        return {"event_id": event_id, "seats_remaining": _initial_seats(), "seeded": False}

    with _LOCAL_LOCK:
        event = LOCAL_EVENTS.get(event_id, {"event_id": event_id, "seats_remaining": _initial_seats()})
        return dict(event)


@app.get("/api/bookings/{booking_id}")
async def get_booking(booking_id: str) -> dict[str, Any]:
    if not re.match(r"^FP-[A-F0-9]{8}$", booking_id):
        raise HTTPException(status_code=400, detail="Invalid booking_id format.")
    proj = _cloud_project()
    if proj:
        from google.cloud import firestore

        db = firestore.Client(project=proj)
        snap = db.collection("festpass_bookings").document(booking_id).get()
        if not snap.exists:
            raise HTTPException(status_code=404, detail="Booking not found.")
        return snap.to_dict()

    with _LOCAL_LOCK:
        if booking_id not in LOCAL_BOOKINGS:
            raise HTTPException(status_code=404, detail="Booking not found.")
        return dict(LOCAL_BOOKINGS[booking_id])


@app.post("/api/bookings", status_code=201)
async def create_booking(
    req: BookingRequest,
    response: Response,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> dict[str, Any]:
    # TODO(security): In production, enable Cloud Armor rate-limiting + user JWT auth
    # via the Terraform production edge module (`enable_production_edge = true`).
    if not EVENT_ID_RE.match(req.event_id):
        raise HTTPException(status_code=400, detail="Invalid event_id format.")
    if not idempotency_key or not IDEMPOTENCY_RE.match(idempotency_key):
        raise HTTPException(
            status_code=400,
            detail="Missing or invalid Idempotency-Key header (8 to 64 safe chars required).",
        )

    key_hash = hashlib.sha256(idempotency_key.encode("utf-8")).hexdigest()[:12]
    proj = _cloud_project()

    if proj:
        booking, is_replay = _book_firestore_atomic(proj, req, idempotency_key)
        if is_replay:
            response.status_code = 200
            _log_json(
                "INFO",
                "Idempotent booking replay returned existing record",
                booking_id=booking["booking_id"],
                event_id=req.event_id,
                idempotency_key_hash=key_hash,
                idempotent_replay=True,
            )
            return {"booking": booking, "idempotent_replay": True}

        from google.cloud import pubsub_v1

        topic_id = os.environ.get("PUBSUB_TOPIC", "festpass-bookings")
        publisher = pubsub_v1.PublisherClient()
        topic_path = publisher.topic_path(proj, topic_id)
        event_payload = json.dumps(
            {
                "booking_id": booking["booking_id"],
                "event_id": req.event_id,
                "ticket_tier": req.ticket_tier,
                "quantity": req.quantity,
                "simulate_pass_error": req.simulate_pass_error,
            }
        ).encode("utf-8")
        msg_id = publisher.publish(topic_path, event_payload).result(timeout=10)
        _log_json(
            "INFO",
            "Booking confirmed atomically and queued for pass issuance",
            booking_id=booking["booking_id"],
            event_id=req.event_id,
            quantity=req.quantity,
            idempotency_key_hash=key_hash,
            pubsub_message_id=msg_id,
            simulate_pass_error=req.simulate_pass_error,
        )
        return {"booking": booking, "idempotent_replay": False, "pubsub_message_id": msg_id}

    booking, is_replay = _book_local_atomic(req, idempotency_key)
    if is_replay:
        response.status_code = 200
    _log_json(
        "INFO",
        "Local dry-run booking processed",
        booking_id=booking["booking_id"],
        event_id=req.event_id,
        idempotent_replay=is_replay,
    )
    return {"booking": booking, "idempotent_replay": is_replay}


@app.get("/", response_class=HTMLResponse)
async def storefront(request: Request) -> str:
    nonce = request.state.csp_nonce
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>FestPass WAF Ticket Checkout</title>
  <style nonce="{nonce}">
    body {{ font-family: -apple-system, BlinkMacSystemFont, Roboto, sans-serif; max-width: 680px; margin: 2rem auto; padding: 0 1rem; background: #f8fafc; color: #0f172a; }}
    .card {{ background: #fff; border: 1px solid #cbd5e1; border-radius: 10px; padding: 1.25rem; }}
    label {{ display: block; font-weight: 600; margin-top: 0.75rem; }}
    input, select {{ width: 100%; padding: 0.5rem; margin-top: 0.25rem; border: 1px solid #cbd5e1; border-radius: 6px; box-sizing: border-box; }}
    button {{ margin-top: 1rem; background: #1a73e8; color: #fff; border: 0; border-radius: 6px; padding: 0.65rem 1.2rem; font-weight: 600; cursor: pointer; }}
    pre {{ background: #0f172a; color: #e2e8f0; padding: 0.9rem; border-radius: 6px; overflow-x: auto; }}
  </style>
</head>
<body>
  <h1>FestPass Ticket Drop (WAF Architecture Core)</h1>
  <div class="card">
    <label for="eventId">Event ID</label>
    <input id="eventId" value="indie-night-2026" />
    <label for="tier">Ticket Tier</label>
    <select id="tier">
      <option value="GENERAL">GENERAL</option>
      <option value="VIP">VIP</option>
    </select>
    <label for="qty">Quantity (1 to 4)</label>
    <input id="qty" type="number" min="1" max="4" value="1" />
    <label for="idemKey">Idempotency Key</label>
    <input id="idemKey" value="buyer-checkout-0001" />
    <button id="bookBtn" type="button">Reserve Ticket Atomically</button>
    <pre id="result">Ready.</pre>
  </div>
  <script nonce="{nonce}">
    document.getElementById("bookBtn").addEventListener("click", async () => {{
      const out = document.getElementById("result");
      out.textContent = "Submitting atomic booking...";
      const resp = await fetch("/api/bookings", {{
        method: "POST",
        headers: {{
          "Content-Type": "application/json",
          "Idempotency-Key": document.getElementById("idemKey").value
        }},
        body: JSON.stringify({{
          event_id: document.getElementById("eventId").value,
          ticket_tier: document.getElementById("tier").value,
          quantity: parseInt(document.getElementById("qty").value, 10)
        }})
      }});
      const data = await resp.json();
      out.textContent = "HTTP " + resp.status + "\\n" + JSON.stringify(data, null, 2);
    }});
  </script>
</body>
</html>"""
