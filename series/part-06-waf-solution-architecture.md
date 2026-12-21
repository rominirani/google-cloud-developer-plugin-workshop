# Optional Part 6 (Architect Track): Designing and Building a Well-Architected App From Day 1

*How to pair `google-cloud-solution-architecture` (`v1.0.10`) with all six Google Cloud Well-Architected Framework (`google-cloud-waf-*`) skills to catch requirement contradictions upfront, generate Terraform IaC, and live-verify a real serverless ticket-drop platform.*

> **Optional Workshop Track:** If you are following our 3-hour hands-on workshop, **Parts 1, 3, 4, and 5** cover the complete core flow. This optional **Part 6** is for developers and architects who want to see how the plugin behaves when you start a production workload from scratch using the **Google Cloud Well-Architected Framework (WAF)** instead of starting with a quick prototype.

Look at how our last three posts fit together:
- **[Part 4](./part-04-three-real-apps-one-prompt-each.md) (Prototype Fast):** Start from one upfront prompt and deploy three small serverless apps in minutes.
- **[Part 5](./part-05-waf-security-posture.md) (Retrofit Security):** Take an already-built app (Case 3) and audit its security and IAM posture at \$0 spend.
- **Part 6 (Architect Right From Day 1):** Start from a real production brief where getting reliability, cost, security, and operations wrong on Day 1 would be expensive to rewrite later.

In the live Google Agent Skills catalog (`github.com/google/skills`), **`google-cloud-solution-architecture` (`v1.0.10`)** is designed specifically for this moment. During its design phase (Task 2.4), it explicitly pulls in all six **`google-cloud-waf-*`** pillar skills (`security`, `reliability`, `cost-optimization`, `operational-excellence`, `performance-optimization`, and `sustainability`), enforces strict requirements discovery before recommending a single product, and refuses to move forward if your requirements contradict each other.

![Part 6 (Optional): FestPass Well-Architected Serverless Architecture](./diagrams/09-festpass-waf-architecture.png)

---

## The Real-World Scenario: FestPass (Spiky Event Ticketing & Digital Pass Platform)

Everyone has seen what happens when tickets drop for a concert or city marathon:
- For 28 days of the month, traffic is almost zero (so paying for always-on clusters or oversized VMs wastes money and energy).
- At 10:00 AM on drop day, traffic spikes 100x in seconds.
- **Zero overselling:** If two buyers click "Buy" for the last remaining seat at the exact same millisecond, strictly one gets the ticket and the other gets a clean `Sold Out`.
- **Safe mobile retries:** If a buyer on flaky cellular Wi-Fi taps "Book" twice, they must not get charged twice.
- **Zero lost paid orders:** Generating the digital pass in the background must not slow down checkout, and if the pass worker fails, that paid booking must land safely in a Dead-Letter Queue instead of disappearing.
- **Small team:** Only 2 developers maintain the system, so everything stays 100% serverless (no Kubernetes clusters to manage).

---

## Step 1: The Stress-Test Prompt (Watch the Plugin Catch Contradictions)

Instead of naming Cloud Run, Firestore, or Pub/Sub, give the plugin a realistic business brief with **two deliberate trade-off conflicts** baked in:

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

### What to Expect: Strict Phase 1 Separation

Because `google-cloud-discovery.md` routes this to **`google-cloud-solution-architecture` (`v1.0.10`)**, the agent **stops without naming a single Google Cloud product**. Following its Phase 1 contradiction rule, it flags both conflicts clearly:

1. **Cost vs. Reliability contradiction:** Active-active multi-region uptime (`99.99%`) plus warm zero-cold-start instances cannot sit under \$50/month off-peak. You have to choose either a realistic regional `99.9%` SLO with scale-to-zero off-peak (warming up only during scheduled drops) or a larger budget.
2. **Security vs. Usability contradiction:** You cannot have zero public internet exposure anywhere while accepting unauthenticated checkout traffic from mobile phones on public Wi-Fi. The clean boundary is an edge **Global External Application Load Balancer + Cloud Armor** in front of private-ingress checkout compute, while keeping the background worker and database strictly private.

That single 60-second pause saves teams from building the wrong system before writing a line of code.

---

## Step 2: Resolve Trade-Offs and Generate the 6-Pillar WAF Blueprint + Terraform

Reply in plain English to resolve both trade-offs and move into Phase 2:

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

### How All Six WAF Pillars Map to Concrete Controls

Instead of generic prose, every single WAF pillar skill maps straight to an engineering control inside our reference kit ([`scenarios/04-festpass-waf-architecture/`](../scenarios/04-festpass-waf-architecture/README.md)):

| WAF Pillar (Live Skill Version) | Concrete Engineering Control in FestPass |
| :--- | :--- |
| **Security** (`google-cloud-waf-security` `v1.0.3`) | Three dedicated keyless Service Accounts (`0` static JSON keys), private `festpass-worker` (`--no-allow-unauthenticated`), strict CSP with per-request nonce, zero PII logged, and Cloud Armor bot rate-limiting (`100 req/min/IP`) in Terraform. |
| **Reliability** (`google-cloud-waf-reliability` `v1.1.2`) | Explicit `99.9%` checkout SLO, **Firestore ACID transaction** preventing overselling, **`Idempotency-Key`** deduplication, and **Pub/Sub exponential backoff + Dead-Letter Topic** (`max_delivery_attempts = 5`). |
| **Cost Optimization** (`google-cloud-waf-cost-optimization` `v1.0.4`) | Scale-to-zero Cloud Run off-peak (`--max-instances=3` sandbox cap), mandatory billing labels (`env`, `team`, `app`) on every resource, **Cloud Storage Lifecycle rules** (30d Nearline, 90d Archive, 365d Delete), and toggleable `enable_production_edge = false` to skip hourly LB fees in sandboxes. |
| **Operational Excellence** (`google-cloud-waf-operational-excellence` `v1.1.3`) | Full Terraform IaC ([`infra/main.tf`](../scenarios/04-festpass-waf-architecture/infra/main.tf)), structured JSON logs carrying `booking_id` across services, Golden Signals 5xx alert policy, and a documented DLQ pull/replay runbook. |
| **Performance Optimization** (`google-cloud-waf-performance-optimization` `v1.0.3`) | **Cloud CDN** caching static event schedules at the edge and async Pub/Sub decoupling so pass rendering never slows down checkout. |
| **Sustainability** (`google-cloud-waf-sustainability` `v1.0.4`) | Low-carbon region selection (`us-central1`, high CFE%), zero idle VMs between events, and automated 365-day pass expiration. |

Notice one practical FinOps detail inside [`infra/main.tf`](../scenarios/04-festpass-waf-architecture/infra/main.tf): the Global External Load Balancer + Cloud Armor + Cloud CDN block is gated behind `variable "enable_production_edge" { default = false }`. Production teams flip one boolean to turn on full edge protection, while learners testing in a short sandbox avoid paying hourly forwarding-rule fees.

---

## Step 3: Validate Locally at \$0 Before Touching the Cloud

Phase 3 of `google-cloud-solution-architecture` always validates statically before provisioning live resources:

1. **Automated local ASGI tests (`test_festpass.py`):** Tests concurrent last-seat locking, idempotent replay, strict CSP nonces, the private `403` worker gate, pass issuance, and the DLQ `500` drill with zero cloud credentials:

```bash
python scenarios/04-festpass-waf-architecture/test_festpass.py
```

Observed output from our run:

```text
FESTPASS WAF TESTS PASSED: Atomic last-seat lock (FP-588AA5BA), idempotency replay, strict CSP nonce, private 403 gate, pass issuance, and DLQ 500 drill verified.
```

2. **Static Terraform validation (if Terraform is installed locally):**

```bash
cd scenarios/04-festpass-waf-architecture/infra
terraform init -backend=false
terraform validate
```

---

## Step 4: Live Verification of the WAF Core in Google Cloud

To verify that every WAF control works in real life (not only on paper), we deployed the FestPass serverless core in Google Antigravity to `YOUR_PROJECT_ID` (`us-central1`) with mandatory labels (`env=sandbox,team=ticketing,app=festpass`), keyless Service Accounts, and `--max-instances=3`, then ran five live checks.

### Check 1: GCS Lifecycle Rules, Labels, and Bucket Lockout (Cost, Sustainability & Security)

Running `gcloud storage buckets describe` confirmed UBLA, Public Access Prevention, mandatory cost labels, and all three lifecycle transitions active:

```json
{
  "labels": {
    "app": "festpass",
    "env": "sandbox",
    "team": "ticketing"
  },
  "lifecycle_config": {
    "rule": [
      {"action": {"storageClass": "NEARLINE", "type": "SetStorageClass"}, "condition": {"age": 30}},
      {"action": {"storageClass": "ARCHIVE", "type": "SetStorageClass"}, "condition": {"age": 90}},
      {"action": {"type": "Delete"}, "condition": {"age": 365}}
    ]
  },
  "public_access_prevention": "enforced",
  "uniform_bucket_level_access": true
}
```

### Check 2: Concurrent Last-Seat Atomic Lock & Idempotent Replay (Reliability)

With `indie-night-2026` initialized to **1 remaining seat** (`INITIAL_SEATS=1`), we fired two simultaneous `POST /api/bookings` requests with different `Idempotency-Key` headers:

- **Buyer Alpha (`live-alpha-key-0001`):** Returned **HTTP `201`** (`"booking_id": "FP-9B5CE6E0"`, `"seats_remaining_after": 0`).
- **Buyer Beta (`live-beta-key-0002`):** Returned **HTTP `409`**: `{"detail": "Sold Out: insufficient seats remaining."}`. Zero overselling.
- **Mobile Retry Test:** Re-sending Buyer Alpha's exact `Idempotency-Key` returned **HTTP `200`** with `"idempotent_replay": true` and the **same `FP-9B5CE6E0`** (which had already flipped to `"status": "PASS_ISSUED"` in **2 seconds**).

### Check 3: Private Worker Gate (`403`) & Private Pass Vault (Security)

- Sending an anonymous `curl` directly to `festpass-worker/health` returned **HTTP `403`**.
- Checking IAM confirmed **`0` user-managed static JSON keys** across all three Service Accounts (`festpass-checkout-sa`, `festpass-worker-sa`, `festpass-pubsub-sa`).
- Listing the private bucket confirmed `passes/FP-9B5CE6E0.json` was written automatically via authenticated Pub/Sub OIDC push.

### Check 4: Live Pub/Sub Dead-Letter Topic Failure Drill (Reliability)

Next, we booked `FP-081151C5` against `dlq-drill-2026` with `"simulate_pass_error": true`. `festpass-worker` logged a structured `ERROR` and returned HTTP `500`. Pub/Sub backed off automatically and, after exactly **5 failed attempts**, delivered the intact JSON order into **`festpass-bookings-dlq`**. Pulling `festpass-dlq-sub` returned:

```json
[
  {
    "message": {
      "attributes": {
        "CloudPubSubDeadLetterSourceDeliveryCount": "5",
        "CloudPubSubDeadLetterSourceSubscription": "festpass-bookings-to-worker",
        "CloudPubSubDeadLetterSourceSubscriptionProject": "YOUR_PROJECT_ID",
        "CloudPubSubDeadLetterSourceTopicPublishTime": "2026-12-21T11:28:31.978+00:00"
      },
      "data": "eyJib29raW5nX2lkIjogIkZQLTA4MTE1MUM1IiwgImV2ZW50X2lkIjogImRscS1kcmlsbC0yMDI2IiwgInRpY2tldF90aWVyIjogIlZJUCIsICJxdWFudGl0eSI6IDEsICJzaW11bGF0ZV9wYXNzX2Vycm9yIjogdHJ1ZX0="
    }
  }
]
```

No paid order was silently dropped. An operator can inspect the root cause and replay the message cleanly.

### Check 5: Cross-Service Structured Logs & Golden Signals Alert (Operational Excellence)

We verified the Cloud Monitoring 5xx alert policy creation (`env=sandbox, team=ticketing, app=festpass`), then queried Cloud Logging compactly by `jsonPayload.booking_id=FP-9B5CE6E0`:

```text
TIMESTAMP             SERVICE_NAME       SEVERITY  MESSAGE
2026-12-21T11:27:01Z  festpass-checkout  INFO      Idempotent booking replay returned existing record
2026-12-21T11:26:59Z  festpass-worker    INFO      Digital pass issued to private GCS bucket and Firestore updated
2026-12-21T11:26:56Z  festpass-checkout  INFO      Booking confirmed atomically and queued for pass issuance
```

One compact query traced the complete lifecycle of `FP-9B5CE6E0` across two separate Cloud Run services in three clean lines. Afterward, we deleted every Cloud Run service, Pub/Sub topic and subscription, GCS bucket, alert policy, and Service Account so zero billable sandbox resources remained.

---

## Key Takeaway: Choosing the Right Entry Point

You now have the full mental model for working with the **Google Cloud Developer Plugin (`google-cloud-developer`)** at every stage of a project:

- **Quick Day-1 ops & checks:** Run small plain-English prompts ([Part 3](./part-03-everyday-gcp-tasks.md)).
- **Fast working prototypes:** Start from one clear upfront prompt per app ([Part 4](./part-04-three-real-apps-one-prompt-each.md)).
- **Hardening an existing prototype:** Run `google-cloud-waf-security` + code-aware IAM checks ([Part 5](./part-05-waf-security-posture.md)).
- **Starting a real production system from scratch:** Start with `google-cloud-solution-architecture` + all six `google-cloud-waf-*` skills so contradictions are caught before writing code (**Optional Part 6**).

Browse the complete FestPass blueprint, Terraform IaC, app code, and local tests in [`scenarios/04-festpass-waf-architecture/`](../scenarios/04-festpass-waf-architecture/README.md).
