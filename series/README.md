# 5-Part Blog Series: Getting Started with the Google Cloud Developer Plugin

A simple, plain-English five-part blog series built around **`google-cloud-developer` v1.1.26** and the **241-skill** live Google Agent Skills catalog (`github.com/google/skills`), with every command and application verified live in Google Antigravity.

| Part | Title | What It Covers | Read |
| :--- | :--- | :--- | :--- |
| **Part 1** | **Getting Started with the Google Cloud Developer Plugin** | Zero-assumption mental models (Agent Harness vs. Agent Plugin), 60-second setup across harnesses, first-time `gcloud` and login clarity, and 4 safe starter prompts. | [part-01-getting-started.md](./part-01-getting-started.md) |
| **Part 2** *(Optional / Additional Reading)* | **Inside the Google Cloud Developer Plugin: How Skills, Guardrails, and Live Discovery Work** | Plugin folder anatomy (`v1.1.26`), 4-step `gcloud` safety loop, live `30.67x` (`96.7%`) Cloud Run token-reduction benchmark, keyless auth ladder, and `finding-google-skills` `v1.2.0` ephemeral fetching. Great as take-home reading after a live workshop. | [part-02-under-the-hood.md](./part-02-under-the-hood.md) |
| **Part 3** | **Everyday Google Cloud With the Plugin: Storage, BigQuery, Cloud Run, Logging, and IAM** | Five quick Day-1 tasks (`Prompt -> What to Expect -> What to Check`): private UBLA GCS bucket, BigQuery `--dry_run` SQL, static Nginx site on Cloud Run, compact 5-line Cloud Logging table, and IAM + Denylist cleanup. | [part-03-everyday-gcp-tasks.md](./part-03-everyday-gcp-tasks.md) |
| **Part 4** | **Three Real Google Cloud Apps, One Prompt Each** | One plain-English upfront prompt per scenario across 3 live-verified serverless apps: Event Photo Wall, Tea-Shop Order & Private Kitchen Queue, and Feedback Classifier (Gemini 4 Hydrogen on Vertex AI `global`) & Live Log Detective. | [part-04-three-real-apps-one-prompt-each.md](./part-04-three-real-apps-one-prompt-each.md) |
| **Part 5** | **From Prototype to Production: Reviewing Security Posture With the Well-Architected Skill** | Hardening Case 3 at \$0 spend using `google-cloud-waf-security` (`v1.0.3`), code-aware least-privilege IAM scanning (`iam-helper-for-code-aware-access`), and read-only `gcloud` project posture checks. | [part-05-waf-security-posture.md](./part-05-waf-security-posture.md) |
| **Part 6** *(Optional / Architect Track)* | **Designing and Building a Well-Architected App From Day 1 (FestPass)** | Pairing `google-cloud-solution-architecture` (`v1.0.10`) with all six `google-cloud-waf-*` skills to catch requirement contradictions upfront, generate Terraform IaC (`enable_production_edge` toggle), and live-verify atomic last-seat locks, idempotency, Pub/Sub DLQ recovery, GCS lifecycle rules, and cost labels. | [part-06-waf-solution-architecture.md](./part-06-waf-solution-architecture.md) |

## Diagrams Included (`series/diagrams/`)

All nine diagrams are provided as both editable `.svg` sources and 2x Retina `.png` renders for clean GitHub and Medium publishing:

1. `01-harness-and-plugin-mental-model.png` (Part 1)
2. `02-gcloud-safety-loop-and-30x-benchmark.png` (Part 2)
3. `03-ondemand-skill-discovery-flow.png` (Part 2)
4. `04-everyday-gcp-5-tasks.png` (Part 3)
5. `05-case1-event-photo-wall.png` (Part 4, Case 1)
6. `06-case2-tea-shop-queue.png` (Part 4, Case 2)
7. `07-case3-feedback-log-detective.png` (Part 4, Case 3)
8. `08-waf-hardening-case3.png` (Part 5)
9. `09-festpass-waf-architecture.png` (Optional Part 6)
