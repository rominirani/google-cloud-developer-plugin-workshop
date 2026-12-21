# From Prototype to Production: Reviewing Security Posture With the Well-Architected Skill (Part 5 of 5)

*How to harden what you just built at \$0 cloud spend using `google-cloud-waf-security` (`v1.0.3`), code-aware IAM analysis (`iam-helper-for-code-aware-access`), and read-only `gcloud` posture checks.*

In [Part 4](./part-04-three-real-apps-one-prompt-each.md), we built and deployed three real serverless apps from one plain-English upfront prompt each. They shipped fast, used zero static JSON keys, and stayed safely capped at three instances.

That leads to an honest question many teams ask right away: **should we run a Well-Architected Framework (WAF) security review *before* writing code instead of using one upfront prompt?**

In practice, **building the working prototype first (Part 4) and hardening it before production (Part 5)** works far better. WAF skills like `google-cloud-waf-security` are structured cloud consultants, not app scaffolders. Running a deep security interrogation before line 1 of code exists often over-engineers a 20-minute prototype with enterprise controls like CMEK or VPC Service Controls before you even prove the idea works. Running that same WAF skill *after* you have a working app makes every question immediately concrete and actionable.

In this final post, we take **Case 3 (the Customer Feedback Classifier)** that you already know from Part 4 and run two \$0-spend reviews that work on any personal sandbox or company project:

1. **An interactive Well-Architected Security Review (`google-cloud-waf-security`)** to uncover production gaps.
2. **A live code and project security posture check (`iam-helper-for-code-aware-access` + read-only `gcloud`)** to verify least-privilege IAM and resource settings against reality.

![Hardening Case 3 With WAF Security and Code/IAM Posture Checks](./diagrams/08-waf-hardening-case3.png)

---

## Step 1: Run an Interactive WAF Security Review on Case 3 (\$0 Spend)

Think back to Case 3 from [Part 4](./part-04-three-real-apps-one-prompt-each.md):
- A public Cloud Run FastAPI app (`feedback-classifier`) accepts free-text reviews and `customer_email`.
- It calls **Gemini 4 Hydrogen** (`gemini-4-hydrogen`) over keyless Vertex AI (`location="global"`) using `feedback-classifier-sa`.
- It writes classified JSON rows (`sentiment`, `category`, `urgency`, `summary`, plus `review_text`) into a partitioned BigQuery table (`customer_feedback.feedback_events`).

Even though we already eliminated static JSON keys and Gemini API keys, is that prototype ready for real customer traffic on the public internet? Let us ask the plugin.

### The Prompt

```text
I built a prototype Customer Feedback Classifier in project YOUR_PROJECT_ID and want to harden it before production.

Current architecture:
- Public Cloud Run FastAPI app (feedback-classifier, --allow-unauthenticated) accepting customer_email and review_text.
- Calls Gemini 4 Hydrogen (gemini-4-hydrogen) via keyless Vertex AI (location=global) using feedback-classifier-sa.
- Stores classified JSON rows and review_text into partitioned BigQuery table customer_feedback.feedback_events.

Evaluate this workload against the Google Cloud Well-Architected Framework security pillar. Start by asking your targeted assessment questions before giving me a prioritized hardening checklist.
```

### What to Expect: Consultant Interrogation First

Because `google-cloud-discovery.md` routes this straight to **`google-cloud-waf-security` (`v1.0.3`)** from the live catalog, the agent does not jump straight into generic advice. Following the official WAF workflow, it first asks focused context questions tailored to Case 3:

1. **Caller identity & abuse risk:** *Should `POST /api/feedback` truly be open to anonymous internet traffic, or only to signed-in customers or an internal support portal?*
2. **Data privacy & PII (`customer_email` and `review_text`):** *Do customer reviews contain credit card numbers, phone numbers, or regulated PII that must be redacted before hitting BigQuery or Gemini logs?*
3. **AI security (Google Secure AI Framework / SAIF):** *How are you protecting the Gemini endpoint from prompt injection inside `review_text` or cost-exhaustion spam?*
4. **Compliance, encryption & audit visibility:** *Do you need Google-managed encryption or customer-managed keys (CMEK), and are BigQuery Data Access audit logs enabled?*

### Answering in Plain English -> Your Concrete Hardening Checklist

Suppose you reply: *"It will be used by logged-in e-commerce customers behind our storefront, reviews may occasionally contain order numbers or accidentally typed card numbers, standard Google-managed encryption is fine for now, and we want to stop bots from running up our Gemini bill."*

The skill maps your answers straight to concrete Google Cloud controls and hands you a prioritized launch checklist:

| Priority | Gap Found in Prototype | Concrete Google Cloud Hardening Fix |
| :---: | :--- | :--- |
| **P0** | Public `--allow-unauthenticated` endpoint lets bots spam Gemini 4 Hydrogen | Put **Cloud Armor** rate-limiting + bot rules on an External Application Load Balancer (or require signed-in JWT / **Identity-Aware Proxy** for internal portals) and keep `--max-instances` bounded. |
| **P0** | Raw `review_text` (which could contain accidental card numbers) lands in BigQuery | Run **Sensitive Data Protection (Cloud DLP)** inspection/de-identification before inserting into BigQuery, drop or hash `customer_email`, and never log raw PII to `stdout`. |
| **P1** | Free-text user input goes straight into the Gemini prompt | Apply **Secure AI Framework (SAIF)** controls: keep strict Pydantic output schema validation (`extra="forbid"`), separate system instructions from untrusted user text, enforce short input caps, and consider **Model Armor** for prompt-injection filtering. |
| **P1** | Broad project-level `roles/bigquery.dataEditor` on `feedback-classifier-sa` | Scope `roles/bigquery.dataEditor` strictly to dataset `customer_feedback` instead of the whole project (keeping only `roles/bigquery.jobUser` at the project level). |
| **P2** | Limited visibility into who queried customer feedback in BigQuery | Enable **BigQuery Data Access audit logs** (`DATA_READ` / `DATA_WRITE`) and enforce **Cloud Build** + **Artifact Registry** vulnerability scanning before deploying new container revisions. |

Notice how much sharper this conversation feels *after* building the prototype: every single recommendation connects directly to a real route, table, or Service Account you already created in Part 4.

---

## Step 2: Verify Real Code and Project Security Posture (\$0 Spend)

Architecture reviews catch design gaps. Next, let us check **what the actual code and live project settings look like** using two zero-cost posture prompts that work in any sandbox project.

### Prompt 2A: Code-Aware Least-Privilege IAM Scan

Point the plugin straight at your real Case 3 source file ([`scenarios/03-feedback-classifier/main.py`](../scenarios/03-feedback-classifier/main.py)):

```text
Scan scenarios/03-feedback-classifier/main.py to determine the exact minimum Google Cloud IAM roles this code actually needs, and tell me if granting roles/editor or project-wide roles/bigquery.dataEditor is over-privileged.
```

#### What to Expect
- **Skill triggered:** `iam-helper-for-code-aware-access` (`v0.1.1`, fetched on demand from `github.com/google/skills`).
- Instead of guessing from memory, the skill uses its static analyzer on your Python client calls (`google.genai.Client(vertexai=True, ...)` and `bigquery.Client().insert_rows_json(...)`) and confirms the exact least-privilege split:
  - `roles/aiplatform.user` (Vertex AI Gemini inference)
  - `roles/bigquery.dataEditor` scoped strictly to dataset `customer_feedback` (table streaming inserts)
  - `roles/bigquery.jobUser` only if the service also runs SQL query jobs
  - Flags `roles/editor` or project-wide dataset roles as unnecessary blast radius.

### Prompt 2B: Read-Only Live Project Hygiene Check

Run one safe, read-only posture sweep across your sandbox project to confirm no leftover open buckets, broad roles, or static JSON keys slipped in:

```text
Run a read-only security posture check on project YOUR_PROJECT_ID without modifying anything:
1. List any Cloud Storage buckets where Uniform Bucket-Level Access is false or Public Access Prevention is not enforced.
2. List any custom Service Accounts that have user-managed static JSON keys.
3. Show whether any Cloud Run services are publicly accessible (--allow-unauthenticated) using compact output.
```

#### What to Expect
- **Skills triggered:** Bundled `gcloud` + `google-cloud-recipe-auth`.
- Runs targeted, read-only `--format` queries (never flooding your context window and never mutating state) so you get a clean pass/fail table of bucket exposure, public Cloud Run endpoints, and `0` static JSON keys in seconds.

---

## Beyond Security: The Other Five WAF Pillars

Once you try `google-cloud-waf-security`, remember that the exact same consultant pattern works for all six Google Cloud Well-Architected Framework pillars in the live catalog without installing anything extra:

- **`google-cloud-waf-reliability`:** SLIs/SLOs, retries with backoff, high availability, backups, and restore drills.
- **`google-cloud-waf-cost-optimization`:** Scale-to-zero tuning, BigQuery partition pruning, storage lifecycle tiers, and billing budget alerts.
- **`google-cloud-waf-operational-excellence`**, **`google-cloud-waf-performance-optimization`**, and **`google-cloud-waf-sustainability`:** Deployment hygiene, latency profiling, and low-carbon region selection.

Simply ask *"Now evaluate this same Feedback Classifier against the Well-Architected Framework cost optimization pillar"* and the plugin fetches the matching skill on demand.

---

## Series Wrap-Up and Companion Assets

Across these five parts, we moved from zero assumptions to live-verified serverless builds and production security reviews using one open plugin (`google-cloud-developer` `v1.1.26`):

- **[Part 1](./part-01-getting-started.md):** Mental models, 60-second setup, first-time `gcloud` and login, and 4 safe starter prompts.
- **[Part 2](./part-02-under-the-hood.md):** Plugin anatomy, `gcloud` 4-step safety loop, live `30.67x` token benchmark, and ephemeral 241-skill discovery.
- **[Part 3](./part-03-everyday-gcp-tasks.md):** Five everyday tasks (GCS, BigQuery, static Cloud Run site, Cloud Logging, IAM + Denylist cleanup).
- **[Part 4](./part-04-three-real-apps-one-prompt-each.md):** Three real serverless apps built from one upfront prompt each (with live Gemini 4 Hydrogen verification).
- **Part 5 (this post):** Hardening Case 3 before production with `google-cloud-waf-security` and code/project security posture checks.
- **[Optional Part 6 (Architect Track)](./part-06-waf-solution-architecture.md):** Designing and building a brand-new workload (**FestPass**) from Day 1 using `google-cloud-solution-architecture` (`v1.0.10`) and all six `google-cloud-waf-*` pillar skills.

All companion markdown posts, 9 Retina diagrams, 2 synced slide decks, and tested reference code live in the public repository: [github.com/rominirani/google-cloud-developer-plugin-workshop](https://github.com/rominirani/google-cloud-developer-plugin-workshop).
