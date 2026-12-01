# Integrations Architecture

<span class="status-badge status-external">EXTERNAL INTEGRATION</span>

Agent-Marketer connects to external platforms through two clean boundaries:
1. **MCP Layer:** `google-ads-mcp` (`stdio`), `pipeboard-ads` (Streamable HTTP OAuth / token), `adspirer-analytics` (Read-only plugin).
2. **Python Libraries & Local LLM:** `crawl4ai`, `scrapegraphai`, `camoufox`, `playwright`, and `llama-cpp` (`http://localhost:8080`).
