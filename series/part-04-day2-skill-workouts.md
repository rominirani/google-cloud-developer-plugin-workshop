# Zero-Infra Day-2 Skill Workouts: Code-Aware IAM, WAF Reviews, Logging FinOps, and Database Selection (Part 4 of 4)

*Four specialized Google Cloud catalog skills you can run today against your existing code and project without deploying a single new server, verified live in Antigravity.*

Most developers install the **Google Cloud Developer Plugin** (`google-cloud-developer` `v1.1.26`) to speed up Day-1 tasks like creating buckets, writing FastAPI apps, and deploying to Cloud Run (which we walked through in [Part 3](./part-03-hands-on-scenarios.md)).

Yet some of the highest-leverage skills inside the 241-skill catalog (`github.com/google/skills`) have nothing to do with deploying new infrastructure. They are **Day-2 engineering skills** that audit what you already have: scanning Python source code to prove minimal IAM roles, checking workloads against Google Cloud's Well-Architected Framework, catching accidental Cloud Logging spend, and helping teams choose the right managed database before scaling up.

In this final part of the series, we run four zero-infra skill workouts directly against our three workshop apps and live sandbox project inside Google Antigravity, sharing the exact live tool outputs and one genuine real-world FinOps surprise we caught along the way.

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

## Workout 2: Well-Architected Security and Cost Review

**Catalog Skills Triggered:** `google-cloud-waf-security` (`v1.0.3`, 18,603 bytes) and `google-cloud-waf-cost-optimization` (`v1.0.4`, 10,771 bytes)  
**Everyday Question:** *"Before taking these three workshop prototypes into production, what security gaps and cost traps would a Google Cloud architect flag?"*

### Copy-Paste Prompt to Try

```text
Fetch the google-cloud-waf-security and google-cloud-waf-cost-optimization skills from github.com/google/skills and run a plain-English production readiness review across Scenarios 1, 2, and 3 in this repository. Map every finding to the exact Well-Architected principle and give concrete next steps.
```

### Structured Findings Grounded in the Real Skill Pillars

Evaluating our three apps directly against the core principles in `google-cloud-waf-security` (`v1.0.3`) and `google-cloud-waf-cost-optimization` (`v1.0.4`) surfaces clear, actionable Day-2 upgrades beyond workshop defaults:

| WAF Pillar & Core Principle | What Scenarios 1 to 3 Already Do Well | Production Day-2 Upgrade to Add Next |
| :--- | :--- | :--- |
| **Security: Zero Trust** | Dedicated Service Accounts (`0` JSON keys), private `kitchen-worker` (`--no-allow-unauthenticated`), OIDC Pub/Sub push tokens, bucket-scoped `roles/storage.objectUser`. | Add Cloud Armor rate limiting in front of public `event-photo-wall` and `order-web`, and enforce `iam.automaticIamGrantsForDefaultServiceAccounts` at the org level. |
| **Security: Shift-Left Security** | Non-root `Dockerfile`, automated ASGI security tests (`422` validation, `403` auth check, MIME allowlist, `html.escape()`). | Add Artifact Registry vulnerability scanning and Binary Authorization attestations in Cloud Build before deploying revisions. |
| **Security: Use AI Securely (SAIF)** | Scenario 3 forces strict Pydantic JSON output (`FeedbackClassification`) and authenticates to Vertex AI keylessly. | Add Model Armor prompt-injection screening on `review_text` and Cloud DLP / Sensitive Data Protection redaction before writing customer feedback into BigQuery. |
| **Cost: Inform & Optimize** | Serverless scale-to-zero (`--min=0`), `--max-instances=3` guardrails, BigQuery `PARTITION BY event_date`, `CLUSTER BY urgency, category`, and `--dry_run` checks. | Add Cloud Storage lifecycle rules (auto-delete or transition old receipts after 90 days), set a BigQuery maximum-bytes-billed cap on queries, and configure Cloud Billing Budgets + FinOps Hub alerts. |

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

## Wrapping Up the Four-Part Series

Across these four posts, we went from zero assumptions to live-verified Google Cloud engineering powered by one open, harness-neutral plugin (`google-cloud-developer` `v1.1.26`):

1. **[Part 1](./part-01-getting-started.md):** Understood Agent Harnesses vs. Agent Plugins, installed `v1.1.26` in 60 seconds, and ran four safe starter prompts.
2. **[Part 2](./part-02-under-the-hood.md):** Verified the 4-step `gcloud` safety engine, measured a live `30.67x` CLI token reduction, and traced ephemeral on-demand fetching across 241 catalog skills.
3. **[Part 3](./part-03-hands-on-scenarios.md):** Built and tested three progressive serverless apps across Cloud Run, Cloud Storage, Pub/Sub OIDC push, Firestore, Gemini (`google-genai`), BigQuery, and Cloud Logging.
4. **Part 4 (this post):** Exercised five specialized Day-2 skills (`iam-helper-for-code-aware-access`, `google-cloud-waf-security`, `google-cloud-waf-cost-optimization`, `cloud-logging-finops`, and `cloud-databases-onboarding`) with zero new infrastructure.

### Where to Go Next

- **Clone the Full Workshop Repo (Slides, Diagrams, Guides & Tests):** [github.com/rominirani/google-cloud-developer-plugin-workshop](https://github.com/rominirani/google-cloud-developer-plugin-workshop)
- **Browse All 241 Google Agent Skills:** [github.com/google/skills](https://github.com/google/skills)
- **Try the Official Hands-On Codelab:** [codelabs.developers.google.com/cloud-dev-plugin-agy](https://codelabs.developers.google.com/cloud-dev-plugin-agy)
- **Explore the Open Plugin Standard:** [agent-plugins.org](https://agent-plugins.org/)
