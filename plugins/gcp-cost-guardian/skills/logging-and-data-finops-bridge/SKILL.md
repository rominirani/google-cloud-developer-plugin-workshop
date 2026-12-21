---
name: logging-and-data-finops-bridge
description: >-
  Bridges cost triage findings for Cloud Logging, BigQuery, Cloud Storage, and
  Well-Architected Cost Optimization directly to Google's officially maintained
  on-demand skills in github.com/google/skills via google-cloud-developer's
  finding-google-skills skill, avoiding duplication and keeping playbooks current.
---

# Logging and Data FinOps Bridge

Do not duplicate Google's officially maintained FinOps skills inside a custom plugin. Instead, route cleanly through `google-cloud-developer`'s `finding-google-skills` skill so you always execute the latest upstream versions from `github.com/google/skills`.

## Routing Map

| Cost Leak Discovered in Triage | Official Catalog Skill to Fetch On Demand | What It Checks |
| :--- | :--- | :--- |
| Duplicate or noisy Cloud Logging sinks / buckets | `cloud-logging-finops` | Bucket retention, duplicate custom sinks alongside `_Default`, top-volume log streams, and copy-paste exclusion filters (`--billing-mode=none` works even without a BigQuery billing export). |
| Expensive or unpartitioned BigQuery queries/tables | `bigquery-optimization` | Missing `PARTITION BY` / `CLUSTER BY`, `--dry_run` byte estimates, `maximum_bytes_billed` caps, physical vs. logical storage billing, and slot editions. |
| Broad architecture spend & FinOps governance | `google-cloud-waf-cost-optimization` | Inform -> Optimize -> Operate FinOps lifecycle, Cloud Billing budgets, FinOps Hub, CUDs, and Cloud Storage lifecycle / Autoclass rules. |
| Artifact Registry cleanup policy failures | `artifact-registry-troubleshooting` | Diagnoses stuck cleanup policies, permission errors, and remote/virtual repository quirks. |

## Execution Workflow

1. Identify which domain the user selected from `finops-triage`.
2. Ask `finding-google-skills` (bundled in `google-cloud-developer`) to fetch the exact matching official `SKILL.md` from `github.com/google/skills/main/index.json` into a temporary directory.
3. Follow that freshly fetched skill in **read-only mode first**, report exact findings and estimated savings, and stop for explicit user confirmation before applying any exclusion filter, lifecycle rule, or table change.
