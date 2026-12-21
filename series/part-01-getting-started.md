# Getting Started with the Google Cloud Developer Plugin (Part 1 of 5)

*A plain-English guide to teaching any AI coding agent to work safely on Google Cloud, updated for `google-cloud-developer` v1.1.26.*

If you have ever asked an AI coding assistant to deploy a service or inspect your Google Cloud project, you have probably run into at least one of three frustrations.

First, the model guesses outdated flags from old blog posts, inventing switches like `--min-scale` that fail the moment they hit your terminal. Second, a single unfiltered `gcloud` list command dumps tens or hundreds of kilobytes of raw JSON into the chat window, crowding out your actual application code. Third, without clear guardrails, an eager agent may suggest downloading a static JSON service account key file or chaining destructive commands without asking.

Earlier this year, my [Google Cloud Skills Tutorial](https://medium.com/google-cloud/google-cloud-skills-tutorial-the-complete-guide-to-ai-powered-cloud-operations-7838fcc9541a) showed how portable Markdown instruction files from [`github.com/google/skills`](https://github.com/google/skills) could guide AI agents through Google Cloud tasks. Since then, Google Cloud has packaged those core skills, always-on routing rules, and live official documentation access into a single open, vendor-neutral package: the **Google Cloud Developer Plugin** (`google-cloud-developer`, currently at **`v1.1.26`**).

This five-part series starts from square one and walks you through everything with real outputs verified live inside Google Antigravity:

- **Part 1 (this post):** Plain-English mental models (Agent Harness vs. Agent Plugin), 60-second setup, first-time `gcloud` and login clarity, and your first four safe prompts.
- **[Part 2](./part-02-under-the-hood.md):** Inside the plugin: how the `gcloud` safety engine, our live `30.67x` token reduction benchmark, keyless auth, and on-demand discovery across 241 catalog skills work.
- **[Part 3](./part-03-everyday-gcp-tasks.md):** Everyday Google Cloud with the plugin: bite-sized prompts across Cloud Storage, BigQuery, a static Cloud Run site, Cloud Logging, and IAM cleanup (`Prompt -> What to Expect -> What to Check`).
- **[Part 4](./part-04-three-real-apps-one-prompt-each.md):** Three real serverless Google Cloud apps, one upfront prompt each (Event Photo Wall, Tea-Shop Order & Kitchen Queue, and Feedback Classifier with Gemini 4 Hydrogen & Live Log Detective).
- **[Part 5](./part-05-waf-security-posture.md):** From prototype to production: running a Well-Architected Framework Security review (`google-cloud-waf-security`) and live code/IAM posture check on what you built.

All companion slides, diagrams, and runnable apps live in the public repository: [github.com/rominirani/google-cloud-developer-plugin-workshop](https://github.com/rominirani/google-cloud-developer-plugin-workshop).

---

## First, Two Simple Mental Models (Zero Assumptions)

Before installing anything, let us translate two phrases that show up constantly in AI coding tools today.

### 1. What Is an Agent Harness?

On its own, an AI model like Gemini is just a brain in a box. It can read text and write code, but it cannot open files on your laptop, run a `gcloud` command in your terminal, or query live documentation.

An **Agent Harness** is simply the application that gives that brain hands. Think of the AI model as a chef, and the Agent Harness as the kitchen equipped with knives, a stove, and a pantry. Popular Agent Harnesses include **Google Antigravity** (which we use for all live runs in this series), **Claude Code**, **Codex CLI**, and other editors supporting open plugins.

### 2. What Is an Agent Plugin?

If the Agent Harness is the kitchen, an **Agent Plugin** is the Day-1 starter pack you hand a new teammate. Instead of pasting long system prompts into every chat, an Agent Plugin bundles three lightweight ingredients into one folder:

1. **Skills:** Plain Markdown playbooks that teach the agent step by step how to complete tasks cleanly (such as setting up keyless authentication or validating `gcloud` syntax).
2. **Rules:** Short, always-on guardrails that stay active on every turn (such as forbidding the agent from guessing a skill it has not read).
3. **MCP Tools:** Connections using the Model Context Protocol (MCP), which works like a USB-C port for AI. Here, the plugin connects straight to Google's live **Developer Knowledge Remote MCP server** (`https://developerknowledge.googleapis.com/mcp`).

![How an Agent Harness and an Open Plugin Work Together](./diagrams/01-harness-and-plugin-mental-model.png)

### Why Portability Matters

The `google-cloud-developer` plugin is not locked to a single IDE. It follows the open [`agent-plugins.org` v1.0.0](https://agent-plugins.org/) specification and consists purely of Markdown files and JSON manifests with zero custom runtime code. If one engineer on your team uses Antigravity, another uses Claude Code, and another prefers Codex CLI, everyone installs the same plugin and gets the exact same Google Cloud safety guardrails.

---

## What Lands on Your Machine in `v1.1.26`

When I inspected the live plugin installed in my current Antigravity environment using `agy plugin list`, here is the exact output:

```text
$ agy plugin list
...
- google-cloud-developer (enabled, 1.1.26-agy.d56e161c)
    Source:     antigravity-plugins-official
    Components: 5 skills, 2 rules, 1 MCP server
```

Checking the installed directory confirms the exact components active in Antigravity:

- **5 Bundled Core Skills:**
  1. `google-cloud-recipe-onboarding` (`v1.0.3`): Safe first-project and billing setup.
  2. `google-cloud-recipe-auth` (`v1.0.5`): Keyless local and Cloud Run authentication (zero JSON keys).
  3. `gcloud` (`v1.0.6`): Live CLI help checks, output trimming, and human approval gates.
  4. `retrieving-developer-knowledge` (`v1.0.3`): Grounded lookup across 20+ official Google developer doc sites.
  5. `finding-google-skills` (`v1.2.0`): On-demand search and temporary fetching across all 241 catalog skills.
- **Routing and Environment Rules:** `google-cloud-discovery.md` (always-on catalog routing in all harnesses) plus `remote-env-auth.md` in Antigravity for non-interactive headless sessions.
- **1 Remote MCP Server:** `developer-knowledge` pointing to `https://developerknowledge.googleapis.com/mcp`.

Upstream `v1.1.26` (released December 2026) also includes tighter marketplace discovery keywords, a lightweight SVG icon, explicit Google Cloud Privacy Notice and Terms links in the plugin manifests, and an outbound URL allowlist table for teams working behind corporate proxies.

---

## Install in 60 Seconds

Pick the harness you already use.

### Option A: Google Antigravity (Our Live Example)

In Antigravity 2.0, open **Customizations > Marketplace**, search for **Google Cloud Developer**, and click **Add**. Or install from the terminal in one command:

```bash
agy plugin install google-cloud-developer
```

Antigravity handles authentication for the Developer Knowledge MCP server automatically via Google credentials (`authProviderType: google_credentials`), so you do not need to manage an extra API key.

### Option B: Claude Code

```bash
claude plugin marketplace add google/skills
claude plugin install google-cloud-developer@google-plugins
gcloud services enable developerknowledge.googleapis.com --project=YOUR_PROJECT_ID
export DEVELOPERKNOWLEDGE_API_KEY=YOUR_API_KEY
```

### Option C: Codex CLI

```bash
codex plugin marketplace add google/skills
codex plugin add google-cloud-developer@google-plugins
gcloud services enable developerknowledge.googleapis.com --project=YOUR_PROJECT_ID
export DEVELOPERKNOWLEDGE_API_KEY=YOUR_API_KEY
```

Then register the `developer-knowledge` MCP block in `~/.codex/config.toml` following the [upstream plugin README](https://github.com/google/skills/tree/main/plugins/cloud/google-cloud-developer#codex-cli).

> **No `gcloud` installed yet on Claude Code or Codex CLI?** You do not need `gcloud` to enable the Developer Knowledge API. Skip the `gcloud services enable` line above, enable the API directly in your browser at [console.cloud.google.com/apis/library/developerknowledge.googleapis.com](https://console.cloud.google.com/apis/library/developerknowledge.googleapis.com) (where you create your API key under **APIs & Services > Credentials** anyway), export `DEVELOPERKNOWLEDGE_API_KEY`, and launch Claude Code or Codex CLI. Once inside, prompt *"Help me get started on Google Cloud"* so the plugin installs `gcloud` for you (with consent) and guides browser sign-in. *(Alternatively, start Claude/Codex right after installing the plugin so the bundled onboarding skill installs `gcloud` first, then export `DEVELOPERKNOWLEDGE_API_KEY` and restart so MCP connects.)*

### First-Time User Check: Do You Need `gcloud` CLI Installed First?

This is one of the most common questions from developers bringing only Antigravity or Claude Code to the table:

- **For docs, architecture, and advisory skills (Antigravity):** You do **not** need `gcloud` CLI installed yet. Because Antigravity signs into the Developer Knowledge Remote MCP using your Google account, Starter Prompts 2, 3, and 4 (live docs grounding, WAF interviews, and Solution Architecture design) work immediately.
- **For inspecting or deploying live Google Cloud resources:** Because the plugin is pure Markdown and JSON (no bundled binaries), the `gcloud` CLI must be installed on your laptop and signed in by you.
  - **Missing `gcloud`?** If you ask *"I am brand new to Google Cloud. Check my setup and help me get started,"* the `google-cloud-recipe-onboarding` skill runs `which gcloud`. When missing, the `gcloud` Denylist forbids installing it silently: the agent shares the official [Google Cloud CLI Installation Guide](https://docs.cloud.google.com/sdk/docs/install-sdk), explains the install method for your OS, and asks your explicit permission before installing it.
  - **Why you run `gcloud auth login` yourself:** `gcloud auth login` and `gcloud auth application-default login` open an interactive browser OAuth consent screen where you sign in and click **Allow** (an AI agent cannot click browser consent for you). Run these three commands once in your own terminal before running live resource prompts:

```bash
gcloud auth login
gcloud auth application-default login
gcloud config set project YOUR_PROJECT_ID
```

*(In hosted remote Antigravity container environments with no local browser, `remote-env-auth.md` handles short-lived OAuth tokens automatically once you click **Connect** on Google Cloud in the host UI.)*

On my test machine during this walkthrough, `gcloud --version` reported `Google Cloud SDK 596.0.1` with an active account and billing enabled (`billingEnabled: true`).

---

## Four Safe Starter Prompts to Try Right After Install

You do not need to memorize any special slash commands or internal skill names. Simply talk to your agent in plain English and watch the right skill activate.

### Starter Prompt 1: Check Your Environment Without Changing Anything

```text
Check my active gcloud authentication, active project configuration, and whether billing is enabled on YOUR_PROJECT_ID without creating or modifying any resources.
```

**What happened in our live Antigravity run:** The `google-cloud-recipe-onboarding` and `gcloud` skills ran strictly read-only, non-interactive checks (`--quiet`, explicit `--project=YOUR_PROJECT_ID`) and confirmed:

```text
$ gcloud billing projects describe YOUR_PROJECT_ID --format="yaml(billingEnabled)" --quiet
billingEnabled: true
```

No resources were created, and nothing hung waiting for interactive CLI prompts.

### Starter Prompt 2: Ask About Keyless Authentication

```text
How do I call Cloud Storage from Python locally and on Cloud Run without downloading a service account JSON key file?
```

**What happened in our live Antigravity run:** The `google-cloud-recipe-auth` skill and live Developer Knowledge MCP server returned official citations from `documents/docs.cloud.google.com/docs/authentication/application-default-credentials` and `documents/docs.cloud.google.com/run/docs/securing/service-identity`:

- Locally, run `gcloud auth application-default login` (or impersonate a service account with `--impersonate-service-account`) so client libraries pick up credentials automatically.
- On Cloud Run, attach a dedicated user-managed service account (`SERVICE_ACCOUNT_NAME@YOUR_PROJECT_ID.iam.gserviceaccount.com`) rather than the broad default Compute Engine service account, and **never** set `GOOGLE_APPLICATION_CREDENTIALS` on a Cloud Run service.

### Starter Prompt 3: Test Grounded Official Docs (`--min` vs. `--min-instances`)

```text
What is the exact difference between --min and --min-instances in gcloud run deploy, and which one does Google Cloud recommend?
```

**What happened in our live Antigravity run:** Instead of guessing from memory, Antigravity queried the live Developer Knowledge MCP (`search_documents`) and returned exact chunks from `documents/docs.cloud.google.com/run/docs/configuring/min-instances`, cross-checked against live `gcloud help run deploy` on `Google Cloud SDK 596.0.1`:

- `--min` configures **service-level** minimum instances (`run.googleapis.com/minScale`). Changes take effect immediately without deploying a new revision, and Google Cloud recommends using service-level scaling.
- `--min-instances` configures **revision-level** minimum instances (`autoscaling.knative.dev/minScale`). A subtle billing trap cited straight from the live doc: if you combine revision-level minimum instances with traffic tags, tagged revisions stay active and billed even when receiving zero requests.

### Starter Prompt 4: Discover Specialized Skills on Demand

```text
What Google Cloud skills exist in the catalog for auditing Cloud Storage bucket security and Cloud Logging costs?
```

**What happened in our live Antigravity run:** The `finding-google-skills` skill (`v1.2.0`) fetched the live `index.json` catalog (`241` total skills, `215` under `skills/cloud/`) into a temporary folder, matched `google-cloud-storage-bucket-architect` and `cloud-logging-finops`, and automatically deleted the temporary folder afterward.

---

## Common Getting-Started Gotchas

- **Do not commit real project IDs or local credentials:** Always keep `YOUR_PROJECT_ID` placeholders in shared code and add `.env` and `*.json` key files to `.gitignore`.
- **Behind a corporate proxy?** Core bundled skills and the Developer Knowledge MCP only need HTTPS access to `*.googleapis.com`, `developerknowledge.googleapis.com`, `docs.cloud.google.com`, and `developers.google.com`. Outbound access to `raw.githubusercontent.com` and `api.github.com` is only needed at runtime when fetching additional catalog skills.
- **Do not expect the plugin to bundle all 241 skills locally:** Keeping only 5 core skills bundled is an intentional design choice so your agent stays fast and focused. We unpack how that works in Part 2.

---

## What to Read Next

In **[Part 2: Inside the Google Cloud Developer Plugin](./part-02-under-the-hood.md)**, we pop the hood open on `v1.1.26` to inspect the 4-step `gcloud` safety loop, run our live `30.67x` token-reduction benchmark against real Cloud Run services, and trace how `finding-google-skills` loads playbooks on demand with zero disk clutter.

You can also browse the companion starter slide deck ([slides.pdf](../presentations/00-starter-presentation/slides.pdf)) or try the official hands-on Codelab at [codelabs.developers.google.com/cloud-dev-plugin-agy](https://codelabs.developers.google.com/cloud-dev-plugin-agy).
