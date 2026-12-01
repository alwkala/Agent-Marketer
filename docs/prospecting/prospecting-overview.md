# B2B Prospecting Overview

<span class="status-badge status-implemented">IMPLEMENTED</span>

## End-to-End Scenario 2: B2B Discovery -> Verification -> Enrichment -> Scoring -> CRM Export

```mermaid
flowchart LR
    D["discover_prospects.py (Camoufox / Playwright / DDG)"] --> M["merge_discovery.py"]
    M --> S["tools/scout/batch_scout.py (Public Channels)"]
    S --> P["prospect_pipeline.py (SQLite Dedup & HTTP Verify)"]
    P --> UI["web/app.py (Human Review Queue)"]
    UI --> CRM["export_crm.py (HubSpot / Zoho / Salesforce / Google)"]
```

- **Required Integrations:** Python 3.11+, SQLite (built-in), optional `camoufox` / `playwright`, optional DNS/SMTP connectivity for `tools/scout`.
- **Human Approval Points:** Reviewing `candidate` / `review` rows in `web/app.py` before marking `verified` and launching outreach.
- **Data Produced:** `data/prospects/prospect_pipeline.sqlite3` (authoritative), `.csv`/`.xlsx` snapshots, CRM import CSVs (all git-ignored).
- **Success Metrics:** Deduplication rate, HTTP live verification rate, public contact completeness.
- **Failure & Fallback Paths:** Browser anti-bot blocks fall back from Camoufox -> Playwright -> DuckDuckGo HTML scraping; blocked sources are marked `blocked` rather than `rejected`.
