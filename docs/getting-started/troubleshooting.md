# Troubleshooting

<span class="status-badge status-implemented">IMPLEMENTED</span>

| Issue | Root Cause | Resolution |
| :--- | :--- | :--- |
| **`google-ads-mcp` `403: access_denied` on OAuth** | GCP OAuth app is in *Testing* mode without your email listed | Add your Google Ads login email under **Test users** in Google Cloud Console. |
| **Google Ads API Developer Token Test-Account Error** | GCP project lacks active Cloud Billing for Explorer Access | Use `pipeboard-ads` (`ads.mcp.pipeboard.co`) or `adspirer-analytics` for live accounts. |
| **Port `8080` collision** | `llama-cpp` uses port `8080` by default | Set `PORT=8090` if running `google-ads-mcp` in HTTP OAuth Proxy mode. |
| **Adspirer quota `15/15` exhausted** | Monthly Free-tier call limit reached | Route read+write queries to `pipeboard-ads` (`30`/week Free) or local GAQL. |
| **Hook path error in Antigravity plugin** | Plugin CWD executes inside `.agents/plugins/marketer/` | Ensure `.agents/plugins/marketer/tools/safety_gate.py` exists alongside `hooks.json`. |
