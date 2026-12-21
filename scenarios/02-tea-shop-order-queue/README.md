# Scenario 2: Tea-Shop Order Intake and Kitchen Queue

**Level:** Intermediate | **Estimated Time:** 25 minutes | **Services:** 2x Cloud Run (`order-web` public + `kitchen-worker` private), Pub/Sub (Authenticated Push), Firestore, Cloud Monitoring

Imagine a busy tea shop at 4:00 PM. Customers walk up to the counter to order Masala Chai, Matcha Latte, or Iced Lemon Tea. If the cashier refused to take the next customer's order until the kitchen finished boiling the previous cup of tea, the line would stretch out the door.

Instead, real shops decouple the counter from the kitchen: the cashier writes down the order ticket, hands you a receipt in two seconds, and pins the ticket onto a kitchen rail. Baristas pull tickets from the rail and mark each order **READY** when it is brewed.

In this workshop scenario, you will build that exact event-driven pattern on Google Cloud using the **Google Cloud Developer Plugin** (`google-cloud-developer`): a public storefront (`order-web`), a private kitchen processor (`kitchen-worker`) locked behind IAM authentication, a **Pub/Sub** ticket queue between them, **Firestore** to store order status, and a **Cloud Monitoring** 5xx alert so you know immediately if the storefront breaks.

> **Works in any Agent Harness:** Every prompt below works identically in Google Antigravity (our workshop example), Claude Code, Codex CLI, or any open `agent-plugins.org` harness once `google-cloud-developer` is installed.

![Scenario 2 Architecture: Tea-Shop Order Intake and Kitchen Queue](./diagram.svg)

---

## What You Will Learn

By the end of this 25-minute scenario, you will see how the Google Cloud Developer Plugin helps you:

1. **Choose the right cloud architecture before writing code:** Use `retrieving-developer-knowledge` and `google-cloud-solution-event-driven-decoupling` to decide why Pub/Sub + Firestore + private Cloud Run beats synchronous HTTP calls.
2. **Enforce a strict public-vs-private boundary:** Deploy `order-web` publicly while locking `kitchen-worker` with `--no-allow-unauthenticated` so random internet callers get HTTP `403 Forbidden`.
3. **Wire authenticated Pub/Sub push delivery:** Configure a dedicated Pub/Sub push Service Account with `roles/run.invoker` so Pub/Sub attaches a verified OIDC token on every ticket delivery.
4. **Add Day-2 observability from the start:** Generate a golden-signal 5xx error alert policy for `order-web` using `cloud-run-alert-configuration`.
5. **Verify everything end to end in Google Cloud Console** and clean up safely via the `gcloud` Denylist.

---

## Plain-English Glossary (Zero Assumptions)

- **Decoupling (Asynchronous Queue):** Separating "accepting the customer's request" from "doing the background work." If the kitchen worker restarts or slows down during a rush, customer orders still land safely in the queue and get retried automatically.
- **Pub/Sub:** Google Cloud's managed message rail. `order-web` publishes a tiny JSON ticket to a **Topic** (`tea-orders`), and a **Push Subscription** delivers that ticket via HTTPS POST to `kitchen-worker`.
- **OIDC Token (OpenID Connect):** A short-lived cryptographic badge signed by Google. Pub/Sub automatically puts this badge in the `Authorization: Bearer ...` header when calling `kitchen-worker`. Cloud Run checks the badge before your worker code even runs.
- **Firestore:** A fast, serverless document database. Here, each tea order is one document in the `orders` collection whose `status` field starts as `RECEIVED` and flips to `READY` once `kitchen-worker` processes it.

---

## Prerequisites

1. A Google Cloud project (`YOUR_PROJECT_ID`) with billing enabled and `gcloud` authenticated.
2. The **Google Cloud Developer Plugin** (`google-cloud-developer`) installed in your Agent Harness.
3. A fresh working directory (`mkdir tea-shop-queue && cd tea-shop-queue`).

> **Stuck during the workshop?** Compare your files with the tested reference implementation right next to this guide: [`order_web/main.py`](./order_web/main.py), [`kitchen_worker/main.py`](./kitchen_worker/main.py), [`alerts/order_web_5xx_alert.tf`](./alerts/order_web_5xx_alert.tf), and [`test_scenario02.py`](./test_scenario02.py).

---

## Quick Start: The 1 Upfront Prompt

Already have `google-cloud-developer` and `gcloud` installed? Start in an empty folder (`mkdir tea-shop-queue && cd tea-shop-queue`) and paste this single plain-English prompt:

```text
Build and deploy a decoupled Tea-Shop Order Intake system with two parts:
1. A public order web app (Masala Chai, Matcha Latte, Earl Grey, Iced Lemon Tea, quantity 1 to 20) that saves new orders as RECEIVED in a serverless database and hands them off asynchronously so customers do not wait.
2. A private background kitchen worker that rejects anonymous internet calls, processes each queued order via authenticated push delivery, and updates the order status to READY.

After deploying, prove a direct anonymous curl to the private worker fails with HTTP 403, submit a real Masala Chai order to confirm it flips to READY, and generate a 5xx error alert policy (> 5% over 5 minutes) for the storefront.

Use Google Cloud project YOUR_PROJECT_ID in region us-central1, keep everything 100% serverless (scale to zero, max 3 instances), and never create static JSON keys.
```

When finished verifying in Console, clean up with: *"Clean up all Google Cloud resources created for the Tea-Shop Queue in project YOUR_PROJECT_ID (us-central1), leaving my default Firestore database untouched."*

Prefer a granular step-by-step breakdown? Keep reading below.

---

## Step-by-Step Prompt Runbook

Follow **Predict -> Prompt -> Inspect** at each step.

---

### Prompt 1: Ask the Plugin to Design the Decoupled Architecture First

**Copy and paste this prompt into your Agent Harness:**

```text
I want to build a Tea-Shop Order Intake system on Google Cloud (project YOUR_PROJECT_ID, region us-central1) with a public order form and a private kitchen processor.
Before writing code, consult official Google Cloud architecture guidance to recommend how to decouple the web frontend from the kitchen worker using Cloud Run, Pub/Sub, and Firestore.
Specifically explain:
1. Why the kitchen worker should be deployed with --no-allow-unauthenticated.
2. Which dedicated Service Accounts and IAM roles we need so zero JSON keys are created.
3. Which APIs we need to enable.
```

#### Predict Before You Run
- Should the agent jump straight into writing Python? **No.** It should first ground its design using the bundled **`retrieving-developer-knowledge`** skill (Developer Knowledge MCP) and fetch **`google-cloud-solution-event-driven-decoupling`** from the live skills catalog.
- How many IAM identities should the design call out? Three clean roles:
  1. `order-web-sa` (`roles/datastore.user` + `roles/pubsub.publisher`)
  2. `kitchen-worker-sa` (`roles/datastore.user`)
  3. `pubsub-invoker-sa` (`roles/run.invoker` strictly on `kitchen-worker`)

#### What Happens Behind the Scenes
Instead of guessing IAM roles from stale memory, the plugin pulls current Google Cloud documentation on authenticated Pub/Sub push to private Cloud Run services.

---

### Prompt 2: Provision Firestore, Pub/Sub Topic, and Least-Privilege Service Accounts

**Copy and paste this prompt into your Agent Harness:**

```text
Let's provision the backing infrastructure in project YOUR_PROJECT_ID (region us-central1):
1. Enable run.googleapis.com, pubsub.googleapis.com, firestore.googleapis.com, cloudbuild.googleapis.com, artifactregistry.googleapis.com, monitoring.googleapis.com, and iam.googleapis.com.
2. Create the default Firestore database in Native mode in us-central1 (if it does not already exist).
3. Create a Pub/Sub topic named tea-orders.
4. Create three dedicated Service Accounts (order-web-sa, kitchen-worker-sa, pubsub-invoker-sa) and assign only the minimum IAM roles needed for Firestore writes and Pub/Sub publishing (we will bind roles/run.invoker right after deploying kitchen-worker).
Show me the safe gcloud commands before running them.
```

#### Predict Before You Run
- Does `gcloud firestore databases create` fail if the `(default)` database already exists? Yes, so the agent should check `gcloud firestore databases list --project=YOUR_PROJECT_ID --quiet` first!
- Notice we create the Pub/Sub **topic** now, and we create the **push subscription** in Prompt 4 once `kitchen-worker` has its live HTTPS URL.

#### Expected Commands Generated
```bash
# 1. Enable required APIs
gcloud services enable \
  run.googleapis.com pubsub.googleapis.com firestore.googleapis.com \
  cloudbuild.googleapis.com artifactregistry.googleapis.com \
  monitoring.googleapis.com iam.googleapis.com \
  --project=YOUR_PROJECT_ID --quiet

# 2. Check and create Firestore Native database (skip if "(default)" exists)
gcloud firestore databases list --project=YOUR_PROJECT_ID --quiet
gcloud firestore databases create \
  --project=YOUR_PROJECT_ID \
  --location=us-central1 \
  --type=firestore-native \
  --quiet

# 3. Create Pub/Sub topic
gcloud pubsub topics create tea-orders --project=YOUR_PROJECT_ID --quiet

# 4. Create dedicated Service Accounts
for SA in order-web-sa kitchen-worker-sa pubsub-invoker-sa; do
  gcloud iam service-accounts create "$SA" \
    --project=YOUR_PROJECT_ID --quiet
done

# 5. Grant least-privilege Firestore and Pub/Sub Publisher roles
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
  --member="serviceAccount:order-web-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/datastore.user" --quiet

gcloud pubsub topics add-iam-policy-binding tea-orders \
  --project=YOUR_PROJECT_ID \
  --member="serviceAccount:order-web-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/pubsub.publisher" --quiet

gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
  --member="serviceAccount:kitchen-worker-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/datastore.user" --quiet
```

---

### Prompt 3: Generate Both Microservices and Test the Security Boundary Locally

**Copy and paste this prompt into your Agent Harness:**

```text
Create two Python FastAPI services in separate folders:
1. order_web/ (main.py, requirements.txt, Dockerfile):
   - GET / shows a clean Tea-Shop Order Form (Customer Name, Drink dropdown: Masala Chai, Matcha Latte, Earl Grey, Iced Lemon Tea, Quantity 1-20).
   - POST /api/orders validates input strictly with Pydantic, saves the order to Firestore collection "orders" with status "RECEIVED", and publishes {"order_id": ..., "drink": ...} to PUBSUB_TOPIC (default "tea-orders").
   - GET /api/orders lists the 20 latest orders from Firestore.
   - Include a local in-memory dry-run mode when GOOGLE_CLOUD_PROJECT is unset.
2. kitchen_worker/ (main.py, requirements.txt, Dockerfile):
   - POST /pubsub/push requires an Authorization: Bearer header (returning HTTP 403 if missing), decodes the Base64 Pub/Sub message payload, and updates that order document in Firestore to status "READY".
3. Write an automated test script (test_scenario02.py) that tests order creation, rejects invalid drink names with 422, confirms /pubsub/push returns 403 without a Bearer token, and confirms valid Pub/Sub push payloads mark the order READY. Run the tests locally.
```

#### Predict Before You Run
- Why have **two** separate folders (`order_web/` and `kitchen_worker/`) with separate `Dockerfile`s? Because they are deployed as two independent Cloud Run services with different scaling, different URLs, different IAM Service Accounts, and different public/private access controls.
- What does `test_scenario02.py` verify before you spend a single second deploying to the cloud? Input validation (`422` on unknown drinks), the unauthenticated `403` guard on `kitchen-worker`, and Base64 Pub/Sub push envelope decoding.

#### Key Code Highlights (How It Works)
In [`kitchen_worker/main.py`](./kitchen_worker/main.py), notice how simple a Pub/Sub push handler is once Cloud Run handles the outer OIDC token verification:

```python
@app.post("/pubsub/push")
async def handle_pubsub_push(
    envelope: PubSubPushEnvelope,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=403, detail="Missing Pub/Sub OIDC Bearer token.")

    decoded = json.loads(base64.b64decode(envelope.message.data).decode("utf-8"))
    order_id = str(decoded["order_id"])

    # Update the Firestore order ticket from RECEIVED to READY
    db = firestore.Client(project=proj)
    db.collection("orders").document(order_id).set(
        {"status": "READY", "updated_at": now}, merge=True
    )
    return {"status": "order_ready", "order_id": order_id}
```

#### Local Verification Output
Running `python test_scenario02.py` outputs:
```text
SCENARIO 2 TESTS PASSED: Order intake, schema validation, 403 OIDC gate, and Pub/Sub push decode verified.
```

---

### Prompt 4: Deploy Both Services and Wire the Authenticated Pub/Sub Push Subscription

**Copy and paste this prompt into your Agent Harness:**

```text
Deploy both services to Cloud Run in project YOUR_PROJECT_ID and region us-central1:
1. Deploy kitchen_worker/ first as service kitchen-worker with --no-allow-unauthenticated, service account kitchen-worker-sa, env GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID, and max-instances=3.
2. Grant roles/run.invoker on kitchen-worker ONLY to pubsub-invoker-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com.
3. Create a Pub/Sub push subscription named tea-orders-to-kitchen on topic tea-orders pushing to <KITCHEN_WORKER_URL>/pubsub/push with --push-auth-service-account=pubsub-invoker-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com.
4. Deploy order_web/ as public service order-web (--allow-unauthenticated) with service account order-web-sa, env GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID,PUBSUB_TOPIC=tea-orders, and max-instances=3.
```

#### Predict Before You Run
- Why deploy `kitchen-worker` *before* creating the Pub/Sub push subscription? Because Pub/Sub needs the live `https://kitchen-worker-...run.app/pubsub/push` URL as its push endpoint!
- Which flag proves `kitchen-worker` is truly private? `--no-allow-unauthenticated`.

#### Expected Commands Generated
```bash
# 1. Deploy private kitchen-worker
gcloud run deploy kitchen-worker \
  --source ./kitchen_worker \
  --project=YOUR_PROJECT_ID \
  --region=us-central1 \
  --service-account="kitchen-worker-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --set-env-vars="GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID" \
  --no-allow-unauthenticated \
  --max-instances=3 \
  --quiet

KITCHEN_URL=$(gcloud run services describe kitchen-worker \
  --project=YOUR_PROJECT_ID --region=us-central1 \
  --format="value(status.url)" --quiet)

# 2. Allow ONLY pubsub-invoker-sa to invoke kitchen-worker
gcloud run services add-iam-policy-binding kitchen-worker \
  --project=YOUR_PROJECT_ID --region=us-central1 \
  --member="serviceAccount:pubsub-invoker-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/run.invoker" --quiet

# 3. Create authenticated OIDC push subscription
gcloud pubsub subscriptions create tea-orders-to-kitchen \
  --project=YOUR_PROJECT_ID \
  --topic=tea-orders \
  --push-endpoint="${KITCHEN_URL}/pubsub/push" \
  --push-auth-service-account="pubsub-invoker-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --quiet

# 4. Deploy public order-web storefront
gcloud run deploy order-web \
  --source ./order_web \
  --project=YOUR_PROJECT_ID \
  --region=us-central1 \
  --service-account="order-web-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --set-env-vars="GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID,PUBSUB_TOPIC=tea-orders" \
  --allow-unauthenticated \
  --max-instances=3 \
  --quiet
```

---

### Prompt 5: Verify the Security Wall and Generate a 5xx Alert Policy

**Copy and paste this prompt into your Agent Harness:**

```text
Let's run two verification checks and add monitoring:
1. Send an unauthenticated curl request directly to the kitchen-worker URL to prove Cloud Run blocks anonymous callers with HTTP 403.
2. Submit a real Masala Chai order to order-web (/api/orders), wait 3 seconds, and fetch GET /api/orders to prove the order automatically transitioned from RECEIVED to READY through Pub/Sub!
3. Using Google Cloud Run alerting best practices, create a golden-signal 5xx error rate alert policy configuration (alerts/order_web_5xx_alert.tf) for order-web that fires if 5xx responses exceed 5% over 5 minutes.
```

#### Predict Before You Run
- What HTTP status code should your direct `curl` against `kitchen-worker` return? **HTTP `403 Forbidden`** (blocked by Google Cloud's front-end IAM check before your container even receives the request!).
- Which live catalog skill should activate for step 3? **`cloud-run-alert-configuration`**, producing a clean Monitoring Query Language (MQL) or PromQL alert definition (see our reference file [`alerts/order_web_5xx_alert.tf`](./alerts/order_web_5xx_alert.tf)).

#### Expected Live Verification Output
```bash
# Check 1: Anonymous direct call to private worker MUST fail with 403
curl -s -o /dev/null -w "Direct kitchen-worker HTTP status: %{http_code}\n" "${KITCHEN_URL}/healthz"
# Output: Direct kitchen-worker HTTP status: 403

# Check 2: Place order via public storefront, then read back READY status
ORDER_URL=$(gcloud run services describe order-web \
  --project=YOUR_PROJECT_ID --region=us-central1 \
  --format="value(status.url)" --quiet)

curl -sS -X POST "${ORDER_URL}/api/orders" \
  -H "Content-Type: application/json" \
  -d '{"customer_name":"Asha","drink":"Masala Chai","quantity":2}'

sleep 3
curl -sS "${ORDER_URL}/api/orders"
# Look for: "status": "READY"
```

---

### Prompt 6: Safe Cleanup (Denylist Guardrail)

**Copy and paste this prompt into your Agent Harness when done:**

```text
Clean up all Scenario 2 resources in project YOUR_PROJECT_ID (region us-central1): Cloud Run services order-web and kitchen-worker, Pub/Sub subscription tea-orders-to-kitchen, topic tea-orders, and the three workshop service accounts. Ask for my confirmation before running any delete commands.
```

#### Predict Before You Run
The `gcloud` skill pauses and prints the exact delete commands (`gcloud run services delete`, `gcloud pubsub subscriptions delete`, `gcloud pubsub topics delete`, `gcloud iam service-accounts delete`) and waits for your explicit confirmation.

---

## Google Cloud Console Verification Checklist

Inspect these five screens in [console.cloud.google.com](https://console.cloud.google.com) before cleaning up:

| Console Page | Where to Click | What You Should See |
| :--- | :--- | :--- |
| **Cloud Run** | Cloud Run -> Services list | `order-web` shows Authentication: **Allow unauthenticated**; `kitchen-worker` shows Authentication: **Require authentication**. |
| **Cloud Run (Permissions)** | `kitchen-worker` -> **Permissions** tab | Only `pubsub-invoker-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com` holds `Cloud Run Invoker`. |
| **Pub/Sub** | Pub/Sub -> Subscriptions -> `tea-orders-to-kitchen` -> **Details** & **Metrics** | Push endpoint points to `.../pubsub/push`, Authentication is **Enabled** (`pubsub-invoker-sa`), and **Delivered messages** shows your order ticket(s). |
| **Firestore** | Firestore -> **Data** -> `orders` collection | Your order document (`TEA-XXXXXX`) shows `drink: "Masala Chai"` and `status: "READY"`, proving the background worker updated it. |
| **Cloud Logging** | Cloud Run -> `kitchen-worker` -> **Logs** tab | An HTTP `200` `POST /pubsub/push` log entry arriving 1 to 2 seconds after your storefront order. |

---

## Troubleshooting Guide

| Symptom | Likely Cause | Fix |
| :--- | :--- | :--- |
| Order stays stuck in `RECEIVED` forever | Pub/Sub cannot invoke `kitchen-worker` due to missing `roles/run.invoker` or a missing Token Creator grant on the Google-managed Pub/Sub service agent. | Verify `pubsub-invoker-sa` has `roles/run.invoker` on `kitchen-worker`, and check Pub/Sub subscription **Metrics -> Unacked messages** or **Cloud Logging** for `401`/`403` push errors. |
| `gcloud pubsub subscriptions create` fails with `serviceAccountTokenCreator` error | In some newer projects, the Google-managed Pub/Sub service agent needs `roles/iam.serviceAccountTokenCreator` on `pubsub-invoker-sa`. | Ask the agent to grant `roles/iam.serviceAccountTokenCreator` on `pubsub-invoker-sa` to `service-<PROJECT_NUMBER>@gcp-sa-pubsub.iam.gserviceaccount.com`. |
| `Firestore database already exists` | Your project already has a `(default)` Firestore database (possibly in another region). | Reuse the existing `(default)` database; both `order-web` and `kitchen-worker` connect to `(default)` automatically. |
| `422 Unprocessable Entity` on `/api/orders` | Drink name did not match one of the four allowed menu items or quantity was outside 1 to 20. | Use `"Masala Chai"`, `"Matcha Latte"`, `"Earl Grey"`, or `"Iced Lemon Tea"` with quantity `1` to `20`. |

---

## What to Try Next

Now that you have built a decoupled multi-service backend, let's bring Gemini AI, BigQuery analytics, and live Cloud Logging debugging together in **[Scenario 3: Customer Feedback Classifier and Live Log Detective](../03-feedback-classifier/README.md)**!
