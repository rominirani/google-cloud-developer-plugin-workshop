# From One Good Prompt to Your Own Google Cloud Cost Plugin

*How to think in prompts first using `google-cloud-developer`, spot where plain prompts hit a ceiling, and build a clean companion FinOps plugin on top.*

Recently, I came across a thoughtful community Agent Skill called [`gcloud-cleanup`](https://github.com/labnol/claude-code-setup/tree/main/skills/gcloud-cleanup) by Amit Agarwal (`labnol`). It scans your Google Cloud projects for unused Artifact Registry Docker images, idle Cloud Run revisions, quiet Cloud Run services, and legacy container buckets, then safely deletes only what you approve.

Reading it sparked a question that many developers ask once they install the official **Google Cloud Developer Plugin** (`google-cloud-developer` `v1.1.26`):

*Can I already do this just by prompting `google-cloud-developer` directly? And if I want to go further (covering idle IPs, databases, logging waste, and cleanup across my team), how should I think about turning good prompts into a reusable Cost / FinOps plugin without rebuilding what Google already maintains?*

This guide walks through that exact thought process in plain English, backed by real live test runs in Google Antigravity and a working, open companion plugin ([`plugins/gcp-cost-guardian`](../plugins/gcp-cost-guardian/README.md)) you can inspect and run today.

---

## The Simple Mental Model: Prompt, Skill, Companion Plugin

Whenever you want an AI coding agent to automate a recurring Google Cloud task, resist the urge to build a huge custom plugin on Day 1. Instead, climb a simple three-step ladder:

![The Three-Step Ladder: Prompt, Skill, Companion Plugin](./diagrams/08-prompt-to-skill-to-plugin-ladder.png)

- **Step 1 (Start with a Prompt):** When you are exploring a problem for the first time, just talk to `google-cloud-developer` in plain English. Pay attention to what works automatically and what the agent misses.
- **Step 2 (Graduate to a Skill):** The moment you catch yourself repeating the same 6-point safety checklist so the agent does not forget an edge case, write that checklist down once as a `SKILL.md` file.
- **Step 3 (Bundle a Companion Plugin):** When your team needs several related skills plus shared safety rules across multiple harnesses (Antigravity, Claude Code, Codex CLI), package them as a lightweight companion plugin following the open [`agent-plugins.org`](https://agent-plugins.org/) standard.

Let us walk through all three steps using real Google Cloud cost cleanup as our example.

---

## Stage 1: What You Can Do Right Now Just by Prompting `google-cloud-developer`

Before writing a single custom file, start with the official `google-cloud-developer` plugin (`v1.1.26`) you already installed in [Part 1](./part-01-getting-started.md).

Here is the single biggest habit when prompting about cloud costs: **always ask a read-only triage question first before asking to delete anything.**

### Prompt 1: The Read-Only "Where Is My Waste?" Triage

Paste this prompt into Antigravity (or Claude Code / Codex CLI) with `google-cloud-developer` active:

```text
Run a strictly read-only cost triage on project YOUR_PROJECT_ID without modifying or deleting any resources and without enabling any disabled APIs:
1. Check Google Cloud Recommender (global and active regions) for active COST recommendations such as idle static IPs, idle VMs, unattached disks, or idle Cloud SQL instances, showing projected monthly USD savings.
2. List Artifact Registry standard Docker repositories with their size in MB.
3. List Cloud Logging buckets and sinks, flagging any custom sink with an empty filter running alongside _Default.
4. Summarize the top cost leaks ranked by estimated monthly USD impact.
```

#### What `google-cloud-developer` Already Does Automatically Here

Without any custom FinOps plugin, `google-cloud-developer` immediately gives you four huge protections:

1. **Live `gcloud help` validation:** On my test machine (`Google Cloud SDK 596.0.1`), `gcloud help recommender recommendations list` and `gcloud help artifacts repositories set-cleanup-policies` verify exact flags before anything executes.
2. **Live official docs grounding:** Developer Knowledge Remote MCP returns the official Recommender IDs from `documents/docs.cloud.google.com/recommender/docs/recommenders` (such as `google.compute.address.IdleResourceRecommender`, `google.compute.disk.IdleResourceRecommender`, `google.cloudsql.instance.IdleRecommender`, and `google.run.service.CostRecommender`).
3. **Lean output (`--format`):** Compact table projections keep busy repository listings from flooding your chat context.
4. **Prohibited Operations Denylist:** If you later ask to delete an idle IP or old image, the `gcloud` skill automatically stops and waits for your explicit confirmation.

#### Exact Live Results From Our Antigravity Run (December 21, 2026)

When I ran that exact read-only triage against my live sandbox project (project ID scrubbed to `YOUR_PROJECT_ID`), look at what showed up in under 25 seconds:

**1. Google Cloud Recommender caught an idle global static IP costing $7/month immediately:**

```text
$ gcloud recommender recommendations list \
  --project=YOUR_PROJECT_ID \
  --location=global \
  --recommender=google.compute.address.IdleResourceRecommender \
  --format="table(name.basename(),recommenderSubtype,primaryImpact.category,primaryImpact.costProjection.cost.units,description)" \
  --quiet

RECOMMENDATION_ID                     RECOMMENDER_SUBTYPE  PRIMARY_IMPACT_CATEGORY  UNITS  DESCRIPTION
3cb7c40d-60a1-41c1-872c-5c3661e4de9f  DELETE_ADDRESS       COST                     -7     Save cost by deleting idle IP address 'YOUR_PROJECT_ID-cymbal-frontend-ip'.
```

**2. Cloud Logging inventory caught a duplicate unfiltered sink (`s1`):**

```text
NAME       DESTINATION                                                                           FILTER
s1         logging.googleapis.com/projects/YOUR_PROJECT_ID/locations/asia-south1/buckets/my_log_bucket  (empty filter)
_Default   logging.googleapis.com/projects/YOUR_PROJECT_ID/locations/global/buckets/_Default     NOT LOG_ID("cloudaudit.googleapis.com/activity") AND ...
```

Because `s1` has an empty filter while `_Default` is still active, every non-audit log entry in the project is ingested twice.

**3. Artifact Registry repositories totaled ~19.4 GB:**

```text
REPOSITORY                 FORMAT  MODE                 SIZE (MB)
cloud-run-source-deploy    DOCKER  STANDARD_REPOSITORY  12931.226
ml-pipelines-repo          DOCKER  STANDARD_REPOSITORY  4293.899
gemini-streamlit-repo      DOCKER  STANDARD_REPOSITORY  578.430
mcp-cloud-run-deployments  DOCKER  STANDARD_REPOSITORY  393.730
mcp-cloud-run-deployments  DOCKER  STANDARD_REPOSITORY  381.642
cloud-run-source-deploy    DOCKER  STANDARD_REPOSITORY  213.564
gcr.io                     DOCKER  STANDARD_REPOSITORY  209.737
agents-repo                DOCKER  STANDARD_REPOSITORY  155.393
cloud-run-source-deploy    DOCKER  STANDARD_REPOSITORY  109.484
gemini-analyzer-repo       DOCKER  STANDARD_REPOSITORY  100.017
gcf-artifacts              DOCKER  STANDARD_REPOSITORY  0
```

At ~$0.10 per GB/month, cleaning up all ~19.4 GB of container images saves roughly **$1.94/month**. Meanwhile, that single 2-second Google Cloud Recommender check found an unused static external IP costing **$7/month** (more than 3.6x the monthly savings!), alongside duplicate log ingestion.

That single live run proves why **triage-first prompting** matters so much: start by ranking dollar impact before spending twenty minutes scrubbing tiny storage buckets.

### Prompt 2: Dig Deeper Into One Leak Safely

Once the triage scorecard points to what you care about, follow up with a targeted prompt:

```text
Focus on the cloud-run-source-deploy Artifact Registry repository in YOUR_PROJECT_ID. Before deleting anything, draft an Artifact Registry cleanup policy JSON that deletes images older than 30 days while keeping the 5 most recent versions and the "latest" tag, verify the schema against official Google Cloud docs, and show me the --dry-run command first.
```

In our live Antigravity run, Developer Knowledge MCP grounded the exact JSON rules directly from `documents/docs.cloud.google.com/artifact-registry/docs/repositories/cleanup-policy` (including two crucial rules: a `Keep` policy always wins when an artifact matches both `Delete` and `Keep`, and cleanup policies for Docker images will not delete child images referenced by a parent manifest).

---

## Stage 2: Where Plain Prompts Hit a Ceiling (The 5 Hidden Traps)

If Prompt 1 and Prompt 2 already work cleanly with `google-cloud-developer`, why did Amit Agarwal write a 10 KB `gcloud-cleanup` skill?

Because once you clean real production or multi-project GCP environments repeatedly, plain prompts run into **five subtle domain traps** that an AI agent will eventually forget unless you encode them as hard rules:

1. **The Cross-Project Image Trap:** A Cloud Run service in Project A might run a container image hosted in Project B's Artifact Registry. Scanning only Project B makes that live image look "unused."
2. **The Multi-Arch Manifest Trap:** Multi-architecture Docker images have a parent manifest list pointing to separate `amd64` and `arm64` child digests. Deleting "untagged" child digests by hand can break a running service.
3. **The "Fake Quiet Service" Trap:** Checking 30 days of Cloud Run request logs and finding 0 rows does *not* prove a service is unused if the `_Default` logging sink was disabled or had an exclusion filter.
4. **The Timing Trap (TOCTOU):** If someone deploys a new revision while you are reading the cleanup report, an "unused" image can become live five minutes before you approve the deletion. You must re-fetch live digests right before running `delete`.
5. **The Blind-Spot Trap:** If a project runs Compute Engine VMs, GKE, Vertex AI jobs, or Dataflow templates, inspecting only Cloud Run misses images used by those other runtimes. Those images must be flagged as **"Check first"** rather than **"Clearly unused."**

Notice the clean dividing line:

- `google-cloud-developer` protects you against **CLI mistakes** (bad flags, huge JSON dumps, static keys, unconfirmed deletes).
- A specialized **Skill** protects you against **domain mistakes** (cross-project digests, multi-arch layers, disabled log sinks, stale rollback removal).

---

## Stage 3: Thinking Like a Plugin Designer (Layer On Top, Do Not Rebuild)

Now suppose you want an "uber" cost hygiene toolkit for yourself or your team.

A common mistake is trying to cram everything into one giant standalone script that re-invents `gcloud` flag safety, bash workarounds, and hardcoded REST URLs. A much cleaner design uses **separation of concerns**: keep `google-cloud-developer` (`v1.1.26`) as your lean foundation layer, and build a small **companion plugin** on top of it.

![How gcp-cost-guardian Layers Cleanly on google-cloud-developer](./diagrams/09-triage-first-finops-plugin-architecture.png)

Look at how clean each responsibility becomes:

| Layer | Who Owns It | What Lives Here |
| :--- | :--- | :--- |
| **Foundation Plugin** | `google-cloud-developer` (`v1.1.26`) | Live `gcloud help` validation, `--quiet` / `--project` scoping, `--limit=1` + `--format` trimming, keyless ADC auth, Developer Knowledge Remote MCP, `finding-google-skills` (241 catalog skills), and the Prohibited Operations Denylist. |
| **Companion Plugin** | `gcp-cost-guardian` (yours!) | **1 always-on FinOps rule** (`rules/finops-safety.md`) + **4 focused skills**: `finops-triage` (front door), `recommender-idle-hunter` (dollar-quantified idle resources), `artifact-and-serverless-cleanup` (with `disable-model-invocation: true`), and `logging-and-data-finops-bridge` (routes straight to Google's official `cloud-logging-finops`, `bigquery-optimization`, and `google-cloud-waf-cost-optimization` skills instead of duplicating them!). |

Notice Skill 4 (`logging-and-data-finops-bridge`): **never copy-paste Google's officially maintained skills into your own plugin.** Instead, let your companion plugin route to `cloud-logging-finops` and `bigquery-optimization` through `google-cloud-developer`'s `finding-google-skills` fetcher so you always get Google's latest upstream improvements automatically.

---

## Stage 4: Inside the Working Companion Plugin (`plugins/gcp-cost-guardian`)

We built this exact companion plugin right inside the workshop repository ([`plugins/gcp-cost-guardian`](../plugins/gcp-cost-guardian/README.md)) so you can inspect every line and try it in Antigravity, Claude Code, or Codex CLI.

Because it follows the open `agent-plugins.org` v1.0.0 specification, the entire plugin is just plain Markdown and JSON with zero runtime code:

```text
plugins/gcp-cost-guardian/
├── plugin.json                                     # Open agent-plugins.org v1.0.0 manifest
├── .claude-plugin/plugin.json                      # Claude Code manifest
├── .codex-plugin/plugin.json                       # Codex CLI manifest
├── rules/
│   └── finops-safety.md                            # Always-on: Read-Only -> Rank $/mo -> Confirm -> Re-verify -> Log
└── skills/
    ├── finops-triage/SKILL.md                      # 5-signal read-only front door ranking top $/mo leaks
    ├── recommender-idle-hunter/SKILL.md            # Verified Google Cloud Recommender IDs & USD impact table
    ├── artifact-and-serverless-cleanup/
    │   ├── SKILL.md                                # Cross-project, multi-arch, rollback & TOCTOU invariants
    │   ├── cleanup-policy.json                     # Delete >30d, keep 5 newest, keep "latest" (always --dry-run first)
    │   └── CONSOLE-LINKS.md                        # Direct Console links for human verification
    └── logging-and-data-finops-bridge/SKILL.md     # Routes to official google/skills FinOps playbooks
```

Two small design choices inside `plugins/gcp-cost-guardian` are worth borrowing for any plugin you ever build:

1. **Always-on safety rule (`rules/finops-safety.md`):** Short (five numbered bullets), clear, and impossible for the agent to ignore: Read-Only first, rank in USD/month, never guess blind spots, re-verify before deleting (TOCTOU), and write a local audit log (`gcp-cleanup-YYYYMMDD.log`).
2. **Manual-only destructive skills (`disable-model-invocation: true`):** Put `disable-model-invocation: true` in the frontmatter of `artifact-and-serverless-cleanup/SKILL.md`. That way, casual questions about Artifact Registry never accidentally trigger a multi-project cleanup workflow; it only activates when a human explicitly invokes it.

---

## A 5-Question Checklist for Your Next Plugin Idea

The next time you see a great community skill or find yourself solving a recurring cloud problem, run through these five quick questions:

1. **Can I solve this today with a read-only prompt in `google-cloud-developer`?** Start there first and observe the real outputs.
2. **Does an official skill already exist in `github.com/google/skills`?** Check the 241-skill catalog before writing anything new; bridge to official skills rather than duplicating them.
3. **What domain edge cases did the agent forget on my first two runs?** Write *those* invariants into a crisp `SKILL.md` (not low-level `gcloud` flag boilerplate that `google-cloud-developer` already enforces).
4. **Should this skill start with a triage step?** For costs, security, and performance, always rank the biggest impact first before fixing minor items.
5. **Is any step destructive?** Gate it with `disable-model-invocation: true`, require explicit user confirmation, re-check live state right before acting, and leave a local audit log.

---

## Explore the Code and Try It Yourself

- **Companion Plugin Source (`gcp-cost-guardian`):** [`plugins/gcp-cost-guardian`](../plugins/gcp-cost-guardian/README.md)
- **Full 4-Part + Bonus Series Index:** [`series/README.md`](./README.md)
- **Public Workshop Repository:** [github.com/rominirani/google-cloud-developer-plugin-workshop](https://github.com/rominirani/google-cloud-developer-plugin-workshop)
- **Community Inspiration Mentioned:** [`labnol/claude-code-setup/skills/gcloud-cleanup`](https://github.com/labnol/claude-code-setup/tree/main/skills/gcloud-cleanup)
- **Official Google Cloud Developer Plugin (`v1.1.26`):** [github.com/google/skills/tree/main/plugins/cloud/google-cloud-developer](https://github.com/google/skills/tree/main/plugins/cloud/google-cloud-developer)
