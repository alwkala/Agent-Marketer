# Changelog

> **Arabic Translation:** [CHANGELOG.ar.md](CHANGELOG.ar.md)

All notable changes to **Agent-Marketer** are documented in this file following [Semantic Versioning](https://semver.org/).

---

## [Unreleased]

---

## [0.17.0] - 2026-12-16

### Meta Ads Campaign Creation, Organic Publishing & Enhanced Automation

- **Graph API v21.0 Write, Upload & Rules ([meta_client.py](src/agent_marketer/integrations/meta_client.py)):**
  - Added stdlib `post_multipart()`, `_major_to_minor()` currency normalization, `get_permissions()`, `upload_ad_image()`, `upload_ad_video()`, `create_campaign()`, `create_adset()` (`Advantage+ Audience` age normalization), `create_ad_creative()`, `create_ad()` (`WITH_ISSUES` abort guard), `get_page_access_token()`, `publish_fb_photo()`, `publish_fb_video()`, `publish_fb_photo_story()`, `publish_ig_media()`, `list_ad_rules()`, `create_ad_rule()`, `set_ad_rule_status()`, and `evaluate_account_health()` (`Watchdog`).
- **Guarded Publisher, Batch Scheduler & Brand-Agnostic UI ([meta_publisher.py](src/agent_marketer/modules/meta_publisher.py), [publishing.py](web/htmx/publishing.py), [overview.py](web/htmx/overview.py), [cli.py](src/agent_marketer/cli.py)):**
  - Added `MetaPublisherService` with `publish_campaign_plan()`, `publish_organic_post()`, `apply_schedule_rules()`, and `publish_content_batch()` (with optional `PUBLIC_MEDIA_BASE_URL` Instagram HTTPS bridge).
  - Added `agent-marketer meta permissions|publish-campaign|publish-post|batch-publish|watchdog|rules` CLI commands, 7-track OS overview strip, and `/ui/partials/publishing` + `/ui/actions/rules-schedule` HTMX routes.
  - Added multi-vertical [meta_inbox_automation_pack.yaml](config/meta_inbox_automation_pack.yaml) and upgraded `meta-ads-performance`, `meta-organic-publishing`, and `agency-ops` skills.

### Clean Architecture System Settings (`General` · `AI Models` · `Integrations`)

- **Domain & Application Separation ([settings_registry.py](src/agent_marketer/core/settings_registry.py), [settings_service.py](src/agent_marketer/core/settings_service.py)):**
  - Extracted typed setting specifications (`SettingSpec`), allowlists, and external tool links into the Core Domain (`settings_registry.py`) and encapsulated validation, `TokenVault` persistence, OAuth cache invalidation, and MCP/plugin readiness detection inside `SettingsService`.
- **6 Focused Settings Tabs & Companion Links ([web/htmx/settings.py](web/htmx/settings.py), [web/htmx_routes.py](web/htmx_routes.py), [dashboard.html](web/templates/dashboard.html), [google_builder.py](web/htmx/google_builder.py), [google_ads.py](web/htmx/google_ads.py)):**
  - Split `Runtime` settings into **General** (`APP_NAME`, `AGENCY_NAME`, `APP_LOGO_URL`, `APP_LOCALE`, `APP_THEME`, `APP_ACCENT_COLOR`, `OAUTH_BRIDGE_BASE_URL` with live shell hydration), **AI Models & Providers** (LLM keys, priority failover, `AI Engine` health & recent requests), and **Integrations** (`Serper`, `Tavily`, `Pipeboard Ads`, `Adspirer Analytics` status cards & keys), alongside `Google Ads`, `Meta Ads`, and `Environment Diagnostics`.

### Enriched Performance Metrics, Sorting & Column Presets (`Meta Ads` & `Google Ads`)

- **Enriched Metrics ([meta_client.py](src/agent_marketer/integrations/meta_client.py), [google_ads_client.py](src/agent_marketer/integrations/google_ads_client.py)):**
  - Added `PRIMARY_ACTION_TYPES` and `_extract_metrics()` in `MetaGraphClient` (`sweep_portfolio`, `get_campaigns_with_insights`, `get_ads_with_insights`) computing `results`, `result_type`, `cost_per_result`, `cpc`, and `cpm` alongside `spend`, `impressions`, `clicks`, `ctr`, and `frequency` (filtering `sweep_portfolio` strictly to `platform="meta"`).
  - Enriched `GoogleAdsClient.get_campaigns()` and `get_ad_groups()` with `cpm`, `results` (`conversions`), and `cost_per_result`.
- **Interactive Table Sorting, Search & Column Presets ([web/htmx/common.py](web/htmx/common.py), [web/htmx/accounts.py](web/htmx/accounts.py), [web/htmx/campaigns.py](web/htmx/campaigns.py), [web/htmx/google_ads.py](web/htmx/google_ads.py), [web/htmx/overview.py](web/htmx/overview.py)):**
  - Added `sort_rows()` and `col_preset_options()` (`all` | `perf` | `cost`) to `web/htmx/common.py`, and wired `q` search, `sort_by`, `sort_dir`, and `cols` column filtering across Meta Accounts, Meta Campaigns & Ads, Google Campaigns & Ad Groups, and Overview.

### Core AI Engine (`src/agent_marketer/ai/`) & Dual-Mode Google Ads CSV Studio

- **System-Wide AI Engine ([src/agent_marketer/ai/](src/agent_marketer/ai/__init__.py), [runtime.py](src/agent_marketer/runtime.py), [cli.py](src/agent_marketer/cli.py)):**
  - Added `AIEngine` on `MarketingRuntime.ai` with provider-agnostic `types.py`, `GeminiProvider` / `OpenAIProvider` / `LlamaCppProvider` adapters, `ProviderRouter` (priority ordering `AI_PROVIDER_ORDER`, dynamic model overrides, circuit-breaker failover, and SQLite `ai_request_log` telemetry), `ToolRegistry`, bounded `AgentLoop` with Pydantic schema self-repair, and `agent-marketer ai health` CLI.
- **Google Ads Editor CSV Studio ([google_ads_builder.py](src/agent_marketer/modules/google_ads_builder.py), [web/htmx/google_builder.py](web/htmx/google_builder.py)):**
  - Added Dual-Mode Studio (`Easy Mode` AI generation with Quick Templates + optional `SEO` landing-page context injection, and `Advanced Mode` multi-draft / multi-campaign / multi-ad-group interactive editor) supporting `Search`/`Performance Max` (`Asset Group`)/`Display`/`Demand Gen`/`Shopping`/`Video`, `Policy Self-Repair`, live char counters, `SERP Preview`, CSV table preview & clipboard copy, and `Paused`-default Google Ads Editor CSV compilation (`agent-marketer google build`).

### Multi-Platform `TokenVault`, Google Ads GAQL Client, OAuth Bridge & `FastAPI + HTMX` Dashboard

- **Encrypted Multi-Platform `TokenVault` & Clients ([meta_token_vault.py](src/agent_marketer/integrations/meta_token_vault.py), [meta_credentials.py](src/agent_marketer/integrations/meta_credentials.py), [meta_oauth_routes.py](src/agent_marketer/integrations/meta_oauth_routes.py), [google_oauth_routes.py](src/agent_marketer/integrations/google_oauth_routes.py)):**
  - Added Fernet-encrypted multi-tenant SQLite `TokenVault` (`meta` and `google_ads` platforms), `meta_token_audit`, `meta_sweep_cache`, `provider_settings`, `appsecret_proof` signing, rate-limit header awareness, `/auth/{meta,google}/*` OAuth routes, and zero-storage PHP relay ([tools/oauth_bridge/callback.php](tools/oauth_bridge/callback.php)).
  - Added read-only `GoogleAdsClient` loading canonical GAQL presets from [gaql_library.yaml](tools/google_ads/gaql_library.yaml) and `agent-marketer meta` / `agent-marketer google` CLI subcommands.
- **Unified `FastAPI + HTMX` Dashboard ([web/app.py](web/app.py), [web/htmx_routes.py](web/htmx_routes.py), [web/templates/dashboard.html](web/templates/dashboard.html)):**
  - Replaced legacy `index.html`/`app.js`/`styles.css` with a modular RTL/Dark-Mode/AR-EN `FastAPI + HTMX` workspace at `/ui` and `/` with `AGENT_MARKETER_UI_TOKEN` guard and `run=1` zero-auto-fetch controls.

---

## [0.16.1] - 2026-12-09

### Meta Organic Publishing Skill & Meta Graph API Production Guardrails

- **Meta Organic Publishing Skill ([.agents/skills/meta-organic-publishing/SKILL.md](.agents/skills/meta-organic-publishing/SKILL.md), [AGENTS.md](AGENTS.md)):**
  - Added `meta-organic-publishing` skill covering Facebook & Instagram organic posts, multi-photo carousels (`attached_media`), Stories (`photo_stories` / `video_stories`), and Reels via Official Meta Graph API `v21.0` and Chrome Meta Business Suite Planner/Composer.
- **Meta Ads Direct API Fallback & Production Guardrails ([.agents/skills/meta-ads-performance/SKILL.md](.agents/skills/meta-ads-performance/SKILL.md)):**
  - Documented direct `graph.facebook.com/v21.0` fallback when third-party MCP quotas are exhausted, `spend_cap` diagnostics, verified error resolutions (`1870189`, `1885183`, `2446493`, `pages_manage_posts`), local-market `CBO` consolidation with `<= 10`-card Carousel chunking, activation cascade verification, and AI-first F&B creative + official logo + `Pillow` Arabic rendering rules.

### Official Meta Ads & WhatsApp Business Tools MCP Routing

- **Meta Ads & WhatsApp MCP Routing ([AGENTS.md](AGENTS.md), [.agents/skills/meta-ads-performance/SKILL.md](.agents/skills/meta-ads-performance/SKILL.md)):**
  - Added Official Meta Ads MCP (`meta-ads` -> `https://mcp.facebook.com/ads`) and WhatsApp Business Tools MCP (`whatsapp-business-tools` -> `https://mcp.facebook.com/whatsapp_business_tools`) to the Meta Ads capability routing matrix and provider fallback order alongside `pipeboard-ads` and `adspirer-analytics`.
  - Hardened Meta access token (`EAA...`) and `Bearer` secret detection/redaction in [ci-security.yml](.github/workflows/ci-security.yml), [safety.py](src/agent_marketer/core/safety.py), and [audit.py](src/agent_marketer/core/audit.py), and added safe MCP server-name discovery to `doctor` ([doctor.py](src/agent_marketer/core/doctor.py)).

### Operating Framework Positioning, OpenAI Ads Skill & MCP Validation

- **OpenAI / ChatGPT Ads Skill ([.agents/skills/openai-ads-performance/](.agents/skills/openai-ads-performance/)):**
  - Added `openai-ads-performance` skill for Ads Manager and user-provided/exported data workflows (no verified public API/MCP) and updated [cli.py](src/agent_marketer/cli.py) and [tests/test_runtime.py](tests/test_runtime.py).
- **Landing Page Architect Skill ([.agents/skills/landing-page-architect/](.agents/skills/landing-page-architect/)):**
  - Added `landing-page-architect` orchestrator skill connecting `market-research` and paid acquisition skills to host UI design engines (`qahera-ui`, `tidyfactor-design`, `tidyfactor-styler`, `tidyfactor-cinematic`) with standalone fallback and mandatory `tidyfactor-seo` preflight.
- **MCP Tool Validation ([mcp_server.py](src/agent_marketer/adapters/mcp_server.py)):**
  - Added tool docstrings and stricter input validation for `seo_audit_landing_page` (mutually exclusive `url`/`html`/`file`), `prospects_query` (`1 <= limit <= 500`), and `reports_render_qahera` (`lang in {"en", "ar"}`).
- **Safe Workspace Sync (`agent-marketer sync` — [sync.py](src/agent_marketer/core/sync.py)):**
  - Added `agent-marketer sync` supporting GitHub URLs (`--branch`, `--dry-run`) and local paths to update code, skills, and docs while preserving operational `data/`, `.env`, and `*.sqlite3` files.
- **Track 1 — Core, Context Engineering & Redacted Audit (`v0.16.x` — [audit.py](src/agent_marketer/core/audit.py)):**
  - Added `AuditLogger` with automatic secret/token redaction to `<workspace_dir>/audit/runtime_audit.jsonl`, `SkillsRegistry.list_references` / `get_context_pack`, `MarketingRuntime.sync` / `audit_tail` / `audit_summary`, and CLI `--version`, `--format {json,table}`, `prospects query`, `reports render`, `audit tail|summary`, and structured JSON error envelopes ([adr-0001-core-and-context.md](docs/architecture/adr-0001-core-and-context.md)).
- **Bilingual Documentation & Host Adapters (`docs/`, [mkdocs.yml](mkdocs.yml)):**
  - Added bilingual (`en` + `ar`) guides for `agent-hosts`, `codex`, `claude-code`, `openai-ads`, `host-adapters`, and `adoption-and-community`, and updated [pyproject.toml](pyproject.toml), [ROADMAP.md](ROADMAP.md), and [status.md](status.md).

---

## [0.16.0] - 2026-12-01

### Embeddable Runtime SDK, Generic HTTP/OpenAPI Sidecar, MCP Server & Skills Bridge

- **Installable Package (`pyproject.toml` + `src/agent_marketer/`):**
  - Packaged core runtime with modular optional extras (`[web]`, `[crawl]`, `[browser]`, `[reports]`, `[mcp]`, `[all]`), packaged default assets via `importlib.resources` ([src/agent_marketer/assets/](src/agent_marketer/assets/)), and unified CLI entrypoint (`agent-marketer`).
- **Workspace Isolation, WAL Storage & Security Guards:**
  - Added [WorkspaceContext](src/agent_marketer/core/context.py), unified SQLite WAL [DatabaseManager](src/agent_marketer/core/storage.py) shared with [web/app.py](web/app.py) and [tools/prospect_pipeline.py](tools/prospect_pipeline.py), non-blocking `ApprovalHook`, `EventHook`, and SSRF / path-containment validation in [SafetyManager](src/agent_marketer/core/safety.py).
  - Scrubbed legacy vertical defaults from [tools/prospect_pipeline.py](tools/prospect_pipeline.py) and normalized [.agents/skills/agency-ops/SKILL.md](.agents/skills/agency-ops/SKILL.md) and [.agents/skills/prospect-pipeline/SKILL.md](.agents/skills/prospect-pipeline/SKILL.md).
- **Skills & Agent Workflow Bridge ([src/agent_marketer/core/skills.py](src/agent_marketer/core/skills.py)):**
  - Added `SkillsRegistry` for programmatic skill discovery, progressive reference loading, and intent routing to runtime actions.
- **Host-Agnostic Adapters (`http_sidecar.py`, `mcp_server.py`, `cli.py`):**
  - Added headless FastAPI Sidecar (`GET /health`, `/v1/skills*`, `/v1/seo/audit`, `/v1/prospects*`, `/v1/reports/qahera`, `/v1/safety/validate`, `/v1/jobs*`) with standardized JSON envelopes, optional Bearer auth, and `--port 0` handshake, plus MCP `stdio` server (`tools` + `skill://` resources).
- **Governance, Safety & Documentation Standardization:**
  - Unified English root governance docs ([ROADMAP.md](ROADMAP.md), [status.md](status.md), [GEMINI.md](GEMINI.md), [agent.md](agent.md), [CHANGELOG.md](CHANGELOG.md)) with `.ar.md` Arabic companions and added [docs/architecture/runtime-sdk.md](docs/architecture/runtime-sdk.md) / `.ar.md`.
  - Expanded [tools/safety_gate.py](tools/safety_gate.py) and added [tests/test_safety_gate.py](tests/test_safety_gate.py) and [tests/test_runtime.py](tests/test_runtime.py).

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
- Added [tools/prospect_pipeline.py](tools/prospect_pipeline.py) and `tools/portal_form_filler.py` with heuristic bilingual form-field matching and interactive pause-and-wait mode.

---

## [0.1.0] – [0.6.0] - 2026-11-28

### Initial Foundation: Skills, Crawling, Extraction & Document Engine

- Established core skills (`market-research`, `prospect-list-builder`, `tidyfactor-marketing`), `tools/scout`, `crawl4ai`, `scrapegraphai`, `tools/doc-craft` (`.docx` / `.pptx`), and initial deduplication/export pipelines.
