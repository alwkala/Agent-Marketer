# Platform Overview

<span class="status-badge status-implemented">IMPLEMENTED</span>

Agent-Marketer is a local-first workspace and Python/MCP automation suite designed to orchestrate marketing research, paid advertising audits, B2B lead pipelines, landing-page SEO preflights, and print-ready executive reporting.

## Core Modules

| Layer | Purpose | Key Files | Status |
| :--- | :--- | :--- | :--- |
| **Agent Routing & Harness** | Skill routing, tool-effect rules, safety hooks | `agent.md`, `.agents/plugins/marketer/` | `IMPLEMENTED` |
| **Paid Ads Playbooks** | Google Ads & Meta Ads audits, Editor CSVs, budgets | `.agents/skills/google-ads-performance/`, `meta-ads-performance/` | `IMPLEMENTED` + `EXTERNAL INTEGRATION` |
| **SEO & Copy Skills** | Landing preflight, JSON-LD, 7-Axis direct-response copy | `.agents/skills/tidyfactor-seo/`, `tidyfactor-marketing/` | `IMPLEMENTED` |
| **B2B Prospect Pipeline** | Discovery, SQLite deduplication, verification, CRM CSV | `tools/prospect_pipeline.py`, `tools/discover_prospects.py`, `tools/scout/` | `IMPLEMENTED` |
| **Executive Reporting** | `QAHERA-PRINT-001` A4 HTML, PDF, DOCX, PPTX | `tools/google_ads/qahera_report_template.html`, `tools/doc-craft/` | `IMPLEMENTED` |
| **Local Console UI** | RTL FastAPI dashboard for filtering & job runs | `web/app.py` | `IMPLEMENTED` |
