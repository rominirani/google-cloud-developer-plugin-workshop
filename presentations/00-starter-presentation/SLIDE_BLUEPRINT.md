# Slide Deck Blueprint: Getting Started with the Google Cloud Developer Plugin

**Target Duration:** 30 minutes (18.5 min slides + 8 min live demo + 3.5 min Q&A)
**Slide Count:** 15 presented slides + 1 skipped appendix slide (16 slides total in deck and exported PDF)
**Audience:** Beginners to experienced developers (zero prior assumptions: defines Agent Harness, Plugin, Skill, Rule, and MCP from scratch)
**Core Message:** One open, vendor-neutral plugin (`google-cloud-developer`, `v1.1.26`) works in **any Agent Harness** (Antigravity, Claude Code, Codex CLI, and any `agent-plugins.org` harness). Antigravity is used as the live example.
**Style:** Romin Irani's 1-idea-per-slide, minimal-text stage design with conversational speaker notes and zero em dashes.

---

### Slide 1 | Title (Dark) | 1.0 min
- **Headline:** Getting Started with the Google Cloud Developer Plugin
- **Subtitle:** Teach any AI coding agent to work safely on Google Cloud. Zero prior knowledge assumed.
- **On-Screen Text:** `STARTER GUIDE | OPEN AGENT PLUGIN (v1.1.26)` | Romin Irani | Google Cloud Developer Relations | Works in Antigravity, Claude Code, Codex CLI & any open harness
- **Visual:** Custom flat-vector hero illustration (`slide01_hero.png`) showing a portable plugin cube linking multiple coding harnesses to Google Cloud.
- **Speaker Notes:** Welcome everyone. Today we are going to walk through the Google Cloud Developer Plugin from absolute square one. Even if you have never heard phrases like Agent Harness, Agent Skill, or MCP before walking into this room, you are in the right place. We will define every single term in plain English, show why this open plugin works in whichever AI coding tool you already prefer, use Antigravity as our concrete example, and get you running safely on Google Cloud in a couple of minutes. Let's start with the problem most developers hit the very first time they ask an AI coding assistant to touch the cloud.

### Slide 2 | Hook: The Problem (Light) | 1.5 min
- **Headline:** Why AI Coding Agents Struggle on Cloud
- **On-Screen Text (3 Cards):**
  1. **Guesses Old Flags:** Models learn from older blog posts and invent flags that fail in your terminal (`--min-scale=1 (invalid!)`)
  2. **Floods Its Memory:** One unfiltered list command dumps huge JSON and pushes your code out of context (`46 KB (just 9 services)`)
  3. **Skips Safety Checks:** Without guardrails, agents suggest static JSON keys or run destructive deletes (`keys create / delete`)
- **Speaker Notes:** If you have ever asked an AI coding assistant to deploy an app or inspect your Google Cloud project, you have probably bumped into at least one of these three headaches. First, models learn from older tutorials on the web, so they confidently invent flags that do not exist, like `--min-scale` instead of `--min-instances`. Second, a single unfiltered `gcloud` list command can dump a quarter megabyte of raw JSON into the chat, crowding out your actual code. Third, without guardrails, an eager agent might suggest downloading a static JSON key file or running a destructive delete command without checking first. Before we look at the fix, let's explain two simple terms that people use all the time: Agent Harness and Agent Plugin.

### Slide 3 | Mental Model 1 (Light) | 1.5 min
- **Headline:** First: What Is an Agent Harness?
- **On-Screen Text (3 Anchor Cards + Analogy Illustration):**
  - **The AI Model (The Brain):** Reads your question, writes code, and plans steps. On its own, it cannot touch your computer.
  - **The Agent Harness (The Kitchen):** The app or CLI that gives the brain hands: reading files, running terminal commands, and calling tools.
  - **Popular Agent Harnesses:** Antigravity, Claude Code, Codex CLI, and other modern AI coding editors.
- **Visual:** Custom minimal flat illustration (`slide03_harness_analogy.png`).
- **Speaker Notes:** Let's demystify the phrase Agent Harness right away. On its own, an AI model like Gemini is just a brain in a box: it can read text and write text, but it cannot open your files, run a terminal command, or talk to Google Cloud. An Agent Harness is simply the software app that gives that brain hands. Think of the AI model as a smart chef, and the Agent Harness as the kitchen with the knives, stove, and pantry. Popular harnesses today include Antigravity, Claude Code, and Codex CLI. Every developer has a favorite kitchen. Now, how do you teach that kitchen how to handle Google Cloud safely? That brings us to Concept 2: what is a plugin?

### Slide 4 | Mental Model 2 (Light) | 1.5 min
- **Headline:** Second: What Is an Agent Plugin?
- **On-Screen Text (3-Part Formula -> 1 Plugin):**
  - **Skills (Step-by-step playbooks):** Plain Markdown guides that teach the agent how to do a task cleanly.
  - **Rules (Always-on guardrails):** Short house rules active on every turn (never guess, always confirm).
  - **MCP Tools (Live USB-C connectors):** Model Context Protocol plugs the agent into live docs and cloud APIs.
  - *Tagline:* `1 Portable Agent Plugin = A Day-1 Starter Pack for Your AI Teammate` (Install one folder instead of copying dozens of prompts, rules, and server URLs by hand.)
- **Speaker Notes:** If an Agent Harness is the kitchen, an Agent Plugin is the Day-1 starter pack you hand a new teammate. It bundles three simple ingredients into one portable folder. First, Skills: plain Markdown playbooks that teach the agent how to run safe commands or set up keyless login. Second, Rules: short always-on guidelines that stay active on every single prompt. Third, MCP Tools: MCP stands for Model Context Protocol, which you can think of as a USB-C port for AI. Instead of writing custom glue code, MCP lets any agent plug straight into live official documentation or Google Cloud tools. And here is the part teams love most: you can drop this exact same plugin into any Agent Harness.

### Slide 5 | Core Theme: Portability (Dark) | 1.5 min
- **Headline:** One Open Plugin. Any Agent Harness.
- **On-Screen Text (Hub & Spoke Visual):**
  - Center: **`google-cloud-developer`** (Open `agent-plugins.org` v1.0.0 standard, Pure Markdown + JSON, 0 lines runtime code)
  - Spokes: **Antigravity** (Example today, 1-click Marketplace or `agy` CLI) | **Claude Code** (`claude plugin install`) | **Codex CLI** (`codex plugin add`) | **Any Open Harness** (`plugin.json` + `.mcp.json`)
- **Speaker Notes:** This slide is the big takeaway if your engineering team uses more than one AI coding tool. The Google Cloud Developer Plugin is NOT tied to one IDE. It is built on the open, vendor-neutral Agent Plugins standard at `agent-plugins.org`. Inside one single folder, Google ships tiny manifest files for Antigravity, Claude Code, Codex CLI, and any open harness supporting `agent-plugins.org`, all pointing to the exact same Markdown skills and rules. There are zero lines of custom runtime code to maintain. Today we will use Antigravity as our live example, but if your teammate prefers Claude Code or Codex CLI, they get the exact same Google Cloud safety guardrails.

### Slide 6 | Inside the Box (Light) | 1.5 min
- **Headline:** What Is Inside the Plugin?
- **On-Screen Text (3 Clean Horizontal Layers):**
  - **5 Core Skills (Everyday Google Cloud Playbooks):** 1) Project Onboarding, 2) Keyless Auth, 3) `gcloud` CLI Safety, 4) Official Docs Lookup, 5) Skill Finder
  - **1 Routing Rule (`google-cloud-discovery.md`, Always On):** Prevents the agent from guessing what a cloud skill says. Tells it to fetch specialized skills on demand.
  - **1 Remote MCP (Developer Knowledge Remote MCP):** Live HTTPS docs (`developerknowledge.googleapis.com/mcp`) across 20+ official Google doc sites.
- **Speaker Notes:** So what actually lands on your laptop when you install `google-cloud-developer` version 1.1.26? Just three clean, lightweight pieces. Five bundled core skills that every single Google Cloud developer needs on Day 1: project onboarding, keyless auth, `gcloud` safety, official docs lookup, and a skill finder. One always-on routing rule that keeps the agent honest by forbidding it from pretending it read a skill it never opened. And one live Remote MCP server pointing straight to Google's official Developer Knowledge service. Let's look at how these five skills protect you every day.

### Slide 7 | Skills 1 & 2: Setup & Security (Light) | 1.5 min
- **Headline:** Safe Project Setup and Zero-Key Auth
- **On-Screen Text (2 Side-by-Side Cards):**
  - **Smart First-Project Setup (`google-cloud-recipe-onboarding`):** Checks personal vs. company org first. Stops shadow IT in enterprise accounts. Verifies billing before creating resources. Asks explicit consent before any change. Ideal for first-time projects & sandboxes.
  - **Zero Static JSON Keys (`google-cloud-recipe-auth`):** Local CLI: `gcloud auth login`. Local code: Application Default Creds. IAM testing: Service Account Impersonation. Cloud Run: Attached Service Account. Never downloads `service-account-key.json`.
- **Speaker Notes:** Two of the most painful beginner mistakes happen in the first ten minutes on the cloud: creating a project in the wrong corporate org, or downloading a static service account JSON key file that later gets accidentally pushed to GitHub. The onboarding skill checks quietly whether you are on a personal account or inside a managed company organization before creating anything. And the auth skill enforces one golden rule: never export static JSON keys. Instead, it guides you to keyless local credentials and short-lived Service Account Impersonation.

### Slide 8 | Skill 3: gcloud Guardrails (Light) | 1.5 min
- **Headline:** How It Stops `gcloud` Hallucinations
- **On-Screen Text (4-Step Process Flow):**
  1. **Check Help:** Runs live `gcloud help <cmd>` first. Never guesses flags from memory.
  2. **Trim Output:** Probes `--limit=1` first, then projects only needed fields with `--format`.
  3. **One Command:** No `&&` or `|` chains. Always passes `--quiet` and explicit `--project` flags.
  4. **Denylist Gate:** Stops to ask before delete, IAM edits, billing, API enable, or CLI installs.
- **Speaker Notes:** The `gcloud` skill is the everyday safety net of this plugin. Before proposing or running a command, it follows a strict four-step loop. Step 1: check live `gcloud help` for that exact subcommand, which catches hallucinated flags like `--min-scale` before they fail. Step 2: probe one item with `--limit=1` so it learns the real field names and fetches only what you asked for. Step 3: run one non-interactive command at a time with `--quiet` and an explicit `--project` flag. Step 4: if a task touches the Prohibited Operations Denylist (like deleting resources, editing IAM roles, touching billing, enabling APIs, or installing CLI components), it stops and asks for your explicit approval.

### Slide 9 | Skills 4 & 5: Live Docs & Dynamic Skills (Light) | 1.5 min
- **Headline:** Live Official Docs + 241 On-Demand Skills
- **On-Screen Text (2 Cards):**
  - **20+ Developer Knowledge Remote MCP (`developerknowledge.googleapis.com/mcp`):** Live official docs over HTTPS across Cloud, Gemini, ADK, Firebase, and Go. Returns exact doc citations & snippets with built-in REST fallback if offline or 429.
  - **241 On-Demand Skills (`finding-google-skills`, `github.com/google/skills`):** Searches live `google/skills` catalog (`index.json`), loads only 1 to 3 skills per task across Cloud Run, BigQuery, WAF Triad & Arch, with ephemeral fetch and zero disk clutter.
- **Speaker Notes:** People often ask why the plugin only bundles 5 skills when Google publishes 241 skills on GitHub. Imagine trying to carry 241 textbooks into a meeting just in case one topic comes up. Instead, the plugin bundles the 5 essentials plus a smart librarian called `finding-google-skills`. When you ask about BigQuery, AlloyDB, Cloud Run, or a Well-Architected security review, it checks the live catalog, fetches just 1 to 3 matching playbooks for that session, and leaves your workspace clean. Alongside that, Developer Knowledge MCP grounds answers against 20+ official Google documentation sites live.

### Slide 10 | Setup Across Harnesses (Light) | 1.5 min
- **Headline:** Install in 60 Seconds in Your Harness
- **On-Screen Text (Clean 3-Row Table):**
  - **Antigravity (Example Today):** `agy plugin install google-cloud-developer` (or 1-click Add in Antigravity Marketplace) | Keyless Google Sign-In (Out of the box)
  - **Claude Code:** `claude plugin marketplace add google/skills` then `claude plugin install google-cloud-developer@google-plugins` | Enable API + export `DEVELOPERKNOWLEDGE_API_KEY`
  - **Codex CLI:** `codex plugin marketplace add google/skills` then `codex plugin add google-cloud-developer@google-plugins` | Enable API + `config.toml` + `DEVELOPERKNOWLEDGE_API_KEY`
  - *Footer note:* Also includes standard `plugin.json` and `.mcp.json` manifests for any `agent-plugins.org` harness.
- **Speaker Notes:** Here is how quick installation is across different harnesses. In Antigravity, you can click Add in the Marketplace or run a single `agy plugin install` command, and it uses keyless Google credentials automatically. In Claude Code or Codex CLI, you add the `google/skills` marketplace, install `google-cloud-developer@google-plugins`, enable the Developer Knowledge API in your GCP project, and export `DEVELOPERKNOWLEDGE_API_KEY`. Same open plugin, same guardrails, whichever tool your team uses.

### Slide 11 | Concrete Example: Antigravity (Light) | 1.5 min
- **Headline:** Three Steps to Get Started in Antigravity
- **On-Screen Text (3 Numbered Step Cards):**
  1. **Add the Plugin:** Open Customizations > Marketplace, search Google Cloud Developer, click Add (`agy plugin install google-cloud-developer`)
  2. **gcloud & Sign In:** Ask agent to install gcloud (with consent), then run login yourself in terminal (`gcloud auth login`, `gcloud auth application-default login`)
  3. **Ask in Plain English:** Docs, WAF & Arch prompts work even before gcloud; live cloud calls use Step 2 (`"List my Cloud Run URLs in YOUR_PROJECT_ID"`)
- **Speaker Notes:** Using Antigravity as our example, getting started takes three simple steps, with one important detail for true first-time users. Step 1: add Google Cloud Developer from the Marketplace or run `agy plugin install google-cloud-developer`. At this point in Antigravity, live documentation, WAF interviews, and Solution Architecture prompts already work because Developer Knowledge MCP uses your Google sign-in. Step 2: once you want the agent to inspect or deploy live Google Cloud resources, you need the `gcloud` CLI installed and signed in. If you do not have `gcloud` installed yet, just ask the agent *"Help me get started on Google Cloud"*. The onboarding skill checks for `gcloud`, asks your explicit permission before installing it (never silently), and then instructs you to run `gcloud auth login` and `gcloud auth application-default login` yourself in your own terminal so you can complete browser OAuth sign-in safely. Step 3: ask in plain English without memorizing any skill names. Let's watch this live.

### Slide 12 | Live Demo Transition (Dark) | 8.0 min (Live Demo)
- **Headline:** Watching the Plugin in Action
- **On-Screen Text (3 Watch-For Cards):**
  1. **Grounded Official Docs:** Ask `--min` vs `--min-instances`. Watch Developer Knowledge MCP cite live docs.
  2. **30x Leaner Listing:** List Cloud Run URLs. Watch `--limit=1` probe + targeted `--format`.
  3. **Denylist Safety Stop:** Ask to delete a service. Watch the agent halt and ask for approval.
- **Speaker Notes:** Before I switch windows into Antigravity for our live demo, watch closely for three moments. First, when I ask about Cloud Run scaling flags, notice how the agent queries Developer Knowledge MCP and returns official citations instead of guessing. Second, when I ask for our Cloud Run service URLs, watch it run a quick `--limit=1` schema probe and project only two fields. Third, I will intentionally ask it to delete a service, and you will see the Prohibited Operations Denylist stop the agent cold and wait for my explicit yes. Let's run it live.

### Slide 13 | Starter Prompts to Try Today (Light) | 1.5 min
- **Headline:** Four Starter Prompts Right After Install
- **On-Screen Text (2x2 Prompt Grid):**
  - **Onboarding Skill:** *"Check my GCP project, billing status, and local authentication setup."*
  - **Zero-Key Auth Skill:** *"How do I call Cloud Storage locally without creating a JSON key file?"*
  - **gcloud + Live Docs:** *"List my Cloud Run URLs in YOUR_PROJECT_ID and explain --min vs --min-instances."*
  - **Skill Finder (241 Skills):** *"Find the right Google Cloud skills to audit my bucket security posture."*
- **Speaker Notes:** When you get back to your desk today, snap a photo of these four starter prompts and run them in whichever Agent Harness you use. Prompt 1 exercises onboarding checks. Prompt 2 confirms the auth skill refuses static JSON keys and teaches impersonation. Prompt 3 pairs live official docs with safe `gcloud` data reduction. And Prompt 4 watches `finding-google-skills` pull a specialized security audit skill from the 241-skill catalog on demand.

### Slide 14 | Closing & Resources (Dark) | 1.0 min
- **Headline:** Start Safely on Google Cloud Today
- **On-Screen Text:**
  - **Left (3 Takeaways):**
    - One Open Plugin, Any Harness: Install once across Antigravity, Claude Code, Codex CLI, or any open harness.
    - Safety & Keyless Auth Built In: Zero static JSON keys, live `gcloud help` checks, and a human Denylist gate.
    - Always Current, Never Bloated: Live official docs via MCP plus 241 on-demand skills loaded only when needed.
  - **Right (Links to Get Started):**
    - Plugin & 241 Skills Repo: `github.com/google/skills`
    - Open Agent Plugins Spec: `agent-plugins.org`
    - Antigravity Hands-On Codelab: `codelabs.developers.google.com/cloud-dev-plugin-agy`
    - 5-Part Series, Code & 3 Slide Decks: `rominirani/google-cloud-developer-plugin-workshop`
- **Speaker Notes:** To wrap up: you do not need to memorize hundreds of cloud flags or build separate guardrails for every AI coding tool your team uses. Install one open plugin, use it inside Antigravity, Claude Code, Codex CLI, or any open harness, and start working safely on Google Cloud with live docs and zero static keys. Grab a photo of these links, try the four starter prompts today, and I would love to answer your questions.

### Slide 15 | Thank You & Q&A (Dark) | Q&A
- **Headline:** Thank You!
- **Subtitle:** Questions & Discussion
- **On-Screen Text:** `GOOGLE CLOUD DEVELOPER PLUGIN` | `Thank You!` | `Questions & Discussion`
- **Speaker Notes:** *(Leave on screen during audience Q&A and open discussion.)*

### Slide 16 | Appendix: Big Impact Stat (Dark, Skipped in Live Deck) | Optional (+1.0 min)
- **Status:** Marked **Skipped** in Google Slides (backup benchmark slide for Q&A or offline PDF reference)
- **Headline:** Smaller Context, Smarter Agent
- **On-Screen Text:**
  - Hero Stat: **`30.7x`** smaller CLI output (96.7% fewer tokens)
  - Visual Comparison Bars (Live Benchmark: Listing 9 Cloud Run Services):
    - Without Plugin (`gcloud run services list --format=json`): **46,068 bytes** (~11,517 tokens)
    - With Plugin (`--format="json(metadata.name,status.url)"`): **1,502 bytes** (~375 tokens)
  - Footer callout: *Less noise in context means faster answers, lower cost, and higher accuracy.*
- **Speaker Notes:** Here is a real measurement we captured on a Google Cloud project with 56 Cloud Run services. A raw list command dumped 254 kilobytes into the chat, over 63,000 tokens, burning nearly a third of the model's working memory on a single lookup. With the plugin's two-step projection, the exact same answer took just 8.3 kilobytes, roughly 2,000 tokens. That is a 30x reduction. Think of it like asking a friend for one phone number instead of handing them the entire city phone book.

---

### Total Pacing Check
- **Presented Slides (15 slides: 13 talking slides + Slide 12 Live Demo + Slide 15 Thank You):** ~18.5 minutes of slides
- **Live Demo (Slide 12):** ~8.0 minutes
- **Q&A Buffer (Slide 15):** ~3.5 to 5.0 minutes
- **Optional Appendix Slide (Slide 16, Skipped):** +1.0 minute if asked about token savings during Q&A
- **Total:** 30 minutes (or 20 minutes with a 3-minute fast demo)
