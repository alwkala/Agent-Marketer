# Credential & Secret Hygiene

<span class="status-badge status-implemented">IMPLEMENTED</span>

- Never store `.env`, `*client_secret*.json`, or `?token=` MCP URLs inside tracked repository files.
- Keep user-level MCP tokens strictly in `~/.gemini/config/mcp_config.json` or untracked `.env`.
- Keep OAuth JSON files outside the repo directory (e.g., `~/.gemini/secrets/`).
