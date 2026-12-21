"""Scenario 1 Reference App: Community Event Photo & Receipt Wall.

Integrates Cloud Run + Cloud Storage using keyless Application Default
Credentials (`google.auth.default()` / attached Cloud Run Service Account).
Supports local dry-run storage when `GCS_BUCKET_NAME` is unset so workshop
participants can verify uploads locally before deploying to Cloud Run.
"""

from __future__ import annotations

import html
import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, Request, Response, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse

ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp", "text/plain"}
MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MiB limit
SAFE_BASENAME = re.compile(r"[^a-zA-Z0-9._-]+")

LOCAL_FALLBACK_DIR = Path(os.environ.get("LOCAL_UPLOAD_DIR", "/tmp/event-wall-local")).resolve()

app = FastAPI(title="Community Event Photo & Receipt Wall", version="1.0.0", redoc_url=None)


@app.middleware("http")
async def security_headers(request: Request, call_next: Any) -> Response:
    response: Response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'unsafe-inline'; frame-ancestors 'none'"
    )
    response.headers["Cache-Control"] = "no-store"
    return response


def _get_gcs_bucket():
    """Returns a keyless Cloud Storage bucket handle if GCS_BUCKET_NAME is configured."""
    bucket_name = os.environ.get("GCS_BUCKET_NAME", "").strip()
    if not bucket_name or bucket_name == "YOUR_BUCKET_NAME":
        return None
    from google.cloud import storage  # Lazy import so local dry-run works cleanly

    client = storage.Client()
    return client.bucket(bucket_name)


def _save_item(safe_name: str, data: bytes, content_type: str, caption: str) -> dict[str, Any]:
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    object_name = f"uploads/{uuid.uuid4().hex[:8]}_{safe_name}"
    meta = {
        "object_name": object_name,
        "caption": caption[:200],
        "content_type": content_type,
        "size_bytes": len(data),
        "uploaded_at": timestamp,
    }

    bucket = _get_gcs_bucket()
    if bucket is not None:
        blob = bucket.blob(object_name)
        blob.metadata = {"caption": meta["caption"], "uploaded_at": timestamp}
        blob.upload_from_string(data, content_type=content_type)
        meta["storage_mode"] = "cloud_storage"
    else:
        LOCAL_FALLBACK_DIR.mkdir(parents=True, exist_ok=True)
        target = (LOCAL_FALLBACK_DIR / f"{uuid.uuid4().hex[:8]}_{safe_name}").resolve()
        if not target.is_relative_to(LOCAL_FALLBACK_DIR):
            raise HTTPException(status_code=400, detail="Invalid upload path.")
        target.write_bytes(data)
        (target.with_suffix(target.suffix + ".meta.json")).write_text(
            json.dumps(meta), encoding="utf-8"
        )
        meta["storage_mode"] = "local_dry_run"

    return meta


def _list_items(limit: int = 20) -> list[dict[str, Any]]:
    bucket = _get_gcs_bucket()
    items: list[dict[str, Any]] = []
    if bucket is not None:
        for blob in bucket.list_blobs(prefix="uploads/", max_results=limit):
            md = blob.metadata or {}
            items.append(
                {
                    "object_name": blob.name,
                    "caption": md.get("caption", "(no caption)"),
                    "size_bytes": blob.size or 0,
                    "uploaded_at": md.get("uploaded_at", ""),
                    "storage_mode": "cloud_storage",
                }
            )
        return items

    if LOCAL_FALLBACK_DIR.exists():
        for mf in sorted(LOCAL_FALLBACK_DIR.glob("*.meta.json"), reverse=True)[:limit]:
            items.append(json.loads(mf.read_text(encoding="utf-8")))
    return items


@app.get("/health")
@app.get("/healthz")
async def healthz() -> dict[str, str]:
    mode = "cloud_storage" if os.environ.get("GCS_BUCKET_NAME") else "local_dry_run"
    return {"status": "ok", "storage_mode": mode}


@app.get("/api/items")
async def list_items_api() -> dict[str, Any]:
    return {"items": _list_items()}


@app.post("/api/upload")
async def upload_item_api(
    caption: str = Form(default="", max_length=200),
    file: UploadFile = File(...),
) -> dict[str, Any]:
    content_type = file.content_type or "application/octet-stream"
    if content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Upload PNG, JPEG, WebP, or plain text.",
        )

    raw_bytes = await file.read()
    if len(raw_bytes) == 0 or len(raw_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="File must be between 1 byte and 5 MiB.")

    original = Path(file.filename or "upload.bin").name
    safe_name = SAFE_BASENAME.sub("_", original)[:80] or "upload.bin"
    saved = _save_item(safe_name, raw_bytes, content_type, caption.strip())
    return {"status": "uploaded", "item": saved}


@app.post("/upload")
async def upload_form(
    caption: str = Form(default="", max_length=200),
    file: UploadFile = File(...),
) -> RedirectResponse:
    await upload_item_api(caption=caption, file=file)
    return RedirectResponse(url="/", status_code=303)


@app.get("/", response_class=HTMLResponse)
async def gallery_page() -> str:
    items = _list_items()
    cards = []
    for it in items:
        cap = html.escape(str(it.get("caption", "")))
        name = html.escape(str(it.get("object_name", "")))
        sz = int(it.get("size_bytes", 0))
        ts = html.escape(str(it.get("uploaded_at", "")))
        cards.append(
            f"<div class='card'><strong>{cap}</strong><div class='meta'>{name} ({sz} bytes) | {ts}</div></div>"
        )
    cards_html = "".join(cards) if cards else "<p class='meta'>No uploads yet. Add your first photo or receipt above.</p>"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Community Event Photo &amp; Receipt Wall</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, Roboto, sans-serif; max-width: 720px; margin: 2rem auto; padding: 0 1rem; background: #f8fafc; color: #0f172a; }}
    .box {{ background: #fff; border: 1px solid #cbd5e1; border-radius: 10px; padding: 1.25rem; margin-bottom: 1.5rem; }}
    .card {{ background: #fff; border-left: 4px solid #1a73e8; border-radius: 6px; padding: 0.85rem 1rem; margin-bottom: 0.75rem; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }}
    .meta {{ color: #64748b; font-size: 0.85rem; margin-top: 0.25rem; }}
    button {{ background: #1a73e8; color: #fff; border: 0; border-radius: 6px; padding: 0.6rem 1.2rem; font-weight: 600; cursor: pointer; }}
    input[type=text] {{ width: 100%; padding: 0.5rem; margin: 0.4rem 0 0.8rem; border: 1px solid #cbd5e1; border-radius: 6px; box-sizing: border-box; }}
  </style>
</head>
<body>
  <h1>Community Event Photo &amp; Receipt Wall</h1>
  <div class="box">
    <form action="/upload" method="post" enctype="multipart/form-data">
      <label>Short Caption</label>
      <input type="text" name="caption" maxlength="200" placeholder="Keynote badge or coffee receipt" required />
      <label>Select Image (PNG/JPEG/WebP) or Text Receipt</label><br/>
      <input type="file" name="file" required /><br/><br/>
      <button type="submit">Upload to Cloud Storage</button>
    </form>
  </div>
  <h2>Recent Uploads</h2>
  {cards_html}
</body>
</html>"""
