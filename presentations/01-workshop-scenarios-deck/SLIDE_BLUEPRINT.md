# Slide Blueprint: Deck 2 (Intermediate Skills in Action)

- **Live Google Slides Deck:** [Intermediate Skills in Action: Auth, BigQuery & Cloud Run](https://docs.google.com/presentation/d/1NcUKFA33mDa_HIKd9w6ZfwiHxhagMjSlUNKrqif46Zc/edit)
- **Companion Blog Post:** [`series/part-03-intermediate-skills-in-action.md`](../../series/part-03-intermediate-skills-in-action.md)
- **Slide Count:** 10 slides (~25 min hands-on)

| Slide | Theme | Title | Focus & Exact Prompts |
| :--- | :--- | :--- | :--- |
| **1** | Dark | Intermediate Skills in Action: Auth, BigQuery & Cloud Run | Empty-folder promise; 3 stacked preview cards (Auth, BigQuery, Cloud Run). |
| **2** | Light | Zero Manual Skill Installs. Purely Prompt-Driven. | 4-step flow showing `recipe-auth` (bundled), `bigquery-basics` & `cloud-run-basics` (fetched on demand), and `gcloud` Denylist cleanup. |
| **3** | Light | Verify Auth & Keyless Cloud Run -> BigQuery IAM | Prompts 1 & 2: verify active auth + keyless Service Account split (`roles/bigquery.jobUser` + `roles/bigquery.dataViewer`). |
| **4** | Dark | BigQuery in Action: Dataset, Sample Data & SQL | Opener for `bigquery-basics` (`v1.0.4`): `skills_tutorial.web_analytics` + 10 rows. |
| **5** | Light | Three Natural-Language Prompts for BigQuery | Exact Prompts 3, 4, and 5 (create dataset, create table + 10 rows, `--dry_run` average session duration by page). |
| **6** | Dark | Cloud Run in Action: Build & Deploy `text-analyzer-api` | Opener for `cloud-run-basics` (`v1.2.1`): `GET /`, `GET /health`, `POST /analyze`. |
| **7** | Light | Generate, Containerize & Deploy in Two Prompts | Exact Prompts 6 & 7 (3-endpoint Flask app + optimized Dockerfile & deploy) + live `curl` test response. |
| **8** | Light | Verify What the Plugin Built in Google Cloud Console | 3-card Console check: BigQuery Studio Preview, Cloud Run Services, IAM Keys (`0 keys`). |
| **9** | Light | Clean Up Safely Without Surprise Deletions | Exact Prompt 8 cleanup + watching the `gcloud` Prohibited Operations Denylist pause for explicit confirmation. |
| **10** | Dark | Simple Prompts. Safe Cloud Execution. | Recap + pointer to optional bonus `scenarios/01-03` + clickable links to Deck 1, Deck 3, Repo, and Official Codelab. |
