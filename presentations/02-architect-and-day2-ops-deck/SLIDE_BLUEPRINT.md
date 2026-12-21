# Slide Blueprint: Deck 3 (Architects & Day-2 Ops)

- **Live Google Slides Deck:** [Architects & Day-2 Ops with the Google Cloud Developer Plugin](https://docs.google.com/presentation/d/1ti6W2jKiRLjkKOeGRunqmgSp70Y00lH2nZ-VhY0VmgM/edit)
- **Companion Deck 1 (Starter):** [Getting Started with the Google Cloud Developer Plugin](https://docs.google.com/presentation/d/1Z7bBrjBoNpQagzlk8TPVKm7cvyM1A4C3bArKfDdHTos/edit)
- **Companion Deck 2 (Hands-On Scenarios):** [Hands-On Workshop: 3 Google Cloud Scenarios](https://docs.google.com/presentation/d/1GavC4ius1FTgd9pW5tAiyB2U_ERd0m8IeABBNS40I48/edit)
- **Companion Blog Posts:** [`series/part-04-day2-skill-workouts.md`](../../series/part-04-day2-skill-workouts.md) and [`series/part-05-solution-architecture.md`](../../series/part-05-solution-architecture.md)
- **Slide Count:** 12 slides (Dark openers + Light content + Dark closing rhythm)

---

## Slide-by-Slide Map

| Slide | Theme | Title | Core Concept & Live Proof |
| :--- | :--- | :--- | :--- |
| **1** | Dark | Architects & Day-2 Ops with the Google Cloud Developer Plugin | Sets scope across Track A (Part 4 Day-2 Audits) and Track B (Part 5 Solution Architecture), $0 spend during design/audit. |
| **2** | Light | Two Workflows Every Architect Runs Weekly | Contrasts Track A (audit existing repo/project) vs. Track B (greenfield brief + budget cap). |
| **3** | Dark | Four Zero-Infra Day-2 Skill Workouts | Track A opener listing Code-Aware IAM, Full WAF Triad, Logging FinOps, and Database Matrix. |
| **4** | Light | Prove Least-Privilege IAM From Actual Source Code | `iam-helper-for-code-aware-access` (`v0.1.1`) Jedi `analyzer.py` -> 19 real `gapic_calls` + `PROVENANCE_IMPLICIT` + real `.venv` gotcha. |
| **5** | Light | WAF Skills Act as a Structured Cloud Consultant | Full WAF Triad (`security` `v1.0.3` + `reliability` `v1.1.2` + `cost-optimization` `v1.0.4`) interactive interview + all 6 WAF skills in catalog. |
| **6** | Light | Reliability Gaps Caught Before Production Launch | Concrete Scenario 2 & 3 Reliability findings (SLO, single-region RTO/RPO, Pub/Sub DLQ, Vertex AI backoff) + Validation Checklist. |
| **7** | Light | Stop Quiet Log Waste & Choose the Right Database | Live `cloud-logging-finops` (`v1.0.3`) catch of duplicate unfiltered sink `s1` + `cloud-databases-onboarding` (`v1.0.3`) Tea-Shop scaling matrix. |
| **8** | Dark | From Ambiguous Brief to Validated Blueprint | Track B opener introducing `google-cloud-solution-architecture` (`v1.0.10`) and the 5,000 articles/hr Media Analytics (< $500/mo) brief. |
| **9** | Light | Four Structured Phases With Hard Human Approval Gates | Phase 1 Discovery (zero premature product bias) -> Phase 2 MCP-Grounded Architecture -> Phase 3 Dry-Run Validation -> Phase 4 Package. |
| **10** | Light | 100% Serverless Media Analytics Pipeline Under $500/Month | Grounded Phase 2 blueprint: Cloud Scheduler -> Cloud Run Job -> Pub/Sub (+ DLQ + Native BQ sub) -> BigQuery + Gemini -> Looker Studio (~$115-$240/mo). |
| **11** | Light | Dry-Run Every Command & Query Before Provisioning | Live Antigravity Phase 3 dry-run (`gcloud help` flags + `bq --dry_run` 0 bytes billed) + Phase 3.2 runtime gate + Phase 4 `solution-architecture-guide.md`. |
| **12** | Dark | Audit Today. Architect Smarter Tomorrow. | Two copy-paste Monday Morning Architect Prompts + clickable links to Deck 1, Deck 2, 5-Part Series Repo, and `github.com/google/skills`. |
