# GCP Cost Guardian (`gcp-cost-guardian`)

A lightweight, portable **companion FinOps plugin** built on the open [`agent-plugins.org` v1.0.0](https://agent-plugins.org/) specification and designed to run **alongside** [`google-cloud-developer`](https://github.com/google/skills/tree/main/plugins/cloud/google-cloud-developer) (`v1.1.26`).

Read the companion teaching blog post explaining how to think from a single prompt to a dedicated skill to this open companion plugin: [From One Good Prompt to Your Own Google Cloud Cost Plugin](../../series/part-05-from-prompts-to-finops-plugin.md).

## Why a Companion Plugin?

- **`google-cloud-developer` stays your lean foundation:** It owns live `gcloud help` syntax checks, `--quiet` / `--project` hygiene, `--limit=1` + `--format` output reduction, keyless auth, live Developer Knowledge docs, and the Prohibited Operations Denylist.
- **`gcp-cost-guardian` adds your FinOps brain:** It enforces a **Triage-First** workflow (*Measure $/month -> Rank biggest leaks -> Check safety invariants -> Ask approval -> Re-verify -> Post-check -> Prevent recurrence*) without rebuilding CLI boilerplate or duplicating Google's maintained catalog skills.

## What Is Inside

```text
gcp-cost-guardian/
├── plugin.json                                     # Open agent-plugins.org v1.0.0 manifest
├── .claude-plugin/plugin.json                      # Claude Code manifest
├── .codex-plugin/plugin.json                       # Codex CLI manifest
├── rules/
│   └── finops-safety.md                            # Always-on FinOps & cleanup safety guardrails
└── skills/
    ├── finops-triage/SKILL.md                      # Read-only front door ranking top $/month leaks
    ├── recommender-idle-hunter/SKILL.md            # Official Google Cloud Recommender idle resource IDs
    ├── artifact-and-serverless-cleanup/
    │   ├── SKILL.md                                # Hardened AR/Cloud Run/bucket cleanup (disable-model-invocation: true)
    │   ├── cleanup-policy.json                     # Safe 30-day delete + keep-5 + keep-latest default
    │   └── CONSOLE-LINKS.md                        # Direct Google Cloud Console verification URLs
    └── logging-and-data-finops-bridge/SKILL.md     # Routes cleanly to official google/skills FinOps playbooks
```

## Trying It Locally

Because this plugin is pure Markdown and JSON (zero runtime code), you can drop the `plugins/gcp-cost-guardian` folder into your harness's plugin directory alongside `google-cloud-developer`:

- **Google Antigravity:** Copy `plugins/gcp-cost-guardian` to `~/.gemini/config/plugins/gcp-cost-guardian` and enable it under **Customizations > Plugins** (or test it inside a workspace).
- **Claude Code / Codex CLI:** Point your local plugin directory at `plugins/gcp-cost-guardian` (using `.claude-plugin/plugin.json` or `.codex-plugin/plugin.json`).

## Starter Prompts to Try

1. *"Run a read-only FinOps triage on `YOUR_PROJECT_ID` and rank my top 5 monthly cost leaks before touching anything."*
2. *"Check Google Cloud Recommender for idle static IPs, disks, VMs, and Cloud SQL instances in `YOUR_PROJECT_ID`."*
3. *"Use `artifact-and-serverless-cleanup` to audit unused Artifact Registry images and idle Cloud Run revisions in `YOUR_PROJECT_ID`, keeping 2 rollback revisions per active service."*
