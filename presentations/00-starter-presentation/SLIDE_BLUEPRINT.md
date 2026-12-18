# Slide Deck Blueprint: Getting Started with the Google Cloud Developer Plugin

**Target Duration:** 30 minutes (18 min slides + 8 min live demo + 4 min Q&A)
**Audience:** Beginners to experienced developers (zero prior assumptions: defines Agent Harness, Plugin, Skill, Rule, and MCP from scratch)
**Core Message:** One open, vendor-neutral plugin (`google-cloud-developer`, `v1.1.25`) works in **any Agent Harness** (Antigravity, Claude Code, Codex CLI, and any `agent-plugins.org` harness). Antigravity is used as the live example.
**Style:** Romin Irani's 1-idea-per-slide, minimal-text stage design with conversational speaker notes and zero em dashes.

---

### Slide 1 | Title (Dark) | 1.0 min
- **Headline:** Getting Started with the Google Cloud Developer Plugin
- **Subtitle:** Teach Any AI Coding Agent to Work Safely on Google Cloud
- **On-Screen Text:** `v1.1.25` | `agent-plugins.org` | Romin Irani, Google Cloud
- **Visual:** Custom flat-vector hero illustration (`slide01_hero.png`) showing a portable plugin cube linking multiple coding harnesses to Google Cloud.
- **Speaker Notes:** Welcome everyone. Today we are going to walk through the Google Cloud Developer Plugin from absolute square one. Even if you have never heard phrases like Agent Harness, Agent Skill, or MCP before walking into this room, you are in the right place. We will define every single term in plain English, show why this works in whichever AI coding tool you already prefer, use Antigravity as a quick example, and get you running safely on Google Cloud in a couple of minutes. Let's start with the problem most developers hit the very first time they ask an AI coding assistant to touch the cloud.

### Slide 2 | Hook: The Problem (Light) | 1.5 min
- **Headline:** Why AI Coding Agents Struggle on Cloud
- **On-Screen Text (3 Cards):**
  1. **Guesses Old Flags:** Invents `--min-scale` instead of `--min-instances`
  2. **Floods Its Memory:** One `list` command dumps 250 KB of JSON
  3. **Skips Safety Checks:** Suggests static JSON keys or risky deletes
- **Speaker Notes:** If you have ever asked an AI assistant to deploy a service or check your Google Cloud project, you have probably seen at least one of these three headaches. First, models learn from older blog posts on the internet, so they confidently invent flags that no longer exist, like `--min-scale` instead of `--min-instances`. Second, a single unfiltered `gcloud` list command can dump a quarter megabyte of raw JSON into the chat, crowding out your actual code. Third, without guardrails, an eager agent might suggest downloading a static JSON key file or chaining destructive delete commands together. Before we fix this, let's clarify two foundational terms that people throw around a lot right now.

### Slide 3 | Mental Model 1 (Light) | 1.5 min
- **Headline:** First: What Is an Agent Harness?
- **On-Screen Text (3 Anchor Cards + Analogy Illustration):**
  - **The AI Model:** The brain that reads and reasons
  - **The Agent Harness:** The app that gives the brain hands (files, terminal, web)
  - **Examples:** Antigravity, Claude Code, Codex CLI, and other modern AI coding editors
- **Visual:** Custom minimal flat illustration (`slide03_harness_analogy.png`).
- **Speaker Notes:** Let's demystify the phrase "Agent Harness" right away. On its own, an AI model like Gemini is just a brain in a box: it can read text and write text, but it cannot open your files, run a terminal command, or talk to Google Cloud. An Agent Harness is simply the software wrapper that gives that brain hands. Think of the AI model as a chef, and the harness as the kitchen with the knives, stove, and pantry. Popular harnesses today include Antigravity, Claude Code, and Codex CLI. Every developer has a favorite kitchen. Now, how do you teach that kitchen how to handle Google Cloud properly? That brings us to the second term: a plugin.

### Slide 4 | Mental Model 2 (Light) | 1.5 min
- **Headline:** Second: What Is an Agent Plugin?
- **On-Screen Text (3-Part Formula -> 1 Plugin):**
  - **Skills:** Step-by-step playbooks (how to do a task)
  - **Rules:** Always-on guardrails (never guess, always ask)
  - **MCP Tools:** Live connections to docs and cloud APIs
  - *Tagline:* Think of it as a Day-1 starter pack for a new teammate.
- **Speaker Notes:** If an Agent Harness is the kitchen, an Agent Plugin is the starter pack you hand a new chef on Day 1. It bundles three simple ingredients into one portable folder. First, Skills: plain Markdown playbooks that teach the agent step by step how to handle tasks like authentication or running safe commands. Second, Rules: short always-on guidelines that stay active on every turn. Third, MCP tools: MCP stands for Model Context Protocol, which you can think of like a USB-C port for AI. Instead of writing custom glue code, MCP lets any agent plug straight into live official documentation or cloud tools. And the best part? You do not have to rebuild this pack for every tool your team uses.

### Slide 5 | Core Theme: Portability (Dark) | 1.5 min
- **Headline:** One Open Plugin. Any Agent Harness.
- **On-Screen Text (Hub & Spoke Visual):**
  - Center: **`google-cloud-developer`** (`agent-plugins.org` open standard, pure Markdown + JSON)
  - Spokes: **Antigravity** (Example Today) | **Claude Code** | **Codex CLI** | **Any Open Harness**
- **Speaker Notes:** This is the single most important takeaway if your team uses more than one AI coding tool. The Google Cloud Developer Plugin is NOT locked to one IDE. It is built on the open, vendor-neutral Agent Plugins specification at `agent-plugins.org`. Inside one single folder, Google ships lightweight manifest files for Antigravity, Claude Code, Codex CLI, and any open harness supporting `agent-plugins.org`, all pointing to the exact same Markdown skills and rules. There are zero lines of custom runtime code to maintain. If one engineer loves Antigravity, another uses Claude Code, and another prefers Codex CLI, everyone gets the exact same Google Cloud safety guardrails.

### Slide 6 | Inside the Box (Light) | 1.5 min
- **Headline:** What Is Inside the Plugin?
- **On-Screen Text (3 Clean Horizontal Layers):**
  - **5 Bundled Core Skills:** Onboarding, Auth, `gcloud` Safety, Live Docs, Skill Finder
  - **1 Always-On Rule:** `google-cloud-discovery.md` (never guess a skill you have not read)
  - **1 Live MCP Server:** Developer Knowledge MCP (`developerknowledge.googleapis.com/mcp`)
- **Speaker Notes:** So what actually lands on your machine when you install `google-cloud-developer` (`v1.1.25`)? Just three lightweight pieces. Five core skills that every Google Cloud session needs on Day 1: project onboarding, keyless authentication, `gcloud` CLI safety, official doc lookup, and a skill finder. One short always-on rule that stops the agent from pretending it read a guide it never opened. And one live Remote MCP server wired straight to Google's official Developer Knowledge corpus. Let's look quickly at what each piece does for you in practice.

### Slide 7 | Skills 1 & 2: Setup & Security (Light) | 1.5 min
- **Headline:** Safe Project Setup and Zero-Key Auth
- **On-Screen Text (2 Side-by-Side Cards):**
  - **Project Onboarding (`recipe-onboarding`):** Checks personal vs. corporate orgs first. Verifies billing. Asks before creating projects.
  - **Keyless Auth (`recipe-auth`):** Zero downloaded JSON keys. Guides you to `gcloud auth login`, ADC, and Service Account Impersonation.
- **Speaker Notes:** Two of the most expensive mistakes beginners make on the cloud happen in the first ten minutes: creating a project in the wrong corporate org, or downloading a static service account JSON key file that later gets leaked to GitHub. The onboarding skill silently checks whether you are on a personal account or inside a managed company organization before creating anything. And the auth skill enforces one golden rule: never export static JSON keys. Instead, it walks you through `gcloud auth application-default login` for local dev and short-lived Service Account Impersonation when testing production permissions.

### Slide 8 | Skill 3: gcloud Guardrails (Light) | 1.5 min
- **Headline:** How It Stops `gcloud` Hallucinations
- **On-Screen Text (4-Step Process Flow):**
  1. **Check Help:** Runs `gcloud help <command>` first
  2. **Trim Output:** Probes `--limit=1`, projects `--format`
  3. **One Command:** No `&&` chains, always `--quiet` + `--project`
  4. **Denylist Gate:** Stops to ask before delete, IAM, billing, or API enable
- **Speaker Notes:** The `gcloud` skill is the everyday hero of this plugin. Whenever you ask for a cloud command, it follows a strict four-step loop. First, it checks the live `gcloud help` page for that exact subcommand instead of guessing flags from memory. Second, before listing resources, it probes one item with `--limit=1` so it learns the exact JSON field names and requests only what you need. Third, it runs one non-interactive command at a time with explicit project flags. Fourth, if a command touches the Prohibited Operations Denylist (like deleting a service, editing IAM permissions, changing billing, enabling APIs, or installing CLI components), it stops and asks for your explicit approval.

### Slide 9 | Big Impact Stat (Dark) | 1.0 min
- **Headline:** Smaller Context, Smarter Agent
- **On-Screen Text:**
  - Hero Stat: **`30x`** smaller CLI responses
  - Visual Comparison Bars:
    - Raw `gcloud run services list --format=json`: **254 KB** (~63,600 tokens)
    - With Plugin (`--format="json(name,url)"`): **8.3 KB** (~2,094 tokens)
- **Speaker Notes:** Here is a real measurement we ran on a Google Cloud project with 56 Cloud Run services. A raw `list` command dumped 254 kilobytes into the agent's context window (over 63,000 tokens, nearly a third of its working memory gone in a single step). With the plugin's two-step projection, the exact same question took just 8.3 kilobytes (about 2,000 tokens). That is a 30x reduction, saving 96.7 percent of tokens so your agent stays fast and focused on your code.

### Slide 10 | Skills 4 & 5: Live Docs & Dynamic Skills (Light) | 1.5 min
- **Headline:** Live Official Docs + 241 On-Demand Skills
- **On-Screen Text (2 Cards):**
  - **Developer Knowledge MCP:** Searches 20+ official Google doc sites live (Cloud, Gemini, ADK, Firebase, Go) with exact citations.
  - **`finding-google-skills` Router:** Searches the live 241-skill catalog, fetches only 1 to 3 needed playbooks on demand, and cleans up after itself.
- **Speaker Notes:** People often ask: why does the plugin only bundle 5 skills when Google publishes 241 skills on GitHub? Imagine trying to study for an exam by carrying all 241 textbooks into the room at once. You would drown in paper. Instead, the plugin bundles the 5 essentials plus a smart librarian called `finding-google-skills`. When you ask about BigQuery, Cloud Run, AlloyDB, or a security review, the librarian checks the live catalog index, fetches just the 1 to 3 playbooks needed for that moment, follows them, and leaves your workspace spotless. Meanwhile, Developer Knowledge MCP grounds answers against live official docs across 20+ Google developer domains.

### Slide 11 | Setup Across Harnesses (Light) | 1.5 min
- **Headline:** Install in 60 Seconds in Your Harness
- **On-Screen Text (Clean 3-Row Table):**
  - **Antigravity (Example):** `agy plugin install google-cloud-developer` (or 1-click Marketplace Add; keyless Google sign-in)
  - **Claude Code:** `claude plugin marketplace add google/skills` then `claude plugin install google-cloud-developer@google-plugins`
  - **Codex CLI:** `codex plugin marketplace add google/skills` then `codex plugin add google-cloud-developer@google-plugins`
  - *Footer note:* Also includes standard `plugin.json` and `.mcp.json` manifests for any `agent-plugins.org` harness. Claude Code and Codex CLI export `DEVELOPERKNOWLEDGE_API_KEY`.
- **Speaker Notes:** Here is how fast it is to get started, no matter which harness your team picked. In Antigravity, you can install it with one click from the Marketplace or a single `agy plugin install` command, and it uses keyless Google credentials out of the box. In Claude Code or Codex CLI, you add the `google/skills` marketplace, install `google-cloud-developer@google-plugins`, enable the Developer Knowledge API in your project, and export `DEVELOPERKNOWLEDGE_API_KEY`. Same plugin, same safety rules, any harness.

### Slide 12 | Concrete Example: Antigravity (Light) | 1.5 min
- **Headline:** Example Walkthrough: Starting in Antigravity
- **On-Screen Text (3 Numbered Step Cards):**
  1. **Add Plugin:** Customizations -> Marketplace -> Google Cloud Developer -> Add
  2. **Sign In Keylessly:** `gcloud auth login` and `gcloud auth application-default login`
  3. **Talk in Plain English:** No special syntax needed; skills activate automatically
- **Speaker Notes:** Let's trace the exact 3-step experience using Antigravity as our example. Step 1: open Customizations, Marketplace, search for "Google Cloud Developer", and click Add (or run `agy plugin install google-cloud-developer`). Step 2: make sure your terminal is signed in keylessly with `gcloud auth login` and `gcloud auth application-default login`. Step 3: just open a chat and ask a normal question in plain English. You never have to remember internal skill names or special flags. Let's switch screens and see this live.

### Slide 13 | Live Demo Transition (Dark) | 8.0 min (Live Demo)
- **Headline:** Live Demo: Watching the Plugin in Action
- **On-Screen Text (3 Watch-For Cards):**
  1. **Grounded Docs:** Ask `--min` vs `--min-instances` and watch live citations appear
  2. **Safe Listing:** List Cloud Run URLs and watch `--limit=1` + lean `--format`
  3. **Denylist Gate:** Ask to delete a test service and watch the agent pause for approval
- **Speaker Notes:** Before I switch over to Antigravity for our 8-minute live demo, keep an eye out for three specific moments. First, when I ask about Cloud Run scaling flags, watch the agent query Developer Knowledge MCP and return official documentation citations instead of guessing. Second, when I ask for our Cloud Run service URLs, watch it probe one service first and project just two fields instead of dumping a wall of JSON. Third, I will intentionally ask it to delete a service, and you will see the Prohibited Operations Denylist stop the agent cold and ask for my explicit approval. Let's dive in.

### Slide 14 | Starter Prompts to Try Today (Light) | 1.5 min
- **Headline:** Four Prompts to Try Right After Install
- **On-Screen Text (2x2 Prompt Grid):**
  - **1. Onboarding:** *"Check my GCP project, billing status, and local auth setup."*
  - **2. Keyless Auth:** *"How do I call Cloud Storage locally without a JSON key?"*
  - **3. Safe CLI + Docs:** *"List my Cloud Run URLs and explain `--min` vs `--min-instances`."*
  - **4. Skill Finder:** *"Find the right Google Cloud skills to audit bucket security."*
- **Speaker Notes:** When you get back to your desk today, try these four starter prompts in whatever harness you prefer. Prompt 1 exercises the onboarding checks. Prompt 2 proves the auth skill refuses static keys and teaches Service Account Impersonation. Prompt 3 triggers live docs plus safe `gcloud` data reduction. And Prompt 4 watches `finding-google-skills` pull a specialized security audit skill from the 241-skill catalog on demand.

### Slide 15 | Closing & Resources (Dark) | 1.0 min
- **Headline:** Start Safely on Google Cloud Today
- **On-Screen Text:**
  - **Left (3 Takeaways):**
    - One open plugin, any Agent Harness
    - Zero static keys and guarded `gcloud` commands
    - Live official docs plus 241 on-demand skills
  - **Right (Links):**
    - Plugin & Skills: `github.com/google/skills`
    - Open Plugin Spec: `agent-plugins.org`
    - Antigravity Codelab: `codelabs.developers.google.com/cloud-dev-plugin-agy`
    - Developer Knowledge MCP: `developers.google.com/knowledge/mcp`
- **Speaker Notes:** To wrap up: you do not need to memorize hundreds of cloud flags or build custom guardrails for every AI coding tool your team uses. Install one open plugin, bring it into Antigravity, Claude Code, Codex CLI, or any open harness, and start building safely on Google Cloud with live docs and zero static keys. Grab a photo of these links, try the four starter prompts today, and I would love to take your questions now.

---

### Total Pacing Check
- **Slides (14 talking slides):** ~19.5 minutes
- **Live Demo (Slide 13):** ~8.0 minutes
- **Q&A Buffer:** ~2.5 to 5.0 minutes
- **Total:** 30 minutes (or 20 minutes with a 3-minute fast demo)
