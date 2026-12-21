# 4-Part Blog Series: Getting Started with the Google Cloud Developer Plugin

A plain-English, hands-on four-part blog series updated for **`google-cloud-developer` v1.1.26** and the **241-skill** live Google Agent Skills catalog (`github.com/google/skills`), with all outputs verified live inside Google Antigravity.

| Part | Title | Focus & Live Verifications | Read |
| :--- | :--- | :--- | :--- |
| **Part 1** | **Getting Started with the Google Cloud Developer Plugin** | Zero-assumption mental models (Agent Harness vs. Agent Plugin), 60-second setup across Antigravity / Claude Code / Codex CLI, and 4 safe starter prompts with live Developer Knowledge MCP citations. | [part-01-getting-started.md](./part-01-getting-started.md) |
| **Part 2** | **Inside the Google Cloud Developer Plugin: How Skills, Guardrails, and Live Discovery Work** | Plugin folder anatomy (`v1.1.26`), 4-step `gcloud` safety loop, live `30.67x` (`96.7%`) Cloud Run token-reduction benchmark, keyless auth ladder, and `finding-google-skills` `v1.2.0` ephemeral temp-dir fetching. | [part-02-under-the-hood.md](./part-02-under-the-hood.md) |
| **Part 3** | **Hands-On Scenarios: Putting Specific Google Cloud Skills to Work** | 3 progressive 100% serverless projects (Photo Wall, Tea-Shop Queue, Feedback Classifier + Live Log Detective) exercising 12+ skills with verified local ASGI tests, BigQuery `--dry_run`, and Console checklists. | [part-03-hands-on-scenarios.md](./part-03-hands-on-scenarios.md) |
| **Part 4** | **Zero-Infra Day-2 Skill Workouts: Code-Aware IAM, WAF Reviews, Logging FinOps, and Database Selection** | Live runs of `iam-helper-for-code-aware-access` (`analyzer.py` finding 19 `gapic_calls`), `google-cloud-waf-security` + `cost-optimization`, `cloud-logging-finops` (catching a live duplicate sink), and `cloud-databases-onboarding`. | [part-04-day2-skill-workouts.md](./part-04-day2-skill-workouts.md) |
| **Part 5 (Bonus)** | **From One Good Prompt to Your Own Google Cloud Cost Plugin** | Teaches the Prompt -> Skill -> Companion Plugin mindset using live Recommender (`$7/mo` idle IP), Logging duplicate sink, and Artifact Registry (19.4 GB) triage, culminating in [`plugins/gcp-cost-guardian`](../plugins/gcp-cost-guardian/README.md). | [part-05-from-prompts-to-finops-plugin.md](./part-05-from-prompts-to-finops-plugin.md) |

## Diagrams Included (`series/diagrams/`)

All seven diagrams are provided as both editable `.svg` sources and 2x Retina `.png` renders for clean GitHub and Medium publishing:

1. `01-harness-and-plugin-mental-model.png` (Part 1)
2. `02-gcloud-safety-loop-and-30x-benchmark.png` (Part 2)
3. `03-ondemand-skill-discovery-flow.png` (Part 2)
4. `04-scenario-01-photo-wall.png` (Part 3)
5. `05-scenario-02-tea-shop-queue.png` (Part 3)
6. `06-scenario-03-feedback-classifier.png` (Part 3)
7. `07-day2-audit-skills-map.png` (Part 4)
8. `08-prompt-to-skill-to-plugin-ladder.png` (Part 5)
9. `09-triage-first-finops-plugin-architecture.png` (Part 5)
