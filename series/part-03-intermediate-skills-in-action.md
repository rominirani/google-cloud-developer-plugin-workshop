# Intermediate Skills in Action: Auth, BigQuery, and Cloud Run (Part 3 of 5)

*Simple, prompt-driven Google Cloud workflows using the Google Cloud Developer Plugin (`v1.1.26`), with zero manual `npx skills add` installs.*

In [Part 1](./part-01-getting-started.md), we installed the open **Google Cloud Developer Plugin** (`google-cloud-developer` `v1.1.26`). In [Part 2](./part-02-under-the-hood.md), we looked under the hood at the `gcloud` safety engine and saw how `finding-google-skills` pulls specialized skills from the 241-skill catalog (`github.com/google/skills`) only when needed.

Now let us actually use it.

If you followed Part 2 of my earlier [Google Cloud Skills Tutorial](https://medium.com/google-cloud/google-cloud-skills-tutorial-part-2-intermediate-skills-in-action-dd599a32fb6c), you remember how simple and refreshing the prompt-driven workflow felt: you talk to your AI coding agent in plain English, and it handles BigQuery datasets, SQL queries, Flask code, Dockerfiles, and Cloud Run deployments cleanly.

The big upgrade with `google-cloud-developer` (`v1.1.26`) is what you **do not** have to do anymore:

- You do **not** have to run `npx skills add google/skills --skill bigquery-basics` or `--skill cloud-run-basics` ahead of time. The plugin fetches them on demand into an auto-cleaned temporary folder.
- Every `gcloud` command is automatically checked against live `gcloud help`, trimmed cleanly, and gated by the Prohibited Operations Denylist before any destructive action.

![Prompt-Driven Flow: Auth Check, BigQuery, Cloud Run, and Safe Cleanup](./diagrams/04-intermediate-skills-flow.png)

---

## Prerequisites (2 Minutes)

Make sure you have completed the setup from [Part 1](./part-01-getting-started.md):

1. `google-cloud-developer` (`v1.1.26`) installed in Google Antigravity, Claude Code, or Codex CLI.
2. `gcloud` CLI installed and signed in from your local terminal:
   ```bash
   gcloud auth login
   gcloud auth application-default login
   gcloud config set project YOUR_PROJECT_ID
   ```
3. Billing enabled on your sandbox project (`YOUR_PROJECT_ID`).

Start from an empty working folder. You do not need to clone any starter template.

---

## Step 1: Prompt-Driven Authentication Checks

Before creating any cloud resources, start by verifying your authentication setup using the bundled `google-cloud-recipe-auth` (`v1.0.5`) skill.

### Prompt 1: Check Active Authentication

```text
Check if my Google Cloud authentication is set up correctly for project YOUR_PROJECT_ID.
```

**What happens behind the scenes:** Because `google-cloud-recipe-auth` and `gcloud` are already bundled in the plugin, your agent immediately runs safe read-only checks (`gcloud auth list --filter="status:ACTIVE" --quiet`, active project check, and ADC verification) without changing anything in your project.

### Prompt 2: Ask About Keyless Service-to-Service Auth (Cloud Run -> BigQuery)

Before building anything that talks to BigQuery, ask the security question most developers get wrong on Day 1:

```text
If I deploy a Cloud Run service that queries BigQuery in project YOUR_PROJECT_ID, how should it authenticate without downloading a static JSON key file, and which exact least-privilege IAM roles should I grant?
```

**What you get back (grounded in official IAM docs via Developer Knowledge MCP):**

- **Zero static JSON keys:** Create a dedicated user-managed Service Account (for example, `cloud-run-bq-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com`) and attach it to Cloud Run with `--service-account=...`. Never download a `.json` key file and never set `GOOGLE_APPLICATION_CREDENTIALS` on Cloud Run.
- **Clean IAM role separation (`documents/docs.cloud.google.com/iam/docs/roles-permissions/bigquery`):**
  - Grant **`roles/bigquery.jobUser`** at the project level so the service account can *run* SQL query jobs (compute permission only).
  - Grant **`roles/bigquery.dataViewer`** (read-only) or **`roles/bigquery.dataEditor`** (read/write) scoped strictly to the specific dataset so it can only access that data.

---

## Step 2: BigQuery Skills in Action (`bigquery-basics`)

Now let us run three simple natural-language prompts to work with BigQuery. You do not need to memorize `bq` flags or write DDL by hand. The plugin's `finding-google-skills` router automatically fetches `bigquery-basics` (`v1.0.4`) on the first prompt.

### Prompt 3: Create a BigQuery Dataset

```text
Create a BigQuery dataset named skills_tutorial in my active Google Cloud project YOUR_PROJECT_ID.
```

**What happens:** The agent fetches `bigquery-basics` (`v1.0.4`), verifies your project scope, and creates the `skills_tutorial` dataset cleanly.

### Prompt 4: Create a Table and Insert Sample Data

```text
Create a table named web_analytics inside the skills_tutorial dataset with columns for timestamp, visitor_id, page, and duration. Then generate and insert 10 realistic sample rows of data into it.
```

**What happens:** The agent defines clean typed columns (`TIMESTAMP`, `STRING`, `STRING`, `INT64` / `FLOAT64`), creates `YOUR_PROJECT_ID.skills_tutorial.web_analytics`, and inserts 10 realistic web visit rows across pages like `/home`, `/docs`, and `/pricing`.

### Prompt 5: Run an Analytical Query Safely

```text
Query the web_analytics table to find the average session duration grouped by page. Check scanned bytes with --dry_run first before running the query.
```

**What happens in our live Antigravity verification:** Before paying to scan any data, `bq query --use_legacy_sql=false --dry_run` validates the SQL syntax cleanly:

```text
Query successfully validated. Assuming the tables are not modified, running this query will process 0 bytes of data.
```

Then the live query runs and prints a clean summary of visit counts and average session duration grouped by `page`, ordered from longest to shortest visit.

**Verify in Google Cloud Console:** Open **BigQuery -> Studio -> `YOUR_PROJECT_ID` -> `skills_tutorial` -> `web_analytics`** and click **Preview** to see your 10 generated rows.

---

## Step 3: Cloud Run Deployment in Action (`cloud-run-basics`)

Next, let us move from data to serverless applications using two simple prompts. The plugin fetches `cloud-run-basics` (`v1.2.1`) on demand.

*(Quick note from `cloud-run-basics` `v1.2.1`: Cloud Run now supports **Services** for HTTP APIs, **Jobs** for batch scripts, **Worker Pools** for pull-based queue consumers, and **Instances** for standalone containers. Below we build a standard HTTP Service.)*

### Prompt 6: Generate a Simple Flask Web API

```text
Create a simple Flask web API with three endpoints:
- GET / (returns basic service info as JSON)
- GET /health (returns status OK)
- POST /analyze (accepts JSON with a "text" field and returns word_count and character_count)
```

**What happens:** Your agent writes a compact, clean Flask app (`app.py`) and `requirements.txt` (including `gunicorn` for production serving) without bloated boilerplate.

### Prompt 7: Containerize and Deploy to Cloud Run

```text
Write an optimized Dockerfile for this Flask application and deploy it as a serverless service named text-analyzer-api to Cloud Run in us-central1 in project YOUR_PROJECT_ID, allowing unauthenticated public access.
```

**What happens behind the scenes:**

1. `cloud-run-basics` (`v1.2.1`) guides the agent to write a slim, non-root Python `Dockerfile` listening on `$PORT` (`8080`).
2. The bundled `gcloud` skill runs `gcloud help run deploy` first so every flag (`--region`, `--project`, `--allow-unauthenticated`, `--quiet`) is verified against your installed SDK.
3. Once deployed, the agent prints your live `https://text-analyzer-api-....run.app` service URL.

### Test Your Live Endpoints

Test the deployed service with `curl` (or ask your agent to test it for you):

```bash
SERVICE_URL="https://YOUR_TEXT_ANALYZER_URL"

curl -s "$SERVICE_URL/health"
curl -s -X POST "$SERVICE_URL/analyze" \
  -H "Content-Type: application/json" \
  -d '{"text": "Google Cloud Developer Plugin makes AI coding agents safer on GCP."}'
```

Expected response from `POST /analyze`:

```json
{
  "text": "Google Cloud Developer Plugin makes AI coding agents safer on GCP.",
  "word_count": 11,
  "character_count": 66
}
```

**Verify in Google Cloud Console:** Open **Cloud Run -> Services -> `text-analyzer-api`** to inspect your active revision, URL, and request logs.

---

## Step 4: Clean Up Safely (Watch the Denylist Gate Work)

When you are done experimenting, test the plugin's safety guardrail directly:

### Prompt 8: Safe Cleanup

```text
Clean up by deleting the text-analyzer-api Cloud Run service in us-central1 and the skills_tutorial BigQuery dataset in project YOUR_PROJECT_ID.
```

**What to watch for:** Because `gcloud * delete` and destructive cleanup sit on the bundled `gcloud` **Prohibited Operations Denylist**, the agent will **stop, display the exact delete commands, and wait for your explicit confirmation** before removing anything.

---

## Want More Hands-On Practice Later?

If you want to push further after finishing these simple examples, the companion GitHub repository also includes three optional bonus workshop apps under [`scenarios/`](../scenarios/) (Event Photo Wall, Tea-Shop Order Queue, and Feedback Classifier).

---

## What to Read Next

So far we have used the plugin to inspect auth, create BigQuery tables, and deploy a Cloud Run API. In **[Part 4: Advanced Ops: Well-Architected Security, Reliability, and Cost Optimization](./part-04-advanced-ops-waf.md)**, we shift from building to reviewing: using three simple prompts to turn your AI agent into an enterprise Google Cloud consultant.
