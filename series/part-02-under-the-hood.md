# Inside the Google Cloud Developer Plugin: How Skills, Guardrails, and Live Discovery Work (Part 2 of 5)

*Opening the hood on `google-cloud-developer` v1.1.26 with live Antigravity benchmarks, exact CLI guardrails, and on-demand catalog discovery.*

In [Part 1](./part-01-getting-started.md), we covered what an Agent Harness and an Agent Plugin are, installed `google-cloud-developer` (`v1.1.26`), and ran four safe starter prompts.

Before trusting any AI tool near a real Google Cloud project, every experienced engineer asks the same question: *what is this plugin actually doing behind the scenes, and how do I know it will not hallucinate a command, blow through my context window, or delete something important?*

In this post, we open the plugin folder, trace each guardrail step by step, and verify every claim with live runs in Google Antigravity (`google-cloud-developer` `1.1.26-agy.d56e161c`, `Google Cloud SDK 596.0.1`).

---

## 1. Anatomy of the Plugin Folder (`v1.1.26`)

If you browse [`plugins/cloud/google-cloud-developer`](https://github.com/google/skills/tree/main/plugins/cloud/google-cloud-developer) on GitHub, the first surprise is how simple it is. There are no compiled binaries and no background daemons:

```text
plugins/cloud/google-cloud-developer/
├── plugin.json                     # Open agent-plugins.org v1.0.0 manifest (v1.1.26)
├── .mcp.json                       # Standard Developer Knowledge Remote MCP config
├── .antigravity-plugin/            # Antigravity marketplace README
├── com.google.antigravity/         # Antigravity Google credentials MCP override
├── .claude-plugin/plugin.json      # Claude Code manifest + Privacy/Terms URLs
├── .codex-plugin/plugin.json       # Codex CLI manifest + default prompts
├── rules/
│   └── google-cloud-discovery.md   # Always-on routing rule (never guess unread skills)
└── skills/
    ├── finding-google-skills/      # v1.2.0: On-demand fetcher across 241 catalog skills
    ├── gcloud/                     # v1.0.6: CLI safety validation + data reduction
    ├── google-cloud-recipe-auth/   # v1.0.5: Keyless IAM / ADC / Impersonation
    ├── google-cloud-recipe-onboarding/ # v1.0.3: First-project and billing flow
    └── retrieving-developer-knowledge/ # v1.0.3: Live official docs MCP + REST fallback
```

When installed through the Antigravity Marketplace (`1.1.26-agy.d56e161c`), the plugin also includes a second rule, `remote-env-auth.md`, which teaches Antigravity how to reuse non-interactive credentials cleanly in headless remote containers without trying to pop open a browser OAuth window.

---

## 2. How the `gcloud` Safety Engine Works (`v1.0.6`)

The `gcloud` skill is the component you feel on almost every single turn. Instead of letting the model fire off commands from memory, it enforces a four-step pipeline before any command executes.

![Four-Step Guardrail Loop and Live 30.67x Token Reduction](./diagrams/02-gcloud-safety-loop-and-30x-benchmark.png)

### Step 1: Leaf-Level Live Help Validation

Before constructing flags for a command like `gcloud run deploy` or `gcloud storage buckets create`, the skill requires checking the live CLI help text on your actual machine.

During our live run on `Google Cloud SDK 596.0.1`, running `gcloud help run deploy` confirmed the exact current flag set directly from the installed binary:

```text
$ gcloud help run deploy | grep -E -- "--min-instances|--min\b|--service-account|--max-instances|--no-allow-unauthenticated"
        [--max=MAX] [--max-instances=MAX_INSTANCES] [--min=MIN]
        [--min-instances=MIN_INSTANCES] [--region=REGION] [--regions=REGIONS]
        [--service-account=SERVICE_ACCOUNT] [--[no-]session-affinity]
        enable and --no-allow-unauthenticated to disable.
     --max-instances=MAX_INSTANCES
     --min=MIN
     --min-instances=MIN_INSTANCES
        --min to set the minimum number of instances across all revisions of
     --service-account=SERVICE_ACCOUNT
```

Similarly, `gcloud help storage buckets create` verified `--uniform-bucket-level-access` and `--public-access-prevention` live. Because the agent checks your installed SDK instead of relying on stale web training data, invented flags disappear.

### Step 2: Two-Step Data Reduction (Live `30.67x` Benchmark)

Unfiltered `gcloud ... list --format=json` commands are one of the fastest ways to ruin an AI coding session. Cloud Run service objects include full Knative annotations, traffic status blocks, container specs, and managed certificate metadata that you rarely need when you only asked for service names and URLs.

The `gcloud` skill forbids blind list commands. Instead, it runs a two-step pattern:

1. Probe one object first (`--limit=1 --format=json`) to discover the exact JSON field paths (`metadata.name`, `status.url`).
2. Fetch the full list projecting **only** those fields via `--format="json(metadata.name,status.url)"`.

To measure the real difference in my current Antigravity sandbox project (which has **9 live Cloud Run services**), I ran both commands side by side on December 20, 2026:

```bash
# Unfiltered baseline (what an unassisted agent typically runs)
gcloud run services list --project=YOUR_PROJECT_ID --format=json --quiet | wc -c

# Plugin Step 2a: Schema probe on 1 service
gcloud run services list --project=YOUR_PROJECT_ID --limit=1 --format=json --quiet | wc -c

# Plugin Step 2b: Projected list with only name and URL
gcloud run services list --project=YOUR_PROJECT_ID --format="json(metadata.name,status.url)" --quiet | wc -c
```

Here are the exact measured results from our live run:

| Command | Live Output Size (Bytes) | Approx. Tokens (~4 chars/token) | Reduction vs. Raw |
| :--- | ---: | ---: | :--- |
| Raw `gcloud run services list --format=json` (9 services) | **46,068 bytes** | ~11,517 tokens | Baseline |
| `--limit=1` probe (discover field names once) | 4,939 bytes | ~1,234 tokens | 9.33x smaller |
| Projected `--format="json(metadata.name,status.url)"` | **1,502 bytes** | **~375 tokens** | **30.67x smaller (96.7% saved)** |

Even on a small sandbox with only 9 services, field projection cuts CLI noise by **96.7%**. On larger projects with 50 or more services, the exact same 30x ratio saves over 60,000 tokens in a single turn.

### Step 3: Non-Interactive Execution Constraints

To prevent terminal hangs and cross-project accidents, the skill requires:

- **One command per call:** No `&&` or pipe chains that hide an intermediate failure.
- **Explicit `--quiet`:** Prevents `gcloud` from pausing indefinitely on interactive `(Y/n)` prompts inside an agent shell.
- **Explicit `--project=YOUR_PROJECT_ID` and `--region`:** Never assumes your global default config points to the intended project.

### Step 4: The Prohibited Operations Denylist

Every destructive or security-sensitive action sits behind a hard human approval gate: deleting services or buckets, modifying IAM policies, linking billing accounts, enabling APIs, or installing CLI components. When you ask the agent to clean up a test app, it prints the exact commands and pauses until you explicitly say yes.

---

## 3. Zero-Key Auth and Smart Onboarding

Two of the most common cloud mistakes happen in the first 10 minutes: accidentally creating a project inside the wrong corporate organization, or downloading a static service account JSON key file that eventually leaks into Git.

- **`google-cloud-recipe-onboarding` (`v1.0.3`):** Checks `gcloud auth list`, active project config, organizations, and billing status silently before proposing any create command.
- **`google-cloud-recipe-auth` (`v1.0.5`):** Guides developers along a strict keyless ladder:
  - Local terminal commands: `gcloud auth login`
  - Local Python/Node/Go code: `gcloud auth application-default login`
  - Testing production IAM permissions locally: Service Account Impersonation (`--impersonate-service-account`)
  - Deployed workloads on Cloud Run: Attached user-managed Service Account (`--service-account=app-sa@YOUR_PROJECT_ID.iam.gserviceaccount.com`)

In our live Developer Knowledge MCP query (`documents/docs.cloud.google.com/run/docs/securing/service-identity`), Google Cloud's own documentation reinforces this exact rule: avoid the default Compute Engine service account (which can carry overly broad `Editor` rights in older projects) and never set `GOOGLE_APPLICATION_CREDENTIALS` on a Cloud Run service.

---

## 4. Why Only 5 Skills Are Bundled Out of 241

A fair question from almost every workshop attendee is: *if [`github.com/google/skills`](https://github.com/google/skills) publishes 241 skills, why does this plugin only bundle 5?*

Think about walking into an exam. Carrying all 241 textbooks into the room would bury your desk before you read question one. Loading 241 Markdown instruction files into an AI agent's prompt causes the exact same context bloat and instruction confusion.

Instead, `google-cloud-developer` uses a two-layer discovery loop built from `rules/google-cloud-discovery.md` and `finding-google-skills` (`v1.2.0`):

![Why Only 5 Skills Are Bundled Out of 241 in the Catalog](./diagrams/03-ondemand-skill-discovery-flow.png)

In our live test run in Antigravity on December 20, 2026, running the `v1.2.0` ephemeral fetch workflow produced:

```text
FETCHED_OK: total=241, cloud=215, temp_dir=/var/folders/.../finding-google-skills.xRXifc/index.json
TEMP_DIR_EXISTS_BEFORE_EXIT=YES
```

Look closely at what changed in `v1.2.0` (landed December 17, 2026):

1. The agent creates an isolated temporary directory (`mktemp -d`), downloads `index.json` and the 1 to 3 matching `SKILL.md` files into that temp folder, and reads them directly from disk rather than relying on lossy web summaries.
2. A shell `trap 'rm -rf "$d"' EXIT` removes the temporary directory automatically as soon as the read completes.
3. Nothing gets added to your Git repository, nothing permanently bloats the plugin, and the routing rule (`google-cloud-discovery.md`) explicitly forbids the agent from pretending it knows a skill's contents if the fetch fails.

### Pairing Skills with Developer Knowledge Remote MCP

Think of the two halves like this:

- **Skills** teach repeatable *procedures and workflows* (how to structure a BigQuery table, how to run a Cloud Logging FinOps audit, when to pause for human confirmation).
- **Developer Knowledge Remote MCP** (`https://developerknowledge.googleapis.com/mcp`) provides live *factual grounding* across 20+ official Google developer sites (`docs.cloud.google.com`, `developers.google.com`, `firebase.google.com`, `adk.dev`, `go.dev`, and more), with exact `documents/...` citations and a built-in REST API fallback if the MCP server is unavailable.

---

## 5. Practical Ops Details in `v1.1.26`

Two subtle details in the latest upstream release are worth knowing before rolling this out to a team:

1. **Corporate Proxy and Sandbox Allowlist:** If your team runs coding agents inside strict network sandboxes, the core plugin and Developer Knowledge MCP only require HTTPS access to `*.googleapis.com`, `developerknowledge.googleapis.com`, `docs.cloud.google.com`, and `developers.google.com`. Outbound access to `raw.githubusercontent.com` and `api.github.com` is only needed when fetching on-demand skills from the 241-skill catalog.
2. **Usage Attribution (`CLOUDSDK_METRICS_ENVIRONMENT` / `X-Goog-Api-Client`):** In recent versions, skills attach lightweight attribution metadata when the agent runs terminal `gcloud` commands or MCP calls (for example, `google-cloud-developer/1.1.26 agent-skills/1.0`) so Google can measure which skills help developers most. The skills strictly forbid placing these attribution tags inside generated application code or Terraform files.

---

## What to Read Next

Now that you know how the plugin works under the hood, let us build quick Day-1 muscle memory across individual Google Cloud services before tackling full multi-service apps. In **[Part 3: Everyday Google Cloud With the Plugin](./part-03-everyday-gcp-tasks.md)**, we run five bite-sized prompts across Cloud Storage, BigQuery, a static Cloud Run site, Cloud Logging, and IAM cleanup, seeing exactly what to expect and what to verify at every step.
