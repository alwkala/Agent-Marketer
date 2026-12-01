# Executive Reporting

<span class="status-badge status-implemented">IMPLEMENTED</span>

## End-to-End Scenario 5: Campaign Data -> Business KPIs -> Executive Report -> Action Plan

```mermaid
flowchart LR
    D["Ad Platforms / SQLite Data"] --> N["Currency & Attribution Normalization"]
    N --> K["Business-Model KPI Mapping (GEMINI.md)"]
    K --> H["QAHERA-PRINT-001 A4 HTML + Markdown"]
    K --> DC["doc-craft (.pdf, .docx, .pptx)"]
    H --> A["Two-Track Action Plan (Tech vs. Ops)"]
```

- **Required Integrations:** Read-only `pipeboard-ads` / `adspirer-analytics` / `google-ads-mcp` or local CSV/SQLite datasets.
- **Human Approval Points:** Reviewing two-track action items prior to executing budget/account changes.
- **Data Produced:** `data/reports/<channel>/*.md` and print-ready `*.html` / `.pdf` / `.pptx` (git-ignored).
- **Success Metrics:** 100% currency/date/attribution transparency, zero emojis, zero broken relative paths.
- **Failure & Fallback Paths:** If live API quotas are exhausted, render executive dossiers from verified local CSV exports.
