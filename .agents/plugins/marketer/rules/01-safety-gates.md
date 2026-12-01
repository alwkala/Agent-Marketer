# Rule 01: Ad Spend Safety Gates & Operational Separation

## 1. Non-Destructive Diagnosis First
- Always execute read-only performance, tracking, and landing-page SEO audits (`tools/seo_landing_audit.py`, GAQL queries, `adspirer-analytics`, read-only `pipeboard-ads`) before proposing budget shifts or mutations.

## 2. Mandatory Approval & `PAUSED` Default
- Every new Google Ads or Meta Ads campaign created via MCP (`pipeboard-ads` / `google-ads-mcp`) or exported via CSV must default to **`PAUSED`**.
- Never activate live spend without explicit user confirmation of target account ID, daily budget, geo targeting, and bidding mode.

## 3. Secret & PII Isolation
- Run `git check-ignore <path>` before saving client dumps, `.env`, `client_secret*.json`, or token-authenticated MCP configs.
- Keep `tools/safety_gate.py` checks green before committing or pushing.

## 4. Two-Track Optimization Separation
In every audit and growth roadmap (`QAHERA-PRINT-001`), separate recommendations into two distinct tracks:
1. **Immediate Technical Ad Controls:** Negative keywords, `Presence` geo-targeting, UTM/pixel fixes, broken canonical/title tags, ad-schedule adjustments, pausing high-CPA waste.
2. **Commercial & Organizational Change Track:** Sales/WhatsApp response SLA changes, pricing/offer restructuring, team training, and landing-page checkout redesigns.

## 5. Model Routing & Google/MCP Discipline
- Route high-volume extraction, classification, and batch SEO checks to fast/lightweight models (`flash` / `flash_lite`), reserving `pro` / primary models for architecture, planning, and approval-gated ad mutations.
- Keep `adspirer-analytics`, `google_analytics`, and `google_search_console` as read-only intelligence sources; require explicit user confirmation before any `google-ads-mcp` or `pipeboard-ads` write call.
