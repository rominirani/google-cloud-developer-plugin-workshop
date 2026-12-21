# Google Cloud Developer Plugin: Starter Presentation & Hands-On Workshop

A complete, zero-assumption workshop kit for learning and practicing the open **Google Cloud Developer Plugin** ([`google-cloud-developer` v1.1.26](https://github.com/google/skills/tree/main/plugins/cloud/google-cloud-developer)).

It starts from square one (explaining what an Agent Harness, an Agent Plugin, a Skill, a Rule, and MCP are in plain English), walks through a simple, prompt-driven **5-part blog series and 3 companion slide decks** covering Setup, Internals, Auth + BigQuery + Cloud Run, Well-Architected Framework reviews, and 4-Phase Solution Architecture, and also includes **three optional bonus serverless workshop scenarios** for deeper hands-on sessions.

> **Works in any Agent Harness:** Everything in this repository follows the open [agent-plugins.org](https://agent-plugins.org/) specification. Google Antigravity is used as the live workshop example, and every prompt and install step works in **Claude Code**, **Codex CLI**, and any other harness supporting the open plugin standard.

---

## Repository Structure

```text
.
├── presentations/
│   ├── 00-starter-presentation/          # Deck 1: 15-slide (+ 1 appendix) starter & guardrail deck (Parts 1 & 2)
│   ├── 01-workshop-scenarios-deck/       # Deck 2: 10-slide Intermediate Skills deck (Part 3: Auth, BigQuery, Cloud Run)
│   └── 02-architect-and-day2-ops-deck/   # Deck 3: 10-slide Advanced Ops (WAF) & Solution Architecture deck (Parts 4 & 5)
├── series/
│   ├── README.md                         # 5-Part Blog Series index (updated for v1.1.26)
│   ├── part-01-getting-started.md        # Part 1: Mental models, setup, first-time gcloud/auth & 4 starter prompts
│   ├── part-02-under-the-hood.md         # Part 2: gcloud 30.67x benchmark, guardrails & on-demand discovery
│   ├── part-03-intermediate-skills-in-action.md  # Part 3: Prompt-driven Auth, BigQuery & Flask Cloud Run API
│   ├── part-04-advanced-ops-waf.md       # Part 4: WAF Security, Reliability & Cost on an Internal Financial Dashboard
│   ├── part-05-solution-architecture.md  # Part 5: 4-Phase Solution Architecture Skill (Media Analytics < $500/mo)
│   └── diagrams/                         # 7 editable SVGs + 2x Retina PNGs
└── scenarios/                            # Optional Bonus Hands-On Workshop Labs (deeper multi-service builds)
    ├── 01-event-photo-wall/              # Bonus 01 (20 min): Cloud Run + Cloud Storage (UBLA) + Keyless IAM
    ├── 02-tea-shop-order-queue/          # Bonus 02 (25 min): 2x Cloud Run + Pub/Sub OIDC + Firestore + 5xx Alert
    └── 03-feedback-classifier/           # Bonus 03 (25 min): Cloud Run + Gemini + BigQuery + Cloud Logging
```

---

## 5-Part Blog Series (`v1.1.26`)

Read the full plain-English, prompt-driven tutorial series verified live in Google Antigravity ([series/README.md](./series/README.md)):

1. **[Part 1: Getting Started with the Google Cloud Developer Plugin](./series/part-01-getting-started.md)**
2. **[Part 2: Inside the Google Cloud Developer Plugin: How Skills, Guardrails, and Live Discovery Work](./series/part-02-under-the-hood.md)**
3. **[Part 3: Intermediate Skills in Action: Auth, BigQuery, and Cloud Run](./series/part-03-intermediate-skills-in-action.md)**
4. **[Part 4: Advanced Ops: Well-Architected Security, Reliability, and Cost Optimization](./series/part-04-advanced-ops-waf.md)**
5. **[Part 5: Designing from Scratch: The Google Cloud Solution Architecture Skill](./series/part-05-solution-architecture.md)**

---

## Presentations

| Order | Deck | Length | Live Google Slides | Offline PDF & Speaker Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Deck 1** | **Getting Started with the Google Cloud Developer Plugin** *(Parts 1 & 2)* | 15 slides + 1 appendix (~30 min incl. demo) | [Open in Google Slides](https://docs.google.com/presentation/d/1Z7bBrjBoNpQagzlk8TPVKm7cvyM1A4C3bArKfDdHTos/edit) | [Overview](./presentations/00-starter-presentation/README.md) / [slides.pdf](./presentations/00-starter-presentation/slides.pdf) / [SLIDE_BLUEPRINT.md](./presentations/00-starter-presentation/SLIDE_BLUEPRINT.md) |
| **Deck 2** | **Intermediate Skills in Action: Auth, BigQuery & Cloud Run** *(Part 3)* | 10 slides (~25 min hands-on) | [Open in Google Slides](https://docs.google.com/presentation/d/1NcUKFA33mDa_HIKd9w6ZfwiHxhagMjSlUNKrqif46Zc/edit) | [Overview](./presentations/01-workshop-scenarios-deck/README.md) / [slides.pdf](./presentations/01-workshop-scenarios-deck/slides.pdf) / [SLIDE_BLUEPRINT.md](./presentations/01-workshop-scenarios-deck/SLIDE_BLUEPRINT.md) |
| **Deck 3** | **Advanced Ops (WAF) & Solution Architecture** *(Parts 4 & 5)* | 10 slides (~30 min, $0 to run) | [Open in Google Slides](https://docs.google.com/presentation/d/1auNe4rBZ4hI41gDiygcFkqV42ZfMd19V4li_GeG5ooQ/edit) | [Overview](./presentations/02-architect-and-day2-ops-deck/README.md) / [slides.pdf](./presentations/02-architect-and-day2-ops-deck/slides.pdf) / [SLIDE_BLUEPRINT.md](./presentations/02-architect-and-day2-ops-deck/SLIDE_BLUEPRINT.md) |

---

## Optional Bonus Hands-On Workshop Labs (`scenarios/`)

Finished Parts 1 through 5 and want deeper multi-service builds for an extended half-day workshop? Try these three optional serverless labs using the streamlined **8-slide prompt-first bonus workshop deck** ([Open in Google Slides](https://docs.google.com/presentation/d/1GavC4ius1FTgd9pW5tAiyB2U_ERd0m8IeABBNS40I48/edit) / [workshop-prompts-deck.pdf](./scenarios/workshop-prompts-deck.pdf)). Every scenario runs strictly on serverless Google Cloud services with `--max-instances=3` cost caps and zero downloaded JSON private key files. Each folder includes a full step-by-step participant guide (`README.md`), an architecture diagram (`diagram.svg`), and tested fallback code with local automated tests.

| # | Scenario | Time & Level | Google Cloud Services | Plugin Skills Used | Step-by-Step Guide & Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **01** | **Community Event Photo and Receipt Wall** | 20 min (Beginner) | Cloud Run, Cloud Storage (UBLA + Public Access Prevention), Dedicated IAM Service Account | `google-cloud-recipe-onboarding`, `google-cloud-recipe-auth`, `gcloud`, `cloud-run-basics`, `google-cloud-storage-bucket-architect` | [Open Scenario 01](./scenarios/01-event-photo-wall/README.md) |
| **02** | **Tea-Shop Order Intake and Kitchen Queue** | 25 min (Intermediate) | 2x Cloud Run (public `order-web` + private `kitchen-worker`), Pub/Sub (OIDC Push), Firestore, Cloud Monitoring (5xx Alert) | `retrieving-developer-knowledge`, `gcloud`, `google-cloud-solution-event-driven-decoupling`, `cloud-run-basics`, `cloud-run-alert-configuration` | [Open Scenario 02](./scenarios/02-tea-shop-order-queue/README.md) |
| **03** | **Customer Feedback Classifier and Live Log Detective** | 25 min (AI + Data + Ops) | Cloud Run, Gemini `gemini-2.5-flash` (`google-genai` via keyless Vertex AI), BigQuery (Partitioned & Clustered), Cloud Logging | `retrieving-developer-knowledge`, `gcloud`, `gemini-api`, `bigquery-basics`, `bigquery-optimization`, `cloud-logging-query-generation` | [Open Scenario 03](./scenarios/03-feedback-classifier/README.md) |

### The 4-Step Workshop Rhythm

On every prompt inside the scenarios, participants follow one simple loop instead of treating the AI as a black box:

1. **Predict (15 seconds):** Guess which bundled or live catalog skill should activate, what IAM role or flag is required, and whether a guardrail should pause.
2. **Prompt:** Paste the plain-English prompt into your Agent Harness (substituting `YOUR_PROJECT_ID` with your sandbox project).
3. **Inspect in Console:** Open the exact Google Cloud Console screens in each guide's **Console Verification Checklist** to confirm real cloud state.
4. **Clean Up Safely:** Run the final cleanup prompt and watch the `gcloud` skill's **Prohibited Operations Denylist** pause to ask for explicit confirmation before deleting resources.

---

## Installing the Plugin (`v1.1.26`) Across Harnesses

Verified against the upstream [`google/skills` repository (`plugins/cloud/google-cloud-developer` v1.1.26)](https://github.com/google/skills/tree/main/plugins/cloud/google-cloud-developer), which ships **5 bundled core skills**, **1 always-on routing rule** (`google-cloud-discovery.md`), the **Developer Knowledge Remote MCP server**, and on-demand access to **241 catalog skills**:

### Antigravity (Workshop Example)
- In Antigravity 2.0, go to **Customizations > Marketplace**, search for **Google Cloud Developer**, and click **Add**, or run:
  ```bash
  agy plugin install google-cloud-developer
  ```
- Uses keyless Google credentials (`authProviderType: google_credentials`) out of the box.

### Claude Code
```bash
claude plugin marketplace add google/skills
claude plugin install google-cloud-developer@google-plugins
gcloud services enable developerknowledge.googleapis.com --project=YOUR_PROJECT_ID
export DEVELOPERKNOWLEDGE_API_KEY=YOUR_API_KEY
```

### Codex CLI
```bash
codex plugin marketplace add google/skills
codex plugin add google-cloud-developer@google-plugins
gcloud services enable developerknowledge.googleapis.com --project=YOUR_PROJECT_ID
export DEVELOPERKNOWLEDGE_API_KEY=YOUR_API_KEY
```
Add the Developer Knowledge MCP entry in `~/.codex/config.toml` (see the [upstream plugin README](https://github.com/google/skills/tree/main/plugins/cloud/google-cloud-developer#codex-cli) for the exact snippet).

### Corporate Firewall, Proxy, and Sandbox Notes (v1.1.26)
If participants run behind a corporate proxy or strict local sandbox, verify outbound HTTPS access to:
- `https://*.googleapis.com` and `https://developerknowledge.googleapis.com` (for `gcloud` and Developer Knowledge MCP)
- `https://docs.cloud.google.com` and `https://developers.google.com` (for official Markdown documentation pages)
- `https://raw.githubusercontent.com` and `https://api.github.com` (only needed at runtime when `finding-google-skills` fetches on-demand catalog skills into an auto-cleaned temporary folder)

> **Note on `CLOUDSDK_METRICS_ENVIRONMENT`:** In `v1.1.26`, the upstream plugin passes lightweight usage-attribution metadata during agent-executed `gcloud` and MCP calls (never inside generated application code or Terraform files). This is expected behavior.

---

## Running the Local Reference Tests (Zero Cloud Credentials Needed)

Every scenario's reference app includes a clean local dry-run fallback mode and an automated ASGI security test suite so you can verify everything on a fresh clone in under 30 seconds:

```bash
git clone https://github.com/rominirani/google-cloud-developer-plugin-workshop.git
cd google-cloud-developer-plugin-workshop
python3 -m venv .venv
source .venv/bin/activate
pip install fastapi uvicorn httpx pydantic python-multipart

# Scenario 1: Upload, MIME guard, filename sanitization, and XSS escaping
PYTHONPATH=scenarios/01-event-photo-wall python scenarios/01-event-photo-wall/test_scenario01.py

# Scenario 2: Order validation (422), private worker OIDC gate (403), and Pub/Sub push decode
PYTHONPATH=scenarios/02-tea-shop-order-queue python scenarios/02-tea-shop-order-queue/test_scenario02.py

# Scenario 3: Structured classification, dry-run sink, and simulated JSON error logging
PYTHONPATH=scenarios/03-feedback-classifier python scenarios/03-feedback-classifier/test_scenario03.py
```

---

## Official Links & References

- **Google Cloud Developer Plugin Source (`v1.1.26`):** [github.com/google/skills/tree/main/plugins/cloud/google-cloud-developer](https://github.com/google/skills/tree/main/plugins/cloud/google-cloud-developer)
- **Full Google Agent Skills Catalog (241 Skills):** [github.com/google/skills](https://github.com/google/skills)
- **Open Agent Plugins Specification:** [agent-plugins.org](https://agent-plugins.org/)
- **Official Hands-On Codelab (Antigravity):** [codelabs.developers.google.com/cloud-dev-plugin-agy](https://codelabs.developers.google.com/cloud-dev-plugin-agy)
- **Developer Knowledge MCP Docs:** [developers.google.com/knowledge/mcp](https://developers.google.com/knowledge/mcp)

## License

This workshop kit is licensed under the [Apache License 2.0](./LICENSE). All sample code uses placeholder identifiers (`YOUR_PROJECT_ID`) and is intended for learning and sandbox testing.
