# 5-Part Blog Series: Getting Started with the Google Cloud Developer Plugin

A plain-English, hands-on five-part blog series updated for **`google-cloud-developer` v1.1.26** and the **241-skill** live Google Agent Skills catalog (`github.com/google/skills`), with all outputs verified live inside Google Antigravity.

| Part | Title | Focus & Live Verifications | Read |
| :--- | :--- | :--- | :--- |
| **Part 1** | **Getting Started with the Google Cloud Developer Plugin** | Zero-assumption mental models (Agent Harness vs. Agent Plugin), 60-second setup across Antigravity / Claude Code / Codex CLI, and 4 safe starter prompts with live Developer Knowledge MCP citations. | [part-01-getting-started.md](./part-01-getting-started.md) |
| **Part 2** | **Inside the Google Cloud Developer Plugin: How Skills, Guardrails, and Live Discovery Work** | Plugin folder anatomy (`v1.1.26`), 4-step `gcloud` safety loop, live `30.67x` (`96.7%`) Cloud Run token-reduction benchmark, keyless auth ladder, and `finding-google-skills` `v1.2.0` ephemeral temp-dir fetching. | [part-02-under-the-hood.md](./part-02-under-the-hood.md) |
| **Part 3** | **Hands-On Scenarios: Putting Specific Google Cloud Skills to Work** | Cloud Run workload shapes, standalone BigQuery basics warm-up + least-privilege `jobUser` vs. `dataViewer`/`dataEditor` IAM split, plus 3 progressive 100% serverless projects exercising 12+ skills with verified local tests and Console checklists. | [part-03-hands-on-scenarios.md](./part-03-hands-on-scenarios.md) |
| **Part 4** | **Zero-Infra Day-2 Skill Workouts: Code-Aware IAM, Full WAF Triad, Logging FinOps, and Database Selection** | Live runs of `iam-helper-for-code-aware-access` (`analyzer.py` finding 19 `gapic_calls`), the full Well-Architected Triad (`google-cloud-waf-security` + `google-cloud-waf-reliability` + `google-cloud-waf-cost-optimization`) with consultant interview & checklist, `cloud-logging-finops` (catching a live duplicate sink), and `cloud-databases-onboarding`. | [part-04-day2-skill-workouts.md](./part-04-day2-skill-workouts.md) |
| **Part 5** | **From Ambiguous Idea to Validated Blueprint: The Google Cloud Solution Architecture Skill** | End-to-end 4-phase walkthrough of `google-cloud-solution-architecture` (`v1.0.10`) on a 5,000-articles/hour Media Analytics platform under $500/month: strict Phase 1 discovery, Developer Knowledge MCP-grounded serverless blueprint, live `$0` Phase 3 `gcloud help` + `bq --dry_run` validation, and Phase 4 packaging. | [part-05-solution-architecture.md](./part-05-solution-architecture.md) |

## Diagrams Included (`series/diagrams/`)

All nine diagrams are provided as both editable `.svg` sources and 2x Retina `.png` renders for clean GitHub and Medium publishing:

1. `01-harness-and-plugin-mental-model.png` (Part 1)
2. `02-gcloud-safety-loop-and-30x-benchmark.png` (Part 2)
3. `03-ondemand-skill-discovery-flow.png` (Part 2)
4. `04-scenario-01-photo-wall.png` (Part 3)
5. `05-scenario-02-tea-shop-queue.png` (Part 3)
6. `06-scenario-03-feedback-classifier.png` (Part 3)
7. `07-day2-audit-skills-map.png` (Part 4)
8. `08-solution-architecture-4-phases.png` (Part 5)
9. `09-media-analytics-solution-blueprint.png` (Part 5)
