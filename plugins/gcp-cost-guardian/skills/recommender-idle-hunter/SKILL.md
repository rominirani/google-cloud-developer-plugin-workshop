---
name: recommender-idle-hunter
description: >-
  Queries Google Cloud Recommender (Active Assist) for official dollar-quantified
  cost savings across idle static IPs, idle VMs, unattached persistent disks,
  idle or overprovisioned Cloud SQL instances, Cloud Run CPU allocation, and
  Cloud Storage Soft Delete. Read-only by default; delegates any deletion to
  explicit user approval via the gcloud Prohibited Operations Denylist.
---

# Recommender Idle Resource Hunter

Instead of writing fragile heuristics to guess whether a resource is idle, let Google Cloud's built-in **Recommender** (`recommender.googleapis.com`) surface ML-backed cost findings with projected monthly USD savings.

## Official Cost Recommender IDs

Verified live against `documents/docs.cloud.google.com/recommender/docs/recommenders`:

| Area | Recommender ID | Typical Location Scope |
| :--- | :--- | :--- |
| Idle Static External IP | `google.compute.address.IdleResourceRecommender` | `global` and active regions (e.g. `us-central1`) |
| Idle Compute VM | `google.compute.instance.IdleResourceRecommender` | Active zones (e.g. `us-central1-a`) |
| Unattached Persistent Disk | `google.compute.disk.IdleResourceRecommender` | Active zones / regions |
| Idle Cloud SQL Instance | `google.cloudsql.instance.IdleRecommender` | Active regions |
| Overprovisioned Cloud SQL | `google.cloudsql.instance.OverprovisionedRecommender` | Active regions |
| Cloud Run CPU Allocation | `google.run.service.CostRecommender` | Active Cloud Run regions |
| BigQuery Partition / Cluster | `google.bigquery.table.PartitionClusterRecommender` | BigQuery dataset location (`US`, `EU`, region) |
| Cloud Storage Soft Delete | `google.storage.bucket.SoftDeleteRecommender` | Bucket location |

## Step 1: Discover Active Locations First

Do not blindly loop across all 40 GCP regions. Inspect active regions/zones from existing resources first (for example, `gcloud compute addresses list`, `gcloud run services list`, or `gcloud sql instances list` with lean `--format`), and always check `--location=global` for global external IPs.

## Step 2: Query Recommendations with Projected USD Impact

Use lean table or JSON projections so context stays compact:

```bash
gcloud recommender recommendations list \
  --project=YOUR_PROJECT_ID \
  --location=global \
  --recommender=google.compute.address.IdleResourceRecommender \
  --format="table(name.basename(),recommenderSubtype,primaryImpact.category,primaryImpact.costProjection.cost.units,description)" \
  --quiet
```

Note that negative `units` (such as `-7`) represent estimated monthly USD savings (`$7/month` saved).

## Step 3: Present Plain-English Recommendations and Gate Actions

1. Group active findings by resource type, listing the exact resource name, location, recommended action (`DELETE_ADDRESS`, `STOP_VM`, `SNAPSHOT_AND_DELETE_DISK`, `SHUTDOWN_INSTANCE`), and projected monthly savings.
2. Warn clearly about irreversible actions (for example, deleting a static IP releases the IP address permanently; take a snapshot before deleting an unattached disk).
3. Stop and wait for explicit user approval before running any state-changing or delete command (enforced alongside `google-cloud-developer`'s `gcloud` Denylist).
