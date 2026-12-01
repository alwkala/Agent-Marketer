# Integrations Architecture

<span class="status-badge status-external">EXTERNAL INTEGRATION</span>

Agent-Marketer connects to external platforms through two clean boundaries:
1. **MCP Layer:** `google-ads-mcp` (`stdio`), `pipeboard-ads` (Streamable HTTP OAuth / token), `adspirer-analytics` (Read-only plugin). OpenAI Ads currently has a documented Ads Manager workflow, but no verified public API/MCP contract; see [OpenAI Ads](../integrations/openai-ads.md).
2. **Python Libraries & Local LLM:** `crawl4ai`, `scrapegraphai`, `camoufox`, `playwright`, and `llama-cpp` (`http://localhost:8080`).
