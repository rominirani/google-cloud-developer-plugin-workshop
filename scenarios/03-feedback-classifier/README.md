# Scenario 3: Customer Feedback Classifier and Live Log Detective

**Level:** AI + Data + Operations | **Estimated Time:** 25 minutes | **Services:** Cloud Run, Gemini API (`google-genai`), BigQuery, Cloud Logging

Picture an online shop that receives hundreds of customer feedback notes every day: *"My credit card was charged twice for order #4412, please refund urgently!"*, *"Loved the packaging, arrived two days early!"*, or *"The zipper broke after one wash."* Reading every message by hand is slow, and searching raw paragraphs in SQL is messy.

In this final workshop scenario, you will use the **Google Cloud Developer Plugin** (`google-cloud-developer`) to build a smart feedback pipeline AND practice real-world production debugging:

1. A Cloud Run web app receives free-text customer reviews.
2. **Gemini** (`gemini-4-hydrogen` via the current `google-genai` SDK on Vertex AI `global`) converts each messy paragraph into a clean, guaranteed JSON record (`sentiment`, `category`, `urgency`, `summary`).
3. **BigQuery** stores every classified record in a cost-optimized, date-partitioned and clustered table (`customer_feedback.feedback_events`).
4. **Live Log Detective ("Break and Debug"):** You click a controlled **"Simulate Error"** button on your live app, and ask your AI agent to write a Cloud Logging filter query, inspect the live logs, find your exact error trace code, and diagnose the root cause!

> **Works in any Agent Harness:** Every prompt below works in Google Antigravity (our example), Claude Code, Codex CLI, or any open `agent-plugins.org` harness with `google-cloud-developer` installed.

![Scenario 3 Architecture: Customer Feedback Classifier and Live Log Detective](./diagram.svg)

---

## What You Will Learn

By the end of this 25-minute scenario, you will see how the Google Cloud Developer Plugin helps you:

1. **Use the current Gemini SDK without deprecated hallucinations:** Fetch the `gemini-api` skill so your agent writes modern `from google import genai` code with Pydantic structured output (and NEVER the deprecated `google-generativeai` library).
2. **Design cost-safe BigQuery tables and queries:** Fetch `bigquery-basics` and `bigquery-optimization` to create a `PARTITION BY event_date` + `CLUSTER BY urgency, category` table and run `bq query --dry_run` before scanning bytes.
3. **Emit structured JSON logs for Cloud Logging:** Format logs with `severity`, `event`, and `trace_code` fields so Cloud Logging parses them automatically.
4. **Turn your agent into a live Ops Detective:** Fetch `cloud-logging-query-generation` to build accurate `gcloud logging read` filters and diagnose a live error in seconds.
5. **Clean up safely** through the `gcloud` Prohibited Operations Denylist.

---

## Plain-English Glossary (Zero Assumptions)

- **Structured Output (Pydantic Schema):** Asking an AI model to return plain text can produce unpredictable formatting. Structured output forces Gemini to reply with valid JSON that strictly matches a schema (for example, `urgency` can ONLY be `LOW`, `MEDIUM`, or `HIGH`), making it safe to insert directly into a database.
- **BigQuery Partitioning and Clustering:** Think of a giant warehouse of filing cabinets. **Partitioning** by `event_date` puts each day in its own cabinet so a 7-day query ignores older years. **Clustering** by `urgency, category` sorts folders alphabetically inside each drawer so BigQuery scans far fewer bytes and costs less.
- **BigQuery Dry Run (`--dry_run`):** Asking BigQuery *"How many bytes will this SQL query scan?"* before actually running it. Zero bytes billed, zero surprises.
- **Structured JSON Logging:** Writing one JSON object per line to `stdout` from Cloud Run. Cloud Logging automatically reads the `"severity": "ERROR"` field and indexes every custom JSON key (`jsonPayload.trace_code`, `jsonPayload.event`) so you can filter instantly.

---

## Prerequisites

1. A Google Cloud project (`YOUR_PROJECT_ID`) with billing enabled and `gcloud` authenticated.
2. The **Google Cloud Developer Plugin** (`google-cloud-developer`) installed in your Agent Harness.
3. A fresh working folder (`mkdir feedback-classifier && cd feedback-classifier`).

> **Stuck during the workshop?** A complete, tested reference copy lives right beside this guide in [`main.py`](./main.py), [`sql/create_feedback_table.sql`](./sql/create_feedback_table.sql), [`Dockerfile`](./Dockerfile), [`requirements.txt`](./requirements.txt), and [`test_scenario03.py`](./test_scenario03.py).

---

## Quick Start: The 1 Upfront Prompt

Already have `google-cloud-developer` and `gcloud` installed? Start in an empty folder (`mkdir feedback-classifier && cd feedback-classifier`) and paste this single plain-English prompt:

```text
Build and deploy a Customer Feedback Classifier web app that accepts free-text customer reviews, uses Gemini (current Python SDK, structured JSON output with sentiment, category, urgency, and summary) to classify each review, and saves the results into a date-partitioned and clustered analytics table.

Also include a POST /api/simulate-error endpoint that writes a structured JSON ERROR log with a unique trace_code (ERR-XXXXXX) and troubleshooting hint, then returns HTTP 500.

Deploy the app, send two sample reviews (one urgent double-billing complaint and one happy early-delivery review), and run a 7-day summary query using a dry run first to check scanned bytes.

Use Google Cloud project YOUR_PROJECT_ID in region us-central1, keep everything 100% serverless (scale to zero, max 3 instances), and never create static JSON keys or Gemini API keys.
```

Once live, click **Simulate Error** (or `POST /api/simulate-error`), wait 15 seconds, and follow up with: *"Users just hit an HTTP 500 error on feedback-classifier in YOUR_PROJECT_ID. Pull the recent ERROR logs safely without flooding my terminal, find the exact trace_code, and explain the root cause."* When finished, clean up with: *"Clean up feedback-classifier, the customer_feedback BigQuery dataset, and feedback-classifier-sa in project YOUR_PROJECT_ID."*

Prefer a granular step-by-step breakdown? Keep reading below.

---

## Step-by-Step Prompt Runbook

Follow **Predict -> Prompt -> Inspect** for all six prompts below.

---

### Prompt 1: Create a Cost-Safe Partitioned BigQuery Table and Dedicated Service Account

**Copy and paste this prompt into your Agent Harness:**

```text
We are building a Customer Feedback Classifier in project YOUR_PROJECT_ID (region us-central1).
1. Enable run.googleapis.com, aiplatform.googleapis.com, bigquery.googleapis.com, logging.googleapis.com, cloudbuild.googleapis.com, artifactregistry.googleapis.com, and iam.googleapis.com.
2. Using BigQuery best practices, write sql/create_feedback_table.sql and create dataset customer_feedback (location US) and table feedback_events partitioned by event_date (DATE) and clustered by urgency, category.
   Columns: event_id, event_date, created_at, sentiment, category, urgency, summary, review_text.
3. Create a dedicated Service Account named feedback-classifier-sa and grant it ONLY roles/aiplatform.user (for Vertex AI Gemini calls) and roles/bigquery.dataEditor on dataset customer_feedback (plus roles/bigquery.jobUser on the project if needed). Do NOT create any JSON keys.
```

#### Predict Before You Run
- Which live skills should the plugin fetch from `github.com/google/skills`? **`bigquery-basics`** and **`bigquery-optimization`** (plus bundled **`gcloud`** and **`google-cloud-recipe-auth`**).
- Why did we grant `roles/aiplatform.user` instead of asking for a static `GEMINI_API_KEY` secret? Using Vertex AI mode (`GOOGLE_GENAI_USE_VERTEXAI=true`) lets our Cloud Run app call Gemini with the exact same keyless Service Account identity!

#### Expected SQL and Commands Generated
See [`sql/create_feedback_table.sql`](./sql/create_feedback_table.sql):

```sql
CREATE SCHEMA IF NOT EXISTS `YOUR_PROJECT_ID.customer_feedback`
OPTIONS (location = "US");

CREATE TABLE IF NOT EXISTS `YOUR_PROJECT_ID.customer_feedback.feedback_events`
(
  event_id STRING NOT NULL,
  event_date DATE NOT NULL,
  created_at TIMESTAMP NOT NULL,
  sentiment STRING NOT NULL,
  category STRING NOT NULL,
  urgency STRING NOT NULL,
  summary STRING,
  review_text STRING
)
PARTITION BY event_date
CLUSTER BY urgency, category;
```

```bash
# Enable APIs
gcloud services enable \
  run.googleapis.com aiplatform.googleapis.com bigquery.googleapis.com \
  logging.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com \
  iam.googleapis.com \
  --project=YOUR_PROJECT_ID --quiet

# Apply DDL via bq CLI
bq --project_id=YOUR_PROJECT_ID query --use_legacy_sql=false < sql/create_feedback_table.sql

# Create keyless Service Account and grant Vertex AI + BigQuery roles
gcloud iam service-accounts create feedback-classifier-sa \
  --project=YOUR_PROJECT_ID --quiet

gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
  --member="serviceAccount:feedback-classifier-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/aiplatform.user" --quiet

gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
  --member="serviceAccount:feedback-classifier-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/bigquery.dataEditor" --quiet
```

---

### Prompt 2: Generate the Gemini + BigQuery FastAPI App Using the Current `google-genai` SDK

**Copy and paste this prompt into your Agent Harness:**

```text
Consult the current Gemini API Python SDK guidance before writing code (make sure to use the modern google-genai SDK, NOT the deprecated google-generativeai package).
Write a Python FastAPI app (main.py, requirements.txt, Dockerfile, test_scenario03.py):
1. GET / renders a clean Customer Feedback form with two buttons: "Classify & Save" (calls POST /api/feedback) and a red "Simulate Error (Log Detective)" button (calls POST /api/simulate-error).
2. POST /api/feedback calls gemini-4-hydrogen via google.genai.Client (supporting keyless Vertex AI on location="global" when GOOGLE_GENAI_USE_VERTEXAI=true, or a deterministic local dry-run fallback when unset) with response_mime_type="application/json" and a Pydantic schema FeedbackClassification (sentiment, category, urgency, summary).
3. Insert the classified row into BigQuery table customer_feedback.feedback_events and emit a structured JSON INFO log to stdout with event="feedback_classified".
4. POST /api/simulate-error emits a structured JSON ERROR log with event="simulated_workshop_error", a unique trace_code (ERR-XXXXXX), reason="missing_bq_partition_column", and a troubleshooting hint, then returns HTTP 500.
5. Run test_scenario03.py locally to verify structured classification, dry-run mode, and simulated error logging.
```

#### Predict Before You Run
- Look carefully at the Python import the agent generates! If the plugin fetched the **`gemini-api`** skill properly, you should see:
  ```python
  from google import genai
  from google.genai import types
  ```
  If an unassisted model ever tried `import google.generativeai as genai`, you immediately spot the difference the plugin makes!
- What should `test_scenario03.py` print? Both structured JSON log lines (`INFO` and `ERROR`) followed by `SCENARIO 3 TESTS PASSED`.

#### Key Code Highlights (How It Works)
In our verified reference file [`main.py`](./main.py), notice how clean structured Gemini classification is with the current SDK:

```python
class FeedbackClassification(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sentiment: Literal["POSITIVE", "NEUTRAL", "NEGATIVE"]
    category: Literal["BILLING", "SHIPPING", "PRODUCT_QUALITY", "SUPPORT", "OTHER"]
    urgency: Literal["LOW", "MEDIUM", "HIGH"]
    summary: str = Field(max_length=200)

client = genai.Client(
    vertexai=True,
    project=proj,
    location=os.environ.get("GOOGLE_CLOUD_LOCATION", "global"),
)
resp = client.models.generate_content(
    model="gemini-4-hydrogen",
    contents=f"Classify this customer feedback into JSON:\n\n{review_text}",
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=FeedbackClassification,
    ),
)
result = FeedbackClassification.model_validate_json(resp.text)
```

#### Local Verification Output
```text
SCENARIO 3 TESTS PASSED: Structured classification, dry-run sink, and simulated error logging verified.
```

---

### Prompt 3: Deploy to Cloud Run and Submit Real Customer Reviews

**Copy and paste this prompt into your Agent Harness:**

```text
Deploy this app to Cloud Run as service feedback-classifier in project YOUR_PROJECT_ID and region us-central1.
Attach service account feedback-classifier-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com, set environment variables:
  GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID
  GOOGLE_CLOUD_LOCATION=global
  GOOGLE_GENAI_USE_VERTEXAI=true
  GEMINI_MODEL=gemini-4-hydrogen
  BQ_DATASET=customer_feedback
  BQ_TABLE=feedback_events
Allow public access for workshop testing, set --max-instances=3, and submit 2 sample customer reviews (one urgent billing issue and one happy shipping review) to POST /api/feedback to confirm Gemini + BigQuery work live.
```

#### Predict Before You Run
- Does the deploy command require passing any API key or secret? **No!** Because `GOOGLE_GENAI_USE_VERTEXAI=true`, the `google-genai` SDK authenticates to Vertex AI using `feedback-classifier-sa` automatically.
- What should the JSON response from `POST /api/feedback` show?
  - `"classifier_mode": "gemini:gemini-4-hydrogen"`
  - `"sink": "bigquery:customer_feedback.feedback_events"`
  - `"classification": {"sentiment": "NEGATIVE", "category": "BILLING", "urgency": "HIGH", ...}`

#### Expected Commands Generated
```bash
gcloud run deploy feedback-classifier \
  --source . \
  --project=YOUR_PROJECT_ID \
  --region=us-central1 \
  --service-account="feedback-classifier-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --set-env-vars="GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID,GOOGLE_CLOUD_LOCATION=global,GOOGLE_GENAI_USE_VERTEXAI=true,GEMINI_MODEL=gemini-4-hydrogen,BQ_DATASET=customer_feedback,BQ_TABLE=feedback_events" \
  --allow-unauthenticated \
  --max-instances=3 \
  --quiet

FEEDBACK_URL=$(gcloud run services describe feedback-classifier \
  --project=YOUR_PROJECT_ID --region=us-central1 \
  --format="value(status.url)" --quiet)

curl -sS -X POST "${FEEDBACK_URL}/api/feedback" \
  -H "Content-Type: application/json" \
  -d '{"customer_email":"reader@example.com","review_text":"My credit card was charged twice for order #4412, please refund urgently."}'
```

---

### Prompt 4: Run a Cost-Safe BigQuery Summary Query (`--dry_run` First!)

**Copy and paste this prompt into your Agent Harness:**

```text
Write a partition-pruned BigQuery SQL query on YOUR_PROJECT_ID.customer_feedback.feedback_events that counts reviews grouped by sentiment, category, and urgency for the last 7 days.
First run bq query --dry_run to show me how many bytes will be scanned, and only after checking the byte estimate, execute the query and summarize the results.
```

#### Predict Before You Run
- Why insist on `WHERE event_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY)` AND `--dry_run`? That is the core habit taught by **`bigquery-optimization`**: filter on the partition column and inspect bytes before spending money on a scan.

#### Expected Commands Generated
```bash
# Step 1: Zero-cost byte estimate
bq --project_id=YOUR_PROJECT_ID query --use_legacy_sql=false --dry_run \
  'SELECT sentiment, category, urgency, COUNT(*) AS review_count
   FROM `YOUR_PROJECT_ID.customer_feedback.feedback_events`
   WHERE event_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY)
   GROUP BY sentiment, category, urgency
   ORDER BY urgency DESC, review_count DESC'

# Step 2: Execute after verifying tiny byte count
bq --project_id=YOUR_PROJECT_ID query --use_legacy_sql=false \
  'SELECT sentiment, category, urgency, COUNT(*) AS review_count
   FROM `YOUR_PROJECT_ID.customer_feedback.feedback_events`
   WHERE event_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY)
   GROUP BY sentiment, category, urgency
   ORDER BY urgency DESC, review_count DESC'
```

---

### Prompt 5: Live Log Detective ("Break and Debug" with Cloud Logging)

Now for the most memorable part of the workshop! Open your live Cloud Run URL in your browser and click the red **"Simulate Error (Log Detective)"** button (or run `curl -X POST "${FEEDBACK_URL}/api/simulate-error"`). You will see an HTTP `500` error with a trace code like `ERR-4B91C2`.

**Copy and paste this prompt into your Agent Harness:**

```text
Users just reported an HTTP 500 error from our Cloud Run service feedback-classifier in project YOUR_PROJECT_ID (region us-central1) in the last 10 minutes!
Using Cloud Logging query best practices, construct a precise gcloud logging read filter for severity >= ERROR on this Cloud Run service, run it with --limit=10 and a compact --format flag so you do not flood the terminal, find the exact trace_code and structured JSON payload, and explain the root cause and recommended fix in plain English.
```

#### Predict Before You Run
- Which live catalog skill should activate? **`cloud-logging-query-generation`** (paired with the **`gcloud`** skill's data-reduction rule!).
- Notice we asked for `--limit=10` and `--format=...`. Dumping thousands of raw Cloud Logging lines wastes tokens and hides the needle in the haystack; the plugin's data-reduction discipline keeps the output focused.

#### Expected Command Generated
```bash
gcloud logging read \
  'resource.type="cloud_run_revision" AND resource.labels.service_name="feedback-classifier" AND severity>=ERROR' \
  --project=YOUR_PROJECT_ID \
  --freshness=15m \
  --limit=10 \
  --format="table(timestamp,severity,jsonPayload.trace_code,jsonPayload.reason,jsonPayload.hint)" \
  --quiet
```

The agent retrieves your exact `ERR-XXXXXX` code, reads `jsonPayload.reason = "missing_bq_partition_column"` and `jsonPayload.hint`, and hands you a plain-English incident summary in seconds!

---

### Prompt 6: Safe Cleanup (Denylist Guardrail)

**Copy and paste this prompt into your Agent Harness when finished:**

```text
I am finished with Scenario 3. Please help me clean up Cloud Run service feedback-classifier, BigQuery dataset customer_feedback (and table feedback_events), and service account feedback-classifier-sa in project YOUR_PROJECT_ID. Ask me to confirm before executing any deletion commands.
```

#### Predict Before You Run
Just like Scenarios 1 and 2, the **`gcloud`** Prohibited Operations Denylist stops before deleting anything and asks for your explicit approval before running `gcloud run services delete`, `bq rm -r -f`, and `gcloud iam service-accounts delete`.

---

## Google Cloud Console Verification Checklist

Inspect these four Console views in [console.cloud.google.com](https://console.cloud.google.com) before running Prompt 6:

| Console Page | Where to Click | What You Should See |
| :--- | :--- | :--- |
| **BigQuery** | BigQuery -> `YOUR_PROJECT_ID` -> `customer_feedback` -> `feedback_events` -> **Details** | **Partitioned by:** `DAY` on field `event_date`; **Clustered by:** `urgency, category`. |
| **BigQuery (Preview)** | `feedback_events` -> **Preview** tab (or SQL Query) | Your classified customer reviews with structured `sentiment`, `category`, `urgency`, and `summary` values populated by Gemini. |
| **Cloud Logging** | Logging -> **Logs Explorer** -> Filter by `resource.labels.service_name="feedback-classifier"` | Both green `INFO` (`event: "feedback_classified"`) and red `ERROR` (`event: "simulated_workshop_error"`) entries with expandable `jsonPayload` fields. |
| **Cloud Run** | Cloud Run -> `feedback-classifier` -> **Security** tab | Attached service account is `feedback-classifier-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com` with zero static API keys or JSON credentials stored in code. |

---

## Troubleshooting Guide

| Symptom | Likely Cause | Fix |
| :--- | :--- | :--- |
| `403 PermissionDenied` calling Gemini on Vertex AI | `aiplatform.googleapis.com` is not enabled or `feedback-classifier-sa` lacks `roles/aiplatform.user`. | Enable `aiplatform.googleapis.com` and verify `roles/aiplatform.user` on `feedback-classifier-sa`. |
| BigQuery `404 Not found: Table ...` | `sql/create_feedback_table.sql` ran against a different project ID or dataset name. | Verify `BQ_DATASET=customer_feedback` and `BQ_TABLE=feedback_events` match `bq ls --project_id=YOUR_PROJECT_ID customer_feedback`. |
| `gcloud logging read` returns empty output | Logs can take 10 to 20 seconds to appear after clicking **Simulate Error**, or `--freshness` window is too narrow. | Wait 15 seconds and re-run with `--freshness=30m`. |
| Agent tries to import `google.generativeai` | Model fell back to old training weights instead of loading the `gemini-api` skill. | Remind the agent: *"Use the google-cloud-developer plugin's gemini-api skill and the modern google-genai SDK (`from google import genai`)."* |

---

## Wrapping Up the Workshop

You have now progressed from a single-service storage app (Scenario 1), to a decoupled public/private event-driven architecture (Scenario 2), to a live AI + BigQuery + Cloud Logging diagnostic workflow (Scenario 3), all powered by one open plugin (`google-cloud-developer`) with zero JSON key files and built-in command guardrails.

Return to the **[Workshop Scenarios Home Page](../../README.md)** for links to the slide deck, reference repositories, and next steps.
