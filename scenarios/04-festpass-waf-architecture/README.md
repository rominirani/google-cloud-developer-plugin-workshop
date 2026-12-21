# Scenario 4 (Optional Architect Track): Designing and Building FestPass With the Well-Architected Framework

**Level:** Intermediate to Advanced (Optional Part 6) | **Estimated Time:** 30 to 45 minutes | **Services:** 2x Cloud Run (`festpass-checkout` + private `festpass-worker`), Firestore (Atomic Transactions), Pub/Sub (OIDC Push + Exponential Backoff + Dead-Letter Topic), Cloud Storage (UBLA + Lifecycle Tiering), Cloud Monitoring (Golden Signals 5xx Alert), Terraform IaC (with toggleable Global LB + Cloud Armor + Cloud CDN)

In Scenarios 1 to 3, we moved fast from one upfront prompt to working serverless prototypes. In this optional Part 6 scenario, we step into a real production planning scenario: **FestPass**, a concert and local marathon ticket-drop platform where traffic sits near zero most of the month, then spikes 100x at 10:00 AM on drop day.

Instead of asking the agent to write code right away, you pair **`google-cloud-solution-architecture` (`v1.0.10`)** with the six **`google-cloud-waf-*` pillar skills** to:
1. Catch deliberate **Cost vs. Reliability** and **Security vs. Public Access** contradictions before writing line 1 of code.
2. Produce a complete 6-pillar **Solution Architecture Guide** ([`solution-architecture-guide.md`](./solution-architecture-guide.md)) and validated **Terraform IaC** ([`infra/main.tf`](./infra/main.tf)).
3. Prove the concrete WAF mechanics live in a sandbox project: **atomic last-seat locking** (`201` vs. `409`), **idempotent retry replay**, **Pub/Sub Dead-Letter Topic (DLQ) failure isolation**, **GCS lifecycle tiering**, **mandatory cost labels**, and **correlated JSON logs**.

> **Works in any Agent Harness:** Every prompt works identically in Google Antigravity, Claude Code, Codex CLI, or any `agent-plugins.org` harness once `google-cloud-developer` is installed.

---

## Folder Contents

```text
04-festpass-waf-architecture/
├── README.md                          # This walkthrough & copy-paste prompts
├── solution-architecture-guide.md     # Complete 8-section WAF architecture blueprint
├── infra/
│   ├── main.tf                        # Full 6-pillar Terraform IaC (+ toggleable Cloud Armor/CDN edge)
│   ├── variables.tf                   # Region, labels, scale bounds, enable_production_edge flag
│   └── outputs.tf                     # Live URLs, passes bucket, and Dead-Letter Topic outputs
├── checkout_app/
│   ├── main.py                        # Atomic Firestore lock + Idempotency-Key + strict CSP nonce
│   ├── requirements.txt
│   └── Dockerfile
├── worker_app/
│   ├── main.py                        # Private OIDC worker + GCS pass vault + DLQ 500 drill path
│   ├── requirements.txt
│   └── Dockerfile
└── test_festpass.py                   # Automated local ASGI test suite ($0, zero cloud creds)
```

---

## Step 1: Phase 1 Stress-Test Prompt (Watch the Plugin Catch Contradictions)

Paste this plain-English business brief into your Agent Harness. Notice it intentionally mixes conflicting goals:

```text
We are a 2-person engineering team building FestPass, a concert and marathon ticket-drop platform on Google Cloud. Traffic is tiny Mon to Thu, then spikes 100x at 10:00 AM Friday.

Requirements:
- Buyers on mobile phones over public Wi-Fi check out 1 to 4 tickets per request; we must never oversell the last seat or double-charge on flaky mobile retries.
- Pass generation (JSON/QR receipt stored privately) must not slow down checkout or lose paid orders if the pass worker fails.
- We want 99.99% active-active multi-region uptime with zero cold starts AND our off-peak cloud budget must stay under $50/month.
- We want zero public internet exposure on any service AND mobile buyers checking out from public Wi-Fi.
- Keep it 100% serverless (no Kubernetes clusters).

Use the Google Cloud Solution Architecture and Well-Architected Framework skills. Start with Phase 1 requirements discovery and flag any contradictions before proposing products or writing code.
```

### What to Expect
- **Skill triggered:** `google-cloud-solution-architecture` (`v1.0.10`), fetched on demand by `finding-google-skills`.
- **Strict Phase 1 separation:** The agent refuses to recommend Google Cloud products yet. Instead, it flags both contradictions clearly (99.99% multi-region warm instances vs. \$50/month budget; zero public internet exposure vs. public mobile checkout) and asks you to resolve the trade-offs.

---

## Step 2: Resolve Trade-Offs & Generate the 6-Pillar WAF Blueprint + Terraform

Reply in plain English with your resolved trade-offs:

```text
Great catches. Let's resolve those trade-offs:
1. Target 99.9% regional high availability in a low-carbon region (us-central1) with scale-to-zero off-peak (min_instances=0) and temporary warm-up only during scheduled drops.
2. Keep the pass worker and database strictly private, and put a toggleable Global External Load Balancer + Cloud Armor rate-limiting + Cloud CDN edge layer in Terraform (default off for sandbox learning).

Now generate:
1. Product selections with alternatives and pros/cons grounded in official Google Cloud docs.
2. A Mermaid architecture diagram and end-to-end flow description.
3. Concrete design controls across all six Well-Architected Framework pillars (Security, Reliability, Cost Optimization, Operational Excellence, Performance, Sustainability).
4. Terraform IaC (infra/main.tf, variables.tf, outputs.tf) and a consolidated solution-architecture-guide.md.
```

### What to Expect
- **Skills triggered:** `google-cloud-solution-architecture` + all six `google-cloud-waf-*` pillar skills (`security`, `reliability`, `cost-optimization`, `operational-excellence`, `performance-optimization`, `sustainability`).
- Compare your agent's output with [`solution-architecture-guide.md`](./solution-architecture-guide.md) and [`infra/main.tf`](./infra/main.tf).

---

## Step 3: Run Local Automated Verification (\$0, Zero Cloud Credentials)

Before deploying anything, run the local automated ASGI suite against [`test_festpass.py`](./test_festpass.py):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install fastapi uvicorn httpx pydantic
python scenarios/04-festpass-waf-architecture/test_festpass.py
```

Expected output:

```text
FESTPASS WAF TESTS PASSED: Atomic last-seat lock (FP-XXXXXXXX), idempotency replay, strict CSP nonce, private 403 gate, pass issuance, and DLQ 500 drill verified.
```

If you have Terraform installed locally, validate the IaC statically at \$0 spend:

```bash
cd scenarios/04-festpass-waf-architecture/infra
terraform init -backend=false
terraform validate
```

---

## Step 4: Live Sandbox Verification of the WAF Core (Optional 10-Min Run)

Ask your agent to deploy the serverless WAF core to `YOUR_PROJECT_ID` (`us-central1`) with mandatory cost labels (`env=sandbox,team=ticketing,app=festpass`), `--max-instances=3`, zero static JSON keys, a private UBLA Cloud Storage bucket with **30d Nearline / 90d Archive / 365d Delete lifecycle rules**, and a Pub/Sub push subscription wired with **exponential backoff (`10s` to `600s`) and Dead-Letter Topic `festpass-bookings-dlq` (`--max-delivery-attempts=5`)**.

Then verify five real WAF guarantees end to end:
1. **Atomic last-seat lock (Reliability):** Fire 2 simultaneous `POST /api/bookings` calls against `indie-night-2026` (`INITIAL_SEATS=1`) with two different `Idempotency-Key` values -> strictly **1 returns HTTP `201`** and **1 returns HTTP `409 Sold Out`**.
2. **Idempotent retry (Reliability):** Resend the winner's exact `Idempotency-Key` -> returns **HTTP `200`** with `"idempotent_replay": true` and the **same `booking_id`**.
3. **Private worker + pass vault (Security & Cost):** Direct anonymous `curl` to `festpass-worker` returns **HTTP `403`**, while the real booking writes `passes/FP-XXXXXXXX.json` into the lifecycle-managed private GCS bucket and flips Firestore status to `PASS_ISSUED`.
4. **Dead-Letter Topic drill (Reliability):** Send one booking with `"simulate_pass_error": true` (against a fresh event `dlq-drill-2026`) -> `festpass-worker` returns `500`, Pub/Sub retries with backoff, and after 5 failed attempts the message lands safely in `festpass-dlq-sub` instead of disappearing.
5. **Governance & Observability (Cost & Operational Excellence):** Inspect GCS lifecycle JSON + resource labels (`env`, `team`, `app`), verify the Golden Signals 5xx alert policy, and query structured Cloud Logging entries by `booking_id`.

---

## Step 5: Safe Cleanup (Denylist Guardrail)

When finished checking Google Cloud Console, clean up every sandbox resource:

```text
Clean up all FestPass Scenario 4 resources in project YOUR_PROJECT_ID (region us-central1): Cloud Run services festpass-checkout and festpass-worker, Pub/Sub subscriptions festpass-bookings-to-worker and festpass-dlq-sub, topics festpass-bookings and festpass-bookings-dlq, Cloud Storage bucket festpass-passes-YOUR_PROJECT_ID, the FestPass 5xx alert policy, and the three FestPass service accounts (leaving the default Firestore database untouched). Ask for my explicit confirmation before running any delete commands.
```
