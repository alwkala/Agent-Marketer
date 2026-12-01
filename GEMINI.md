# Reporting, Data & Governance Standards — Agent-Marketer

> **Arabic Translation:** [GEMINI.ar.md](GEMINI.ar.md)

1. **Executive Output Standard (`QAHERA-PRINT-001`):**
   - When producing any analytics report, campaign plan, performance audit, market study, or commercial brief in `data/reports/`, generate a print-ready `HTML` deliverable based on `tools/google_ads/qahera_report_template.html` alongside `Markdown` or `CSV` outputs as needed.
   - Enforce standard `A4` dimensions (`210mm × 297mm` via `.qhr-print-sheet`), first-page cover with a `2×2` index, floating print toolbar hidden in `@media print`, `Alexandria`, `Cairo`, and `Inter` fonts, proper document direction (`lang="ar" dir="rtl"` or `lang="en" dir="ltr"`), and `<bdi>` isolation for bidirectional text and numbers.
   - Use pure `SVG` icons only; prohibit emojis (Zero Emojis) and banned terminology across all reports and interfaces.
   - Adapt KPI cards to the client's actual business model (e.g., `ROAS / AOV / Purchase` for E-commerce, `CPL / SQL / Reply Rate` for B2B lead generation and services, `CAC / Trial-to-Paid` for SaaS).

2. **Data Integrity, Transparency & Path Governance:**
   - Use project-relative paths only inside all repository files (`file:///` absolute links are strictly prohibited in documentation and reports).
   - Always state currency, exact date range, and attribution window; never merge different currencies or incomplete periods without explicit disclosure, and clearly separate `Read-Only` diagnostics from live mutations.
   - **MCP Credential Security:** Never store MCP URLs containing authentication tokens (`?token=...`) or API secrets inside any tracked repository file; keep them strictly in local user configuration (`~/.gemini/config/mcp_config.json`) or an untracked `.env` file.
