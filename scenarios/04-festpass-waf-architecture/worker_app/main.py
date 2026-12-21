"""Part 6 (Optional) FestPass Private Pass-Issuer Worker (`festpass-worker`).

Deployed with `--no-allow-unauthenticated` so ONLY the Pub/Sub OIDC push
Service Account (`roles/run.invoker`) can invoke it.

Demonstrates WAF Reliability + Cost Optimization + Security in practice:
- Happy path: Writes a JSON pass receipt (`passes/FP-XXXXXXXX.json`) into the
  private UBLA Cloud Storage bucket (with 30d Nearline / 90d Archive lifecycle
  rules) and updates Firestore status to `PASS_ISSUED`.
- Poison / simulated failure path: Returns HTTP 500 with structured JSON error
  logs so Pub/Sub performs exponential backoff retries and routes the message
  safely into the Dead-Letter Topic (`festpass-bookings-dlq`) after 5 attempts.
"""

from __future__ import annotations

import base64
import json
import logging
import os
import re
import sys
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict

logging.basicConfig(stream=sys.stdout, level=logging.INFO, format="%(message)s")
logger = logging.getLogger("festpass-worker")

app = FastAPI(title="FestPass Private Pass Worker (WAF Core)", version="1.0.0", redoc_url=None)

BOOKING_ID_RE = re.compile(r"^FP-[A-F0-9]{8}$")
LOCAL_PASSES: dict[str, dict[str, Any]] = {}


def _cloud_project() -> str:
    proj = os.environ.get("GOOGLE_CLOUD_PROJECT", "").strip()
    return "" if proj in ("", "YOUR_PROJECT_ID", "PROJECT_ID") else proj


def _log_json(severity: str, message: str, **fields: Any) -> None:
    payload = {
        "severity": severity,
        "service": "festpass-worker",
        "message": message,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        **fields,
    }
    logger.info(json.dumps(payload))


@app.middleware("http")
async def security_headers(request: Request, call_next: Any) -> Response:
    response: Response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    response.headers["Cache-Control"] = "no-store"
    return response


class PubSubMessage(BaseModel):
    model_config = ConfigDict(extra="allow")

    data: str
    messageId: str | None = None


class PubSubPushEnvelope(BaseModel):
    model_config = ConfigDict(extra="allow")

    message: PubSubMessage
    subscription: str | None = None
    deliveryAttempt: int | None = None


PubSubPushEnvelope.model_rebuild()


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "festpass-worker"}


@app.post("/pubsub/push")
async def handle_pubsub_push(
    envelope: PubSubPushEnvelope,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=403, detail="Missing Pub/Sub OIDC Bearer token.")

    try:
        raw = base64.b64decode(envelope.message.data).decode("utf-8")
        decoded = json.loads(raw)
        booking_id = str(decoded["booking_id"])
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid Pub/Sub payload: {type(exc).__name__}") from exc

    if not BOOKING_ID_RE.match(booking_id):
        raise HTTPException(status_code=400, detail="Invalid booking_id pattern.")

    # Controlled failure path to demonstrate Pub/Sub exponential backoff + Dead-Letter Topic
    if decoded.get("simulate_pass_error") is True:
        _log_json(
            "ERROR",
            "Simulated pass rendering failure; returning 500 for Pub/Sub backoff and DLQ",
            booking_id=booking_id,
            delivery_attempt=envelope.deliveryAttempt or 1,
            pubsub_message_id=envelope.message.messageId,
        )
        raise HTTPException(status_code=500, detail="Transient pass renderer failure (DLQ drill).")

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    pass_object_path = f"passes/{booking_id}.json"
    pass_doc = {
        "booking_id": booking_id,
        "event_id": str(decoded.get("event_id", "unknown")),
        "ticket_tier": str(decoded.get("ticket_tier", "GENERAL")),
        "quantity": int(decoded.get("quantity", 1)),
        "issued_at": now,
        "pass_object": pass_object_path,
    }

    proj = _cloud_project()
    bucket_name = os.environ.get("PASSES_BUCKET", "").strip()
    if proj:
        from google.cloud import firestore, storage

        if bucket_name:
            gcs = storage.Client(project=proj)
            blob = gcs.bucket(bucket_name).blob(pass_object_path)
            blob.upload_from_string(json.dumps(pass_doc, indent=2), content_type="application/json")

        db = firestore.Client(project=proj)
        db.collection("festpass_bookings").document(booking_id).set(
            {"status": "PASS_ISSUED", "pass_object": pass_object_path, "updated_at": now},
            merge=True,
        )
        _log_json(
            "INFO",
            "Digital pass issued to private GCS bucket and Firestore updated",
            booking_id=booking_id,
            pass_object=pass_object_path,
            bucket=bucket_name,
        )
        return {"status": "pass_issued", "booking_id": booking_id, "pass_object": pass_object_path}

    LOCAL_PASSES[booking_id] = pass_doc
    _log_json(
        "INFO",
        "Local dry-run digital pass issued",
        booking_id=booking_id,
        pass_object=pass_object_path,
    )
    return {"status": "pass_issued", "booking_id": booking_id, "pass_object": pass_object_path, "mode": "local_dry_run"}
