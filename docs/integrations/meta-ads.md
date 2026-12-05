# Meta Ads Integration

<span class="status-badge status-external">EXTERNAL INTEGRATION</span>

Meta Ads (`Facebook & Instagram`) is operated through:

1. **Official Meta Ads MCP (`meta-ads` → `https://mcp.facebook.com/ads`):** Meta-hosted Streamable HTTP server supporting `Facebook Login for Business` OAuth 2.0 or local `Bearer` header auth in `~/.gemini/config/mcp_config.json` (User Access Token or **Employee-role** System User token; Admin-role System User tokens are not supported). Companion server: **`whatsapp-business-tools`** (`https://mcp.facebook.com/whatsapp_business_tools`) for WABA onboarding, Cloud API phone registration, templates, and webhook testing.
2. **Read-Only Analytics (`adspirer-analytics`):** `meta_ads_analytics` and conversion-tracking audits.
3. **Fallback Read + Write (`pipeboard-ads`):** `meta_ads_*` tools when `meta-ads` is unauthenticated.

Always run read-only diagnostics first, inspect account currency/timezone, separate messaging conversions from pixel purchases, respect **Ads MCP Server Rules**, and default new campaigns/ad sets to `PAUSED`. Never store Meta tokens (`EAA...`) or `Bearer` credentials inside tracked repository files; `ci-security.yml`, `safety.py`, and `audit.py` enforce automated detection and redaction.
