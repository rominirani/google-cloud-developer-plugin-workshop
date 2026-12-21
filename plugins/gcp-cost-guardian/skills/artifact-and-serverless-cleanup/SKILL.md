---
name: artifact-and-serverless-cleanup
description: >-
  Safely identifies and cleans unused Artifact Registry Docker images, old Cloud
  Run revisions, quiet Cloud Run services, and legacy container registry buckets
  while protecting cross-project image references, multi-arch manifest children,
  and recent rollback revisions. Delegates CLI syntax checks and Denylist gates
  to google-cloud-developer.
disable-model-invocation: true
---

# Artifact Registry and Serverless Safe Cleanup

This skill layers strict domain safety invariants (inspired by battle-tested community cleanup patterns such as `labnol/gcloud-cleanup`) cleanly on top of `google-cloud-developer`'s `gcloud` safety engine and Developer Knowledge MCP grounding.

Because deletions are permanent, `disable-model-invocation: true` ensures this skill runs **only** when the user explicitly asks for cleanup.

## Four Classification Labels

- **Live:** Any Cloud Run revision in a service's traffic list (including tagged 0% revisions), the latest ready or created revision, every image digest they reference (including child platform digests of a live multi-arch manifest list), and images referenced by Cloud Run Jobs, Cloud Functions, or App Engine versions.
- **Idle:** A Cloud Run revision that is not live. Always keep the **2 most recent idle revisions** (and their digests) for any service deployed in the last 30 days as safe rollbacks.
- **Unused:** A Docker image digest or legacy registry/build bucket not referenced by anything live or any kept rollback.
- **Quiet:** A Cloud Run service with 0 request logs in the last 30 days, **only** if `_Default` logging sink is confirmed enabled without request exclusions (otherwise mark it **Unknown**).

## Step 1: Read-Only Discovery and Safety Graph

1. Check enabled APIs per project (`artifactregistry`, `run`, `cloudfunctions`, `appengine`). Note if `container`, `compute`, `aiplatform`, or `dataflow` is enabled.
2. Build **one shared set of live image digests** across all scanned projects (a Cloud Run service in Project A can run an image stored in Project B).
3. List only `STANDARD_REPOSITORY` Docker repos in Artifact Registry (`gcloud artifacts repositories list` with lean `--format`). Skip `REMOTE_REPOSITORY` caches, `VIRTUAL_REPOSITORY` proxies, and `/cache` build cache packages.
4. For legacy buckets (`artifacts.<project>.appspot.com`, `<project>_cloudbuild`, `run-sources-*`), inspect each bucket's soft-delete duration (`soft_delete_policy.retentionDurationSeconds`). Never offer user-data buckets.
5. Check `_Default` sink status (`gcloud logging sinks describe _Default`) before checking 30-day request activity (`--freshness=30d --limit=1`) on Cloud Run services.
6. Search the active workspace for repository image paths (`-docker.pkg.dev/`, `gcr.io/`) so scripts or CI configs referencing an image are flagged before deletion.

## Step 2: Report and Stop for Explicit Approval

Present one numbered table per project with direct Console links from [`CONSOLE-LINKS.md`](./CONSOLE-LINKS.md), sorted into three buckets:

- **Clearly unused:** Idle revisions (beyond the 2 kept rollbacks) and unreferenced images in projects without GKE, Compute Engine, Vertex AI, or Dataflow.
- **Check first:** Images in projects running GKE/Compute/Vertex/Dataflow, `gcf-artifacts` for 1st-gen Functions, images matched in local code, and legacy GCR buckets.
- **Quiet services:** Listed separately with last deploy date (note that deleting a scale-to-zero service frees zero storage and may miss rare monthly jobs).

List every bucket on its own confirmation line with its soft-delete window (explicitly warning if soft delete is disabled). **Stop and wait for explicit numbered user approval.**

## Step 3: Re-Verify (TOCTOU) and Delete Approved Items

Right before deleting:

1. **Re-fetch live services, jobs, and digests** in case someone deployed while you were reviewing Step 2. Skip anything that became live.
2. Delete in safe order using `google-cloud-developer`'s `gcloud` guidelines (`--project`, `--region`, `--quiet`):
   - Approved idle Cloud Run revisions first (`gcloud run revisions delete`).
   - Approved quiet services (`gcloud run services delete`).
   - Approved image digests (`gcloud artifacts docker images delete <package>@<digest> --delete-tags --quiet`), skipping any child digest of a live multi-arch manifest list.
   - Approved legacy buckets (`gcloud storage rm -r --all-versions gs://<bucket> --quiet`).
3. Record every deleted resource into `./gcp-cleanup-<YYYYMMDD>.log`.

## Step 4: Post-Delete Health Check and Preventive Policy

1. Verify every remaining live Cloud Run service is `Ready` and compare recent `5xx` error logs before vs. after deletion.
2. Share recovery facts: deleted images/revisions/services cannot be restored; soft-deleted buckets require `gcloud storage restore gs://<bucket>#<generation>` followed by `gcloud storage restore 'gs://<bucket>/**' --async` (verify current syntax via Developer Knowledge MCP).
3. Offer to attach a preventive Artifact Registry cleanup policy using [`cleanup-policy.json`](./cleanup-policy.json) in **`--dry-run` mode first** (after confirming no live image is older than 30 days outside the 5 newest versions of its package):

```bash
gcloud artifacts repositories set-cleanup-policies REPO_NAME \
  --project=YOUR_PROJECT_ID \
  --location=REGION \
  --policy=cleanup-policy.json \
  --dry-run
```
