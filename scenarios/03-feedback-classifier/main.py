"""Scenario 3 Reference App: Customer Feedback Classifier & Live Log Detective.

Combines:
  - Cloud Run web form & API (`POST /api/feedback`)
  - Current `google-genai` SDK with structured Pydantic JSON output
  - Partitioned BigQuery streaming insert (`feedback_events`)
  - Structured JSON Cloud Logging + controlled `/api/simulate-error` endpoint
    for the workshop "Break & Debug" Ops Detective exercise.
"""

from __future__ import annotations

import json
import logging
import os
import sys
import uuid
from datetime import datetime, timezone
from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, ConfigDict, Field

# Structured JSON logging so Cloud Logging parses severity and fields cleanly
class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "severity": record.levelname,
            "message": record.getMessage(),
            "logger": record.name,
        }
        extra = getattr(record, "extra_fields", None)
        if isinstance(extra, dict):
            payload.update(extra)
        return json.dumps(payload)


handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())
logger = logging.getLogger("feedback-classifier")
logger.setLevel(logging.INFO)
logger.handlers = [handler]

app = FastAPI(title="Customer Feedback Classifier (Scenario 3)", version="1.0.0", redoc_url=None)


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


class FeedbackInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    customer_email: str = Field(min_length=3, max_length=100)
    review_text: str = Field(min_length=5, max_length=1500)


class FeedbackClassification(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sentiment: Literal["POSITIVE", "NEUTRAL", "NEGATIVE"]
    category: Literal["BILLING", "SHIPPING", "PRODUCT_QUALITY", "SUPPORT", "OTHER"]
    urgency: Literal["LOW", "MEDIUM", "HIGH"]
    summary: str = Field(max_length=200)


def _cloud_project() -> str:
    proj = os.environ.get("GOOGLE_CLOUD_PROJECT", "").strip()
    return "" if proj in ("", "YOUR_PROJECT_ID", "PROJECT_ID") else proj


def classify_with_gemini(review_text: str) -> tuple[FeedbackClassification, str]:
    """Classifies feedback via current `google-genai` SDK (falls back cleanly in local dry-run)."""
    use_vertex = os.environ.get("GOOGLE_GENAI_USE_VERTEXAI", "").lower() == "true"
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    proj = _cloud_project()

    if (use_vertex and proj) or api_key:
        from google import genai
        from google.genai import types

        if use_vertex and proj:
            client = genai.Client(
                vertexai=True,
                project=proj,
                location=os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1"),
            )
        else:
            client = genai.Client(api_key=api_key)

        model_name = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
        resp = client.models.generate_content(
            model=model_name,
            contents=f"Classify this customer feedback into JSON:\n\n{review_text}",
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=FeedbackClassification,
                temperature=0.0,
            ),
        )
        return FeedbackClassification.model_validate_json(resp.text), f"gemini:{model_name}"

    # Deterministic local fallback so participants can test locally without keys
    lower = review_text.lower()
    if any(w in lower for w in ("broken", "charged twice", "damaged", "urgent", "refund")):
        return (
            FeedbackClassification(
                sentiment="NEGATIVE",
                category="BILLING" if "charged" in lower or "refund" in lower else "PRODUCT_QUALITY",
                urgency="HIGH",
                summary=review_text[:120],
            ),
            "local_dry_run_classifier",
        )
    return (
        FeedbackClassification(
            sentiment="POSITIVE",
            category="PRODUCT_QUALITY",
            urgency="LOW",
            summary=review_text[:120],
        ),
        "local_dry_run_classifier",
    )


def write_to_bigquery(row: dict[str, Any]) -> str:
    proj = _cloud_project()
    dataset = os.environ.get("BQ_DATASET", "customer_feedback")
    table = os.environ.get("BQ_TABLE", "feedback_events")
    if not proj:
        return "local_dry_run_skipped_bq"

    from google.cloud import bigquery

    client = bigquery.Client(project=proj)
    table_ref = f"{proj}.{dataset}.{table}"
    errors = client.insert_rows_json(table_ref, [row])
    if errors:
        logger.error(
            "BigQuery streaming insert failed",
            extra={"extra_fields": {"event": "bq_insert_error", "errors": str(errors)[:300]}},
        )
        raise HTTPException(status_code=502, detail="BigQuery insert failed.")
    return f"bigquery:{dataset}.{table}"


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok", "service": "feedback-classifier"}


@app.post("/api/feedback")
async def submit_feedback(payload: FeedbackInput) -> dict[str, Any]:
    event_id = f"FB-{uuid.uuid4().hex[:8].upper()}"
    now = datetime.now(timezone.utc)
    classification, classifier_mode = classify_with_gemini(payload.review_text)

    row = {
        "event_id": event_id,
        "event_date": now.strftime("%Y-%m-%d"),
        "created_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sentiment": classification.sentiment,
        "category": classification.category,
        "urgency": classification.urgency,
        "summary": classification.summary,
        "review_text": payload.review_text,
    }
    sink = write_to_bigquery(row)
    logger.info(
        "Classified customer feedback",
        extra={
            "extra_fields": {
                "event": "feedback_classified",
                "event_id": event_id,
                "urgency": classification.urgency,
                "category": classification.category,
            }
        },
    )
    return {
        "status": "processed",
        "event_id": event_id,
        "classifier_mode": classifier_mode,
        "sink": sink,
        "classification": classification.model_dump(),
    }


@app.post("/api/simulate-error")
async def simulate_error(reason: str = "missing_bq_partition_column") -> None:
    """Deliberate error endpoint for the Workshop Cloud Logging Detective step."""
    trace_code = f"ERR-{uuid.uuid4().hex[:6].upper()}"
    logger.error(
        f"Simulated pipeline failure ({trace_code}): {reason}",
        extra={
            "extra_fields": {
                "event": "simulated_workshop_error",
                "trace_code": trace_code,
                "reason": reason,
                "hint": "Check BigQuery table schema and partition column event_date.",
            }
        },
    )
    raise HTTPException(status_code=500, detail=f"Simulated error logged ({trace_code})")


@app.get("/", response_class=HTMLResponse)
async def feedback_form() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Customer Feedback Classifier</title>
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, Roboto, sans-serif; max-width: 720px; margin: 2rem auto; padding: 0 1rem; background: #f8fafc; color: #0f172a; }
    .box { background: #fff; border: 1px solid #cbd5e1; border-radius: 10px; padding: 1.25rem; margin-bottom: 1.5rem; }
    input, textarea { width: 100%; padding: 0.55rem; margin: 0.35rem 0 0.9rem; border: 1px solid #cbd5e1; border-radius: 6px; box-sizing: border-box; }
    button { background: #1a73e8; color: #fff; border: 0; border-radius: 6px; padding: 0.65rem 1.2rem; font-weight: 600; cursor: pointer; margin-right: 0.5rem; }
    button.err { background: #c5221f; }
  </style>
</head>
<body>
  <h1>Customer Feedback Classifier (Gemini + BigQuery)</h1>
  <div class="box">
    <label>Customer Email</label>
    <input id="email" value="reader@example.com" />
    <label>Feedback Note</label>
    <textarea id="note" rows="4">My credit card was charged twice for order #4412, please refund urgently.</textarea>
    <button onclick="sendFeedback()">Classify &amp; Save</button>
    <button class="err" onclick="simErr()">Simulate Error (Log Detective)</button>
    <pre id="out"></pre>
  </div>
  <script>
    async function sendFeedback() {
      const r = await fetch('/api/feedback', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          customer_email: document.getElementById('email').value,
          review_text: document.getElementById('note').value
        })
      });
      document.getElementById('out').textContent = JSON.stringify(await r.json(), null, 2);
    }
    async function simErr() {
      const r = await fetch('/api/simulate-error', { method: 'POST' });
      document.getElementById('out').textContent = 'HTTP ' + r.status + ': ' + JSON.stringify(await r.json());
    }
  </script>
</body>
</html>"""
