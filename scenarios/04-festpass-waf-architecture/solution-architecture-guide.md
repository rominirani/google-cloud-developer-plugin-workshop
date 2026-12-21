# Solution Architecture Guide: FestPass Event Ticketing & Digital Pass Platform

*Structured output following the Google Cloud `google-cloud-solution-architecture` (`v1.0.10`) blueprint template, grounded across all six Google Cloud Well-Architected Framework (WAF) pillars.*

---

## 1. Overview

**FestPass** is a 100% serverless event-ticketing and digital-pass platform designed for a small 2-person engineering team running concert and marathon ticket drops. Traffic sits near zero for most of the month, then spikes 100x during scheduled 10:00 AM release windows.

This blueprint demonstrates how to design a workload from Day 1 using the **Google Cloud Well-Architected Framework (WAF)** rather than bolting reliability, cost controls, and security onto a finished prototype later.

---

## 2. Requirements

### 2.1. Functional Requirements
- **Browse events & check seat counts:** Mobile and web buyers view upcoming events and available tickets.
- **Atomic ticket booking:** Buyers reserve 1 to 4 seats per request. Two concurrent buyers competing for the last remaining seat must never oversell inventory.
- **Idempotent checkout retries:** Mobile users on flaky cellular networks who tap "Book" twice with the same `Idempotency-Key` receive their original booking instead of a duplicate charge.
- **Asynchronous digital pass issuance:** Paid bookings immediately confirm to the buyer while a private background worker generates and stores the pass artifact (`passes/FP-XXXXXXXX.json`) in private Cloud Storage.

### 2.2. Non-Functional Requirements (Resolved After Phase 1 Contradiction Check)

During Phase 1 discovery, two deliberate requirement contradictions were caught and resolved before choosing any Google Cloud product:

1. **Contradiction 1 (Cost vs. Reliability):** Initial goal asked for *99.99% multi-region active-active with zero cold starts* AND *under \$50/month off-peak budget*. **Resolved trade-off:** Target **99.9% regional high availability** in a multi-zone low-carbon region (`us-central1`) with scale-to-zero off-peak (`min_instances = 0`) and scheduled temporary warm-up (`min_instances = 2`) only during 2-hour ticket drops.
2. **Contradiction 2 (Security vs. Public Mobile Access):** Initial goal asked for *zero public internet exposure* AND *mobile buyers checking out over public Wi-Fi*. **Resolved trade-off:** Keep the worker and database strictly private (`--no-allow-unauthenticated` + OIDC push), and in production front the checkout service with a **Global External Application Load Balancer + Cloud Armor** (`INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER`).

| WAF Pillar | Agreed Production Target |
| :--- | :--- |
| **Security** | Zero static JSON keys, dedicated least-privilege Service Accounts per tier, strict CSP headers, private worker, Cloud Armor bot rate-limiting at the edge. |
| **Reliability** | 99.9% checkout SLO (< 500ms p95), atomic seat lock, idempotency deduplication, Pub/Sub exponential backoff + Dead-Letter Topic (`max_delivery_attempts = 5`). |
| **Cost Optimization** | Scale-to-zero compute off-peak, `--max-instances` cap in sandboxes, 100% resource labeling (`env`, `team`, `app`), GCS lifecycle transitions (30d Nearline, 90d Archive, 365d Delete), Cloud Billing budget alerts. |
| **Operational Excellence** | Full Terraform IaC (`infra/`), structured JSON logs with `booking_id` correlation, Golden Signals alerting, and documented DLQ replay runbook. |
| **Performance** | Cloud CDN edge caching for static event pages/schedules, async Pub/Sub decoupling of pass generation from checkout latency. |
| **Sustainability** | Deploy in a high Carbon-Free Energy (CFE%) region (`us-central1`), scale-to-zero serverless compute, automated storage expiration so no idle capacity burns energy. |

### 2.3. Current State
Greenfield cloud-native workload built for a 2-person engineering team with zero Kubernetes operations staff (no GKE).

### 2.4. Dependencies
- **Internal dependencies:** None outside the FestPass bounded context.
- **External dependencies:** Mobile/browser HTTP clients on public internet networks.

---

## 3. Technical Decomposition of the Workload

1. **Edge Protection & Caching Layer:** Absorbs static read bursts and throttles scalper bots before traffic reaches compute.
2. **Checkout API Tier:** Stateless HTTP API validating input, enforcing `Idempotency-Key`, executing atomic seat locks, and publishing booking events.
3. **Transactional State Store:** Strongly consistent serverless database holding event inventory, booking records, and idempotency keys.
4. **Reliable Event Rail + Dead-Letter Queue:** Decouples checkout latency from background pass rendering and preserves failed messages for inspection.
5. **Private Pass-Issuer Worker:** Authenticated internal processor rendering pass receipts and writing them to durable object storage.
6. **Lifecycle-Managed Pass Vault:** Private object storage automatically tiering aged passes to cheaper storage classes.
7. **Observability & Cost Governance Plane:** Structured JSON logs, Golden Signals alerts, and mandatory billing labels across every resource.

---

## 4. Proposed Solution Architecture

### 4.1. Google Cloud Products and Features Mapping

| Component | Recommended Google Cloud Product | Justification and Citations | Alternatives Considered | Pros and Cons of Alternatives |
| :--- | :--- | :--- | :--- | :--- |
| **Edge & Bot Protection** | **Global External Application Load Balancer + Cloud Armor + Cloud CDN** | Edge caching absorbs event-page reads while Cloud Armor throttles scalper IPs (`429`) before Cloud Run scales ([Cloud Armor](https://docs.cloud.google.com/armor/docs/rate-limiting-overview)). Toggleable in Terraform (`enable_production_edge`). | Direct Cloud Run URL only | **Pros:** \$0 hourly LB fee in short learning sandboxes. <br> **Cons:** No edge DDoS/rate-limiting or CDN caching in production. |
| **Checkout & Worker Compute** | **Cloud Run (2 services: public checkout + private worker)** | Scales to zero off-peak (Cost & Sustainability), bursts horizontally during drops, requires zero cluster maintenance ([Cloud Run](https://docs.cloud.google.com/run/docs/about-instance-autoscaling)). | GKE Autopilot | **Pros:** Full Kubernetes ecosystem. <br> **Cons:** Operational overhead and baseline cluster cost unnecessary for a 2-person team. |
| **Transactional Inventory Store** | **Firestore (Native mode)** | Serverless pay-per-request pricing with multi-document ACID transactions preventing overselling ([Firestore Transactions](https://docs.cloud.google.com/firestore/docs/manage-data/transactions)). | Cloud SQL / Spanner | **Pros:** Familiar relational SQL / global 99.999% SLA (Spanner). <br> **Cons:** Hourly always-on node cost blows the \$50 off-peak budget. |
| **Async Rail + Dead-Letter Queue** | **Pub/Sub (OIDC Push + Retry Policy + Dead-Letter Topic)** | Authenticated push with exponential backoff (`10s` to `600s`) and DLQ after 5 failed attempts ensures zero lost bookings ([Pub/Sub Dead-Letter Topics](https://docs.cloud.google.com/pubsub/docs/handling-failures)). | Synchronous HTTP call | **Pros:** Simpler code. <br> **Cons:** Slow pass rendering blocks checkout and drops orders during worker restarts. |
| **Pass Receipt Storage** | **Cloud Storage (UBLA + Public Access Prevention + Lifecycle Rules)** | Private object storage with automated 30-day Nearline, 90-day Archive, and 365-day Delete tiering ([Object Lifecycle](https://docs.cloud.google.com/storage/docs/lifecycle)). | Storing JSON blobs in Firestore | **Pros:** One fewer service. <br> **Cons:** Higher per-GB storage cost and no cold-tier archival policies. |
| **Observability & Governance** | **Cloud Logging + Cloud Monitoring + Billing Labels** | Correlates `booking_id` across services via structured JSON logs and triggers Golden Signals 5xx alerts ([WAF Reliability Observability](https://docs.cloud.google.com/architecture/framework/reliability/observability)). | Third-party APM agent | **Pros:** Custom UIs. <br> **Cons:** Extra license spend and sidecar overhead. |

### 4.2. Architecture Diagram

```mermaid
flowchart LR
    Buyer(["Mobile / Web Buyer"]) --> Edge["Production Edge (Terraform Toggle)\nGlobal External LB + Cloud Armor + Cloud CDN"]
    Edge --> Checkout["Cloud Run: festpass-checkout\nAtomic Lock + Idempotency Key\nSA: festpass-checkout-sa"]
    Checkout -->|"ACID Transaction"| DB[("Firestore Native\nEvents, Bookings, Idempotency")]
    Checkout -->|"Publish Event"| Topic["Pub/Sub Topic\nfestpass-bookings"]
    Topic -->|"OIDC Push + Backoff"| Worker["Private Cloud Run: festpass-worker\n--no-allow-unauthenticated\nSA: festpass-worker-sa"]
    Topic -.->|"After 5 Failed Attempts"| DLQ["Pub/Sub Dead-Letter Topic\nfestpass-bookings-dlq"]
    Worker -->|"PASS_ISSUED"| DB
    Worker -->|"passes/FP-*.json"| GCS[("Private GCS Bucket\nUBLA + 30d Nearline / 90d Archive")]
    Checkout -.-> Ops["Cloud Logging + Monitoring\nbooking_id JSON Logs + 5xx Alert + Cost Labels"]
    Worker -.-> Ops
```

### 4.3. Architecture Description
- **Control & Checkout Flow:** A buyer submits `POST /api/bookings` with an `Idempotency-Key` header. `festpass-checkout` opens a Firestore transaction checking `festpass_idempotency/{key}` and `festpass_events/{event_id}`. If the key already exists, it immediately replays the prior booking (`200`). If `seats_remaining < quantity`, it aborts with `409 Sold Out`. Otherwise it atomically decrements seats, writes `CONFIRMED_PENDING_PASS`, and publishes an event to `festpass-bookings`.
- **Async Pass Issuance & Failure Isolation:** Pub/Sub pushes the event with an OIDC token signed for `festpass-pubsub-sa` to private `festpass-worker`. On success, `festpass-worker` writes `passes/FP-XXXXXXXX.json` to Cloud Storage and flips Firestore to `PASS_ISSUED`. On persistent failures (simulated via `simulate_pass_error: true`), `festpass-worker` returns `500`, Pub/Sub backs off (`10s` to `600s`), and after 5 attempts forwards the message intact to `festpass-bookings-dlq` so operators can inspect and replay it.

---

## 5. Design and Configuration Recommendations (All 6 WAF Pillars)

### 5.1. Security, Privacy, and Compliance (`google-cloud-waf-security`)
- Separate keyless Service Accounts (`festpass-checkout-sa`, `festpass-worker-sa`, `festpass-pubsub-sa`); zero static JSON keys.
- Private `festpass-worker` deployed with `--no-allow-unauthenticated` and `roles/run.invoker` granted exclusively to `festpass-pubsub-sa`.
- Strict HTTP security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, per-request CSP `nonce`, `Cache-Control: no-store`) and zero PII logged to `stdout`.
- Cloud Armor IP rate-limiting (`100 req/min`, `429` throttle) encoded in `infra/main.tf` under `enable_production_edge`.

### 5.2. Reliability (`google-cloud-waf-reliability`)
- Explicit user-journey SLO: `99.9%` checkout success under `500ms`.
- Atomic Firestore transactions + `Idempotency-Key` guarantee zero overselling and safe client retries.
- Pub/Sub push subscription configured with exponential backoff (`10s` to `600s`) and a Dead-Letter Topic (`max_delivery_attempts = 5`).

### 5.3. Operational Excellence (`google-cloud-waf-operational-excellence`)
- Full Infrastructure as Code in [`infra/main.tf`](./infra/main.tf) with static validation before applying changes.
- Structured JSON logs with shared `booking_id` correlation across both Cloud Run services.
- Cloud Monitoring Golden Signals 5xx alert policy (`checkout_5xx`) plus a simple DLQ pull inspection command (`gcloud pubsub subscriptions pull festpass-dlq-sub`).

### 5.4. Cost Optimization (`google-cloud-waf-cost-optimization`)
- 100% scale-to-zero serverless core off-peak (`min_instances = 0`, `max_instances = 3` in sandbox).
- Mandatory cost-attribution labels (`env`, `team`, `app`, `managed_by`) on every Cloud Run service, Pub/Sub resource, GCS bucket, and alert policy for Cloud Billing Reports.
- Cloud Storage Lifecycle policy transitions aged passes to Nearline at 30 days, Archive at 90 days, and deletes expired records at 365 days (inspect access patterns with Storage Insights first in production).
- Toggleable `enable_production_edge = false` avoids unnecessary hourly Global LB forwarding-rule spend during sandbox testing.

### 5.5. Performance Optimization (`google-cloud-waf-performance-optimization`)
- Async Pub/Sub decoupling keeps checkout response times fast while pass creation scales independently.
- Cloud CDN enabled on the production backend service caches static event pages and schedules at the edge.

### 5.6. Sustainability (`google-cloud-waf-sustainability`)
- Regional deployment in `us-central1` (high Carbon-Free Energy percentage) with zero always-on VMs and automated 365-day object expiration.

---

## 6. Deployment Guidance

See [`README.md`](./README.md) for the exact prompts, Terraform IaC usage (`infra/`), and live serverless verification commands.

## 7. Validation Plan

1. **Local Automated Tests (\$0):** Run `python test_festpass.py` to prove concurrent last-seat locking (`201` + `409`), idempotency replay (`200`), strict CSP nonces, private `403` worker gate, pass generation, and DLQ `500` handling.
2. **Static Terraform Dry-Run (\$0):** Run `terraform init -backend=false && terraform validate` inside `infra/`.
3. **Live Sandbox Verification:** Deploy the serverless core (`festpass-checkout`, `festpass-worker`, Pub/Sub + DLQ, GCS bucket with lifecycle + labels, and 5xx alert), fire 2 simultaneous last-seat requests, confirm idempotency replay, trigger a real poison event into `festpass-bookings-dlq`, verify GCS lifecycle and labels, query `booking_id` across Cloud Logging, and clean up 100%.

## 8. References
- [Google Cloud Well-Architected Framework](https://docs.cloud.google.com/architecture/framework)
- [WAF Reliability: Graceful Degradation](https://docs.cloud.google.com/architecture/framework/reliability/graceful-degradation)
- [WAF Cost Optimization: Optimize Resource Usage](https://docs.cloud.google.com/architecture/framework/cost-optimization/optimize-resource-usage)
- [Firestore Transactions and Batched Writes](https://docs.cloud.google.com/firestore/docs/manage-data/transactions)
- [Pub/Sub Handling Message Failures (Dead-Letter Topics)](https://docs.cloud.google.com/pubsub/docs/handling-failures)
- [Cloud Storage Object Lifecycle Management](https://docs.cloud.google.com/storage/docs/lifecycle)
