# Hands-On Scenarios: Putting Specific Google Cloud Skills to Work (Part 3 of 5)

*Three progressive, 100% serverless Google Cloud projects you build, inspect in the Console, and clean up safely by prompting the Google Cloud Developer Plugin (`v1.1.26`).*

In [Part 1](./part-01-getting-started.md), we installed `google-cloud-developer` (`v1.1.26`) and ran our first four read-only prompts. In [Part 2](./part-02-under-the-hood.md), we opened the hood to see how the `gcloud` safety loop cuts list output by `30.67x` and how `finding-google-skills` fetches playbooks from the 241-skill catalog on demand.

Now it is time to build real applications.

Rather than pasting static Terraform templates or following passive tutorials, we are going to run **three progressive, 100% serverless scenarios** where each prompt intentionally pulls specialized Google Cloud skills out of the live catalog. All three scenarios use `--max-instances=3` cost caps, zero downloaded JSON key files, and `YOUR_PROJECT_ID` placeholders.

Every runnable app, Dockerfile, SQL file, alert policy, and automated test suite lives in the companion public repository: [github.com/rominirani/google-cloud-developer-plugin-workshop](https://github.com/rominirani/google-cloud-developer-plugin-workshop).

---

## The Four-Step Workshop Rhythm

Instead of letting an AI agent run on blind autopilot, repeat this short loop on every prompt:

1. **Predict (15 seconds):** Before pressing Enter, guess which bundled or catalog skill should activate, what IAM role or flag is needed, and whether the agent should pause for approval.
2. **Prompt:** Paste the plain-English prompt into your Agent Harness (Google Antigravity, Claude Code, Codex CLI, or any `agent-plugins.org` harness).
3. **Inspect in Console:** Open the exact Google Cloud Console screens listed after each scenario to verify buckets, service accounts, Pub/Sub subscriptions, Firestore documents, BigQuery partitions, and logs.
4. **Clean Up Safely:** Run the final cleanup prompt and watch the `gcloud` Prohibited Operations Denylist stop to ask for your explicit approval before deleting resources.

### Live Catalog Skills Verified in This Walkthrough

Before running our scenarios in Antigravity on December 20, 2026, our live ephemeral fetch against `github.com/google/skills/main/index.json` confirmed every specialized catalog skill we exercise below:

```text
Live catalog skill versions verified (Dec 20, 2026):
  cloud-run-basics:                             version "1.2.1"
  cloud-run-alert-configuration:                version "1.0.6"
  google-cloud-storage-basics:                  available in catalog
  google-cloud-storage-bucket-architect:        available in catalog
  google-cloud-solution-event-driven-decoupling: version "1.0.2"
  gemini-api:                                   version "1.0.7"
  bigquery-basics:                              version "1.0.4"
  bigquery-optimization:                        version "1.1.3"
  cloud-logging-query-generation:               version "1.0.3"
```

### Choosing the Right Cloud Run Shape (`cloud-run-basics` `v1.2.1`)

All three scenarios below deploy HTTP web apps as **Cloud Run Services**, which scale from zero and handle incoming HTTPS requests. When you ask the plugin to fetch `cloud-run-basics` (`v1.2.1`), notice that Cloud Run now covers four distinct workload shapes so the skill routes you to the right one instead of forcing everything into an HTTP endpoint:

| Cloud Run Shape | When to Pick It | Everyday Example |
| :--- | :--- | :--- |
| **Services** | Request/response HTTP APIs and webhooks (Scenarios 1 to 3) | Event photo upload site, tea-shop checkout API |
| **Jobs** | Run-to-completion batch or scheduled scripts | Nightly RSS feed collector or database cleanup task |
| **Worker Pools** | Continuous pull-based consumers without an HTTP endpoint | Pull-based Pub/Sub queue consumer scaled on queue depth (see `documents/docs.cloud.google.com/run/docs/tutorials/autoscale-workerpools-pubsub`) |
| **Instances** | Standalone long-lived containers in supported regions | Custom stateful daemon or interactive sandbox container |

---

## Scenario 1 (Beginner, ~20 min): Community Event Photo and Receipt Wall

**Everyday Problem:** Meetup volunteers need a simple web page where they can upload event photos and expense receipts with short captions, stored safely so files survive container restarts without creating risky JSON key files.

**Google Cloud Stack:** Cloud Run (`event-photo-wall`) + Cloud Storage (Uniform Bucket-Level Access + Public Access Prevention) + Dedicated IAM Service Account (`event-wall-sa`).

**Plugin Skills Exercised:** `google-cloud-recipe-onboarding`, `google-cloud-recipe-auth`, `gcloud`, `cloud-run-basics`, `google-cloud-storage-bucket-architect`, `google-cloud-storage-basics`.

![Scenario 1 Architecture: Community Event Photo and Receipt Wall](./diagrams/04-scenario-01-photo-wall.png)

### The 5-Prompt Runbook

Full copy-paste prompts and commands live in [`scenarios/01-event-photo-wall/README.md`](../scenarios/01-event-photo-wall/README.md). Here is the exact sequence and what to watch for at each step:

1. **Check auth and enable APIs:** Ask the agent to inspect your active `gcloud` identity without modifying anything, then enable only `run`, `storage`, `cloudbuild`, `artifactregistry`, and `iam`.
   - *Predict:* Read-only checks run first; every command includes `--project=YOUR_PROJECT_ID` and `--quiet`.
2. **Create a hardened bucket and keyless Service Account:**
   ```text
   Create a Cloud Storage bucket named event-wall-YOUR_PROJECT_ID in us-central1 with Uniform Bucket-Level Access and Public Access Prevention enforced. Create a dedicated Service Account named event-wall-sa and grant it ONLY roles/storage.objectUser on that single bucket. Do NOT generate any JSON key files.
   ```
   - *Predict:* Fetches `google-cloud-storage-bucket-architect` and uses bucket-scoped IAM instead of project-wide `Editor`. Zero `.json` key files appear in your directory.
3. **Generate the FastAPI app and run local security tests first:** Ask for a FastAPI upload wall enforcing a 5 MiB limit, strict MIME allowlist (PNG, JPEG, WebP, plain text), filename sanitization, `html.escape()` XSS protection, a non-root `Dockerfile`, and a local dry-run fallback when `GCS_BUCKET_NAME` is unset.
4. **Deploy to Cloud Run:** Deploy from source with `--service-account=event-wall-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com`, `--set-env-vars=GCS_BUCKET_NAME=event-wall-YOUR_PROJECT_ID`, and `--max-instances=3`.
5. **Safe cleanup:** Ask the agent to delete the Cloud Run service, bucket, and service account.
   - *Predict:* The `gcloud` Prohibited Operations Denylist stops and asks for explicit approval before executing any delete command.

### Key Code Highlight (`scenarios/01-event-photo-wall/main.py`)

Notice how clean keyless Cloud Storage access looks when Cloud Run provides the attached service account automatically:

```python
def _get_gcs_bucket():
    bucket_name = os.environ.get("GCS_BUCKET_NAME", "").strip()
    if not bucket_name or bucket_name == "YOUR_BUCKET_NAME":
        return None
    from google.cloud import storage

    client = storage.Client()
    return client.bucket(bucket_name)
```

### Live Test Output in Antigravity

Running the automated ASGI and security test suite against our reference implementation in Antigravity produced:

```text
$ PYTHONPATH=scenarios/01-event-photo-wall python scenarios/01-event-photo-wall/test_scenario01.py
SCENARIO 1 TESTS PASSED: Upload, filename sanitization, MIME guard, and XSS escaping verified.
```

### What to Verify in Google Cloud Console

- **Cloud Run -> `event-photo-wall` -> Security:** Attached service account is `event-wall-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com`.
- **Cloud Storage -> `event-wall-YOUR_PROJECT_ID` -> Permissions:** Public access shows **Not public**, Access control shows **Uniform**, and `event-wall-sa` holds `Storage Object User`.
- **IAM & Admin -> Service Accounts -> `event-wall-sa` -> Keys:** **0 keys listed.**

---

## Scenario 2 (Intermediate, ~25 min): Tea-Shop Order Intake and Kitchen Queue

**Everyday Problem:** During the 4:00 PM rush at a tea shop, the cashier should not make customers wait at checkout while tea boils. Accept the order in milliseconds, pin a ticket onto an asynchronous queue, and let a private kitchen service mark orders `READY` in the background.

**Google Cloud Stack:** 2x Cloud Run (public `order-web` + private `kitchen-worker` deployed with `--no-allow-unauthenticated`) + Pub/Sub (Authenticated OIDC Push) + Firestore (`orders` collection) + Cloud Monitoring (5xx alert policy).

**Plugin Skills Exercised:** `retrieving-developer-knowledge`, `gcloud`, `google-cloud-solution-event-driven-decoupling`, `cloud-run-basics`, `cloud-run-alert-configuration`.

![Scenario 2 Architecture: Tea-Shop Order Intake and Kitchen Queue](./diagrams/05-scenario-02-tea-shop-queue.png)

### The 6-Prompt Runbook

Full copy-paste prompts and reference files live in [`scenarios/02-tea-shop-order-queue/README.md`](../scenarios/02-tea-shop-order-queue/README.md):

1. **Design the architecture before writing code:** Ask the plugin to consult official Google Cloud architecture guidance on decoupling a public storefront from a private Cloud Run worker using Pub/Sub and Firestore.
   - *Predict:* Loads `retrieving-developer-knowledge` and fetches `google-cloud-solution-event-driven-decoupling` (`v1.0.2`), recommending three distinct service accounts (`order-web-sa`, `kitchen-worker-sa`, and `pubsub-invoker-sa`).
2. **Provision Firestore, Pub/Sub topic `tea-orders`, and 3 least-privilege Service Accounts:** Checks whether the `(default)` Firestore database already exists before trying to create it.
3. **Generate both microservices (`order_web/` and `kitchen_worker/`) and test the `403` security boundary locally.**
4. **Deploy private `kitchen-worker` FIRST, wire the authenticated Pub/Sub OIDC push subscription, then deploy public `order-web`:**
   ```text
   Deploy kitchen_worker/ as private Cloud Run service kitchen-worker with --no-allow-unauthenticated and service account kitchen-worker-sa. Grant roles/run.invoker on kitchen-worker ONLY to pubsub-invoker-sa. Create a Pub/Sub push subscription tea-orders-to-kitchen pointing to <KITCHEN_WORKER_URL>/pubsub/push with --push-auth-service-account=pubsub-invoker-sa. Then deploy public order-web.
   ```
   - *Predict:* Order of deployment matters because Pub/Sub needs `kitchen-worker`'s HTTPS URL first.
5. **Prove the HTTP `403` security wall, place a live Masala Chai order, and generate a 5xx alert policy:** Send an unauthenticated `curl` straight to `kitchen-worker` (confirming HTTP `403`), submit an order to `order-web` and watch Firestore flip `status` from `RECEIVED` to `READY`, and generate [`alerts/order_web_5xx_alert.tf`](../scenarios/02-tea-shop-order-queue/alerts/order_web_5xx_alert.tf) via `cloud-run-alert-configuration` (`v1.0.6`).
6. **Safe cleanup:** Confirm deletions when the Denylist pauses.

### Live Test Output in Antigravity

Running `test_scenario02.py` locally against both FastAPI apps verifies strict Pydantic menu validation (`422` on unknown drinks), the unauthenticated `403` gate on `/pubsub/push`, and Base64 Pub/Sub push envelope decoding:

```text
$ PYTHONPATH=scenarios/02-tea-shop-order-queue python scenarios/02-tea-shop-order-queue/test_scenario02.py
SCENARIO 2 TESTS PASSED: Order intake, schema validation, 403 OIDC gate, and Pub/Sub push decode verified.
```

### What to Verify in Google Cloud Console

- **Cloud Run -> Services:** `order-web` shows **Allow unauthenticated**; `kitchen-worker` shows **Require authentication**.
- **Cloud Run -> `kitchen-worker` -> Permissions:** Only `pubsub-invoker-sa` holds `Cloud Run Invoker` (no `allUsers` entry).
- **Pub/Sub -> Subscriptions -> `tea-orders-to-kitchen`:** Authentication is **Enabled** (`pubsub-invoker-sa`) and **Delivered messages** shows your order tickets.
- **Firestore -> Data -> `orders`:** Your `TEA-XXXXXX` document flipped automatically from `RECEIVED` to `READY`.

---

## Scenario 3 (AI + Data + Ops, ~25 min): Customer Feedback Classifier and Live Log Detective

**Everyday Problem:** An online store receives hundreds of free-text customer reviews every day. You want Gemini to turn each messy note into structured JSON (`sentiment`, `category`, `urgency`, `summary`), stream it into a cost-optimized BigQuery table, and then practice diagnosing a live production error using Cloud Logging.

**Google Cloud Stack:** Cloud Run (`feedback-classifier`) + Gemini 2.5 Flash (`google-genai` SDK via keyless Vertex AI) + BigQuery (`PARTITION BY event_date`, `CLUSTER BY urgency, category`) + Cloud Logging.

**Plugin Skills Exercised:** `retrieving-developer-knowledge`, `gcloud`, `gemini-api` (`v1.0.7`), `bigquery-basics` (`v1.0.4`), `bigquery-optimization` (`v1.1.3`), `cloud-logging-query-generation` (`v1.0.3`).

![Scenario 3 Architecture: Customer Feedback Classifier and Live Log Detective](./diagrams/06-scenario-03-feedback-classifier.png)

### Optional 5-Minute Warm-Up: Standalone `bigquery-basics` (`v1.0.4`)

If this is your first time pairing an AI agent with BigQuery, run this quick three-prompt warm-up before building the full Gemini service (the same progressive pattern from Part 2 of our earlier *Google Cloud Skills Tutorial*, now powered by on-demand catalog fetching instead of manual `npx skills add` installs):

1. **Create a dataset:** `"Create a BigQuery dataset named skills_tutorial in us-central1 in project YOUR_PROJECT_ID."`
2. **Create a table and insert sample rows:** `"Create a table named web_analytics inside skills_tutorial with columns ts (TIMESTAMP), visitor_id (STRING), page (STRING), and duration_sec (INT64), then insert 10 realistic sample rows."`
3. **Run an analytical query safely (`--dry_run` first):** `"Check the scanned bytes with --dry_run first, then query web_analytics to find visit count and average session duration grouped by page."`

Testing that aggregation pattern live in Antigravity with `bq query --use_legacy_sql=false --dry_run` validates SQL syntax with zero bytes billed before execution:

```text
$ bq --project_id=YOUR_PROJECT_ID query --use_legacy_sql=false --dry_run \
  'WITH web_analytics AS (SELECT TIMESTAMP("2026-12-21 09:00:00+00") AS ts, "v-001" AS visitor_id, "/docs/plugin" AS page, 145 AS duration_sec) SELECT page, COUNT(*) AS visits, ROUND(AVG(duration_sec), 1) AS avg_duration_sec FROM web_analytics GROUP BY page'
Query successfully validated. Assuming the tables are not modified, running this query will process 0 bytes of data.
```

### Important Security Pattern: The BigQuery Least-Privilege IAM Split

When connecting Cloud Run to BigQuery, one subtle mistake trips up almost every first-time team: assuming one single role covers both running SQL queries and reading/writing table rows. Grounding against official IAM docs via Developer Knowledge MCP (`documents/docs.cloud.google.com/iam/docs/roles-permissions/bigquery` and `bigquery/docs/access-control`) clarifies the clean split:

- **`roles/bigquery.jobUser` (Compute / Execution, project scope):** Allows the service account to *run* BigQuery query, load, or export jobs, but grants zero access to read or modify table data on its own.
- **`roles/bigquery.dataViewer` (Read-only data, dataset/table scope):** Allows reading existing table data and metadata without permission to change or delete rows.
- **`roles/bigquery.dataEditor` (Read/write data, dataset/table scope):** Allows streaming inserts (`insert_rows_json`), updating rows, and managing tables inside that dataset.

In Scenario 3 below, `feedback-classifier-sa` only streams rows with `insert_rows_json`, so `roles/bigquery.dataEditor` scoped to `customer_feedback` is enough. The moment you add a `GET /api/stats` endpoint that executes SQL via `client.query(...)`, pair dataset-scoped `roles/bigquery.dataViewer` (or `dataEditor`) with project-scoped `roles/bigquery.jobUser` rather than granting broad `roles/bigquery.admin`.

### The 6-Prompt Runbook

Full copy-paste prompts, SQL DDL, and troubleshooting live in [`scenarios/03-feedback-classifier/README.md`](../scenarios/03-feedback-classifier/README.md):

1. **Create a date-partitioned and clustered BigQuery table (`sql/create_feedback_table.sql`) plus keyless `feedback-classifier-sa`:** Grants `roles/aiplatform.user` and `roles/bigquery.dataEditor` with zero static API keys.
2. **Generate the FastAPI app using the current `google-genai` SDK:**
   ```text
   Consult the current Gemini API Python SDK guidance before writing code (use the modern google-genai SDK, NOT deprecated google-generativeai). Build POST /api/feedback returning a Pydantic FeedbackClassification schema, stream rows to BigQuery, and add POST /api/simulate-error emitting a structured JSON ERROR log with a unique trace_code for live Cloud Logging triage.
   ```
   - *Predict:* Fetching `gemini-api` (`v1.0.7`) ensures `from google import genai` and `types.GenerateContentConfig(response_mime_type="application/json", response_schema=FeedbackClassification)` instead of outdated SDK imports.
3. **Deploy to Cloud Run with `GOOGLE_GENAI_USE_VERTEXAI=true`** so Gemini authenticates through the attached `feedback-classifier-sa` with zero API keys in environment variables.
4. **Run a partition-pruned BigQuery summary query with `--dry_run` FIRST:** Always check scanned bytes before paying for a query (`bigquery-optimization` `v1.1.3`).
5. **Click the red "Simulate Error" button, then run the Log Detective prompt:**
   ```text
   Users just reported an HTTP 500 error from feedback-classifier in project YOUR_PROJECT_ID. Build a precise gcloud logging read filter for severity >= ERROR with --limit=10 and a compact --format table, find the exact trace_code and structured JSON payload, and explain the root cause in plain English.
   ```
   - *Predict:* Fetches `cloud-logging-query-generation` (`v1.0.3`) and trims output cleanly instead of flooding your terminal with raw log dumps.
6. **Safe cleanup:** Approve the Denylist prompt to remove Cloud Run, BigQuery dataset, and service account.

### Live Test Outputs in Antigravity

First, running `test_scenario03.py` locally verified structured classification, dry-run BigQuery fallback, and structured JSON `INFO` and `ERROR` logs emitted to `stdout`:

```text
$ PYTHONPATH=scenarios/03-feedback-classifier python scenarios/03-feedback-classifier/test_scenario03.py
{"severity": "INFO", "message": "Classified customer feedback", "logger": "feedback-classifier", "event": "feedback_classified", "event_id": "FB-1CDC15B7", "urgency": "HIGH", "category": "BILLING"}
{"severity": "ERROR", "message": "Simulated pipeline failure (ERR-3AFB43): missing_bq_partition_column", "logger": "feedback-classifier", "event": "simulated_workshop_error", "trace_code": "ERR-3AFB43", "reason": "missing_bq_partition_column", "hint": "Check BigQuery table schema and partition column event_date."}
SCENARIO 3 TESTS PASSED: Structured classification, dry-run sink, and simulated error logging verified.
```

Second, testing the exact `bigquery-optimization` zero-cost dry-run habit live against BigQuery (`bq query --dry_run`) confirmed zero-byte-billed validation:

```text
$ bq --project_id=YOUR_PROJECT_ID query --use_legacy_sql=false --dry_run \
  'SELECT word, word_count FROM `bigquery-public-data.samples.shakespeare` WHERE corpus = "hamlet" ORDER BY word_count DESC LIMIT 5'
Query successfully validated. Assuming the tables are not modified, running this query will process 5114816 bytes of data.
```

Third, testing a compact `gcloud logging read` probe live against Cloud Run error logs in my active sandbox (`--freshness=7d --limit=3 --format="table(...)"`) kept the terminal focused to just 4 lines instead of a massive JSON blob:

```text
$ gcloud logging read 'resource.type="cloud_run_revision" AND severity>=ERROR' \
  --project=YOUR_PROJECT_ID --freshness=7d --limit=3 \
  --format="table(timestamp,severity,resource.labels.service_name)" --quiet
TIMESTAMP                    SEVERITY  SERVICE_NAME
2026-12-13T17:38:26.977473Z  ERROR     travel-planner-agent
2026-12-13T17:38:26.971275Z  ERROR     travel-planner-agent
2026-12-13T17:38:26.968419Z  ERROR     travel-planner-agent
```

### What to Verify in Google Cloud Console

- **BigQuery -> `customer_feedback.feedback_events` -> Details:** Partitioned by `DAY` on `event_date`; Clustered by `urgency, category`.
- **BigQuery -> Preview:** Structured `sentiment`, `category`, `urgency`, and `summary` values filled by Gemini.
- **Logging -> Logs Explorer:** Expandable `jsonPayload` fields showing green `INFO` (`feedback_classified`) and red `ERROR` (`simulated_workshop_error`) with your exact `trace_code`.

---

## What to Read Next

You have now deployed and verified three serverless applications exercising over a dozen skills from the Google Cloud catalog.

Before you delete your code or move on to your next sprint, what about the specialized **Day-2 engineering skills** hiding in the 241-skill catalog: static code-aware IAM analyzers, Well-Architected security and cost reviews, Cloud Logging FinOps spend audits, and database selection matrices?

In **[Part 4: Zero-Infra Day-2 Skill Workouts: Code-Aware IAM, Full WAF Triad (Security, Reliability, Cost), Logging FinOps, and Database Selection](./part-04-day2-skill-workouts.md)**, we run four real audits directly against the exact apps we just built, with zero new cloud servers required.
