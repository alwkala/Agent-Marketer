# Google Ads Performance

<span class="status-badge status-implemented">IMPLEMENTED (Playbooks, GAQL & Editor CSV)</span>
<span class="status-badge status-external">EXTERNAL INTEGRATION (google-ads-mcp / Pipeboard / Adspirer)</span>

## Business Problem & Solution
Running Search/PMax campaigns without structured GAQL audits or character-validated bulk builds leads to wasted search-term spend, broad-geo leakage (`Presence or interest`), and unguarded live edits.

## End-to-End Scenario 3: Google Ads Audit -> Waste Analysis -> Recommendations -> Approval -> Execution

```mermaid
flowchart LR
    A["Account Discovery & gaql_library.yaml"] --> W["Search Term Waste & Quality Audit"]
    W --> LP["Landing Preflight (seo_landing_audit.py)"]
    LP --> C["3-Scenario Budget Council (+/-20%)"]
    C --> G{"Human Approval Gate"}
    G -->|"Approved Draft"| E["PAUSED MCP Create / Editor CSV"]
    G -->|"Rejected"| R["Revise Bids & Negatives"]
```

- **Required Integrations:** `google-ads-mcp` (`v0.0.6`), `pipeboard-ads` (`google_ads_*`), or `adspirer-analytics` (read-only fallback), plus `tools/seo_landing_audit.py`.
- **Human Approval Points:** Mandatory `Propose (validate_only=True) -> Checksum -> Confirm` on `google-ads-mcp`, and explicit confirmation before changing `PAUSED` campaigns to `ENABLED` on Pipeboard.
- **Data Produced:** Audit Markdown, `QAHERA-PRINT-001` A4 HTML report, `Google Ads Editor v2.14.2` CSV (`Headline <= 30`, `Description <= 90`, `Presence`, `AI Max = Off` on Maximize clicks).
- **Success Metrics:** Search-term waste reduction, CTR lift, CPA / ROAS within target unit economics.
- **Failure & Fallback Paths:** When `google-ads-mcp` is limited to Test Access (no GCP Cloud Billing), route live reads/writes through `pipeboard-ads` (`30`/week Free) or export Google Ads Editor CSVs for manual upload (`MANUAL WORKFLOW`).
