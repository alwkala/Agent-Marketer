# System Operational Status

> **Arabic Translation:** [status.ar.md](status.ar.md)  
> **Last Updated:** 2026-12-13  
> **Current Release:** `v0.17.0`  
> **License:** `AGPL-3.0` (Community / Open Source) + [COMMERCIAL_LICENSE.md](COMMERCIAL_LICENSE.md)

This file summarizes the public operational status of **Agent-Marketer** components and verification gates. Client-specific datasets, reports, and credentials are strictly excluded from version control (`.gitignore`).

---

## Component Readiness Matrix

| Component | Entrypoint / Path | Status | Verification |
| :--- | :--- | :--- | :--- |
| **Marketing Intelligence & Research** | `.agents/skills/market-research/SKILL.md`, `crawl4ai`, `scrapegraphai` | `IMPLEMENTED` | `pytest -q tests/` |
| **Technical SEO & GEO Preflight** | `tools/seo_landing_audit.py`, `.agents/skills/tidyfactor-seo/SKILL.md` | `IMPLEMENTED` | `tests/test_core.py` |
| **Conversion Landing Page Architect** | `.agents/skills/landing-page-architect/SKILL.md` | `IMPLEMENTED` | Orchestrates `qahera-ui` / `tidyfactor-*` + `tidyfactor-seo` |
| **Google Ads Performance & GAQL** | `tools/google_ads/`, `.agents/skills/google-ads-performance/SKILL.md` | `IMPLEMENTED` + `EXTERNAL INTEGRATION` | `google-ads-mcp`, `pipeboard-ads`, `adspirer-analytics` |
| **Meta Ads Performance** | `.agents/skills/meta-ads-performance/SKILL.md` | `IMPLEMENTED` + `EXTERNAL INTEGRATION` | `pipeboard-ads`, `adspirer-analytics` |
| **OpenAI / ChatGPT Ads** | `.agents/skills/openai-ads-performance/SKILL.md` | `MANUAL / EXPORT WORKFLOW` | No verified public Ads API/MCP; user-provided/exported data only |
| **B2B Prospecting Pipeline** | `tools/discover_prospects.py`, `tools/prospect_pipeline.py`, `tools/scout/` | `IMPLEMENTED` | SQLite + synthetic fixtures in `data/examples/` |
| **CRM Export & Master Merge** | `tools/export_crm.py`, `tools/merge_prospects_master.py` | `IMPLEMENTED` | `tests/test_core.py` |
| **Web Workspace UI (`FastAPI + HTMX`)** | `web/app.py`, `web/htmx/`, `web/templates/dashboard.html` | `IMPLEMENTED` | `tests/test_web_htmx.py`, `tests/test_core.py` |
| **System-Wide AI Engine** | `src/agent_marketer/ai/`, `MarketingRuntime.ai` | `IMPLEMENTED` | `tests/test_ai_engine.py`, `agent-marketer ai health` |
| **Encrypted `TokenVault` & OAuth Bridge** | `src/agent_marketer/integrations/`, `tools/oauth_bridge/` | `IMPLEMENTED` | `tests/test_meta_token_vault.py`, `tests/test_meta_client.py`, `tests/test_google_ads_client.py` |
| **Google Ads CSV Studio & Settings Service** | `src/agent_marketer/modules/google_ads_builder.py`, `src/agent_marketer/core/settings_service.py` | `IMPLEMENTED` | `tests/test_google_ads_builder.py`, `tests/test_settings_service.py` |
| **Executive Reporting (`QAHERA-PRINT-001`)** | `tools/google_ads/qahera_report_template.html`, `tools/doc-craft/` | `IMPLEMENTED` | Bilingual A4 HTML / DOCX / PPTX |
| **Antigravity Host Package & Safety Gate** | `.agents/plugins/marketer/`, `tools/safety_gate.py` | `IMPLEMENTED` + `HOST-SPECIFIC` | `tests/test_safety_gate.py`, `tests/test_core.py` |
| **Embeddable Runtime SDK & Sidecar** | `src/agent_marketer/`, `pyproject.toml`, `agent-marketer` CLI | `IMPLEMENTED` | `tests/test_runtime.py` |
| **Redacted Runtime Audit & Context Pack** | `src/agent_marketer/core/audit.py`, `src/agent_marketer/core/skills.py` | `IMPLEMENTED` | `runtime_audit.jsonl`, `get_context_pack`, `tests/test_runtime.py` |
| **Safe Workspace Sync (`agent-marketer sync`)** | `src/agent_marketer/core/sync.py`, `agent-marketer sync` | `IMPLEMENTED` | Preserves `data/`, `.env`, `*.sqlite3` across updates |
| **Strict Docs, Lint & Governance CI** | `.github/workflows/ci-security.yml`, `.github/workflows/docs.yml` | `IMPLEMENTED` | `ruff`, `pytest`, `mkdocs build --strict`, `VERSION` sync |
| **Marketing Agent Operating Framework** | Runtime + skills + MCP/CLI/HTTP interfaces | `FOUNDATION / IN PROGRESS` | `docs/product/capabilities.md`, `ROADMAP.md` |
| **Bilingual Documentation Portal** | `mkdocs.yml`, `docs/` (`en` + `ar`) | `IMPLEMENTED` | `mkdocs build --strict` |

---

## Security & Privacy Boundaries

- **Zero Client Data in Repository:** All live client exports, ad account dumps, `.env` files, and `data/reports/` outputs remain local and gitignored.
- **Secret Hygiene:** `tools/safety_gate.py` (`PreToolUse` hook) and `.github/workflows/ci-security.yml` enforce secret, IPv4, and broken-link checks.
- **Ad Spend Protection:** All MCP campaign creation workflows default to `PAUSED` and require explicit user approval prior to mutation.
