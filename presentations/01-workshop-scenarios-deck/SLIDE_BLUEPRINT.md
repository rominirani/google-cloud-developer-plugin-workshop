# Slide Blueprint: 3 Real Google Cloud Apps, 1 Prompt Each (Deck 2)

**Live Deck:** [Open in Google Slides](https://docs.google.com/presentation/d/1GavC4ius1FTgd9pW5tAiyB2U_ERd0m8IeABBNS40I48/edit)
**Offline PDF:** [`slides.pdf`](./slides.pdf)
**Companion Blog Post:** [Part 4: Three Real Google Cloud Apps, One Prompt Each](../../series/part-04-three-real-apps-one-prompt-each.md)
**Slide Count:** 8 slides (minimal prerequisites; assumes Deck 1 already installed the plugin and `gcloud`)

| Slide | Title | Flow & Key Takeaway |
| :---: | :--- | :--- |
| **1** | **3 Real Google Cloud Apps, 1 Prompt Each** | Minimal 2-item readiness (`YOUR_PROJECT_ID` + empty folder per case), 1 prompt + 2 or 3 Denylist confirmations, and jump cards to Cases 1, 2, and 3. |
| **2** | **Case 1 (What We Are Building): Community Event Photo and Receipt Wall** | Meetup volunteer upload wall story, 3-box visual flow (`Volunteer -> Cloud Run -> Private UBLA Bucket`), starting folder, and skills inferred automatically. |
| **3** | **Case 1: The 1 Upfront Prompt & What to Expect** | Exact plain-English upfront prompt (zero `gcloud` flags or API lists) paired side-by-side with live-verified outputs (`HTTP 200`, `uploads/`, `.sh` blocked with `400`, `0` static keys) + 1-line Denylist cleanup. |
| **4** | **Case 2 (What We Are Building): Tea-Shop Order Intake and Private Kitchen Queue** | Busy tea-shop counter-vs-kitchen story and 4-box visual flow (`order-web Public -> Pub/Sub OIDC -> kitchen-worker Private 403 -> Firestore READY`). |
| **5** | **Case 2: The 1 Upfront Prompt & What to Expect** | Exact plain-English upfront prompt paired with live proof (direct curl -> `HTTP 403`, Masala Chai order flips `RECEIVED -> READY` in ~4s, 5xx alert policy, `0` static keys across 3 SAs) + 1-line cleanup. |
| **6** | **Case 3 (What We Are Building): Customer Feedback Classifier and Live Log Detective** | Dual-row visual flow: Happy Path (`Review -> Cloud Run -> Gemini 4 Hydrogen -> Partitioned BigQuery`) and Ops Detective Path (`Simulate Error -> JSON Log -> gcloud logging read -> Root Cause`). |
| **7** | **Case 3: The 1 Upfront Prompt & What to Expect** | Exact plain-English upfront prompt paired with live proof (`from google import genai` via keyless Vertex AI `global`, `DAY`-partitioned BigQuery + `0 bytes` `--dry_run`, live `ERR-XXXXXX` Log Detective) + 1-line follow-ups. |
| **8** | **One Plain-English Prompt. Safe Production Habits.** | Recap of why 1 upfront prompt works, the 3 real gotchas caught live (`Cloud Run reserves /healthz -> use /health`, `--condition=None`, `Gemini 4 on Vertex AI -> location=global`), and clickable links to Deck 1 and GitHub. |
