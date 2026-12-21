# Everyday Google Cloud With the Plugin: Storage, BigQuery, Cloud Run, Logging, and IAM (Part 3 of 5)

*Five quick, bite-sized Day-1 tasks after installing `google-cloud-developer` (`v1.1.26`), following one simple rhythm: Prompt, What to Expect, and What to Check.*

In [Part 1](./part-01-getting-started.md), we installed the open **Google Cloud Developer Plugin**. In [Part 2](./part-02-under-the-hood.md), we looked under the hood at its `gcloud` safety loop, keyless authentication rules, and on-demand catalog discovery.

Before jumping into full multi-service apps in [Part 4](./part-04-three-real-apps-one-prompt-each.md), most developers want a quick feel for everyday interactions: *"How do I create a locked-down bucket, test a BigQuery query safely, put a simple static web page on Cloud Run, read recent logs without drowning in JSON, and clean everything up?"*

This post gives you **five 2-minute tasks** verified live in a real Google Cloud project (`YOUR_PROJECT_ID`, region `us-central1`). Every task uses the exact same three-step rhythm: **Prompt -> What to Expect -> What to Check**.

![Everyday Google Cloud Tasks With the Plugin](./diagrams/04-everyday-gcp-5-tasks.png)

*(Assumes `google-cloud-developer` and `gcloud` are already installed from Part 1. All you need is a sandbox `YOUR_PROJECT_ID` and an empty folder.)*

---

## Task 1: Cloud Storage (Create a Private Bucket and Upload a File)

### The Prompt

```text
In project YOUR_PROJECT_ID (region us-central1), create a private Cloud Storage bucket named plugin-demo-gcs-YOUR_PROJECT_ID with Uniform Bucket-Level Access and Public Access Prevention enabled. Upload a small welcome.txt file to notes/welcome.txt and verify the bucket is not public.
```

### What to Expect

- **Skills triggered:** `google-cloud-storage-basics` and `google-cloud-storage-bucket-architect` (fetched on demand), plus bundled `gcloud`.
- **Safe defaults applied automatically:** Uses `gcloud storage buckets create` with `--uniform-bucket-level-access`, `--public-access-prevention`, `--project=YOUR_PROJECT_ID`, and `--quiet`.
- **Live output from our run:**

```text
Creating gs://plugin-demo-gcs-YOUR_PROJECT_ID/...
Copying file:///tmp/welcome.txt to gs://plugin-demo-gcs-YOUR_PROJECT_ID/notes/welcome.txt
gs://plugin-demo-gcs-YOUR_PROJECT_ID/notes/welcome.txt
{
  "public_access_prevention": "enforced",
  "uniform_bucket_level_access": true
}
```

### What to Check

- Open **Google Cloud Console -> Cloud Storage -> Buckets -> `plugin-demo-gcs-YOUR_PROJECT_ID`**.
- Under **Objects**, confirm `notes/welcome.txt` is listed.
- Under **Permissions**, confirm **Public access** shows `Not public` and **Access control** shows `Uniform`.

---

## Task 2: BigQuery (Create a Table, Insert Sample Rows, and Run a `--dry_run` Query)

### The Prompt

```text
In project YOUR_PROJECT_ID, create a BigQuery dataset named plugin_demo (location US) and a table named page_visits with columns visit_date, visitor_id, page, and duration_sec. Insert 6 realistic sample rows across /home, /docs, and /pricing, then query average duration by page using --dry_run first so I can see scanned bytes before running it.
```

### What to Expect

- **Skills triggered:** `bigquery-basics` and `bigquery-optimization` (fetched on demand).
- **Cost-safe query habit:** Instead of firing a blind query, the agent validates SQL with `bq query --dry_run` first, prints the exact byte estimate, and only then runs the query.
- **Live output from our run:**

```text
Dataset 'YOUR_PROJECT_ID:plugin_demo' successfully created.
Created YOUR_PROJECT_ID.plugin_demo.page_visits
Number of affected rows: 6

BQ DRY RUN:
Query successfully validated. Assuming the tables are not modified, running this query will process 96 bytes of data.

BQ LIVE QUERY:
+----------+--------+---------+
|   page   | visits | avg_sec |
+----------+--------+---------+
| /docs    |      2 |   195.0 |
| /pricing |      2 |   110.0 |
| /home    |      2 |    52.5 |
+----------+--------+---------+
```

### What to Check

- Open **BigQuery Studio -> `YOUR_PROJECT_ID` -> `plugin_demo` -> `page_visits`**.
- Click **Schema** to confirm clean types (`DATE`, `STRING`, `INT64`) and **Preview** to inspect the 6 generated rows at zero query cost.

---

## Task 3: Cloud Run (Deploy a Static HTML Site in One Shot)

### The Prompt

```text
In this empty folder, create a clean single-page HTML/CSS Community Cloud Meetup Schedule website served by Nginx on port 8080 (with a /health endpoint returning JSON status ok). Deploy it to Cloud Run as static-event-page in project YOUR_PROJECT_ID (region us-central1), allow public access, cap max instances at 2, and verify both / and /health.
```

### What to Expect

- **Skills triggered:** `cloud-run-basics` (fetched on demand) plus bundled `gcloud`.
- **Clean container packaging:** Generates `index.html`, `nginx.conf` listening on port `8080`, and a lightweight `nginx:1.27-alpine` `Dockerfile`, then deploys from source with `--max-instances=2` and `--quiet`.
- **Why `/health` instead of `/healthz`?** Google Cloud Run's frontend reserves `/healthz` on `*.run.app` URLs, so using `/health` ensures your check returns `200 OK`.
- **Live output from our run:**

```text
Service [static-event-page] revision [static-event-page-00001-8np] has been deployed and is serving 100 percent of traffic.
GET / -> <title>Community Cloud Meetup Schedule</title>
GET /health -> {"status":"ok"}
```

### What to Check

- Open the live `https://static-event-page-...run.app` URL in your browser to see your formatted schedule page.
- In **Google Cloud Console -> Cloud Run -> `static-event-page` -> Revisions**, verify **Maximum number of instances** is `2` and **Minimum number of instances** is `0` (scales to zero when idle).

---

## Task 4: Cloud Logging (Inspect Recent Request Logs Without Raw JSON Bloat)

### The Prompt

```text
Show me the last 5 log entries for my Cloud Run service static-event-page in project YOUR_PROJECT_ID from the last 15 minutes as a compact table with timestamp, request method, HTTP status, and URL. Do not dump raw JSON.
```

### What to Expect

- **Skills triggered:** `cloud-logging-query-generation` (fetched on demand) paired with the bundled `gcloud` skill's data-reduction discipline (`--limit=5` and `--format="table(...)"`).
- **Live output from our run:**

```text
TIMESTAMP                    REQUEST_METHOD  STATUS  REQUEST_URL
2026-12-21T10:54:15.289183Z
2026-12-21T10:54:15.285682Z  GET             200     https://static-event-page-...run.app/health
2026-12-21T10:54:14.915964Z
2026-12-21T10:54:14.885321Z  GET             200     https://static-event-page-...run.app/
2026-12-21T10:54:11.073382Z
```

### What to Check

- Open **Cloud Logging -> Logs Explorer**, filter by `resource.labels.service_name="static-event-page"`, and confirm the same `GET 200` requests match your compact CLI table.

---

## Task 5: IAM Keyless Check and Safe Denylist Cleanup

### The Prompt

```text
First, verify my active gcloud account and explain how a local Python script should authenticate to Cloud Storage without downloading a JSON service account key. Second, clean up the static-event-page Cloud Run service, gs://plugin-demo-gcs-YOUR_PROJECT_ID bucket, and plugin_demo BigQuery dataset in project YOUR_PROJECT_ID.
```

### What to Expect

- **Skills triggered:** Bundled `google-cloud-recipe-auth` and `gcloud`.
- **Zero-key guidance:** Explains using `gcloud auth application-default login` (ADC) locally and attached Service Accounts on Cloud Run, never exporting static `.json` key files.
- **Denylist safety stop:** Before running any `delete` or `rm` command, the agent pauses, prints the exact cleanup commands (`gcloud run services delete`, `gcloud storage rm --recursive`, `bq rm -r -f`), and waits for your explicit `"Yes"`.
- **Live cleanup output from our run:**

```text
Deleted service [static-event-page].
Removing gs://plugin-demo-gcs-YOUR_PROJECT_ID/notes/welcome.txt...
Removing gs://plugin-demo-gcs-YOUR_PROJECT_ID/...
Dataset 'YOUR_PROJECT_ID:plugin_demo' deleted.
```

### What to Check

- Refresh **Cloud Run**, **Cloud Storage**, and **BigQuery Studio** in Google Cloud Console to confirm all three demo resources are cleanly gone and nothing billable remains running.

---

## What to Read Next

Now that you have quick Day-1 muscle memory across Cloud Storage, BigQuery, Cloud Run, Cloud Logging, and IAM, let us see how far a single plain-English upfront prompt can take you on full multi-service apps. Continue to **[Part 4: Three Real Google Cloud Apps, One Prompt Each](./part-04-three-real-apps-one-prompt-each.md)**.
