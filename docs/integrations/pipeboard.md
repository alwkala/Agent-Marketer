# Pipeboard Unified All Ads MCP

<span class="status-badge status-external">EXTERNAL INTEGRATION</span>

- **Endpoint:** `https://ads.mcp.pipeboard.co/` (`pipeboard-ads`)
- **Capabilities:** Unified Streamable HTTP MCP covering `google_ads_*`, `meta_ads_*`, `google_analytics_*`, `google_search_console_*`, and additional ad networks (`736` tools) without GCP Cloud Billing.
- **Quota & Safety:** Free plan provides `30` executions/week and `2` ad account slots. Inspect `tools/list` (`0` quota) before `tools/call`. Store any `?token=` URL strictly inside local `~/.gemini/config/mcp_config.json`, never in tracked repo files.
