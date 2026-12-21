---
name: finops-triage
description: >-
  Runs a fast, strictly read-only Google Cloud cost triage across a project to
  rank the top monthly dollar leaks before running any cleanup or optimization.
  Checks Google Cloud Recommender, Cloud Logging sinks, Artifact Registry
  storage, unattached disks and static IPs, and Cloud Run minimum instances.
  Use first whenever a user asks "Where am I wasting money on GCP?", "How do I
  cut my Google Cloud bill?", or "Audit my project for unused resources."
---

# FinOps Triage (Read-Only Front Door)

Always start cost work here so the user focuses on the highest-dollar leaks first instead of spending 15 minutes deleting pennies of storage while overlooking a larger ongoing charge.

## Prerequisites and Delegation

- Follow `google-cloud-developer`'s `gcloud` skill for every CLI command: validate flags via `gcloud help` if uncertain, pass `--project=YOUR_PROJECT_ID` and `--quiet`, and use targeted `--format` projections so output stays lean.
- Strictly **read-only**. Do NOT delete anything, change any sink, or enable disabled APIs during triage.

## Step 1: Check Active Project and Available Cost APIs

Run read-only checks to confirm the target project, billing status, and whether `recommender.googleapis.com` and `cloudasset.googleapis.com` are enabled:

```bash
gcloud billing projects describe YOUR_PROJECT_ID --format="yaml(billingEnabled)" --quiet
gcloud services list --enabled --project=YOUR_PROJECT_ID \
  --filter="config.name=recommender.googleapis.com OR config.name=cloudasset.googleapis.com OR config.name=artifactregistry.googleapis.com OR config.name=run.googleapis.com OR config.name=compute.googleapis.com OR config.name=sqladmin.googleapis.com" \
  --format="value(config.name)" --quiet
```

## Step 2: Run the 5-Signal Read-Only Cost Scan

Collect compact summaries across five common waste surfaces:

1. **Google Cloud Recommender (Dollar-Quantified Findings):** If `recommender.googleapis.com` is enabled, hand off to `recommender-idle-hunter` to pull active `COST` recommendations (idle static IPs, idle VMs, unattached disks, idle Cloud SQL, Cloud Run cost tips).
2. **Unused Static External IPs and Unattached Disks:** If `compute.googleapis.com` is enabled, check `gcloud compute addresses list --filter="status=RESERVED"` and `gcloud compute disks list --filter="-users:*"`.
3. **Duplicate or Broad Cloud Logging Sinks:** List buckets and sinks (`gcloud logging buckets list`, `gcloud logging sinks list`). Flag any custom sink with an empty filter running alongside `_Default` (duplicate ingestion).
4. **Artifact Registry and Legacy Bucket Bloat:** List standard Docker repositories (`gcloud artifacts repositories list --format="table(name.basename(),format,mode,location,sizeBytes)"`) and compute approximate monthly cost at ~$0.10/GB.
5. **Always-On Serverless Costs:** Check Cloud Run services with `--min` / `--min-instances > 0` or tagged revisions keeping containers warm.

## Step 3: Present the Ranked Top-5 Scorecard

Present a single plain-English table sorted from **highest estimated monthly USD savings to lowest**:

| Rank | Resource / Finding | Signal Source | Estimated Monthly Savings | Next Specialist Skill |
| :--- | :--- | :--- | :--- | :--- |
| 1 | *(e.g. Idle global static IP)* | Recommender (`DELETE_ADDRESS`) | ~$7/mo | `recommender-idle-hunter` |
| 2 | *(e.g. Unfiltered custom log sink)* | `gcloud logging sinks list` | Varies (up to 50% log spend) | `logging-and-data-finops-bridge` |
| 3 | *(e.g. 19 GB Artifact Registry)* | `gcloud artifacts repositories list` | ~$1.90/mo | `artifact-and-serverless-cleanup` |

Ask the user which numbered item(s) they want to investigate or clean up next. Stop there until they choose.
