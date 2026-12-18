"""Automated ASGI & Security Tests for Scenario 1 (Event Photo & Receipt Wall)."""

from __future__ import annotations

import asyncio
import tempfile
from pathlib import Path

from httpx import ASGITransport, AsyncClient
import main as app_mod


async def run_tests() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        app_mod.LOCAL_FALLBACK_DIR = Path(tmp).resolve()
        async with AsyncClient(transport=ASGITransport(app=app_mod.app), base_url="http://127.0.0.1") as c:
            r_h = await c.get("/healthz")
            assert r_h.status_code == 200 and r_h.json()["status"] == "ok"
            assert r_h.headers["x-content-type-options"] == "nosniff"
            assert r_h.headers["x-frame-options"] == "DENY"

            # Valid plain-text receipt upload with XSS test payload in caption
            r_up = await c.post(
                "/api/upload",
                data={"caption": "<script>alert(1)</script> Coffee receipt"},
                files={"file": ("../receipt.txt", b"Latte $4.50", "text/plain")},
            )
            assert r_up.status_code == 200, r_up.text
            obj_name = r_up.json()["item"]["object_name"]
            assert ".." not in obj_name

            # Verify XSS payload is escaped in HTML gallery
            r_html = await c.get("/")
            assert r_html.status_code == 200
            assert "<script>alert(1)</script>" not in r_html.text
            assert "&lt;script&gt;alert(1)&lt;/script&gt;" in r_html.text

            # Reject unsupported MIME type
            r_bad = await c.post(
                "/api/upload",
                data={"caption": "bad"},
                files={"file": ("evil.exe", b"MZ...", "application/x-msdownload")},
            )
            assert r_bad.status_code == 400
    print("SCENARIO 1 TESTS PASSED: Upload, filename sanitization, MIME guard, and XSS escaping verified.")


if __name__ == "__main__":
    asyncio.run(run_tests())
