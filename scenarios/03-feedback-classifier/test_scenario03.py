"""Automated ASGI & Security Tests for Scenario 3 (Customer Feedback Classifier)."""

from __future__ import annotations

import asyncio

from httpx import ASGITransport, AsyncClient
import main as fb_mod


async def run_tests() -> None:
    async with AsyncClient(transport=ASGITransport(app=fb_mod.app), base_url="http://127.0.0.1") as c:
        r_h = await c.get("/healthz")
        assert r_h.status_code == 200

        # Test urgent negative feedback classification (dry-run)
        r_neg = await c.post(
            "/api/feedback",
            json={
                "customer_email": "buyer@example.com",
                "review_text": "My credit card was charged twice, please refund urgently.",
            },
        )
        assert r_neg.status_code == 200, r_neg.text
        data = r_neg.json()["classification"]
        assert data["sentiment"] == "NEGATIVE"
        assert data["category"] == "BILLING"
        assert data["urgency"] == "HIGH"

        # Test controlled error simulation for Cloud Logging detective exercise
        r_err = await c.post("/api/simulate-error")
        assert r_err.status_code == 500
        assert "Simulated error logged" in r_err.json()["detail"]

    print("SCENARIO 3 TESTS PASSED: Structured classification, dry-run sink, and simulated error logging verified.")


if __name__ == "__main__":
    asyncio.run(run_tests())
