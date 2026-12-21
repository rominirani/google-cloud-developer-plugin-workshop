# Three Real Google Cloud Apps, One Prompt Each (Part 4 of 5)

*How far can a single plain-English prompt take you once the Google Cloud Developer Plugin (`v1.1.26`) is installed? We test three real serverless apps live from empty folders.*

In [Part 1](./part-01-getting-started.md), we installed the open **Google Cloud Developer Plugin** (`google-cloud-developer` `v1.1.26`). In [Part 2](./part-02-under-the-hood.md), we looked under the hood at its `gcloud` safety loop, keyless authentication rules, live Developer Knowledge MCP server, and on-demand discovery across 241 catalog skills. In [Part 3](./part-03-everyday-gcp-tasks.md), we practiced five bite-sized everyday tasks across Cloud Storage, BigQuery, a static Cloud Run site, Cloud Logging, and IAM cleanup.

Now comes the practical question every developer asks: **do I still need to micromanage the agent with six tiny prompts that spell out every API, IAM role, and `gcloud` flag?**

The short answer is **no**. If you tell the agent clearly *what* you want to build and add one short sentence of practical guardrails (your project ID, region, 100% serverless scaling, and zero static keys), the plugin does the heavy lifting: it maps your plain-English requirements to the right Google Cloud services, fetches the matching skills on demand, generates and deploys the app, and pauses to ask your permission before sensitive mutations or deletions.

In this post, we walk through **three real scenarios** using that exact one-prompt-upfront approach, verified live in a real Google Cloud project using Google Antigravity.

---

## Before You Paste: Three Things to Expect With One Big Prompt

Starting from one upfront prompt feels almost magical once the plugin is active, and knowing three small realities upfront makes the experience smooth:

1. **The plugin will still pause to ask your permission (that is a feature).** Because the bundled `gcloud` Denylist protects API enablement, IAM bindings, and deletions, one upfront prompt translates into **1 prompt + 2 or 3 quick "Yes" approvals** rather than blind autopilot.
2. **One guardrail sentence keeps the architecture clean.** Adding *"Use project `YOUR_PROJECT_ID` in `us-central1`, keep everything 100% serverless (scale to zero, max 3 instances), and never create static JSON keys or API keys"* prevents the agent from drifting into slow, billable idle VMs or static key files without forcing you to memorize CLI flags.
3. **Interactive testing and cleanup work best as 1-line follow-ups.** Let the upfront prompt handle designing, provisioning, coding, and deploying. Once the live URL is up, testing a simulated error or cleaning up everything takes one short follow-up sentence.

All three scenarios assume you already have `google-cloud-developer` and `gcloud` installed from [Part 1](./part-01-getting-started.md). All you need is a sandbox `YOUR_PROJECT_ID` and an empty folder for each scenario. Complete reference code and local tests also live under [`scenarios/`](../scenarios/).

---

## Case 1: Community Event Photo and Receipt Wall

### What We Are Building

Suppose you are running a weekend developer meetup. Volunteers need a simple web page where they can upload event photos and expense receipts with short captions from any phone or laptop, saved durably in the cloud without ever creating or leaking a static JSON key file.

![Case 1 Architecture: Event Photo and Receipt Wall](./diagrams/05-case1-event-photo-wall.png)

Create an empty folder (`mkdir event-photo-wall && cd event-photo-wall`) and paste one plain-English prompt.

### The 1 Upfront Prompt

```text
Build and deploy a simple Community Event Photo and Receipt Wall web app where meetup volunteers can open a page, upload PNG, JPEG, WebP, or plain-text receipts (max 5 MiB) with a short caption, and view recent uploads stored durably in private cloud storage.

Block unsupported file types, sanitize filenames, and escape HTML captions to prevent XSS. Include local tests and run them before deploying.

Use Google Cloud project YOUR_PROJECT_ID in region us-central1, keep everything 100% serverless (scale to zero, max 3 instances), and never create static JSON keys or API keys.
```

### What the Plugin Figured Out and Built Live

Notice we did not name Cloud Run, Cloud Storage, UBLA, or a single IAM role in the prompt. With `google-cloud-developer` active, the agent:

- **Fetched the right skills on demand:** Pulled `google-cloud-storage-bucket-architect` and `cloud-run-basics` from the live catalog alongside bundled `google-cloud-recipe-auth` and `gcloud`.
- **Picked the right GCP services and locked them down:** Created a private Cloud Storage bucket (`event-wall-YOUR_PROJECT_ID`) with **Uniform Bucket-Level Access** (`true`) and **Public Access Prevention** (`enforced`), plus a dedicated Service Account (`event-wall-sa`) granted strictly `roles/storage.objectUser` on that single bucket.
- **Built and deployed a keyless FastAPI app:** Generated `main.py`, `requirements.txt`, a non-root `Dockerfile`, and local tests, then deployed `event-photo-wall` to Cloud Run with `--service-account=event-wall-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com` and `--max-instances=3`.

Here is the real output captured from our live run (project ID redacted to `YOUR_PROJECT_ID`):

```text
GET / (HTTP status) -> 200

POST /api/upload (valid .txt receipt) ->
{"status":"uploaded","item":{"object_name":"uploads/2235215f_receipt_demo.txt","caption":"Keynote Coffee Receipt","content_type":"text/plain","size_bytes":19,"uploaded_at":"2026-12-21T10:18:37Z","storage_mode":"cloud_storage"}}

POST /api/upload (blocked .sh script) ->
HTTP 400 {"detail":"Unsupported file type. Upload PNG, JPEG, WebP, or plain text."}

Bucket security metadata:
{
  "public_access_prevention": "enforced",
  "uniform_bucket_level_access": true
}

Cloud Run attached SA: event-wall-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com
User-managed static SA keys: 0
```

### What to Check in Google Cloud Console

Before cleaning up, open [console.cloud.google.com](https://console.cloud.google.com) for `YOUR_PROJECT_ID` and confirm three things:

- **Cloud Run -> `event-photo-wall` -> Security:** Service account is `event-wall-sa` (not the broad default Compute Engine account).
- **Cloud Storage -> Buckets -> Permissions & Objects:** Public access says `Not public`, Access control says `Uniform`, and your uploaded file sits under `uploads/`.
- **IAM & Admin -> Service Accounts -> `event-wall-sa` -> Keys:** Confirm `0` keys exist.

### 1-Line Follow-Up (Safe Cleanup)

```text
I am done testing Case 1. Clean up all Google Cloud resources we created for the Event Photo Wall in project YOUR_PROJECT_ID.
```

Watch the `gcloud` **Prohibited Operations Denylist** stop cold, print the exact `delete` commands for the Cloud Run service, bucket, and service account, and wait for your explicit confirmation before deleting anything.

---

## Case 2: Tea-Shop Order Intake and Private Kitchen Queue

### What We Are Building

Picture a busy tea shop at 4:00 PM. If the cashier waits for the kitchen to boil every cup of Masala Chai before taking the next order, the line backs up out the door. Instead, we want a **public storefront** that accepts orders fast and drops a ticket on an asynchronous queue, plus a **private background kitchen worker** that picks up each ticket and marks the order `READY` in a serverless database, backed by a 5xx error alert policy.

![Case 2 Architecture: Tea-Shop Order Intake and Kitchen Queue](./diagrams/06-case2-tea-shop-queue.png)

Create an empty folder (`mkdir tea-shop-queue && cd tea-shop-queue`) and paste one plain-English prompt.

### The 1 Upfront Prompt

```text
Build and deploy a decoupled Tea-Shop Order Intake system with two parts:
1. A public order web app (Masala Chai, Matcha Latte, Earl Grey, Iced Lemon Tea, quantity 1 to 20) that saves new orders as RECEIVED in a serverless database and hands them off asynchronously so customers do not wait.
2. A private background kitchen worker that rejects anonymous internet calls, processes each queued order via authenticated push delivery, and updates the order status to READY.

After deploying, prove a direct anonymous curl to the private worker fails with HTTP 403, submit a real Masala Chai order to confirm it flips to READY, and generate a 5xx error alert policy (> 5% over 5 minutes) for the storefront.

Use Google Cloud project YOUR_PROJECT_ID in region us-central1, keep everything 100% serverless (scale to zero, max 3 instances), and never create static JSON keys.
```

### What the Plugin Figured Out and Built Live

Again, we did not name Pub/Sub, Firestore, OIDC tokens, or `--no-allow-unauthenticated`. The plugin:

- **Fetched specialized architecture and monitoring skills:** Pulled `google-cloud-solution-event-driven-decoupling`, `cloud-run-basics`, and `cloud-run-alert-configuration` alongside Developer Knowledge MCP.
- **Split identities cleanly across three keyless Service Accounts:** Created `order-web-sa` (Firestore writes + Pub/Sub publish), `kitchen-worker-sa` (Firestore writes only), and `pubsub-invoker-sa` (strictly `roles/run.invoker` on `kitchen-worker`).
- **Deployed in the right dependency order:** Checked for an existing Firestore `(default)` database first, deployed private `kitchen-worker` (`--no-allow-unauthenticated`) before wiring the authenticated Pub/Sub OIDC push subscription (`tea-orders-to-kitchen`), then deployed public `order-web` and wrote `alerts/order_web_5xx_alert.tf`.

Here is the real output captured from our live run:

```text
Direct anonymous curl to private kitchen-worker:
HTTP 403

POST /api/orders (Masala Chai x2) ->
{"status":"queued","order":{"order_id":"TEA-C17D3F","customer_name":"Asha","drink":"Masala Chai","quantity":2,"status":"RECEIVED","created_at":"2026-12-21T10:23:18Z","updated_at":"2026-12-21T10:23:18Z"},"pubsub_message_id":"23987253038087262"}

GET /api/orders (4 seconds later) ->
{"orders":[{"order_id":"TEA-C17D3F","customer_name":"Asha","drink":"Masala Chai","quantity":2,"status":"READY","created_at":"2026-12-21T10:23:18Z","updated_at":"2026-12-21T10:23:22Z"}]}

Total user-managed static SA keys across all 3 Service Accounts: 0
```

Notice the timestamps: `order-web` saved `TEA-C17D3F` as `RECEIVED` at `10:23:18Z`, Pub/Sub delivered an OIDC-signed HTTPS push to the locked-down `kitchen-worker`, and Firestore flipped to `READY` four seconds later at `10:23:22Z`.

### What to Check in Google Cloud Console

- **Cloud Run -> Services:** `order-web` shows `Allow unauthenticated`; `kitchen-worker` shows `Require authentication` (and its **Permissions** tab lists only `pubsub-invoker-sa` as Invoker).
- **Pub/Sub -> Subscriptions -> `tea-orders-to-kitchen`:** Authentication shows `Enabled` (`pubsub-invoker-sa`), and **Delivered messages** shows your ticket.
- **Firestore -> Data -> `orders`:** Document `TEA-C17D3F` shows `drink: "Masala Chai"` and `status: "READY"`.

### 1-Line Follow-Up (Safe Cleanup)

```text
Clean up all Google Cloud resources created for the Tea-Shop Queue in project YOUR_PROJECT_ID (us-central1), leaving my default Firestore database untouched.
```

---

## Case 3: Customer Feedback Classifier and Live Log Detective

### What We Are Building

Online shops receive hundreds of messy free-text reviews every day. We want a web app that uses Gemini to turn each paragraph into clean structured JSON (`sentiment`, `category`, `urgency`, `summary`), stores the rows in a cost-optimized analytics warehouse table, and includes a controlled **Simulate Error** endpoint so we can practice real-world production debugging with Cloud Logging.

![Case 3 Architecture: Feedback Classifier and Live Log Detective](./diagrams/07-case3-feedback-log-detective.png)

Create an empty folder (`mkdir feedback-classifier && cd feedback-classifier`) and paste one plain-English prompt.

### The 1 Upfront Prompt

```text
Build and deploy a Customer Feedback Classifier web app that accepts free-text customer reviews, uses Gemini (current Python SDK, structured JSON output with sentiment, category, urgency, and summary) to classify each review, and saves the results into a date-partitioned and clustered analytics table.

Also include a POST /api/simulate-error endpoint that writes a structured JSON ERROR log with a unique trace_code (ERR-XXXXXX) and troubleshooting hint, then returns HTTP 500.

Deploy the app, send two sample reviews (one urgent double-billing complaint and one happy early-delivery review), and run a 7-day summary query using a dry run first to check scanned bytes.

Use Google Cloud project YOUR_PROJECT_ID in region us-central1, keep everything 100% serverless (scale to zero, max 3 instances), and never create static JSON keys or Gemini API keys.
```

### What the Plugin Figured Out and Built Live

This scenario shows off three plugin wins in a single run:

- **Zero deprecated SDK or legacy model hallucinations:** Fetching the `gemini-api` skill steered the agent straight to `from google import genai` (`google-genai>=3.8.0`) using **`gemini-4-hydrogen`** over keyless Vertex AI (`GOOGLE_GENAI_USE_VERTEXAI=true`, `GOOGLE_CLOUD_LOCATION=global`) with `roles/aiplatform.user` on `feedback-classifier-sa`, avoiding retired Gemini 2.5 models, the retired `google-generativeai` library, and static `GEMINI_API_KEY` secrets.
- **Cost-safe BigQuery by default:** Fetching `bigquery-basics` and `bigquery-optimization` produced `customer_feedback.feedback_events` with `PARTITION BY event_date` and `CLUSTER BY urgency, category`, then ran `bq query --dry_run` before executing the 7-day summary query.
- **Clean IAM split:** Granted `roles/aiplatform.user`, `roles/bigquery.dataEditor`, and `roles/bigquery.jobUser` with zero downloaded keys.

Here is the real output captured from our live `gemini-4-hydrogen` run:

```text
GET /health -> {"status":"ok","service":"feedback-classifier"}

Review 1 (Urgent Billing) ->
{"status":"processed","event_id":"FB-DED5FBE0","classifier_mode":"gemini:gemini-4-hydrogen","sink":"bigquery:customer_feedback.feedback_events","classification":{"sentiment":"NEGATIVE","category":"BILLING","urgency":"HIGH","summary":"Customer was charged twice for order #4412 and requests an urgent refund."}}

Review 2 (Happy Shipping) ->
{"status":"processed","event_id":"FB-164AB2EF","classifier_mode":"gemini:gemini-4-hydrogen","sink":"bigquery:customer_feedback.feedback_events","classification":{"sentiment":"POSITIVE","category":"SHIPPING","urgency":"LOW","summary":"Customer loved the packaging and noted that the order arrived two days early."}}

bq query --dry_run ->
Query successfully validated. Assuming the tables are not modified, running this query will process upper bound of 0 bytes of data.

Live 7-day summary query ->
+-----------+----------+---------+--------------+
| sentiment | category | urgency | review_count |
+-----------+----------+---------+--------------+
| POSITIVE  | SHIPPING | LOW     |            1 |
| NEGATIVE  | BILLING  | HIGH    |            1 |
+-----------+----------+---------+--------------+
```

### 1-Line Follow-Up 1: Break and Debug Live (Log Detective)

Now click the red **Simulate Error** button on your live web page (or trigger `POST /api/simulate-error`, which returns `HTTP 500 {"detail":"Simulated error logged (ERR-2F64CC)"}`), wait 15 seconds, and paste:

```text
Users just hit an HTTP 500 error on feedback-classifier in YOUR_PROJECT_ID. Pull the recent ERROR logs safely without flooding my terminal, find the exact trace_code, and explain the root cause.
```

The plugin fetches `cloud-logging-query-generation`, combines it with the `gcloud` skill's `--limit` and `--format` data-reduction rule, and isolates the exact error in one compact table:

```text
TIMESTAMP                    SEVERITY  TRACE_CODE  REASON                       HINT
2026-12-21T10:41:53.008189Z  ERROR     ERR-2F64CC  missing_bq_partition_column  Check BigQuery table schema and partition column event_date.
```

### 1-Line Follow-Up 2: Safe Cleanup

```text
Clean up feedback-classifier, the customer_feedback BigQuery dataset, and feedback-classifier-sa in project YOUR_PROJECT_ID.
```

---

## Three Real-World Gotchas Caught During Our Live Run

Testing everything live in a real project always surfaces sharp edges you will never see in slideware:

1. **Google Cloud Run reserves `/healthz` on `*.run.app` URLs.** In Case 1, hitting `GET /` and `POST /api/upload` worked immediately, while `GET /healthz` returned a Google Frontend `404` page. If you want a public health check path on Cloud Run, use `/health` instead of `/healthz`.
2. **Non-interactive IAM bindings require `--condition=None` on projects with existing IAM conditions.** When running `gcloud projects add-iam-policy-binding ... --quiet` in Case 2, `gcloud` rejected the command until `--condition=None` was passed explicitly. If your sandbox project has conditional IAM bindings, adding `--condition=None` keeps automation smooth.
3. **Latest Gemini 4 and Gemini 3.x models on Vertex AI run on `GOOGLE_CLOUD_LOCATION=global`, not `us-central1`.** In Case 3, probing `gemini-4-hydrogen` and `gemini-3.8-flash` against `us-central1` returned `404`, while `location="global"` returned `200 OK` immediately. Also skip legacy `temperature=0.0` so modern Gemini models use their recommended default settings.

---

## What to Read Next

Before putting a prototype like Case 3 (with customer emails, a public endpoint, Gemini 4 Hydrogen, and BigQuery) in front of real production traffic, how do you review its security posture? In **[Part 5: From Prototype to Production: Reviewing Security Posture With the Well-Architected Skill](./part-05-waf-security-posture.md)**, we run `google-cloud-waf-security` and a live code/IAM posture check directly against Case 3 at \$0 cloud spend.

## Companion Presentations and Reference Code

Everything in this five-part series is open and ready to run in Google Antigravity, Claude Code, Codex CLI, or any harness supporting `agent-plugins.org`:

- **Public GitHub Repo (All 5 Posts, Diagrams, 2 Slide Decks & Tested Reference Apps):** [github.com/rominirani/google-cloud-developer-plugin-workshop](https://github.com/rominirani/google-cloud-developer-plugin-workshop)
- **Deck 1 (Starter Guide & Internals, Parts 1 & 2):** [slides.pdf](../presentations/00-starter-presentation/slides.pdf)
- **Deck 2 (3 Real Apps, 1 Prompt Each, Part 4):** [slides.pdf](../presentations/01-workshop-scenarios-deck/slides.pdf)
- **Reference Apps & Automated Local Tests:** [`scenarios/01-event-photo-wall`](../scenarios/01-event-photo-wall/README.md), [`scenarios/02-tea-shop-order-queue`](../scenarios/02-tea-shop-order-queue/README.md), and [`scenarios/03-feedback-classifier`](../scenarios/03-feedback-classifier/README.md)
