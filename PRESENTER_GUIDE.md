# Presenter Guide: Conducting a 3-Hour Hands-On Workshop

A practical run-of-show for speakers, Developer Advocates, GDEs, and community organizers delivering the **Google Cloud Developer Plugin (`google-cloud-developer` v1.1.26)** hands-on workshop.

Everything you need is linked in this repository:
- **Deck 1 (Starter Guide, 15 slides + 1 appendix):** [Google Slides](https://docs.google.com/presentation/d/1Z7bBrjBoNpQagzlk8TPVKm7cvyM1A4C3bArKfDdHTos/edit) | [Offline PDF](./presentations/00-starter-presentation/slides.pdf) | [Speaker Notes](./presentations/00-starter-presentation/SLIDE_BLUEPRINT.md) *(For workshops, present **Slides 1 to 5** and **10 to 13**; keep **Slides 6 to 9** and **Slide 16** optional for Q&A or deep-dive interest.)*
- **Deck 2 (3 Real Apps, 1 Prompt Each, 8 slides):** [Google Slides](https://docs.google.com/presentation/d/1GavC4ius1FTgd9pW5tAiyB2U_ERd0m8IeABBNS40I48/edit) | [Offline PDF](./presentations/01-workshop-scenarios-deck/slides.pdf) | [Speaker Notes](./presentations/01-workshop-scenarios-deck/SLIDE_BLUEPRINT.md)
- **Written Guides:** [series/README.md](./series/README.md) *(Hands-on core: Parts 1, 3, 4, and 5; **[Part 2: Under the Hood](./series/part-02-under-the-hood.md)** and **[Part 6: Full 6-Pillar WAF Architecture (FestPass)](./series/part-06-waf-solution-architecture.md)** are optional additional reading / architect tracks.)*
- **Tested Reference Apps & Local Tests:** [`scenarios/01-event-photo-wall`](./scenarios/01-event-photo-wall/README.md), [`scenarios/02-tea-shop-order-queue`](./scenarios/02-tea-shop-order-queue/README.md), [`scenarios/03-feedback-classifier`](./scenarios/03-feedback-classifier/README.md), and optional [`scenarios/04-festpass-waf-architecture`](./scenarios/04-festpass-waf-architecture/README.md)
- **Live Participant Feedback Instructions:** [`WORKSHOP_FEEDBACK.md`](./WORKSHOP_FEEDBACK.md) (30-second Remote MCP + browser screenshot setup; share today's `<EVENT_CODE>` on Slide 1)

---

## 1. Pre-Session Prep (Send Attendees 24 Hours Before)

Attendees do **not** have to install `gcloud` manually just to use the plugin. If someone arrives with only an Agent Harness and the `google-cloud-developer` plugin, prompting *"Help me get started on Google Cloud"* lets the plugin check `which gcloud`, ask explicit confirmation (per its Denylist), install `gcloud` for them, and guide them to run browser sign-in (`gcloud auth login` and `gcloud auth application-default login`).

For **large live workshops (25+ people on shared venue Wi-Fi)**, sending this short checklist ahead of time is an optional time-saver so 50 laptops are not downloading the ~150 MB Google Cloud SDK simultaneously during Act 1:

1. **A sandbox Google Cloud project (`YOUR_PROJECT_ID`)** with billing enabled (avoid production projects).
2. **Their preferred Agent Harness installed:** Google Antigravity (used as our live stage example), Claude Code, or Codex CLI.
3. **Optional Wi-Fi time-saver (`gcloud` pre-installed & signed in):** If you want to skip the live SDK download on conference Wi-Fi, install `gcloud` ahead of time and run:
   ```bash
   gcloud auth login
   gcloud auth application-default login
   gcloud config set project YOUR_PROJECT_ID
   ```
   *(If an attendee skips this step, no problem: the plugin can install `gcloud` for them with consent during Act 1, and only the browser OAuth click needs the human. **Claude Code / Codex CLI attendees without `gcloud`:** have them enable the Developer Knowledge API directly in Cloud Console at `console.cloud.google.com/apis/library/developerknowledge.googleapis.com` when creating `DEVELOPERKNOWLEDGE_API_KEY`, rather than running `gcloud services enable` in their shell before launching their harness.)*
4. **This repo bookmarked** (`github.com/rominirani/google-cloud-developer-plugin-workshop`) for copy-paste prompts and fallback code.

### Presenter Pre-Flight Checklist (15 Minutes Before Doors Open)
- [ ] Run `gcloud config get-value project` in your own terminal to confirm you are on a clean sandbox project.
- [ ] Open two browser tabs ready to share: **Google Cloud Console** (`console.cloud.google.com`) and the live **GitHub repo**.
- [ ] Open **Deck 1** and **Deck 2** in presenter mode (or download the offline PDFs as a backup).
- [ ] Keep **Deck 1, Slides 6 to 9 & Slide 16** (how the plugin works under the hood and the `30.67x` CLI token-reduction benchmark) handy as optional Q&A backup if attendees ask about internals.
- [ ] Verify outbound HTTPS access on venue Wi-Fi to `googleapis.com`, `docs.cloud.google.com`, and `raw.githubusercontent.com`.
- [ ] *(Optional)* Share [`WORKSHOP_FEEDBACK.md`](./WORKSHOP_FEEDBACK.md) plus today's `<EVENT_CODE>` in room chat so attendees can submit issues or screenshots directly from their Agent Harness.

---

## 2. The "Watch Then Do" Workshop Cadence

Never explain new architecture concepts *while* attendees are typing prompts or waiting on builds. Follow three short beats for every hands-on block:

1. **Eyes on Screen (2 min):** Show the **What We Are Building** slide first so everyone understands the everyday problem and architecture.
2. **Paste & Predict (1 min):** Show the prompt, ask the room *"What do you predict the plugin will do or stop to ask?"*, then let everyone paste and hit Enter.
3. **Narrate the Wait & Sync (3 to 5 min):** While Cloud Run containers build (~60 to 90 seconds), narrate what the plugin is doing behind the scenes (fetching skills, avoiding JSON keys, applying `--max-instances=3`), then run an **Audience Sync Checkpoint** (*"Give me a thumbs up or drop your URL in chat when you see..."*).

---

## 3. Complete 3-Hour Run-of-Show (180 Minutes)

| Time | Block | Deck / Material | What Attendees Do & Sync Checkpoint |
| :--- | :--- | :--- | :--- |
| **0:00 to 0:25** *(25 min)* | **Act 1: Kickoff, Mental Models & Setup** | **Deck 1** (**Slides 1 to 5**, then **10 to 13**) + [Part 1](./series/part-01-getting-started.md) | Learn Harness vs. Plugin and cross-harness portability, watch a quick 5-min stage demo, install `google-cloud-developer`, and run 1 or 2 starter prompts (Slide 13). Anyone without `gcloud` runs *"Help me get started on Google Cloud"* so the plugin installs `gcloud` with consent and guides browser OAuth login. *(Skip Slides 6 to 9 during live kickoff; share [Part 2](./series/part-02-under-the-hood.md) as optional reading.)* **Checkpoint:** Everyone gets a live docs answer or active project check. |
| **0:25 to 0:55** *(30 min)* | **Act 2: Warm-Up Lab (Everyday GCP)** | [Part 3](./series/part-03-everyday-gcp-tasks.md) (screen + chat; no extra slides) | Run 5 bite-sized tasks (`Prompt -> What to Expect -> What to Check`): private UBLA GCS bucket, BigQuery `96B` `--dry_run` query, static Nginx site on Cloud Run (`/health`), compact 5-line Cloud Logging table, and IAM + Denylist cleanup. **Checkpoint:** Attendees share their live static Cloud Run URL in chat. |
| **0:55 to 1:10** *(15 min)* | **Coffee Break** | None | Keep Part 3 link on screen for anyone catching up. |
| **1:10 to 1:35** *(25 min)* | **Act 3A: Case 1 (Event Photo & Receipt Wall)** | **Deck 2** (Slides 1 to 3) + [Part 4](./series/part-04-three-real-apps-one-prompt-each.md) | Paste the **1 Upfront Prompt** in an empty folder. Approve 2 to 3 Denylist prompts. Verify private UBLA bucket, `0` keys in IAM, valid `.txt` upload, and HTTP `400` block on `.sh`. **Checkpoint:** Confirm `0` keys under IAM Service Accounts. |
| **1:35 to 2:00** *(25 min)* | **Act 3B: Case 2 (Tea-Shop Order & Private Kitchen Queue)** | **Deck 2** (Slides 4 to 5) + [Part 4](./series/part-04-three-real-apps-one-prompt-each.md) | Paste the **1 Upfront Prompt** to deploy public `order-web`, private `kitchen-worker`, Pub/Sub OIDC push, Firestore, and 5xx alert. **High-energy checkpoint:** Direct `curl` to `kitchen-worker` returns **HTTP `403`**, and a Masala Chai order flips `RECEIVED -> READY` in Firestore (~4s). |
| **2:00 to 2:25** *(25 min)* | **Act 3C: Case 3 (Feedback Classifier & Live Log Detective)** | **Deck 2** (Slides 6 to 7) + [Part 4](./series/part-04-three-real-apps-one-prompt-each.md) | Paste the **1 Upfront Prompt** using **Gemini 4 Hydrogen** (`gemini-4-hydrogen` on Vertex AI `global`, `google-genai>=3.8.0`) + partitioned BigQuery (`--dry_run`). **Finale checkpoint:** Click **Simulate Error**, wait 15s, and run the 1-line Log Detective prompt to isolate `ERR-XXXXXX`. |
| **2:25 to 2:45** *(20 min)* | **Act 4: Hardening for Production (WAF Security & IAM Posture, $0)** | [Part 5](./series/part-05-waf-security-posture.md) (walk through live on Case 3) | Run `google-cloud-waf-security` on Case 3, answer the agent's consultant questions (public abuse, `customer_email` PII, Gemini SAIF), review the prioritized checklist, and run `iam-helper-for-code-aware-access` + read-only `gcloud` posture checks. **Checkpoint:** Compare prototype vs. P0/P1 production fixes. |
| **2:45 to 3:00** *(15 min)* | **Act 5: Group Cleanup, Live Gotchas & Q&A** | **Deck 2** (Slide 8) + Optional **Deck 1** (Slides 6 to 9, 16) | Run the 1-line cleanup prompts together so **zero billable resources** remain. Highlight the 3 live gotchas on Deck 2 Slide 8, share [Part 2](./series/part-02-under-the-hood.md) as optional take-home reading for anyone curious about internals, and open the floor for Q&A. |

### Optional Tracks & Additional Reading (Take-Home / Q&A)
Workshop participants do **not** need to study plugin internals or full multi-pillar Terraform blueprints during the 3-hour session. Share these two optional tracks at wrap-up:
- **[Part 2: How the Plugin Works Under the Hood](./series/part-02-under-the-hood.md)** + **Deck 1, Slides 6 to 9 & Slide 16:** For developers who want to inspect the `v1.1.26` folder layout, the 4-step `gcloud` safety loop, the `30.67x` token-reduction benchmark, or how `finding-google-skills` fetches from the 241-skill catalog. (Jump to Deck 1 Slides 6 to 9 or Slide 16 during Q&A if anyone asks *"How does it work?"*.)
- **[Part 6 (Architect Track): Full 6-Pillar WAF Design & Build (FestPass)](./series/part-06-waf-solution-architecture.md)** + [`scenarios/04-festpass-waf-architecture/`](./scenarios/04-festpass-waf-architecture/README.md): For architects and team leads who want to see `google-cloud-solution-architecture` (`v1.0.10`) + all six `google-cloud-waf-*` skills catch requirement contradictions upfront, generate Terraform IaC (with toggleable Cloud Armor & Cloud CDN), and live-verify atomic last-seat locking, idempotency, Pub/Sub Dead-Letter Topic recovery, and GCS lifecycle tiering.

---

## 4. Wait-Time Narration Ideas (During 60-Second Cloud Run Deploys)

Use container build time to reinforce key habits instead of letting the room go quiet:
- **During Case 1 deploy:** Point out that the prompt never mentioned Cloud Run, Cloud Storage, UBLA, or `roles/storage.objectUser`. Explain how `finding-google-skills` fetched `google-cloud-storage-bucket-architect` and `cloud-run-basics` into an auto-cleaned temporary folder.
- **During Case 2 deploy:** Explain why the agent deployed private `kitchen-worker` *before* creating the Pub/Sub push subscription (Pub/Sub needs the live HTTPS URL to configure authenticated OIDC push).
- **During Case 3 deploy:** Highlight two AI-specific wins: importing the current `from google import genai` SDK (never deprecated `google-generativeai`) and calling `gemini-4-hydrogen` over keyless Vertex AI on `location="global"` so zero static `GEMINI_API_KEY` secrets exist.

---

## 5. Adapting to Shorter Time Slots

| Session Length | What to Present |
| :--- | :--- |
| **30-min Conference Talk** | **Deck 1 only** (Slides 1 to 15 including how the plugin works, live 5-min demo, Slide 16 in Q&A). |
| **60-min Meetup / Webinar** | **Deck 1** (Slides 1 to 5 & 10 to 13, 20 min) + **Part 3 Warm-Up** (30 min live) OR **Case 1** from **Deck 2** (30 min) + Q&A (10 min). Keep Part 2 as optional reading. |
| **90-min Hands-On Lab** | **Deck 1** (Slides 1 to 5 & 10 to 13, 20 min) + **Deck 2: Case 1 & Case 3** (55 min; covers Storage, Cloud Run, IAM, Gemini 4 Hydrogen, BigQuery, and Cloud Logging) + Cleanup & Q&A (15 min). Leave Part 2, Case 2, and Part 5 as optional take-home guides. |
| **3-Hour Full Workshop** | Full 5-Act agenda above (Parts 1, 3, 4, and 5 live + both slide decks; Part 2 optional additional reading). |

---

## 6. Live Gotchas & Recovery Cheatsheet

Keep these four practical fixes handy if any attendee hits a snag:

1. **Cloud Run returns Google 404 on `/healthz`:** Google Frontend reserves `/healthz` on `*.run.app` URLs. Tell attendees to test `/` or `/health` instead.
2. **`gcloud projects add-iam-policy-binding --quiet` asks for a condition:** On projects that already have conditional IAM bindings, add `--condition=None` (or ask the agent to retry with `--condition=None`).
3. **Vertex AI returns `404` on `gemini-4-hydrogen`:** Latest Gemini 4 and Gemini 3.x models on Vertex AI run on `GOOGLE_CLOUD_LOCATION=global`, not `us-central1`.
4. **Attendee falls behind on a build:** Point them straight to the tested reference files inside [`scenarios/01-event-photo-wall/`](./scenarios/01-event-photo-wall/), [`scenarios/02-tea-shop-order-queue/`](./scenarios/02-tea-shop-order-queue/), or [`scenarios/03-feedback-classifier/`](./scenarios/03-feedback-classifier/) so they can deploy or run local tests immediately and stay with the room.

---

## 7. Volunteer / Facilitator Skills Checklist (Optional for Large Rooms)

If you are recruiting 1 helper per 15 to 20 attendees, look for helpers comfortable with:
- Basic `gcloud` authentication (`gcloud auth login`, `gcloud config set project`, checking billing status).
- Navigating Google Cloud Console tabs (**Cloud Run**, **Cloud Storage**, **IAM & Admin**, **Pub/Sub**, **Firestore**, **BigQuery Studio**, **Logs Explorer**).
- Basic Python virtual environments (`python3 -m venv`, `pip install`) and `curl` testing.
