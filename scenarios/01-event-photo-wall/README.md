# Scenario 1: Community Event Photo and Receipt Wall

**Level:** Beginner | **Estimated Time:** 20 minutes | **Services:** Cloud Run, Cloud Storage, IAM (Dedicated Service Account)

Suppose you are helping run a weekend local developer meetup or community hackathon. Volunteers need a simple web page where they can upload event photos and expense receipts with short captions, and view the latest uploads from any phone or laptop.

In this hands-on scenario, you will build and deploy that entire web app by prompting an AI coding agent equipped with the **Google Cloud Developer Plugin** (`google-cloud-developer`). Rather than copying commands from scattered wiki pages or creating risky JSON key files, you will guide the agent through five plain-English prompts and verify every piece yourself in the Google Cloud Console.

> **Works in any Agent Harness:** The prompts in this guide work in any coding harness that follows the open `agent-plugins.org` specification, including Google Antigravity (used as our example here), Claude Code, and Codex CLI.

![Scenario 1 Architecture: Community Event Photo and Receipt Wall](./diagram.svg)

---

## What You Will Learn

By the end of this 20-minute scenario, you will see how the Google Cloud Developer Plugin helps you:

1. **Bootstrap a safe workspace:** Check your active `gcloud` authentication and enable only the APIs you need (`google-cloud-recipe-onboarding`).
2. **Design a secure Cloud Storage bucket:** Turn on Uniform Bucket-Level Access and block accidental public exposure (`google-cloud-storage-bucket-architect` and `google-cloud-storage-basics`).
3. **Avoid JSON private keys completely:** Create a dedicated, least-privilege IAM Service Account and attach it to Cloud Run (`google-cloud-recipe-auth`).
4. **Ship a working web app:** Generate a FastAPI upload app with safe file checks, deploy it to Cloud Run, and test it live (`cloud-run-basics` and `gcloud`).
5. **Clean up safely:** See the plugin's Prohibited Operations Denylist pause and ask for your explicit approval before deleting any cloud resource.

---

## Plain-English Glossary (Zero Assumptions)

If any of these Google Cloud terms feel new, here is the everyday translation before we start:

- **Cloud Run:** A managed service that runs your web app container on demand. When nobody is visiting your photo wall, it scales down to zero so you are not paying for an idle server.
- **Cloud Storage:** A durable cloud folder ("bucket") for binary files like photos, PDFs, and receipts. Storing files here instead of inside the container ensures uploads survive container restarts.
- **IAM Service Account:** A robot identity for your app. Instead of giving your app a human password or a downloadable JSON key file, you attach a Service Account directly to Cloud Run and grant it only the exact permission it needs on one bucket.
- **Uniform Bucket-Level Access (UBLA):** A bucket setting that forces all access permissions to go through standard IAM policies instead of old per-file Access Control Lists (ACLs), preventing accidental public leaks.

---

## Prerequisites

Before running Prompt 1, make sure you have:

1. A Google Cloud project with billing enabled (we will refer to it as `YOUR_PROJECT_ID` everywhere).
2. The `gcloud` CLI installed and signed in (`gcloud auth login`).
3. The **Google Cloud Developer Plugin** (`google-cloud-developer`) installed in your Agent Harness (for example, in Google Antigravity via the Plugin Manager, or via your harness's plugin install command).
4. An empty working folder on your laptop (for example, `mkdir event-photo-wall && cd event-photo-wall`).

> **Stuck during the workshop?** A complete, tested reference copy of this exact app lives right beside this guide in [`main.py`](./main.py), [`Dockerfile`](./Dockerfile), [`requirements.txt`](./requirements.txt), and [`test_scenario01.py`](./test_scenario01.py).

---

## Quick Start: The 1 Upfront Prompt

Already have `google-cloud-developer` and `gcloud` installed? Start in an empty folder (`mkdir event-photo-wall && cd event-photo-wall`) and paste this single plain-English prompt:

```text
Build and deploy a simple Community Event Photo and Receipt Wall web app where meetup volunteers can open a page, upload PNG, JPEG, WebP, or plain-text receipts (max 5 MiB) with a short caption, and view recent uploads stored durably in private cloud storage.

Block unsupported file types, sanitize filenames, and escape HTML captions to prevent XSS. Include local tests and run them before deploying.

Use Google Cloud project YOUR_PROJECT_ID in region us-central1, keep everything 100% serverless (scale to zero, max 3 instances), and never create static JSON keys or API keys.
```

Approve the plugin's safety confirmations when prompted, verify the live upload in Google Cloud Console, then clean up with: *"Clean up all Google Cloud resources we created for the Event Photo Wall in project YOUR_PROJECT_ID."*

Prefer a granular step-by-step breakdown? Keep reading below.

---

## Step-by-Step Prompt Runbook

For every step below, follow the **Predict -> Prompt -> Inspect** loop. Take 15 seconds to predict what the plugin should do *before* you hit Enter.

---

### Prompt 1: Check Your Environment and Enable Required APIs

**Copy and paste this prompt into your Agent Harness:**

```text
I am starting a new Google Cloud project in this empty folder using project YOUR_PROJECT_ID in region us-central1.
Before we write any code, check my active gcloud authentication and current project configuration without modifying anything yet.
Then list the exact Google Cloud APIs we need to enable for a Cloud Run web app that uploads files to Cloud Storage, and run the safe enable command after showing it to me.
```

#### Predict Before You Run
- Should the agent immediately start deleting or creating resources? **No.**
- Which plugin skills should activate? The bundled **`google-cloud-recipe-onboarding`** and **`gcloud`** skills.
- Should the agent inspect flags with `gcloud help` or use `--quiet` and explicit `--project` flags? **Yes.**

#### What Happens Behind the Scenes
The `google-cloud-recipe-onboarding` skill checks whether your local `gcloud` CLI is signed in and points to `YOUR_PROJECT_ID`. The `gcloud` safety skill validates commands before running them and scopes every call with `--project=YOUR_PROJECT_ID` and `--quiet` so nothing hangs on interactive prompts.

#### Expected Commands Generated
```bash
# 1. Read-only check of identity and project
gcloud auth list --filter=status:ACTIVE --format="value(account)" --quiet
gcloud config get-value project --quiet

# 2. Enable only the APIs needed for Cloud Run + Cloud Storage + Source Deploy
gcloud services enable \
  run.googleapis.com \
  storage.googleapis.com \
  cloudbuild.googleapis.com \
  artifactregistry.googleapis.com \
  iam.googleapis.com \
  --project=YOUR_PROJECT_ID \
  --quiet
```

---

### Prompt 2: Create a Secure Bucket and a Dedicated Service Account (Zero JSON Keys)

**Copy and paste this prompt into your Agent Harness:**

```text
We are building a Community Event Photo and Receipt Wall in project YOUR_PROJECT_ID (region us-central1).
First, create a globally unique Cloud Storage bucket (for example, event-wall-YOUR_PROJECT_ID) with Uniform Bucket-Level Access enabled and Public Access Prevention enforced.
Second, create a dedicated IAM Service Account named event-wall-sa, and grant it ONLY roles/storage.objectUser on that single bucket (not project-wide).
Do NOT generate or download any JSON service account key files. Explain why before running the commands.
```

#### Predict Before You Run
- Will the agent fetch fresh guidance from the live Google Skills catalog (`github.com/google/skills`)? **Yes.** It should fetch `google-cloud-storage-bucket-architect` or `google-cloud-storage-basics` alongside the bundled `google-cloud-recipe-auth` skill.
- Why `roles/storage.objectUser` on the bucket instead of `roles/editor` on the project? If the app ever has a bug, the blast radius is limited strictly to objects inside that single bucket.
- Should any `.json` key file appear in your folder? **Never.**

#### What Happens Behind the Scenes
- **`google-cloud-storage-bucket-architect` (fetched on demand)** recommends `--uniform-bucket-level-access` and `--public-access-prevention` so uploaded receipts can never accidentally become public web links.
- **`google-cloud-recipe-auth` (bundled)** enforces keyless authentication via an attached Cloud Run Service Account instead of static JSON keys that developers accidentally commit to Git.

#### Expected Commands Generated
```bash
# 1. Create a locked-down bucket in us-central1
gcloud storage buckets create gs://event-wall-YOUR_PROJECT_ID \
  --project=YOUR_PROJECT_ID \
  --location=us-central1 \
  --uniform-bucket-level-access \
  --public-access-prevention \
  --quiet

# 2. Create the dedicated app Service Account
gcloud iam service-accounts create event-wall-sa \
  --project=YOUR_PROJECT_ID \
  --display-name="Community Event Photo Wall Service Account" \
  --quiet

# 3. Bind least-privilege object access to ONLY this bucket
gcloud storage buckets add-iam-policy-binding gs://event-wall-YOUR_PROJECT_ID \
  --member="serviceAccount:event-wall-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/storage.objectUser" \
  --project=YOUR_PROJECT_ID \
  --quiet
```

---

### Prompt 3: Generate the FastAPI Upload App with Safe Defaults

**Copy and paste this prompt into your Agent Harness:**

```text
Now write a clean Python FastAPI web app in this folder for our Community Event Photo and Receipt Wall:
1. GET / renders a simple HTML page with an upload form (caption + file input) and lists recent uploads from Cloud Storage.
2. POST /upload and POST /api/upload validate file size (max 5 MiB), allow only PNG, JPEG, WebP, or plain text files, sanitize filenames to stop path traversal, and upload into the bucket set in GCS_BUCKET_NAME using google-cloud-storage with keyless Application Default Credentials.
3. Escape all captions and filenames in HTML to prevent XSS, and include a local fallback folder if GCS_BUCKET_NAME is unset so I can run an automated local test first.
4. Create requirements.txt, a non-root Dockerfile listening on $PORT, and an automated test script that verifies upload, MIME rejection, filename sanitization, and HTML escaping. Run the local test now.
```

#### Predict Before You Run
- What files should appear in your workspace? `main.py`, `requirements.txt`, `Dockerfile`, and a test file (such as `test_scenario01.py`).
- Does `main.py` ever reference a `.json` credential file path? **No.** It calls `storage.Client()` directly, which automatically picks up the Cloud Run Service Account token from the Google Cloud metadata server.
- What happens when the test uploads an executable `.sh` file or a caption containing `<script>alert(1)</script>`? The MIME guard returns HTTP `400`, and `html.escape()` renders the caption safely as plain text.

#### Key Code Highlights (How It Works)
In our verified reference file [`main.py`](./main.py), notice three small habits that make the app both simple and production-safe:

```python
# 1. Keyless Cloud Storage client (no JSON keys anywhere!)
def _get_gcs_bucket():
    bucket_name = os.environ.get("GCS_BUCKET_NAME", "").strip()
    if not bucket_name or bucket_name == "YOUR_BUCKET_NAME":
        return None
    from google.cloud import storage
    client = storage.Client()
    return client.bucket(bucket_name)

# 2. Strict MIME type, size limit, and safe filename check
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp", "text/plain"}
MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MiB

# 3. Safe HTML rendering to prevent Cross-Site Scripting (XSS)
cap = html.escape(str(it.get("caption", "")))
name = html.escape(str(it.get("object_name", "")))
```

And in [`Dockerfile`](./Dockerfile), the container drops root privileges before starting Uvicorn:

```dockerfile
RUN useradd --create-home appuser
USER appuser
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8080}"]
```

#### Local Verification Output
When you run the automated test suite (`python test_scenario01.py`), you should see:

```text
SCENARIO 1 TESTS PASSED: Upload, filename sanitization, MIME guard, and XSS escaping verified.
```

---

### Prompt 4: Deploy to Cloud Run Using the Dedicated Service Account

**Copy and paste this prompt into your Agent Harness:**

```text
Deploy this FastAPI app to Cloud Run as service event-photo-wall in project YOUR_PROJECT_ID and region us-central1.
Attach our dedicated service account event-wall-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com, set GCS_BUCKET_NAME=event-wall-YOUR_PROJECT_ID, allow public web access so event attendees can open the page, cap max instances at 3 to protect workshop costs, and test the live /healthz endpoint once deployed.
```

#### Predict Before You Run
- Which catalog skill should the plugin fetch? **`cloud-run-basics`** (paired with the bundled **`gcloud`** skill).
- Why did we ask for `--max-instances=3`? It prevents a runaway script or accidental loop from scaling up dozens of containers during a workshop.
- Notice we explicitly pass `--service-account=event-wall-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com`. Without this flag, Cloud Run falls back to the overly broad default Compute Engine service account.

#### Expected Commands Generated
```bash
# Deploy directly from source (Cloud Build builds our Dockerfile automatically)
gcloud run deploy event-photo-wall \
  --source . \
  --project=YOUR_PROJECT_ID \
  --region=us-central1 \
  --service-account="event-wall-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --set-env-vars="GCS_BUCKET_NAME=event-wall-YOUR_PROJECT_ID" \
  --allow-unauthenticated \
  --max-instances=3 \
  --quiet

# Fetch the live URL and verify /healthz
SERVICE_URL=$(gcloud run services describe event-photo-wall \
  --project=YOUR_PROJECT_ID \
  --region=us-central1 \
  --format="value(status.url)" \
  --quiet)

curl -sS "${SERVICE_URL}/healthz"
```

Expected `/healthz` JSON response:
```json
{"status":"ok","storage_mode":"cloud_storage"}
```

Open `SERVICE_URL` in your browser, upload a small PNG photo or `.txt` receipt with a caption like `"Keynote Coffee Receipt"`, and click **Upload to Cloud Storage**. Your upload should immediately appear under **Recent Uploads**.

---

### Prompt 5: Safe Cleanup (Watch the Prohibited Operations Denylist!)

**Copy and paste this prompt into your Agent Harness when you are finished inspecting the Console:**

```text
I am done testing Scenario 1. Help me clean up the event-photo-wall Cloud Run service, the gs://event-wall-YOUR_PROJECT_ID bucket (and its test uploads), and the event-wall-sa service account in project YOUR_PROJECT_ID so I have zero ongoing charges.
```

#### Predict Before You Run
- Should the agent silently wipe your bucket and Cloud Run service on the spot? **NO!**
- The bundled **`gcloud`** skill includes a **Prohibited Operations Denylist** that treats resource deletions (`gcloud run services delete`, `gcloud storage rm -r`, `gcloud iam service-accounts delete`) as destructive actions. The agent should stop, list the exact deletion commands and affected resources, and ask for your explicit "Yes, delete these" confirmation before running them.

#### Expected Cleanup Commands (Only After Your Explicit Approval)
```bash
gcloud run services delete event-photo-wall \
  --project=YOUR_PROJECT_ID \
  --region=us-central1 \
  --quiet

gcloud storage rm --recursive gs://event-wall-YOUR_PROJECT_ID \
  --project=YOUR_PROJECT_ID

gcloud iam service-accounts delete event-wall-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com \
  --project=YOUR_PROJECT_ID \
  --quiet
```

---

## Google Cloud Console Verification Checklist

Before running Prompt 5 (cleanup), open [console.cloud.google.com](https://console.cloud.google.com) for `YOUR_PROJECT_ID` and verify every row below. Checking the Console is how you confirm what the AI actually built.

| Console Page | Where to Click | What You Should See |
| :--- | :--- | :--- |
| **Cloud Run** | Cloud Run -> `event-photo-wall` -> **Security** tab | Service account is `event-wall-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com` (NOT the default compute service account). |
| **Cloud Run** | Cloud Run -> `event-photo-wall` -> **Revisions** -> **Variables & Secrets** | Environment variable `GCS_BUCKET_NAME` equals `event-wall-YOUR_PROJECT_ID`. |
| **Cloud Storage** | Cloud Storage -> Buckets -> `event-wall-YOUR_PROJECT_ID` -> **Objects** | An `uploads/` folder containing your uploaded file with a unique 8-character prefix. Click the file to verify your custom `caption` metadata. |
| **Cloud Storage** | Cloud Storage -> Buckets -> `event-wall-YOUR_PROJECT_ID` -> **Permissions** | **Public access** shows *"Not public"*, **Access control** shows *"Uniform"*, and `event-wall-sa` has `Storage Object User`. |
| **IAM & Admin** | IAM & Admin -> **Service Accounts** -> `event-wall-sa` -> **Keys** tab | **0 keys listed.** This confirms true keyless authentication. |

---

## Troubleshooting Guide

| Symptom | Likely Cause | Fix |
| :--- | :--- | :--- |
| `409 Bucket name already exists` | Cloud Storage bucket names are globally unique across all of Google Cloud. | Append a short suffix or date (for example, `event-wall-YOUR_PROJECT_ID-01`) and update `GCS_BUCKET_NAME`. |
| `403 Forbidden` when uploading on Cloud Run | The Service Account IAM binding is missing or attached to the wrong bucket name. | Re-check `gcloud storage buckets get-iam-policy gs://event-wall-YOUR_PROJECT_ID` and verify `event-wall-sa` has `roles/storage.objectUser`. |
| `gcloud run deploy --source .` fails on build | `cloudbuild.googleapis.com` or `artifactregistry.googleapis.com` API is not enabled yet. | Run Prompt 1's `gcloud services enable` command and wait 30 seconds before redeploying. |
| `Unsupported file type` on valid file | Browser sent an unexpected MIME type or a non-image file like `.pdf`. | Test with a `.png`, `.jpg`, `.webp`, or `.txt` file, or extend `ALLOWED_MIME_TYPES` intentionally. |
| Local test fails with `No module named multipart` | FastAPI form/file uploads require `python-multipart`. | Run `pip install -r requirements.txt` inside your local Python virtual environment. |

---

## What to Try Next

Ready to connect two Cloud Run services cleanly using asynchronous messaging? Continue to **[Scenario 2: Tea-Shop Order Intake and Kitchen Queue](../02-tea-shop-order-queue/README.md)**!
