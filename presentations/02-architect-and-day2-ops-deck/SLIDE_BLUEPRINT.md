# Slide Blueprint: Deck 3 (Advanced Ops WAF & Solution Architecture)

- **Live Google Slides Deck:** [Advanced Ops (WAF) & Solution Architecture (Deck 3)](https://docs.google.com/presentation/d/1auNe4rBZ4hI41gDiygcFkqV42ZfMd19V4li_GeG5ooQ/edit)
- **Companion Blog Posts:** [`series/part-04-advanced-ops-waf.md`](../../series/part-04-advanced-ops-waf.md) and [`series/part-05-solution-architecture.md`](../../series/part-05-solution-architecture.md)
- **Slide Count:** 10 slides (~30 min, `$0` cloud spend)

| Slide | Theme | Title | Focus & Exact Prompts |
| :--- | :--- | :--- | :--- |
| **1** | Dark | Advanced Ops (WAF) & Solution Architecture | Hero framing Part 4 (WAF Financial Dashboard) and Part 5 (Media Analytics Solution Architecture), `$0` to run. |
| **2** | Dark | WAF Reviews on One Simple Workload | Introduces the single 50-employee Internal Financial Reporting Dashboard (Cloud Run Flask, Cloud SQL PostgreSQL, BigQuery, Cloud Storage PDFs). |
| **3** | Light | WAF Skills Are Interactive Cloud Consultants | 3-step consultant loop (Interview -> Product Mapping -> Checklist) + all 6 WAF pillar skills in `github.com/google/skills`. |
| **4** | Light | WAF Security Review: Financial Reporting Dashboard | Exact `google-cloud-waf-security` (`v1.0.3`) prompt + IAP, keyless SAs, Cloud SQL Private IP/Proxy, UBLA/CMEK & checklist. |
| **5** | Light | WAF Reliability Review: Uptime, HA & Backups | Exact `google-cloud-waf-reliability` (`v1.1.2`) prompt + SLOs, Cloud SQL HA + PITR backups, RTO/RPO drills, backoff & checklist. |
| **6** | Light | WAF Cost Review: Eliminate Off-Hours Idle Spend | Exact `google-cloud-waf-cost-optimization` (`v1.0.4`) prompt + scale-to-zero Cloud Run, Cloud SQL rightsizing, BigQuery partitioning, GCS lifecycles & checklist. |
| **7** | Dark | Solution Architecture From Scratch | Opener for `google-cloud-solution-architecture` (`v1.0.10`) + 5,000 articles/hr Media Analytics (`< $500/month`) brief. |
| **8** | Light | Four Phases With Built-In Human Approval Gates | Phase 1 strict Discovery (zero premature product bias) -> Phase 2 MCP-grounded Architecture -> Phase 3 `$0` Validation -> Phase 4 `solution-architecture-guide.md`. |
| **9** | Light | 100% Serverless Media Analytics Under $500/Month | Clean 5-node pipeline (Cloud Scheduler -> Cloud Run Job -> Pub/Sub + DLQ -> BigQuery + Gemini -> Looker BI) + live Phase 3 dry-run + `~$115-$240/mo` estimate. |
| **10** | Dark | Review Existing Apps. Architect New Ones Safely. | 2 copy-paste `$0` prompts + clickable links to Deck 1, Deck 2, 5-Part Series Repo, and `github.com/google/skills`. |
