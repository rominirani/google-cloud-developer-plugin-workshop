# Zero-Infra Day-2 Skill Workouts: Code-Aware IAM, Full WAF Triad (Security, Reliability, Cost), Logging FinOps, and Database Selection (Part 4 of 5)

*Four specialized Google Cloud catalog skills you can run today against your existing code and project without deploying a single new server, verified live in Antigravity.*

Most developers install the **Google Cloud Developer Plugin** (`google-cloud-developer` `v1.1.26`) to speed up Day-1 tasks like creating buckets, writing FastAPI apps, and deploying to Cloud Run (which we walked through in [Part 3](./part-03-hands-on-scenarios.md)).

Yet some of the highest-leverage skills inside the 241-skill catalog (`github.com/google/skills`) have nothing to do with deploying new infrastructure. They are **Day-2 engineering skills** that audit what you already have: scanning Python source code to prove minimal IAM roles, checking workloads against Google Cloud's Well-Architected Framework, catching accidental Cloud Logging spend, and helping teams choose the right managed database before scaling up.

In this fourth part of the series, we run four zero-infra skill workouts directly against our three workshop apps and live sandbox project inside Google Antigravity, sharing the exact live tool outputs, interactive Well-Architected Framework assessments across Security, Reliability, and Cost, and one genuine real-world FinOps surprise we caught along the way.

![Four Specialized Audits You Can Run on Your Existing Code Today](./diagrams/07-day2-audit-skills-map.png)

---

## Workout 1: Code-Aware Least-Privilege IAM Scanning

**Catalog Skill Triggered:** `iam-helper-for-code-aware-access` (`v0.1.1`)  
**Everyday Question:** *"How do I prove, from my actual Python source code rather than guesswork, which Google Cloud APIs my app calls and whether it is really using keyless Application Default Credentials?"*

### What Surprised Me When I Read the Real Skill

Before fetching `iam-helper-for-code-aware-access`, I assumed it was a simple prompt checklist telling the LLM to eyeball Python imports. When `finding-google-skills` fetched the real `SKILL.md` (`v0.1.1`, 14,731 bytes), it turned out to be far more rigorous:

- It explicitly **forbids** the agent from manually guessing roles by eyeballing code.
- Instead, it runs a deterministic 3-step pipeline:
  1. **Static Analysis (`scripts/python/analyzer.py` via `uv`):** Uses Jedi static analysis against your project's actual Python virtual environment (`-p <venv>/bin/python`, excluding tests via `-e 'test_*.py'`) to emit a structured `.txtpb` scan file of every Google Cloud client call and its credential provenance.
  2. **Policy Generation (`scripts/policy/policy.py`):** Sends that `.txtpb` to Google Cloud's `policyassist.googleapis.com` API (`--response_type allow_policy` or `permissions`, `--runtime cloud_run`) to generate least-privilege IAM roles or Terraform bindings.
  3. **Formatted Output + Cleanup:** Formats the result and deletes temporary scratch files.

### Copy-Paste Prompt to Try

```text
Use the iam-helper-for-code-aware-access skill from github.com/google/skills to scan scenarios/01-event-photo-wall, scenarios/02-tea-shop-order-queue, and scenarios/03-feedback-classifier (excluding test_*.py) and report every Google Cloud API call and credential provenance found. Ask before enabling any new Google Cloud API.
```

### Live Antigravity Run: A Real Gotcha First, Then Exact Output

Running `analyzer.py` live on December 20, 2026 (`uv 0.9.21`) taught an immediate practical lesson:

- **Live Run 1 (wrong `.venv`):** On my first run, I passed a local test `.venv` that had `fastapi` and `httpx` installed, but did **not** have `google-cloud-storage` or `google-cloud-bigquery` installed (because our local unit tests use dry-run mode). `analyzer.py` completed in `1.76 seconds` and reported **0 resolved calls** because Jedi could not resolve imports that were not installed in the target environment.
- **Live Run 2 (real app dependencies installed in `-p target-venv/bin/python`):** As soon as I pointed `-p` at a virtual environment containing the real app dependencies (`google-cloud-storage`, `google-cloud-firestore`, `google-cloud-pubsub`, `google-cloud-bigquery`, `google-genai`), `analyzer.py` resolved **19 exact `gapic_calls`** across all three scenarios in seconds.

Here is the exact live `.txtpb` output from Scenario 1 (`scenarios/01-event-photo-wall/main.py`, 192 lines, 4 calls detected):

```text
gapic_calls {
  fullname: "google.cloud.storage.blob.Blob.upload_from_string"
  source_location {
    file_path: "scenarios/01-event-photo-wall/main.py"
    line: 70
    source_line: "blob.upload_from_string(data, content_type=content_type)"
    resolution: "jedi"
  }
  client_fullname: "google.cloud.storage.blob.Blob"
  credentials {
    source: "default/implicit"
    provenance: PROVENANCE_IMPLICIT
    identity: IDENTITY_APP
  }
}
gapic_calls {
  fullname: "google.cloud.storage.bucket.Bucket.list_blobs"
  source_location {
    file_path: "scenarios/01-event-photo-wall/main.py"
    line: 90
    source_line: "for blob in bucket.list_blobs(prefix=\"uploads/\", max_results=limit):"
    resolution: "jedi"
  }
  client_fullname: "google.cloud.storage.bucket.Bucket"
  credentials {
    source: "default/implicit"
    provenance: PROVENANCE_IMPLICIT
    identity: IDENTITY_APP
  }
}
```

And here is the exact live scan summary across all three scenarios:

| Scenario Scanned | Live `gapic_calls` Found | Exact Key SDK Calls Resolved | Credential Proof |
| :--- | :---: | :--- | :--- |
| `01-event-photo-wall/main.py` | **4** | `storage.Client.bucket`, `Bucket.blob`, `Blob.upload_from_string`, `Bucket.list_blobs` | `PROVENANCE_IMPLICIT` (`IDENTITY_APP`) |
| `02-tea-shop-order-queue/` (`order_web` + `kitchen_worker`) | **13** | `kitchen_worker`: Firestore `DocumentReference.set` only; `order_web`: Firestore `set` + `Query.stream` + `pubsub_v1.publisher.Client.publish` | `PROVENANCE_IMPLICIT` (`IDENTITY_APP`) |
| `03-feedback-classifier/main.py` | **2** | Line 101: `google.genai.models.Models.generate_content`; Line 146: `bigquery.Client.insert_rows_json` | BigQuery: `PROVENANCE_IMPLICIT` (`IDENTITY_APP`) |

Look at one more real check from our live run: when we checked whether `policyassist.googleapis.com` was enabled on our sandbox project (`gcloud services list --enabled --filter="config.name=policyassist.googleapis.com"`), it returned empty. That is where Step 2 (`policy.py`) pairs cleanly with the bundled `gcloud` Denylist: the agent stops and asks your permission before enabling `policyassist.googleapis.com` to map those `.txtpb` calls into Terraform IAM bindings.

---

## Workout 2: Full Well-Architected Triad Review (Security + Reliability + Cost Optimization)

**Catalog Skills Triggered:** `google-cloud-waf-security` (`v1.0.3`, 18,603 bytes), `google-cloud-waf-reliability` (`v1.1.2`, 193 lines), and `google-cloud-waf-cost-optimization` (`v1.0.4`, 10,771 bytes)  
**Everyday Question:** *"Before taking these three workshop prototypes into production, what security gaps, reliability failure modes, and cost traps would a senior Google Cloud architect flag?"*

### Why WAF Skills Feel Different: The Structured Consultant Interview

One of the biggest misconceptions about Google Cloud's Well-Architected Framework (WAF) skills is thinking they work like automated CLI scanners that dump generic advice. When you read the actual `SKILL.md` files for `google-cloud-waf-security`, `google-cloud-waf-reliability`, and `google-cloud-waf-cost-optimization`, they turn your agent into a **structured enterprise cloud consultant**:

1. **They interview you first:** Each skill carries a structured set of **Workload Assessment Questions** covering Zero Trust boundaries, user-experience SLOs and error budgets, RTO/RPO targets, single-region vs. multi-region dependencies, graceful degradation, and spend accountability.
2. **They map your answers to concrete Google Cloud controls:** Instead of vague reminders to "be resilient," they point to specific patterns (Cloud Armor, KMS CMEK, Pub/Sub dead-letter topics, exponential backoff with jitter, multi-region Firestore/Cloud Storage, Cloud Monitoring golden-signal alerts, and storage lifecycle rules).
3. **They output a crisp Validation Checklist** you can track directly in your pull requests or launch review doc.

*(Good to know: `github.com/google/skills` now publishes all **6 Well-Architected pillar skills**: `google-cloud-waf-security`, `google-cloud-waf-reliability`, `google-cloud-waf-cost-optimization`, `google-cloud-waf-operational-excellence`, `google-cloud-waf-performance-optimization`, and `google-cloud-waf-sustainability`.)*

### Copy-Paste Prompt to Try

```text
Fetch google-cloud-waf-security, google-cloud-waf-reliability, and google-cloud-waf-cost-optimization from github.com/google/skills. First ask me 5 targeted workload assessment questions covering Security, Reliability (SLOs, RTO/RPO, multi-region failover, graceful degradation), and Cost Optimization for Scenarios 1, 2, and 3. After I answer, produce a pillar-by-pillar findings table and a Reliability Validation Checklist.
```

### Example Consultant Interview Loop (What the Agent Asks First)

When running `google-cloud-waf-reliability` (`v1.1.2`) against our Scenario 2 Tea-Shop Order Queue and Scenario 3 Feedback Classifier, the skill probes user-impacting realities before prescribing infrastructure:

- **Q1 (User-focused SLO):** *"If `kitchen-worker` slows down during the 4:00 PM rush, what is acceptable to customers: taking orders immediately while kitchen prep catches up in 2 minutes, or rejecting orders?"* -> Keeps checkout available (`order-web` returns `202 Accepted`) while Pub/Sub buffers spikes cleanly.
- **Q2 (RTO / RPO & Single-Region Risk):** *"Are Scenarios 1 to 3 running in a single region (`us-central1`)? What is your maximum tolerable downtime (RTO) and data loss (RPO) during a regional outage?"* -> Exposes that single-region Cloud Run services and buckets are fine for a meetup demo, but a 500-store production rollout needs regional failover planning and scheduled Firestore backups.
- **Q3 (Graceful Degradation):** *"What happens in Scenario 3 if Vertex AI Gemini throttles or times out on a batch of reviews?"* -> Flags missing retries with exponential backoff + jitter and a fallback path so user submissions are not silently dropped.

### Structured Findings Grounded in All Three WAF Skill Pillars

Evaluating our three apps directly against the core principles in `google-cloud-waf-security` (`v1.0.3`), `google-cloud-waf-reliability` (`v1.1.2`), and `google-cloud-waf-cost-optimization` (`v1.0.4`) surfaces clear Day-2 upgrades beyond workshop defaults:

| WAF Pillar & Core Principle | What Scenarios 1 to 3 Already Do Well | Production Day-2 Upgrade to Add Next |
| :--- | :--- | :--- |
| **Security: Zero Trust** | Dedicated Service Accounts (`0` JSON keys), private `kitchen-worker` (`--no-allow-unauthenticated`), OIDC Pub/Sub push tokens, bucket-scoped `roles/storage.objectUser`. | Add Cloud Armor rate limiting in front of public `event-photo-wall` and `order-web`, and enforce `iam.automaticIamGrantsForDefaultServiceAccounts` at the org level. |
| **Security: Shift-Left & AI (SAIF)** | Non-root `Dockerfile`, automated ASGI tests (`422` validation, `403` auth check, MIME allowlist, `html.escape()`), strict Pydantic JSON output for Gemini. | Add Artifact Registry vulnerability scanning, Binary Authorization, Model Armor prompt-injection checks on `review_text`, and Cloud DLP redaction before writing to BigQuery. |
| **Reliability: SLOs & Golden Signals** | Scenario 2 includes a Terraform 5xx alert policy (`order_web_5xx_alert.tf`); Scenario 3 emits structured JSON `INFO`/`ERROR` logs with `trace_code`. | Define explicit user-facing SLIs/SLOs (for example, 99.9% of tea orders acknowledged under 500 ms) and build a Cloud Monitoring dashboard covering all four golden signals (latency, traffic, errors, saturation). |
| **Reliability: Redundancy & Graceful Degradation** | Async Pub/Sub decoupling protects `order-web` from `kitchen-worker` latency; Cloud Run autoscales horizontally across zones within a region. | Attach a **Pub/Sub Dead-Letter Topic** (`--dead-letter-topic`, `--max-delivery-attempts=5`) for poison messages, add exponential backoff + jitter on Vertex AI calls, enable scheduled Firestore backups, and test restore drills against explicit RTO/RPO targets. |
| **Cost: Inform & Optimize** | Serverless scale-to-zero (`--min=0`), `--max-instances=3` guardrails, BigQuery `PARTITION BY event_date`, `CLUSTER BY urgency, category`, and `--dry_run` checks. | Add Cloud Storage lifecycle rules (auto-delete or transition old receipts after 90 days), set a BigQuery maximum-bytes-billed cap on queries, and configure Cloud Billing Budgets + FinOps Hub alerts. |

### Reliability Validation Checklist (From `google-cloud-waf-reliability` `v1.1.2`)

Before promoting any prototype from Part 3 to production, check off these eight concrete items from the skill's official validation checklist:

- [ ] User-focused SLIs and SLOs (with error budgets) are explicitly defined and actively monitored.
- [ ] Single points of failure are eliminated through cross-zone (or cross-region) redundancy matching your RTO/RPO.
- [ ] Horizontal autoscaling and proactive quota monitoring are configured for traffic spikes.
- [ ] Application health checks (`/health`) and golden-signal alerts are wired cleanly.
- [ ] Automated backup schedules (Firestore / BigQuery snapshots) and routine restore drills are verified.
- [ ] Graceful degradation patterns (Pub/Sub dead-letter topic, timeouts, retries with exponential backoff and jitter) are implemented.
- [ ] Periodic game days or rollback drills test failure recovery before real incidents hit.
- [ ] A blameless postmortem template is ready so outages turn into permanent engineering fixes.

---

## Workout 3: Cloud Logging FinOps Audit (With a Real Live Surprise)

**Catalog Skill Triggered:** `cloud-logging-finops` (`v1.0.3`, 20,028 bytes)  
**Everyday Question:** *"Am I paying quietly for redundant or noisy logs in my Google Cloud project?"*

### How the Real Skill Works

Fetching `cloud-logging-finops` (`v1.0.3`) shows a thoughtfully engineered FinOps workflow:

1. **Step 0 (Billing Export Choice):** Before searching across an entire billing account (which can take minutes), the skill asks whether you know your BigQuery Cloud Billing export table (`--billing-mode=explicit`), want to skip billing export and use fast list-price estimates from Cloud Monitoring volume metrics (`--billing-mode=none`), or want it to search (`--billing-mode=search`).
2. **Environment & Inventory Collection:** Uses `collect_logging_data.py`, `waste.py`, and `exclusion_rules.py` to inspect log buckets, retention days, sinks, exclusions, and top-volume log streams, then generates copy-paste exclusion filters.

### Copy-Paste Prompt to Try

```text
Use the cloud-logging-finops skill to audit Cloud Logging buckets, retention periods, and log sinks in project YOUR_PROJECT_ID in read-only mode (--billing-mode=none if no BigQuery billing export is configured). Flag any duplicate log routing or unexpected ingestion waste without modifying any sinks yet.
```

### Live Antigravity Output: A Real Duplicate-Routing Catch

When I ran the read-only bucket and sink inventory commands on my active sandbox project on December 20, 2026 (with the project ID replaced by `YOUR_PROJECT_ID`), look at what showed up immediately:

```text
$ gcloud logging buckets list --project=YOUR_PROJECT_ID \
  --format="table(name.basename(),location,retentionDays,lifecycleState)" --quiet
NAME           LOCATION     RETENTION_DAYS  LIFECYCLE_STATE
_Default       global       30              ACTIVE
_Required      global       400             ACTIVE
my_log_bucket  asia-south1  30              ACTIVE

$ gcloud logging sinks list --project=YOUR_PROJECT_ID \
  --format="table(name,destination,filter)" --quiet
NAME       DESTINATION                                                                           FILTER
s1         logging.googleapis.com/projects/YOUR_PROJECT_ID/locations/asia-south1/buckets/my_log_bucket  (empty filter)
_Required  logging.googleapis.com/projects/YOUR_PROJECT_ID/locations/global/buckets/_Required    LOG_ID("cloudaudit.googleapis.com/activity") OR ...
_Default   logging.googleapis.com/projects/YOUR_PROJECT_ID/locations/global/buckets/_Default     NOT LOG_ID("cloudaudit.googleapis.com/activity") AND ...
```

Look closely at sink `s1`:

- Its filter is **`(empty filter)`**, which means it matches **100% of project logs** and routes them into `my_log_bucket` (`asia-south1`, 30-day retention).
- At the exact same time, the `_Default` sink is still enabled and routing all non-audit logs into `_Default` (`global`, 30-day retention).
- Result: **every non-audit log entry in the project is being ingested and billed twice.**

In a real production project, fixing a single forgotten test sink like `s1` (either adding a narrow filter for the specific service you wanted in `asia-south1`, adding a matching exclusion on `_Default`, or removing the old test sink after Denylist approval) can cut Cloud Logging ingestion costs in half overnight.

---

## Workout 4: Picking the Right Database Before You Scale

**Catalog Skill Triggered:** `cloud-databases-onboarding` (`v1.0.3`, 7,119 bytes)  
**Everyday Question:** *"Our Tea-Shop Order Queue from Scenario 2 works great on Firestore today. What if we grow from 1 local shop to 500 stores with complex financial reporting or strict SQL joins? Should we stay on Firestore or move?"*

### How the Real Skill Works

Fetching `cloud-databases-onboarding` (`v1.0.3`) reveals a disciplined 3-phase Just-in-Time (JiT) workflow:

1. **Phase 1 (Requirement Discovery):** Loads `references/onboarding_prompts.md` and gathers data model, workload pattern, scale, and migration context using a 90% confidence threshold before jumping to a recommendation.
2. **Phase 2 (Recommendation Matrix):** Reads only the relevant slice of `references/recommendation_matrix.txt` (using built-in line-range hints across MySQL, PostgreSQL, SQL Server, Oracle, HBase, DynamoDB, Cassandra, Redis/Valkey, Memcached, Aerospike, MongoDB/DocumentDB/CosmosDB, and Graph databases) to save context tokens.
3. **Phase 3 (Plan-Validate-Execute):** Drafts stamped Terraform or `gcloud beta` provisioning plans only after you accept the recommendation.

### Copy-Paste Prompt to Try

```text
Use the cloud-databases-onboarding skill to evaluate the database choice for our Scenario 2 Tea-Shop Order Intake system (currently storing order documents in Firestore). Compare staying on Firestore versus moving to Cloud SQL, AlloyDB, or Spanner as we scale from 1 shop to 500 regional stores, and explain the trade-offs in plain English.
```

### Live Matrix Result Applied to Our Tea-Shop App

Reading lines 731 to 776 of the live `references/recommendation_matrix.txt` directly from `github.com/google/skills` lays out the exact decision boundary for document workloads like our Tea-Shop `orders` collection:

| Option | When the Matrix Recommends It | Plain-English Fit for the Tea-Shop App |
| :--- | :--- | :--- |
| **Firestore (Current Choice)** | Serverless elastic scaling, lower combined storage + I/O cost (no extra I/O fees), up to **99.999% SLA**, global multi-document ACID transactions, and native event triggers for Cloud Run. | **Best fit for 1 to 500 shops** handling fast order tickets (`RECEIVED -> READY`) with zero server management and pay-per-use pricing. |
| **Cloud SQL / AlloyDB for PostgreSQL** | Relational joins, existing PostgreSQL apps, strict foreign keys, or heavy transactional + analytical SQL on the operational store. | Choose this if the tea shop grows into a full ERP with inventory tables, supplier invoices, and complex multi-table SQL joins. |
| **Spanner** | Extreme global scale exceeding standard document database limits, strong multi-region consistency, 99.999% SLA with zero maintenance downtime, and native JSON + relational SQL indexing. | Choose this only if you become a global multi-continent chain needing massive write throughput plus complex SQL/JSON queries in one database. |

Notice the practical architectural takeaway: you do **not** have to replace Firestore to run analytics. Keeping operational order tickets in **Firestore** (Scenario 2) while streaming analytical summaries into **BigQuery** (Scenario 3) gives you serverless simplicity at checkout and petabyte-scale SQL reporting without managing database servers.

---

## What to Read Next

Across Parts 1 through 4, we set up the plugin, inspected its safety guardrails under the hood, built three progressive serverless apps, and ran four zero-infra Day-2 audits (`iam-helper-for-code-aware-access`, the full Well-Architected Triad of `security` + `reliability` + `cost-optimization`, `cloud-logging-finops`, and `cloud-databases-onboarding`).

Now comes one of the highest-leverage workflows in the entire 241-skill catalog: **what if you do not have any code or infrastructure yet, only a messy business problem and a hard monthly budget?**

In **[Part 5: From Ambiguous Idea to Validated Blueprint: The Google Cloud Solution Architecture Skill](./part-05-solution-architecture.md)**, we run `google-cloud-solution-architecture` (`v1.0.10`) through all four structured phases (strict Requirements Discovery without premature product bias, Developer Knowledge MCP-grounded blueprint and diagram, static Pre-Deployment Validation, and final Solution Packaging) on a real 5,000-articles-per-hour media analytics platform capped under $500/month.
