# From Ambiguous Idea to Validated Blueprint: The Google Cloud Solution Architecture Skill (Part 5 of 5)

*How `google-cloud-solution-architecture` (`v1.0.10`) turns your plugin-equipped AI agent into a disciplined four-phase cloud architect grounded in live Google Cloud docs.*

Across Parts 1 through 4 of this series, we installed `google-cloud-developer` (`v1.1.26`), checked its `gcloud` safety engine under the hood, deployed three progressive serverless apps, and ran four Day-2 audits (Code-Aware IAM, the full Well-Architected Triad of Security + Reliability + Cost, Cloud Logging FinOps, and Database Selection).

Now flip the question around. What if you do **not** have an existing app or codebase yet?

Suppose a product manager drops a one-paragraph brief on your desk on Monday morning:

> *"We need a real-time media content analytics platform on Google Cloud. Ingest 5,000 articles per hour from multiple RSS and partner API feeds, analyze each article for sentiment, key topics, and named entities using Gemini, store everything in a queryable data warehouse for historical trend reports, and power a live trending dashboard. Keep our initial monthly cloud bill under $500/month."*

If you paste that prompt into an unguided AI model, it usually jumps straight to a wall of service names in five seconds, skipping clarifying questions, inventing outdated features, or recommending a heavyweight cluster that blows past $500/month before lunch.

That is where one of the strongest skills in the 241-skill catalog shines: **`google-cloud-solution-architecture`** (`v1.0.10`, 287 lines). In Part 4 of my earlier *Google Cloud Skills Tutorial*, we installed this skill manually with `npx skills add`. Today, with the **Google Cloud Developer Plugin** (`v1.1.26`), it works even better: `finding-google-skills` fetches it on demand into a temporary folder, **Developer Knowledge Remote MCP** grounds every service choice against live official docs, the **Well-Architected Framework skills** plug directly into design recommendations, and the bundled **`gcloud` safety engine** protects pre-deployment validation.

---

## Why This Skill Behaves Like a Real Solutions Architect

When `finding-google-skills` fetches `google-cloud-solution-architecture` (`v1.0.10`) from `github.com/google/skills`, the first surprise is how strict its discipline is. It divides greenfield architecture into **four explicit phases** backed by three hard guardrails:

![Four-Phase Solution Architecture Workflow with Hard Guardrails](./diagrams/08-solution-architecture-4-phases.png)

1. **Strict Phase Separation (Zero Confirmation Bias):** During Phase 1 (Requirements Discovery), the skill *explicitly forbids* the agent from naming GCP products, outlining architectures, or proposing technical decompositions while asking clarifying questions. Gathering real constraints first prevents premature anchoring on the wrong service.
2. **Iterative Human Approval Between Tasks:** The agent pauses for your approval after each deliverable (technical decomposition, product selection, architecture diagram, design recommendations, deployment plan, and validation steps) instead of racing from vague idea to Terraform in one blind turn.
3. **No Autonomous Execution:** Even when generating validation scripts or Terraform configs in Phase 3, the skill forbids running any code without your explicit, unambiguous permission.

*(Note: If you already completed discovery or already picked your services, the skill also lets you skip straight to Phase 2 or Phase 3 by saying so in your prompt.)*

---

## Phase 1: Requirements Discovery (Ask First, Architect Second)

### Copy-Paste Starter Prompt

Paste this prompt into Google Antigravity (or Claude Code / Codex CLI) with `google-cloud-developer` (`v1.1.26`) active:

```text
Fetch the google-cloud-solution-architecture skill from github.com/google/skills and help me design a real-time media content analytics platform on Google Cloud.

High-level brief:
- Ingest ~5,000 articles per hour from multiple RSS feeds and partner REST APIs.
- Analyze each article for sentiment, key topics, and named entities using Gemini.
- Store structured results in a queryable data warehouse for historical trend analysis.
- Serve a real-time dashboard showing trending topics and sentiment shifts.
- Keep initial monthly cloud spend strictly under $500/month.

Start strictly with Phase 1: Requirements Discovery. Do not recommend any Google Cloud products yet; ask me any clarifying questions needed across functional and non-functional requirements, flag any contradictions, and wait for my reply.
```

### What Happens in a Live Phase 1 Run

Instead of spitting out a diagram immediately, the skill inspects what is missing across four buckets: **Functional Requirements**, **Non-Functional Requirements** (security, privacy, compliance, reliability, DR, cost, operations, performance, sustainability), **Current State**, and **System Dependencies**.

It also explains *why* missing non-functional answers matter (because they dictate availability tiers, scaling caps, IAM boundaries, and monthly spend) and flags contradictions early. For example, if a team asks for *"100% private networking with zero outbound internet access"* while also asking to *"poll external public RSS feeds every 5 minutes,"* the skill stops and asks you to resolve that trade-off before moving on.

Here is a realistic set of Phase 1 answers we supply back to the agent:

- **Freshness & SLA:** Near real-time (1 to 5 minute end-to-end latency from feed publish to dashboard is fine; sub-second streaming is not required). Target 99.5% ingestion availability; losing a single poll interval is acceptable if the next poll catches up, and deduplication prevents double-counting.
- **Data Size & Retention:** Average article is ~4 KB of text (~20 MB/hour raw, ~14.4 GB/month raw). Retain enriched analytics in the warehouse for 12 months.
- **Security & Privacy:** Publicly published news articles (no sensitive personal financial data), zero static API keys or JSON service account key files, keyless IAM identities everywhere, and outbound HTTPS egress only to allowlisted feed domains.
- **Current State & Ops:** Greenfield on Google Cloud, small 2-person engineering team that prefers 100% serverless managed services with zero cluster or VM management.

Once those answers are clear, Phase 1 finishes by presenting a **product-neutral Technical Decomposition** for your approval:

1. **Scheduled Feed Collector** (polls RSS/API endpoints, normalizes payloads, generates deterministic `article_id` hashes for deduplication).
2. **Durable Event Buffer & Dead-Letter Queue** (decouples bursts from downstream AI and storage writes).
3. **AI Enrichment Stage** (extracts structured JSON: `sentiment`, `topics`, `entities`, `confidence`).
4. **Analytical Data Warehouse** (partitioned and clustered historical store for trend queries).
5. **Live Analytics Dashboard** (real-time charts filtered by date, topic, and sentiment).
6. **Observability & Budget Guardrails** (golden-signal alerts, structured logs, and monthly spend caps).

Only after you approve that logical breakdown does the skill unlock **Phase 2**.

---

## Phase 2: MCP-Grounded Solution Architecture (Tasks 2.1 to 2.5)

Phase 2 is where pairing `google-cloud-solution-architecture` (`v1.0.10`) with the **Google Cloud Developer Plugin** pays off immediately. The skill's instructions require grounding every product choice and checking release status via the **Developer Knowledge Remote MCP server** (`https://developerknowledge.googleapis.com/mcp`) so deprecated or retired services never sneak into your blueprint.

### Task 2.1: Grounded Product Selection (Verified Live via Developer Knowledge MCP)

Querying Developer Knowledge MCP live in Antigravity on December 21, 2026 (`documents/docs.cloud.google.com/bigquery/docs/generate-text-tutorial-gemini`, `documents/cloud.google.com/pubsub`, `documents/docs.cloud.google.com/run/docs/overview/what-is-cloud-run`, `documents/docs.cloud.google.com/scheduler/docs/tut-gcf-pub-sub`) confirmed active release status and produced a clean, 100% serverless stack well under $500/month:

| Logical Component | Grounded Google Cloud Product | Why It Fits This Brief & Budget |
| :--- | :--- | :--- |
| **1. Scheduled Trigger** | **Cloud Scheduler** | Cron trigger every 5 minutes using keyless `--oidc-service-account-email` auth. First 3 jobs are free each month. |
| **2. RSS/API Collector** | **Cloud Run Jobs** (`feed-collector`) | Runs to completion on each poll, fetches feeds in parallel (`--tasks`), normalizes text, hashes `article_id`, and scales straight back to zero when done. |
| **3. Durable Event Buffer** | **Pub/Sub** (`raw-articles` + DLQ) | Buffers feed spikes cleanly with **10 GB/month free ingestion/delivery**, plus a Dead-Letter Topic (`--dead-letter-topic`, `--max-delivery-attempts=5`) for malformed payloads. |
| **4. Streaming Warehouse Load** | **Pub/Sub Native BigQuery Subscription** | Streams raw articles directly from Pub/Sub into a date-partitioned BigQuery landing table with zero custom Dataflow cluster overhead. |
| **5. AI Sentiment & Topic Enrichment** | **Vertex AI Gemini (`gemini-2.5-flash` / `gemini-3.5-flash-lite`)** | Two grounded patterns: **BigQuery ML Remote Model (`AI.GENERATE_TEXT` / `AI.AGG`)** right inside SQL for zero-compute batch enrichment, *or* a private **Cloud Run Service / Worker Pool** using `google-genai` when strict per-article Pydantic JSON is required before landing. |
| **6. Data Warehouse** | **BigQuery** (`PARTITION BY publish_date`, `CLUSTER BY topic, sentiment`) | Serverless analytics store; partition pruning keeps dashboard queries tiny and predictable. |
| **7. Live Dashboard** | **Looker Studio** | Connects directly to BigQuery views or materialized views with **$0 licensing cost**. |

![Media Content Analytics Architecture Blueprint (Under $500/Month)](./diagrams/09-media-analytics-solution-blueprint.png)

### Tasks 2.2 to 2.5: Diagrams, Description, WAF Recommendations, and IaC Guidance

Following the skill's iterative approval loop, once you approve the product table above:

- **Task 2.2 (Diagram):** Generates a clean architecture diagram (Mermaid in chat, rendered as our blueprint figure above for publishing) showing every boundary, keyless service account, and dead-letter path.
- **Task 2.3 (Architecture Description):** Walks through the exact data flow from Cloud Scheduler -> Cloud Run Job -> Pub/Sub -> BigQuery / Vertex AI -> Looker Studio.
- **Task 2.4 (Design Recommendations via Part 4's WAF Triad!):** Notice how `google-cloud-solution-architecture` explicitly chains directly into the **Well-Architected Framework skills** from [Part 4](./part-04-day2-skill-workouts.md):
  - **Security (`google-cloud-waf-security`):** Separate keyless Service Accounts per hop (`scheduler-invoker-sa`, `feed-collector-sa`, `enricher-sa`), zero static JSON keys, dataset-scoped `roles/bigquery.dataEditor` paired with project-scoped `roles/bigquery.jobUser` only where SQL jobs run, and egress restrictions for feed polling.
  - **Reliability (`google-cloud-waf-reliability`):** Pub/Sub Dead-Letter Topic for poison payloads, deterministic `article_id` deduplication in BigQuery (`MERGE` or deduplicated view), retries with exponential backoff and jitter on RSS/Vertex AI calls, and Cloud Monitoring golden-signal alerts (failed job executions + DLQ message depth > 0).
  - **Cost (`google-cloud-waf-cost-optimization`):** Scale-to-zero Cloud Run Jobs, `gemini-3.5-flash-lite` / `gemini-2.5-flash` instead of heavyweight reasoning models for routine classification, `PARTITION BY publish_date` + `require_partition_filter = true` on BigQuery tables, 12-month partition expiration, and a Cloud Billing Budget alert at 50%, 80%, and 100% of $500/month.
- **Task 2.5 (Deployment Guidance):** Drafts declarative Terraform or step-by-step `gcloud` deployment instructions for review without touching your live project yet.

### Grounded Monthly Budget Sanity Check (~3.6M Articles/Month)

At 5,000 articles/hour (~120,000/day, ~3.6M/month at ~4 KB/article):

| Service | Estimated Monthly Usage | Rough Monthly Cost Range |
| :--- | :--- | :--- |
| **Cloud Scheduler** | 1 cron job (every 5 min) | **$0** (within 3 free jobs/month) |
| **Cloud Run Jobs** | Short 5-min poll runs, scale-to-zero | **~$5 to $15** |
| **Pub/Sub (Topic + BQ Subscription + DLQ)** | ~15 GB/month ingested (first 10 GB free) | **~$1 to $5** |
| **Vertex AI Gemini (`gemini-3.5-flash-lite` / `2.5-flash`)** | Short title + snippet classification (batch/prompt-compact) | **~$90 to $180** |
| **BigQuery (Storage + Partition-Pruned Queries)** | ~20 to 30 GB active storage + pruned dashboard views | **~$15 to $40** |
| **Looker Studio** | Direct BigQuery connector | **$0** |
| **Total Estimated Initial Scale** | **All serverless, zero idle clusters** | **~$115 to $240/month** *(comfortably under $500)* |

*(Always confirm final estimates in the official Google Cloud Pricing Calculator using your exact average article token length and dashboard refresh frequency.)*

---

## Phase 3: Solution Validation (Verify Before Spending a Dollar)

Phase 3 splits validation into two explicit gates:

### Task 3.1: Pre-Deployment Static & Dry-Run Validation (Live Verified in Antigravity)

Before provisioning a single billable resource, the skill builds a static validation plan (syntax checks, IAM policy review, `gcloud help` flag checks, `terraform validate`/`plan`, and BigQuery `--dry_run`) and asks your permission to execute read-only checks.

Running those exact pre-deployment checks live inside Antigravity on December 21, 2026 (`Google Cloud SDK 596.0.1`) confirmed every CLI flag and dashboard SQL query with **zero cloud resources created and 0 bytes billed**:

```text
# 1. Verify Cloud Run Jobs flags live on installed SDK
$ gcloud help run jobs deploy | grep -E -- "--service-account|--max-retries|--tasks|--task-timeout"
        [--max-retries=MAX_RETRIES] [--parallelism=PARALLELISM]
        [--service-account=SERVICE_ACCOUNT]
        [--task-timeout=TASK_TIMEOUT] [--tasks=TASKS; default=1]

# 2. Verify Pub/Sub Dead-Letter Topic & OIDC flags live
$ gcloud help pubsub subscriptions create | grep -E -- "--dead-letter-topic|--max-delivery-attempts|--push-auth-service-account"
        [--max-delivery-attempts=MAX_DELIVERY_ATTEMPTS
          [--dead-letter-topic=DEAD_LETTER_TOPIC ...]]
        [--push-auth-service-account=SERVICE_ACCOUNT_EMAIL

# 3. Verify Cloud Scheduler OIDC flags live
$ gcloud help scheduler jobs create http | grep -E -- "--schedule|--uri|--oidc-service-account-email"
        --schedule=SCHEDULE --uri=URI [--attempt-deadline=ATTEMPT_DEADLINE]
          | [--oidc-service-account-email=OIDC_SERVICE_ACCOUNT_EMAIL

# 4. Validate dashboard trend aggregation SQL at $0 via BigQuery --dry_run
$ bq --project_id=YOUR_PROJECT_ID query --use_legacy_sql=false --dry_run \
  'WITH sample_articles AS (
     SELECT CURRENT_DATE() AS publish_date, "tech" AS topic, "POSITIVE" AS sentiment, 0.86 AS confidence
   )
   SELECT publish_date, topic, sentiment, COUNT(*) AS article_count, ROUND(AVG(confidence), 2) AS avg_confidence
   FROM sample_articles
   WHERE publish_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY)
   GROUP BY publish_date, topic, sentiment'
Query successfully validated. Assuming the tables are not modified, running this query will process 0 bytes of data.
```

### Task 3.2: Runtime Validation Gate

After static checks pass, the skill pauses again and asks: *"Do you want to deploy this infrastructure now to run live runtime verification (`curl`, job execution checks, and DLQ inspection), or skip straight to Phase 4 packaging?"*

Because of this explicit gate, teams can complete an entire architecture review and design sign-off in 20 minutes with **$0 spent**, then run deployment only when leadership approves the design.

---

## Phase 4: Solution Packaging and Presentation

In the final phase, `google-cloud-solution-architecture` (`v1.0.10`) consolidates every approved deliverable from Phases 1 through 3 into a single review-ready document named **`solution-architecture-guide.md`** (structured using the skill's built-in `assets/output-template.md`):

- Approved functional and non-functional requirements plus resolved trade-offs
- Product-selection rationale with live official Google Cloud documentation citations
- Architecture diagram and component-by-component data flow
- Well-Architected Security, Reliability, and Cost design recommendations
- Deployment commands / IaC stubs, pre-deployment dry-run results, and runtime verification checklist

Just like Phase 3, Phase 4 **asks your permission before writing any files** into your workspace.

---

## Wrapping Up the Five-Part Series

Across all five posts, we walked through the full lifecycle of working with AI coding agents on Google Cloud using one open, harness-neutral plugin (`google-cloud-developer` `v1.1.26`):

1. **[Part 1: Getting Started](./part-01-getting-started.md):** Plain-English mental models (Agent Harness vs. Agent Plugin), 60-second install across Antigravity / Claude Code / Codex CLI, and four safe starter prompts.
2. **[Part 2: Inside the Plugin](./part-02-under-the-hood.md):** Plugin folder anatomy, 4-step `gcloud` safety loop, our live `30.67x` CLI token-reduction benchmark, keyless auth, and ephemeral on-demand discovery across 241 catalog skills.
3. **[Part 3: Hands-On Scenarios](./part-03-hands-on-scenarios.md):** Three progressive 100% serverless projects (Photo Wall, Tea-Shop Queue, Feedback Classifier + Live Log Detective), plus a standalone BigQuery warm-up, the `jobUser` vs. `dataViewer`/`dataEditor` IAM split, and Cloud Run workload shapes.
4. **[Part 4: Zero-Infra Day-2 Skill Workouts](./part-04-day2-skill-workouts.md):** Code-Aware IAM static scanning (`analyzer.py` -> 19 SDK calls), the full Well-Architected Triad (`security` + `reliability` + `cost-optimization`) with interactive consultant interview and Reliability checklist, Cloud Logging FinOps (catching a live duplicate sink), and database selection.
5. **Part 5 (this post): Solution Architecture Skill:** Going from an ambiguous business brief and a $500/month cap to an MCP-grounded, dry-run-validated architecture blueprint across all four phases of `google-cloud-solution-architecture` (`v1.0.10`).

### Companion Presentations, Code, and Official Links

- **Public Workshop & Series Repo (All 5 Articles, Diagrams, Code & Tests):** [github.com/rominirani/google-cloud-developer-plugin-workshop](https://github.com/rominirani/google-cloud-developer-plugin-workshop)
- **Deck 1 (Starter Presentation, Parts 1 & 2):** [`presentations/00-starter-presentation/slides.pdf`](../presentations/00-starter-presentation/slides.pdf)
- **Deck 2 (Hands-On Workshop Scenarios, Part 3):** [`presentations/01-workshop-scenarios-deck/slides.pdf`](../presentations/01-workshop-scenarios-deck/slides.pdf)
- **Deck 3 (Architects & Day-2 Ops, Parts 4 & 5):** [`presentations/02-architect-and-day2-ops-deck/slides.pdf`](../presentations/02-architect-and-day2-ops-deck/slides.pdf)
- **Browse All 241 Google Agent Skills:** [github.com/google/skills](https://github.com/google/skills)
- **Try the Official Hands-On Codelab:** [codelabs.developers.google.com/cloud-dev-plugin-agy](https://codelabs.developers.google.com/cloud-dev-plugin-agy)
- **Open Agent Plugins Standard:** [agent-plugins.org](https://agent-plugins.org/)
