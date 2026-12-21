"""Scenario 2 Public Storefront: Tea-Shop Order Intake (`order-web`).

Saves incoming tea orders to Firestore (`status: RECEIVED`) and publishes a
Pub/Sub event so the private `kitchen-worker` Cloud Run service fulfills the
order asynchronously without slowing down checkout.
"""

from __future__ import annotations

import html
import json
import os
import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, Request, Response
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="Tea-Shop Order Intake (order-web)", version="1.0.0", redoc_url=None)

# In-memory store used only when GOOGLE_CLOUD_PROJECT is unset (local dry-run mode)
LOCAL_ORDERS: dict[str, dict[str, Any]] = {}


@app.middleware("http")
async def security_headers(request: Request, call_next: Any) -> Response:
    response: Response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'"
    )
    response.headers["Cache-Control"] = "no-store"
    return response


class TeaOrderRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    customer_name: str = Field(min_length=1, max_length=60)
    drink: str = Field(pattern=r"^(Masala Chai|Matcha Latte|Earl Grey|Iced Lemon Tea)$")
    quantity: int = Field(ge=1, le=20)


def _cloud_project() -> str:
    proj = os.environ.get("GOOGLE_CLOUD_PROJECT", "").strip()
    return "" if proj in ("", "YOUR_PROJECT_ID", "PROJECT_ID") else proj


@app.get("/health")
@app.get("/healthz")
async def healthz() -> dict[str, str]:
    mode = "gcp" if _cloud_project() else "local_dry_run"
    return {"status": "ok", "service": "order-web", "mode": mode}


@app.post("/api/orders")
async def create_order(order: TeaOrderRequest) -> dict[str, Any]:
    order_id = f"TEA-{uuid.uuid4().hex[:6].upper()}"
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    record = {
        "order_id": order_id,
        "customer_name": order.customer_name.strip(),
        "drink": order.drink,
        "quantity": order.quantity,
        "status": "RECEIVED",
        "created_at": now,
        "updated_at": now,
    }

    proj = _cloud_project()
    topic_id = os.environ.get("PUBSUB_TOPIC", "tea-orders")
    if proj:
        from google.cloud import firestore, pubsub_v1

        db = firestore.Client(project=proj)
        db.collection("orders").document(order_id).set(record)

        publisher = pubsub_v1.PublisherClient()
        topic_path = publisher.topic_path(proj, topic_id)
        payload = json.dumps({"order_id": order_id, "drink": order.drink}).encode("utf-8")
        msg_id = publisher.publish(topic_path, payload).result(timeout=10)
        return {"status": "queued", "order": record, "pubsub_message_id": msg_id}

    LOCAL_ORDERS[order_id] = record
    return {"status": "queued_local_dry_run", "order": record}


@app.get("/api/orders")
async def list_orders() -> dict[str, Any]:
    proj = _cloud_project()
    if proj:
        from google.cloud import firestore

        db = firestore.Client(project=proj)
        docs = db.collection("orders").order_by("created_at", direction=firestore.Query.DESCENDING).limit(20).stream()
        return {"orders": [d.to_dict() for d in docs]}
    return {"orders": list(reversed(list(LOCAL_ORDERS.values())))[:20]}


@app.get("/", response_class=HTMLResponse)
async def storefront() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Tea-Shop Order Intake</title>
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, Roboto, sans-serif; max-width: 720px; margin: 2rem auto; padding: 0 1rem; background: #f8fafc; color: #0f172a; }
    .box { background: #fff; border: 1px solid #cbd5e1; border-radius: 10px; padding: 1.25rem; margin-bottom: 1.5rem; }
    input, select { width: 100%; padding: 0.55rem; margin: 0.35rem 0 0.9rem; border: 1px solid #cbd5e1; border-radius: 6px; box-sizing: border-box; }
    button { background: #137333; color: #fff; border: 0; border-radius: 6px; padding: 0.65rem 1.25rem; font-weight: 600; cursor: pointer; }
  </style>
</head>
<body>
  <h1>Tea-Shop Order Intake</h1>
  <div class="box">
    <label>Customer Name</label>
    <input id="cust" placeholder="Asha" value="Asha" />
    <label>Drink</label>
    <select id="drink">
      <option>Masala Chai</option>
      <option>Matcha Latte</option>
      <option>Earl Grey</option>
      <option>Iced Lemon Tea</option>
    </select>
    <label>Quantity</label>
    <input id="qty" type="number" min="1" max="20" value="2" />
    <button onclick="placeOrder()">Place Order</button>
    <pre id="out"></pre>
  </div>
  <script>
    async function placeOrder() {
      const resp = await fetch('/api/orders', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          customer_name: document.getElementById('cust').value,
          drink: document.getElementById('drink').value,
          quantity: parseInt(document.getElementById('qty').value, 10)
        })
      });
      document.getElementById('out').textContent = JSON.stringify(await resp.json(), null, 2);
    }
  </script>
</body>
</html>"""
