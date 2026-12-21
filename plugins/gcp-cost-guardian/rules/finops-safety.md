---
trigger: always_on
description: Safety guardrails for Google Cloud cost triage and resource cleanup.
---

# FinOps and Resource Cleanup Safety Rules

This plugin is a companion to `google-cloud-developer`. Delegate CLI syntax checks (`gcloud help`), `--quiet` / `--project` scoping, field projection (`--format`), live official docs lookup (Developer Knowledge MCP), and the Prohibited Operations Denylist to `google-cloud-developer`.

Follow these five rules on every cost or cleanup request:

1. **Read-Only Discovery First:** Never delete, stop, resize, or modify any Google Cloud resource during discovery or triage. Never auto-enable a disabled Google Cloud API without asking first.
2. **Rank by Dollar Impact Before Acting:** Estimate monthly savings in USD (using Google Cloud Recommender projections, Cloud Billing exports, or list-price math) so the user fixes big leaks (idle IPs, idle databases, duplicate logging sinks) before tiny storage cleanups.
3. **Never Guess Blind Spots:** If a project runs Compute Engine, GKE, Vertex AI, or Dataflow, flag container images as "Check first" rather than "Clearly unused" unless those runtimes were explicitly audited.
4. **Re-Verify Before Deleting (TOCTOU Protection):** Right before executing approved deletions, re-fetch live references (active Cloud Run traffic revisions, multi-arch parent manifests, attached disks/IPs) in case a deployment happened while the user was reviewing the report.
5. **Leave an Audit Trail and Recovery Plan:** Write a local timestamped log (`gcp-cleanup-YYYYMMDD.log`) of every deleted item, report pre- vs. post-delete service health (`5xx` check), and show Cloud Storage soft-delete restore commands whenever a bucket is removed.
