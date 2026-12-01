# Changelog

> **Arabic Translation:** [CHANGELOG.ar.md](CHANGELOG.ar.md)

All notable changes to **Agent-Marketer** are documented in this file following [Semantic Versioning](https://semver.org/).

---

## [Unreleased]

### Governance, Safety & Documentation Standardization

- **Language & Privacy Hygiene:** Standardized root governance and documentation files ([ROADMAP.md](ROADMAP.md), [status.md](status.md), [GEMINI.md](GEMINI.md), [agent.md](agent.md), [CHANGELOG.md](CHANGELOG.md)) in English with dedicated `.ar.md` Arabic companion translations, and scrubbed legacy client-specific references from `status.md` and historical changelog entries.
- **Safety Gate & IDE Ergonomics:** Expanded [tools/safety_gate.py](tools/safety_gate.py) to block destructive PowerShell `Remove-Item` patterns, added [tests/test_safety_gate.py](tests/test_safety_gate.py), updated [01-safety-gates.md](.agents/plugins/marketer/rules/01-safety-gates.md) and [02-verification-dod.md](.agents/plugins/marketer/rules/02-verification-dod.md), and configured `.vscode/settings.json` (`yaml.customTags`) and `.vscode/tasks.json`.

---

## [0.15.0] - 2026-12-01

### Plugin Harness, `tidyfactor-seo`, Budget Council & Bilingual Docs Portal

- **Community, Support & CI Hardening (`tidyfactor-github`):**
  - Enabled **GitHub Discussions** (Announcements & Community), added [SUPPORT.md](SUPPORT.md), closed conflicting Dependabot PR `#15`, and added `pip install --dry-run -r requirements.txt` to [.github/workflows/ci-security.yml](.github/workflows/ci-security.yml).
- **Bilingual Documentation Portal (`MkDocs Material` + GitHub Pages):**
  - Added [mkdocs.yml](mkdocs.yml), [requirements-docs.txt](requirements-docs.txt), 15 bilingual documentation sections under `docs/`, brand assets ([docs/assets/agent-marketer-hero.jpg](docs/assets/agent-marketer-hero.jpg), [docs/assets/logo.svg](docs/assets/logo.svg), [docs/assets/social-preview.png](docs/assets/social-preview.png)), `Qahera UI Kit` + `TidyFactor Styler` CSS variables in [docs/assets/extra.css](docs/assets/extra.css), and automated deployment in [.github/workflows/docs.yml](.github/workflows/docs.yml).
- **Technical SEO Skill & Preflight (`tidyfactor-seo`):**
  - Added [.agents/skills/tidyfactor-seo/SKILL.md](.agents/skills/tidyfactor-seo/SKILL.md) and deterministic read-only [tools/seo_landing_audit.py](tools/seo_landing_audit.py) validating `<title>`, `meta description`, `canonical`, `hreflang`, `OpenGraph`, `Schema JSON-LD`, and `TTFB`.
- **Plugin Adapter & Safety Gate (`.agents/plugins/marketer/`):**
  - Registered [.agents/plugins.json](.agents/plugins.json), [hooks.json](.agents/plugins/marketer/hooks.json), [tools/safety_gate.py](tools/safety_gate.py), role profiles (`auditor`, `guardian`, `operator`), and mandatory DoD gates.
- **Performance Marketing Skills Upgrade:**
  - Added 3-scenario budget allocation modeling (`±20%` stress test) and separated immediate technical ad controls from commercial/organizational change tracks in `google-ads-performance` and `meta-ads-performance`.

---

## [0.14.0] - 2026-12-01

### Multi-Vertical Generalization, DB Initialization Fix & Automated Tests

- **History & Artifact Hygiene:** Removed unrelated test artifacts and IP traces from `tools/playwright/`, and fixed `39` broken relative documentation links.
- **Database & Tool Generalization:**
  - Updated `ensure_db()` in [web/app.py](web/app.py) to initialize `prospects`, `runs`, `search_log`, `jobs`, and `ui_notes` tables on fresh clones with [config/vertical_preset.yaml](config/vertical_preset.yaml) support.
  - Rebuilt [tools/merge_prospects_master.py](tools/merge_prospects_master.py) and generalized [tools/export_crm.py](tools/export_crm.py) via CLI flags.
- **Automated Testing & CI:** Added [tests/test_core.py](tests/test_core.py) and expanded [.github/workflows/ci-security.yml](.github/workflows/ci-security.yml) to check relative links, IPv4 leaks, and `pytest`.

---

## [0.13.1] - 2026-12-01

### Open-Source Attribution (`Qahera UI Kit`, `TidyFactor` & Ecosystem)

- Updated [README.md](README.md), [README.ar.md](README.ar.md), and [NOTICE](NOTICE) with explicit attribution for `alwkala/Qahera-UI-Kit`, `TidyFactor`, `TidyFactor/Marketing`, `googleads/google-ads-mcp`, `Pipeboard`, `Adspirer`, `kiryano/Scout`, `Crawl4AI`, `ScrapeGraphAI`, and `doc-craft`.

---

## [0.13.0] - 2026-12-01

### Public Open-Source Release (`AGPL-3.0` + Commercial Dual-License)

- **Licensing & Governance:** Added [LICENSE](LICENSE) (`AGPL-3.0`), [COMMERCIAL_LICENSE.md](COMMERCIAL_LICENSE.md), [NOTICE](NOTICE), [SECURITY.md](SECURITY.md), [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), and `.github/` governance files (`CODEOWNERS`, `dependabot.yml`, issue/PR templates, `ci-security.yml`).
- **Repository Hygiene:** Cleaned Git history via `git filter-repo`, consolidated Python dependencies into [requirements.txt](requirements.txt), and added synthetic fixtures in [data/examples/sample_prospects.csv](data/examples/sample_prospects.csv).

---

## [0.12.0] – [0.12.1] - 2026-12-01

### Pipeboard Unified Ads MCP & Credential Security

- Integrated `pipeboard-ads` (`https://ads.mcp.pipeboard.co/`) via Streamable HTTP and `OAuth 2.0` alongside `Adspirer` and `google-ads-mcp`, with `PAUSED` campaign defaults, `tools/list` quota discipline, and `Days 1–3` month-start lookback rules.
- Added strict MCP `?token=` credential isolation rules in [GEMINI.md](GEMINI.md).

---

## [0.10.0] – [0.11.1] - 2026-12-01

### Google Ads MCP, Meta Ads Performance, `QAHERA-PRINT-001` & Bilingual README

- Integrated `googleads/google-ads-mcp` (`v0.0.6`), GAQL templates ([tools/google_ads/gaql_library.yaml](tools/google_ads/gaql_library.yaml)), and Google Ads Editor CSV export bridge.
- Added `QAHERA-PRINT-001` bilingual A4 HTML executive report template ([tools/google_ads/qahera_report_template.html](tools/google_ads/qahera_report_template.html)).
- Created `google-ads-performance` and `meta-ads-performance` skills, plus bilingual [README.md](README.md) and [README.ar.md](README.ar.md).

---

## [0.7.0] – [0.9.3] - 2026-11-30

### Unified Python Prospecting Engine & Portal Automation

- Built unified Python discovery engine [tools/discover_prospects.py](tools/discover_prospects.py) (`Camoufox`, `Playwright Python`, `DuckDuckGo` fallback) and connected it to [web/app.py](web/app.py).
- Added [tools/prospect_pipeline.py](tools/prospect_pipeline.py) and [tools/portal_form_filler.py](tools/portal_form_filler.py) with heuristic bilingual form-field matching and interactive pause-and-wait mode.

---

## [0.1.0] – [0.6.0] - 2026-11-28

### Initial Foundation: Skills, Crawling, Extraction & Document Engine

- Established core skills (`market-research`, `prospect-list-builder`, `tidyfactor-marketing`), `tools/scout`, `crawl4ai`, `scrapegraphai`, `tools/doc-craft` (`.docx` / `.pptx`), and initial deduplication/export pipelines.
