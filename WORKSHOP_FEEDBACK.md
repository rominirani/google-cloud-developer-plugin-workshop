# Submitting Live Workshop Feedback (30-Second Setup)

Hit a bug, a confusing prompt, or something that worked great during today's workshop? Report it directly from your AI coding tool (text or screenshots) using the **Event Code (`<EVENT_CODE>`)** shared by your presenter at the start of the session.

Replace `<EVENT_CODE>` in any snippet below with today's event code.

---

## 1. Connect the Feedback MCP Server (Pick Your Tool)

### Option A: Google Antigravity
Add this block to your Antigravity MCP config (`mcp_config.json`) and refresh your MCP servers:

```json
{
  "mcpServers": {
    "workshop-feedback": {
      "serverUrl": "https://workshop-feedback-submit-ido3ocn3pq-uc.a.run.app/mcp",
      "headers": {
        "X-Workshop-Code": "<EVENT_CODE>"
      }
    }
  }
}
```

### Option B: Claude Code (1 Command)
Run this command in your terminal, then launch `claude`:

```bash
claude mcp add --transport http workshop-feedback https://workshop-feedback-submit-ido3ocn3pq-uc.a.run.app/mcp \
  --header "X-Workshop-Code: <EVENT_CODE>"
```

### Option C: Codex CLI
Add this block to `~/.codex/config.toml`:

```toml
[mcp_servers.workshop-feedback]
  url = "https://workshop-feedback-submit-ido3ocn3pq-uc.a.run.app/mcp"
  http_headers = { "X-Workshop-Code" = "<EVENT_CODE>" }
```

### Option D: Browser Fallback (Zero Harness Setup)
Open [https://workshop-feedback-submit-ido3ocn3pq-uc.a.run.app/](https://workshop-feedback-submit-ido3ocn3pq-uc.a.run.app/), enter `<EVENT_CODE>`, type your note, and press **`Cmd+V` / `Ctrl+V`** to paste screenshots directly from your clipboard.

---

## 2. How to Submit Feedback During the Labs

- **Text feedback:** Tell your agent in plain English, for example:
  *"Submit workshop feedback for Case 2: kitchen-worker returned HTTP 500 instead of 403."*
- **Adding screenshots (2 easy ways):**
  - **From your clipboard (`Cmd+Shift+4` / `Win+Shift+S`):** Click the 15-minute **Attach** link your agent returns after submitting, press **`Cmd+V` / `Ctrl+V`** anywhere on the page, and click **Upload Screenshots** (up to 3 PNG, JPEG, or WEBP images, 5 MB each).
  - **From a local file:** Mention the file path (for example *"attach `./error.png`"*), and let your agent upload it via `curl -F` after you confirm.
- **Privacy check:** Never include personal Google Cloud project IDs, API keys, or tokens. Your agent will show a short preview and ask for your confirmation before sending.

---

## 3. Optional: Make Feedback Proactive in Every Chat

Paste this short note at the start of your first workshop conversation (or drop it into your workspace `AGENTS.md` / `CLAUDE.md`):

```text
During this workshop, I have the workshop-feedback MCP server connected. If we hit an unexpected error/friction point or finish a lab cleanly, offer in one short line to log it via submit_workshop_feedback (always scrub secrets/project IDs and ask before sending).
```
