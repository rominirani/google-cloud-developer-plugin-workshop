"""Scenario 2 Private Worker: Tea-Shop Kitchen Queue (`kitchen-worker`).

Deployed with `--no-allow-unauthenticated` so only the Pub/Sub push subscription
Service Account (`roles/run.invoker`) can call it. Decodes the Pub/Sub push
envelope and marks the order `READY` in Firestore.
"""

from __future__ import annotations

import base64
import json
import os
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict

app = FastAPI(title="Tea-Shop Kitchen Worker (Private)", version="1.0.0", redoc_url=None)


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


PubSubPushEnvelope.model_rebuild()


def _cloud_project() -> str:
    proj = os.environ.get("GOOGLE_CLOUD_PROJECT", "").strip()
    return "" if proj in ("", "YOUR_PROJECT_ID", "PROJECT_ID") else proj


@app.get("/health")
@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok", "service": "kitchen-worker"}


@app.post("/pubsub/push")
async def handle_pubsub_push(
    envelope: PubSubPushEnvelope,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    """Handles authenticated Pub/Sub push notifications and updates order status."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=403, detail="Missing Pub/Sub OIDC Bearer token.")

    try:
        decoded = json.loads(base64.b64decode(envelope.message.data).decode("utf-8"))
        order_id = str(decoded["order_id"])
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid Pub/Sub payload: {type(exc).__name__}") from exc

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    proj = _cloud_project()
    if proj:
        from google.cloud import firestore

        db = firestore.Client(project=proj)
        db.collection("orders").document(order_id).set(
            {"status": "READY", "updated_at": now}, merge=True
        )
        return {"status": "order_ready", "order_id": order_id, "mode": "firestore"}

    return {"status": "order_ready", "order_id": order_id, "mode": "local_dry_run", "updated_at": now}
