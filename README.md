# Google Cloud Developer Plugin: 5-Part Series & Hands-On Workshop

A clean, zero-assumption learning kit for the open **Google Cloud Developer Plugin** ([`google-cloud-developer` v1.1.26](https://github.com/google/skills/tree/main/plugins/cloud/google-cloud-developer)).

It moves step by step from zero-assumption mental models and setup (Part 1), to five quick everyday GCP tasks (Part 3), to three full 100% serverless Google Cloud apps built from one plain-English upfront prompt each (Part 4), and finally to hardening a prototype for production using the Well-Architected Security skill and code-aware IAM checks (Part 5). Two optional tracks are included for readers going deeper: **Part 2** (*How the Plugin Works Under the Hood*) and **Part 6** (*Architecting FestPass From Day 1 With All 6 WAF Pillars*).

> **Works in any Agent Harness:** Everything in this repository follows the open [agent-plugins.org](https://agent-plugins.org/) specification. Google Antigravity is used as our live example, and every prompt and install step works in **Claude Code**, **Codex CLI**, and any other harness supporting open plugins.

> **Conducting this as a live workshop?** Start with the **[3-Hour Presenter Guide (`PRESENTER_GUIDE.md`)](./PRESENTER_GUIDE.md)** for a complete timed run-of-show, wait-time talking points, shorter 60/90-min cutdowns, and a live recovery cheatsheet.
>
> **Attending a live workshop and want to report an issue or share feedback?** Follow the 30-second setup in **[`WORKSHOP_FEEDBACK.md`](./WORKSHOP_FEEDBACK.md)** using the event code shared by your presenter.

---

## Repository Structure

```text
.
├── PRESENTER_GUIDE.md                    # Complete 3-hour workshop run-of-show, timing & recovery cheatsheet
├── WORKSHOP_FEEDBACK.md                  # 30-second participant instructions to report live workshop feedback (MCP + browser)
├── presentations/
│   ├── 00-starter-presentation/          # Deck 1: 15-slide (+ 1 appendix) starter & internals deck (Parts 1 & 2)
│   └── 01-workshop-scenarios-deck/       # Deck 2: 8-slide deck for the 3 real one-prompt cases (Part 4)
├── series/
│   ├── README.md                         # 5-Part Blog Series index (updated for v1.1.26)
│   ├── part-01-getting-started.md        # Part 1: Mental models, 60-sec setup, first-time gcloud/auth & 4 starter prompts
│   ├── part-02-under-the-hood.md         # Part 2 (Optional Reading): gcloud 30.67x benchmark, guardrails & live discovery
│   ├── part-03-everyday-gcp-tasks.md     # Part 3: 5 quick Day-1 tasks (GCS, BigQuery, static Cloud Run, Logging, IAM)
│   ├── part-04-three-real-apps-one-prompt-each.md  # Part 4: 3 real live-verified apps, 1 upfront prompt each
│   ├── part-05-waf-security-posture.md   # Part 5: Hardening Case 3 with WAF Security & Code/IAM posture checks ($0)
│   ├── part-06-waf-solution-architecture.md  # Part 6 (Optional Architect Track): Full 6-pillar WAF FestPass design & build
│   └── diagrams/                         # 9 editable SVGs + 2x Retina PNGs
└── scenarios/                            # Tested reference apps, step-by-step guides & local automated tests
    ├── 01-event-photo-wall/              # Case 1: Cloud Run + Private UBLA Bucket + Keyless IAM
    ├── 02-tea-shop-order-queue/          # Case 2: 2x Cloud Run (403 Wall) + Pub/Sub OIDC + Firestore + 5xx Alert
    ├── 03-feedback-classifier/           # Case 3: Cloud Run + Gemini 4 Hydrogen (global) + Partitioned BigQuery + Logging
    └── 04-festpass-waf-architecture/     # Optional Part 6: FestPass 6-pillar WAF Blueprint, Terraform IaC, Atomic Lock & DLQ
```

---

## 5-Part Blog Series (`v1.1.26`)

Read the full plain-English series verified live in Google Antigravity ([series/README.md](./series/README.md)):

1. **[Part 1: Getting Started with the Google Cloud Developer Plugin](./series/part-01-getting-started.md)**
2. **[Part 2: Inside the Google Cloud Developer Plugin: How Skills, Guardrails, and Live Discovery Work](./series/part-02-under-the-hood.md)** *(Optional / Additional Reading for Workshops)*
3. **[Part 3: Everyday Google Cloud With the Plugin: Storage, BigQuery, Cloud Run, Logging, and IAM](./series/part-03-everyday-gcp-tasks.md)**
4. **[Part 4: Three Real Google Cloud Apps, One Prompt Each](./series/part-04-three-real-apps-one-prompt-each.md)**
5. **[Part 5: From Prototype to Production: Reviewing Security Posture With the Well-Architected Skill](./series/part-05-waf-security-posture.md)**
6. **[Part 6: Designing and Building a Well-Architected App From Day 1 (FestPass)](./series/part-06-waf-solution-architecture.md)** *(Optional / Architect Track)*

---

## Presentations (2 Synced Decks)

| Order | Deck | Length | Live Google Slides | Offline PDF & Speaker Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Deck 1** | **Getting Started with the Google Cloud Developer Plugin** *(Parts 1 & 2)* | 15 slides + 1 appendix (~30 min incl. demo) | [Open in Google Slides](https://docs.google.com/presentation/d/1Z7bBrjBoNpQagzlk8TPVKm7cvyM1A4C3bArKfDdHTos/edit) | [Overview](./presentations/00-starter-presentation/README.md) / [slides.pdf](./presentations/00-starter-presentation/slides.pdf) / [SLIDE_BLUEPRINT.md](./presentations/00-starter-presentation/SLIDE_BLUEPRINT.md) |
| **Deck 2** | **3 Real Google Cloud Apps, 1 Prompt Each** *(Part 4)* | 8 slides (~30 to 45 min hands-on) | [Open in Google Slides](https://docs.google.com/presentation/d/1GavC4ius1FTgd9pW5tAiyB2U_ERd0m8IeABBNS40I48/edit) | [Overview](./presentations/01-workshop-scenarios-deck/README.md) / [slides.pdf](./presentations/01-workshop-scenarios-deck/slides.pdf) / [SLIDE_BLUEPRINT.md](./presentations/01-workshop-scenarios-deck/SLIDE_BLUEPRINT.md) |

---

## The 3 Real Cases (`scenarios/`)

Each scenario runs 100% serverless with `--max-instances=3` cost caps and zero downloaded JSON private keys. Every folder starts with the **1 Upfront Prompt** for quick runs and also includes a granular step-by-step runbook, an architecture diagram (`diagram.svg`), tested reference code, and automated local tests.

| Case | Scenario | Google Cloud Services Inferred by the Plugin | Key Plugin Skills Triggered | Reference Guide & Code |
| :--- | :--- | :--- | :--- | :--- |
| **01** | **Community Event Photo and Receipt Wall** | Cloud Run, Cloud Storage (UBLA + Public Access Prevention), Dedicated IAM Service Account | `google-cloud-recipe-auth`, `gcloud`, `cloud-run-basics`, `google-cloud-storage-bucket-architect` | [Open Case 1](./scenarios/01-event-photo-wall/README.md) |
| **02** | **Tea-Shop Order Intake and Kitchen Queue** | 2x Cloud Run (public `order-web` + private `kitchen-worker`), Pub/Sub (OIDC Push), Firestore, Cloud Monitoring (5xx Alert) | `retrieving-developer-knowledge`, `gcloud`, `google-cloud-solution-event-driven-decoupling`, `cloud-run-basics`, `cloud-run-alert-configuration` | [Open Case 2](./scenarios/02-tea-shop-order-queue/README.md) |
| **03** | **Customer Feedback Classifier and Live Log Detective** | Cloud Run, Gemini 4 Hydrogen (`gemini-4-hydrogen` via keyless Vertex AI `global`), BigQuery (Partitioned & Clustered), Cloud Logging | `retrieving-developer-knowledge`, `gcloud`, `gemini-api`, `bigquery-basics`, `bigquery-optimization`, `cloud-logging-query-generation`, `google-cloud-waf-security` (Part 5) | [Open Case 3](./scenarios/03-feedback-classifier/README.md) |
| **04** *(Optional)* | **FestPass Event Ticketing & Digital Pass Platform** *(Part 6 WAF Track)* | 2x Cloud Run (public checkout + private worker), Firestore (ACID Seat Lock), Pub/Sub (OIDC Push + Backoff + Dead-Letter Topic), GCS (Lifecycle Tiering), Monitoring 5xx Alert, Terraform IaC (+ toggleable Cloud Armor & CDN) | `google-cloud-solution-architecture` (`v1.0.10`) + all 6 `google-cloud-waf-*` pillar skills | [Open Part 6 Kit](./scenarios/04-festpass-waf-architecture/README.md) |

---

## Installing the Plugin (`v1.1.26`) Across Harnesses

Verified against the upstream [`google/skills` repository (`plugins/cloud/google-cloud-developer` v1.1.26)](https://github.com/google/skills/tree/main/plugins/cloud/google-cloud-developer), which ships **5 bundled core skills**, **1 always-on routing rule** (`google-cloud-discovery.md`), the **Developer Knowledge Remote MCP server**, and on-demand access to **241 catalog skills**:

### Antigravity (Live Example)
- In Antigravity, go to **Customizations > Marketplace**, search for **Google Cloud Developer**, and click **Add**, or run:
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

> **No `gcloud` installed yet on Claude Code or Codex CLI?** Skip the `gcloud services enable` line above so you do not hit `command not found: gcloud`. Enable the **Developer Knowledge API** directly in the browser ([console.cloud.google.com/apis/library/developerknowledge.googleapis.com](https://console.cloud.google.com/apis/library/developerknowledge.googleapis.com)), create your API key under **APIs & Services > Credentials**, export `DEVELOPERKNOWLEDGE_API_KEY`, and launch Claude Code or Codex CLI. Once inside, prompt *"Help me get started on Google Cloud"* and let the plugin install `gcloud` for you (with consent) and guide browser sign-in. *(Alternatively, launch Claude/Codex right after installing the plugin so the bundled onboarding skill installs `gcloud` first, then export `DEVELOPERKNOWLEDGE_API_KEY` and restart.)*

---

## Running the Local Reference Tests (Zero Cloud Credentials Needed)

Every reference app includes a clean local dry-run fallback mode and an automated ASGI test suite:

```bash
git clone https://github.com/rominirani/google-cloud-developer-plugin-workshop.git
cd google-cloud-developer-plugin-workshop
python3 -m venv .venv
source .venv/bin/activate
pip install fastapi uvicorn httpx pydantic python-multipart

# Case 1: Upload, MIME guard, filename sanitization, and XSS escaping
PYTHONPATH=scenarios/01-event-photo-wall python scenarios/01-event-photo-wall/test_scenario01.py

# Case 2: Order validation (422), private worker OIDC gate (403), and Pub/Sub push decode
PYTHONPATH=scenarios/02-tea-shop-order-queue python scenarios/02-tea-shop-order-queue/test_scenario02.py

# Case 3: Structured classification, dry-run sink, and simulated JSON error logging
PYTHONPATH=scenarios/03-feedback-classifier python scenarios/03-feedback-classifier/test_scenario03.py

# Optional Part 6 (FestPass): Concurrent last-seat atomic lock (201 + 409), idempotency, CSP nonce & DLQ drill
python scenarios/04-festpass-waf-architecture/test_festpass.py
```

---

## Official Links & References

- **Google Cloud Developer Plugin Source (`v1.1.26`):** [github.com/google/skills/tree/main/plugins/cloud/google-cloud-developer](https://github.com/google/skills/tree/main/plugins/cloud/google-cloud-developer)
- **Full Google Agent Skills Catalog (241 Skills):** [github.com/google/skills](https://github.com/google/skills)
- **Open Agent Plugins Specification:** [agent-plugins.org](https://agent-plugins.org/)
- **Official Hands-On Codelab (Antigravity):** [codelabs.developers.google.com/cloud-dev-plugin-agy](https://codelabs.developers.google.com/cloud-dev-plugin-agy)
- **Developer Knowledge MCP Docs:** [developers.google.com/knowledge/mcp](https://developers.google.com/knowledge/mcp)

## License

This kit is licensed under the [Apache License 2.0](./LICENSE). All sample code uses placeholder identifiers (`YOUR_PROJECT_ID`) and is intended for learning and sandbox testing.
