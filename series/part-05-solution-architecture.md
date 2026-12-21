# Designing from Scratch: The Google Cloud Solution Architecture Skill (Part 5 of 5)

*Walking cleanly through all four phases of `google-cloud-solution-architecture` (`v1.0.10`) with one simple prompt and live Google Cloud docs grounding.*

In [Part 3](./part-03-intermediate-skills-in-action.md), we built a BigQuery table and deployed a small Flask API to Cloud Run. In [Part 4](./part-04-advanced-ops-waf.md), we reviewed an internal financial dashboard across Security, Reliability, and Cost Optimization.

Now let us look at one of the most impressive skills in the entire 241-skill catalog (`github.com/google/skills`): **`google-cloud-solution-architecture`** (`v1.0.10`).

In Part 4 of my earlier [Google Cloud Skills Tutorial](https://medium.com/google-cloud/google-cloud-skills-tutorial-part-4-google-cloud-solution-architecture-skill-bc1db1594d03), we installed this skill manually with `npx skills add` and walked through a real-time content analytics platform for a media company. With the **Google Cloud Developer Plugin** (`v1.1.26`), you do not install it manually anymore, and it pairs automatically with the plugin's **Developer Knowledge Remote MCP** (for up-to-date official Google Cloud product checks) and the **`gcloud` safety engine** (for safe dry-run validation).

---

## How the 4-Phase Workflow Works

Instead of dumping a random list of cloud services in five seconds, `google-cloud-solution-architecture` (`v1.0.10`) walks you through **four disciplined phases** and pauses for your approval after each step:

![Four-Phase Solution Architecture Workflow With Human Approval Gates](./diagrams/06-solution-architecture-4-phases.png)

1. **Phase 1: Requirements Discovery:** Gathers your functional and non-functional requirements first. **Important rule:** the skill explicitly forbids the agent from recommending any Google Cloud products during Phase 1 so it does not jump to conclusions before understanding your constraints.
2. **Phase 2: Solution Architecture:** Uses your approved requirements to select active Google Cloud services (verifying release status live via Developer Knowledge MCP), draw an architecture diagram, explain the data flow, apply Well-Architected recommendations (from [Part 4](./part-04-advanced-ops-waf.md)), and outline deployment steps.
3. **Phase 3: Solution Validation:** Prepares a pre-deployment validation plan (`gcloud help`, IAM checks, `bq --dry_run` or `terraform plan`) and asks your permission before running anything. It never deploys billable resources autonomously.
4. **Phase 4: Solution Packaging and Presentation:** Consolidates everything you approved into one clean Markdown guide (`solution-architecture-guide.md`) and asks permission before writing files to your workspace.

---

## Our Scenario & Exact Starter Prompt

Here is our exact scenario for a media analytics company:

- **Ingestion:** 5,000 articles per hour from multiple RSS and partner API feeds
- **AI Processing:** Analyze sentiment, key topics, and named entities using Gemini
- **Storage:** Store structured results in a queryable data warehouse for historical trend analysis
- **Serving:** Real-time dashboard showing trending topics and sentiment shifts
- **Budget:** Strictly under **$500/month** at initial scale

### Copy-Paste Starter Prompt

Open a fresh chat in Google Antigravity, Claude Code, or Codex CLI with `google-cloud-developer` active and paste:

```text
I want to use the google-cloud-solution-architecture skill to design a production-grade cloud architecture from scratch.

Here is our scenario:
- Project: Real-time content analytics platform for a media analytics company.
- Requirements overview: Ingests 5,000 articles/hour from RSS/API sources; analyzes sentiment, key topics, and named entities using Gemini; stores data in a queryable data warehouse; serves a real-time dashboard tracking trends over time.
- Budget: Under $500/month at initial scale.

Please begin Phase 1 (Requirements discovery) by asking me any necessary clarifying questions before proposing an architecture.
```

---

## Walking Through All 4 Phases

### Phase 1: Requirements Discovery (Ask First, Design Second)

Notice what happens immediately on Turn 1: the agent fetches `google-cloud-solution-architecture` (`v1.0.10`) and **refuses to name any Google Cloud services yet**. Instead, it asks short clarifying questions across four areas:

- **Freshness & Uptime:** Is 1 to 5 minute freshness acceptable, or do you need sub-second streaming? What is your target uptime?
- **Data Size & Retention:** Roughly how large is each article, and how long should historical analytics stay queryable?
- **Security & Privacy:** Are these public news articles or sensitive paywalled/PII content?
- **Team & Operations:** Is this greenfield on Google Cloud, and do you prefer managed serverless services with minimal ops?

We reply simply: *1 to 5 minute freshness is fine, ~4 KB per article, 12-month retention, public news articles with keyless auth (zero static JSON keys), greenfield 2-person team preferring 100% serverless services.*

The agent checks for contradictions (none found) and presents a short, **product-neutral Technical Decomposition** (Scheduled Feed Collector -> Event Buffer -> AI Enrichment -> Data Warehouse -> Live Dashboard -> Monitoring & Budget Alerts) and waits for us to say **"Approved, move to Phase 2."**

---

### Phase 2: Solution Architecture (Grounded Live via Developer Knowledge MCP)

Once we approve Phase 1, the skill queries the plugin's **Developer Knowledge Remote MCP** (`https://developerknowledge.googleapis.com/mcp`) to verify current product release status (avoiding deprecated services) and proposes a clean, 100% serverless stack designed to stay well under $500/month:

![Media Content Analytics Architecture Blueprint (Under $500/Month)](./diagrams/07-media-analytics-solution-blueprint.png)

Here is how each piece fits together cleanly in plain English:

1. **Cloud Scheduler (`$0` free tier):** Triggers ingestion every 5 minutes using keyless OIDC authentication.
2. **Cloud Run Job (`feed-collector`):** Polls RSS and partner APIs, hashes each `article_id` for deduplication, publishes articles to Pub/Sub, and scales back to zero immediately.
3. **Pub/Sub Topic + Native BigQuery Subscription:** Buffers traffic spikes (first 10 GB/month is free), routes malformed messages to a **Dead-Letter Topic** (`--max-delivery-attempts=5`), and streams raw articles directly into BigQuery without running an expensive Dataflow cluster.
4. **BigQuery + Vertex AI Gemini (`gemini-2.5-flash` / `gemini-3.5-flash-lite`):** Stores articles in a date-partitioned, clustered table (`PARTITION BY publish_date`, `CLUSTER BY topic, sentiment`). Grounded live via Developer Knowledge MCP (`documents/docs.cloud.google.com/bigquery/docs/generate-text-tutorial-gemini`), you can enrich articles right inside SQL with **BigQuery ML `AI.GENERATE_TEXT`** (zero extra servers) or via a private Cloud Run worker if you need strict per-article structured JSON before landing.
5. **Looker Studio (`$0` license):** Connects directly to BigQuery views to render the live trending dashboard.

At 5,000 articles/hour (~3.6M articles/month), this serverless design typically runs around **$115 to $240/month** at initial scale, comfortably inside the **$500/month** cap.

Before finishing Phase 2, the skill also pulls in the **Well-Architected Framework pillars** from [Part 4](./part-04-advanced-ops-waf.md): keyless dedicated Service Accounts, Pub/Sub Dead-Letter Topic, `require_partition_filter = true` on BigQuery, and Cloud Billing Budget alerts at 50%, 80%, and 100% of $500.

---

### Phase 3: Solution Validation (Verify at `$0` Before Deploying)

Next, the skill builds a pre-deployment validation plan and asks our permission before running read-only checks. Running those checks live inside Google Antigravity (`Google Cloud SDK 596.0.1`) validated the exact deployment flags and dashboard SQL with **0 cloud resources created and 0 bytes billed**:

```text
# Live CLI flag checks (via gcloud help)
$ gcloud help run jobs deploy            -> verified --service-account, --tasks, --max-retries
$ gcloud help pubsub subscriptions create -> verified --dead-letter-topic, --max-delivery-attempts
$ gcloud help scheduler jobs create http  -> verified --schedule, --uri, --oidc-service-account-email

# Live BigQuery SQL validation (0 bytes billed)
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

Then the skill pauses again and asks: *"Would you like to deploy now to run live runtime verification, or skip straight to Phase 4 packaging?"* We choose to package first, keeping our design review completely free (`$0`).

---

### Phase 4: Solution Packaging and Presentation

Finally, the skill consolidates everything we approved (requirements, product rationale with live official doc links, Mermaid architecture diagram, Well-Architected recommendations, deployment commands, and validation checks) into one clean handoff document: **`solution-architecture-guide.md`**. Just like Phase 3, it asks our explicit permission before writing any file into the workspace.

---

## Wrapping Up the Five-Part Series

Across five plain-English posts, we moved smoothly from installing one open plugin (`google-cloud-developer` `v1.1.26`) to running real cloud operations, Well-Architected reviews, and greenfield architecture design:

1. **[Part 1: Getting Started](./part-01-getting-started.md):** Mental models, 60-second setup, first-time `gcloud` and auth clarity, and four starter prompts.
2. **[Part 2: Inside the Plugin](./part-02-under-the-hood.md):** `gcloud` safety loop, live `30.67x` token reduction benchmark, keyless auth, and on-demand catalog discovery across 241 skills.
3. **[Part 3: Intermediate Skills in Action](./part-03-intermediate-skills-in-action.md):** Prompt-driven auth checks, BigQuery (`skills_tutorial.web_analytics`), and Cloud Run (`text-analyzer-api`).
4. **[Part 4: Advanced Ops (WAF Triad)](./part-04-advanced-ops-waf.md):** Interactive Well-Architected Security, Reliability, and Cost reviews on an internal financial reporting dashboard.
5. **Part 5 (this post): Solution Architecture Skill:** Four-phase greenfield design for a real-time media analytics platform under $500/month.

### Companion Decks, Code, and Official Links

- **Public GitHub Repo (All 5 Posts, Diagrams, Slides & Bonus Workshop Apps):** [github.com/rominirani/google-cloud-developer-plugin-workshop](https://github.com/rominirani/google-cloud-developer-plugin-workshop)
- **Deck 1 (Starter Guide, Parts 1 & 2):** [`presentations/00-starter-presentation/slides.pdf`](../presentations/00-starter-presentation/slides.pdf)
- **Deck 2 (Intermediate Skills in Action, Part 3):** [`presentations/01-workshop-scenarios-deck/slides.pdf`](../presentations/01-workshop-scenarios-deck/slides.pdf)
- **Deck 3 (Advanced Ops WAF & Solution Architecture, Parts 4 & 5):** [`presentations/02-architect-and-day2-ops-deck/slides.pdf`](../presentations/02-architect-and-day2-ops-deck/slides.pdf)
- **Browse All 241 Google Agent Skills:** [github.com/google/skills](https://github.com/google/skills)
- **Official Hands-On Codelab:** [codelabs.developers.google.com/cloud-dev-plugin-agy](https://codelabs.developers.google.com/cloud-dev-plugin-agy)
