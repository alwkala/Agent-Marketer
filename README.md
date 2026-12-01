<div align="center">

<img src="docs/assets/agent-marketer-hero.jpg" alt="Agent-Marketer — Marketing Intelligence & Growth Operations Platform" width="100%"/>

# Agent-Marketer `v0.16.0`
### Autonomous Marketing Intelligence, Paid Performance Growth & B2B Acquisition Suite

**Built by Alwkala Digital Agency (`الوكالة للحلول الرقمية`) — Engineered for Measurable Pipeline, Lower Acquisition Costs, and Print-Ready Executive Reporting.**

[![Version](https://img.shields.io/badge/Version-v0.16.0-6D28D9?style=for-the-badge)](VERSION)
[![License](https://img.shields.io/badge/License-AGPL--3.0%20%7C%20Commercial-DC2626?style=for-the-badge)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![MCP Ready](https://img.shields.io/badge/MCP-Google%20Ads%20%7C%20Pipeboard%20%7C%20Adspirer-0284C7?style=for-the-badge)](tools/google_ads/tools_config.yaml)
[![RTL & LTR](https://img.shields.io/badge/BiDi-English%20%26%20Arabic%20RTL-4F46E5?style=for-the-badge)](README.ar.md)

[ English ](README.md) • [ العربية ](README.ar.md) • [ Documentation Portal ](https://alwkala.github.io/Agent-Marketer/) • [ Discussions ](https://github.com/alwkala/Agent-Marketer/discussions) • [ Support ](SUPPORT.md)

</div>

---

> [!NOTE]
> **Stop Running Disconnected Spreadsheets, Blind Ad Spend, and Generic AI Fluff.**
> **Agent-Marketer** turns autonomous coding and growth agents into a full-stack commercial growth operator—unifying **Google Ads & Meta Ads performance engineering**, **verified B2B account discovery**, **stealth web intelligence**, **vendor portal automation**, and **boardroom-ready A4 PDF/HTML dossiers** inside one auditable workspace.

---

## Why Agent-Marketer

| For Founders & Commercial Directors | For Performance Marketers | For AI Agents & Growth Engineers |
|---|---|---|
| **Built for Any Business Model**: Adapts KPI scorecards, campaign architectures, and bidding logic across **E-Commerce (`ROAS / AOV`)**, **B2B & High-Ticket Services (`CPL / SQL`)**, **SaaS (`CAC / Trial-to-Paid`)**, and **Mobile Apps (`CPI`)**. | **Zero-Waste Paid Acquisition**: Separates high-CPC and low-CPC geos, blocks retail curiosity traps with validated negative keyword lists, and deduplicates overlapping Meta/Google funnel events before reporting. | **Modular Skill Routing**: Progressive skill loading across `google-ads-performance`, `meta-ads-performance`, `tidyfactor-marketing`, `market-research`, `prospect-pipeline`, and `agency-ops`. |
| **Evidence-Backed B2B Pipeline**: Every prospect record is HTTP-verified, deduplicated in SQLite, enriched across public company channels, and exported directly for HubSpot, Zoho, Salesforce, and Google Contacts. | **Guarded Account Safety**: Enforces two-step `Propose & Confirm` checksums on `google-ads-mcp` mutations, `Paused` defaults on Google Ads Editor CSVs, and strict Read-Only separation on reporting connectors. | **Local-First & Cost-Controlled**: Runs content crawling and entity extraction against local `llama-cpp` (`port 8080`) first, keeping sensitive client data private and token costs predictable. |
| **Executive `QAHERA-PRINT-001` & Technical SEO Preflight (`tools/seo_landing_audit.py`)**: Produces `A4` HTML print packages alongside deterministic landing-page SEO checks (`<title>`, meta, canonical, bilingual `hreflang`, OpenGraph, JSON-LD, and `TTFB`) before ad spend scales. | **3-Scenario Council & Two-Track Remediation**: Evaluates `As-Is / Optimize / Hybrid Scale` budgets under `±20%` stress testing, separating immediate technical ad controls from sales/operations changes. | **Harness & Plugin Safety (`plugins/marketer`)**: Role-scoped subagents (`auditor`, `guardian`, `operator`), `PreToolUse` command safety gate (`tools/safety_gate.py`), and verified `DoD` gates. |

---

## Core Capabilities & Feature Suite

### 1. Paid Performance Marketing (`Google Ads` & `Meta Ads`)
- **Official Google Ads MCP Integration (`googleads/google-ads-mcp` `v0.0.6`)**: Structured GAQL querying via [`tools/google_ads/gaql_library.yaml`](tools/google_ads/gaql_library.yaml), resource schema inspection (`metadata_get_resource_metadata`), accessible/MCC account discovery, and guarded asset/label mutations (`Propose -> Checksum -> Confirm`) governed by [`tools/google_ads/tools_config.yaml`](tools/google_ads/tools_config.yaml).
- **Pipeboard Unified All Ads MCP (`https://ads.mcp.pipeboard.co/`)**: Single OAuth 2.0 Streamable HTTP connection providing full read+write management across Google Ads (`google_ads_*`), Meta Ads (`meta_ads_*`), GA4, and Search Console (`PAUSED` by default, with mandatory user confirmation gates and `30` executions/week across `2` ad account slots on Free).
- **Read-Only Fallback & Quota-Aware Analytics (`Adspirer`)**: Supports live Keyword Planner CPC/volume research, geo constant resolution, conversion tracking grading (`A–F`), wasted-spend diagnostics, and Meta Ads campaign/creative/placement/demographic audits.
- **Google Ads Editor `v2.14.2` Bulk Bridge**: Generates character-validated, multi-campaign CSV build sheets (`Exact`/`Phrase` keywords, 15-headline/4-description RSAs, Sitelinks, Callouts, Negatives) defaulting to `Paused` with `Presence` geo-targeting, `EU political ads = No`, `AI Max = Off` under `Maximize clicks`, and `Observation` audiences.
- **Business-Model-Agnostic Optimization**: Dedicated playbooks in [`.agents/skills/google-ads-performance/SKILL.md`](.agents/skills/google-ads-performance/SKILL.md) and [`.agents/skills/meta-ads-performance/SKILL.md`](.agents/skills/meta-ads-performance/SKILL.md) for empirical segment pruning, video retention funnels (`25% -> 50% -> 75% -> 100%`), creative fatigue thresholds, and 48h/72h kill-scale rules.

### 2. B2B Prospecting, Web Crawling & Intelligence
- **Iterative SQLite Prospect Pipeline (`tools/prospect_pipeline.py`)**: End-to-end state machine (`Discover -> Store raw evidence -> Normalize -> Deduplicate -> Verify -> Enrich -> Score -> Export`) documented in [`tools/PROSPECT_PIPELINE.md`](tools/PROSPECT_PIPELINE.md).
- **3-Layer Resilient Discovery (`tools/discover_prospects.py`)**: Combines **Camoufox** stealth browser (anti-fingerprinting/Cloudflare resistance), **Playwright Python**, and a **DuckDuckGo** no-browser fallback.
- **Multi-Platform Channel & SMTP Verification (`tools/scout/`)**: Discovers official public company channels (LinkedIn, Instagram, TikTok, YouTube, GitHub, Linktree) and verifies email deliverability via DNS/SMTP checks.
- **AI Crawling & Extraction (`crawl4ai` & `scrapegraphai` via `requirements.txt`)**: Clean Markdown conversion and structured entity/pricing extraction powered by local `llama-cpp` (`http://localhost:8080`) with cloud fallback.

### 3. Local Mission Control WebUI & CRM Export
- **Local Discovery Dashboard (`web/app.py`)**: FastAPI + Uvicorn RTL web interface (`http://127.0.0.1:8000`) for filtering prospects by country/category/status, running async discovery jobs, and exporting CSVs.
- **CRM Export Ready (`tools/export_crm.py`)**: Synchronized import packs for **HubSpot**, **Zoho**, **Salesforce**, and **Google Contacts** (all runtime outputs in `data/` remain git-ignored).

### 4. Executive Print & Document Engineering (`QAHERA-PRINT-001` & `doc-craft`)
- **`QAHERA-PRINT-001` A4 HTML Standard (`tools/google_ads/qahera_report_template.html`)**: Fixed `210mm × 297mm` `.qhr-print-sheet` layout, dark executive cover with `2×2` TOC, `Alexandria` / `Cairo` / `Inter` typography, `<bdi dir="ltr">` isolation, zero emojis, pure inline SVGs, and floating `A4 PDF` print toolbar hidden on `@media print`.
- **Multi-Format `doc-craft` Engine (`tools/doc-craft/`)**: Programmatic synthesis from Python or Markdown into **A4 PDF**, **Interactive HTML**, **Word (`.docx`)**, and **16:9 Widescreen PowerPoint (`.pptx`)**.

### 5. Embeddable Runtime SDK, HTTP Sidecar & MCP Server (`v0.16.0`)
- **Python SDK & `agent-marketer` CLI ([`pyproject.toml`](pyproject.toml))**: Install with modular extras (`[web]`, `[crawl]`, `[browser]`, `[reports]`, `[mcp]`) and embed `MarketingRuntime` with isolated `WorkspaceContext` and `DatabaseManager` (`SQLite WAL`).
- **Host-Agnostic Sidecar & Skills Bridge ([`docs/architecture/runtime-sdk.md`](docs/architecture/runtime-sdk.md))**: Run `agent-marketer serve --mode http` (OpenAPI 3.1 + async `/v1/jobs`) or `agent-marketer serve --mode mcp` with programmatic discovery over `.agents/skills/` via `SkillsRegistry`.

---

## System Architecture

```mermaid
flowchart TB
    U["Growth Operator / User"] --> AG["Antigravity Agent + Agent-Marketer"]
    AG --> RULES["Workspace Rules: GEMINI.md + agent.md"]
    AG --> SKILLS["Skills: google-ads-performance · meta-ads-performance · tidyfactor-marketing · market-research · prospect-pipeline"]

    SKILLS --> ADS["Paid Ads Layer"]
    ADS --> GMCP["google-ads-mcp v0.0.6 (GAQL, Assets, Labels)"]
    ADS --> PB["Pipeboard All Ads (ads.mcp.pipeboard.co)"]
    ADS --> ADSP["Adspirer Analytics (Read-Only Google & Meta)"]
    ADS --> GEDIT["Google Ads Editor CSV + Meta Blueprints"]

    SKILLS --> INTEL["B2B Intelligence & Pipeline"]
    INTEL --> DISC["discover_prospects.py (Camoufox / Playwright / DDG)"]
    INTEL --> SCOUT["tools/scout + crawl4ai + scrapegraphai"]
    INTEL --> CRM["tools/export_crm.py (HubSpot / Zoho / Salesforce)"]
    INTEL --> SQLITE[("data/prospects/prospect_pipeline.sqlite3 (git-ignored)")]

    AG --> OUT["Deliverables"]
    OUT --> QAHERA["data/reports/**/*.html (QAHERA-PRINT-001 A4)"]
    OUT --> DOCCRAFT["tools/doc-craft (.pdf, .docx, .pptx)"]
    OUT --> WEB["web/app.py (Local FastAPI UI)"]
```

---

## Repository Structure

```text
Agent-Marketer/
├── LICENSE                            # AGPL-3.0 open-source license
├── COMMERCIAL_LICENSE.md              # Commercial / enterprise dual-licensing terms
├── SECURITY.md                        # Vulnerability disclosure & secret hygiene policy
├── CONTRIBUTING.md                    # Open-source contribution guidelines
├── GEMINI.md                          # Workspace rules: QAHERA-PRINT-001 & secret safety
├── agent.md                           # Master routing matrix & governance rules
├── VERSION                            # Authoritative SemVer version (0.15.0)
├── CHANGELOG.md                       # Semantic release history
├── ROADMAP.md                         # Project milestones & release tracking
├── status.md                          # Operational status snapshot
├── requirements.txt                   # Root Python dependencies (WebUI, crawl4ai, doc-craft, scout)
├── .env.example                       # Environment variables template (no secrets)
├── config/
│   └── vertical_preset.yaml           # Configurable markets & B2B vertical presets
├── .github/                           # CI secret/link/IP hygiene, Dependabot, CODEOWNERS & templates
├── .agents/
│   ├── plugins/marketer/              # Plugin adapter, safety hooks & auditor/guardian/operator agents
│   └── skills/                        # Domain playbooks (google/meta ads, tidyfactor-seo, tidyfactor-marketing)
├── tests/
│   └── test_core.py                   # Automated pytest verification suite
├── tools/
│   ├── google_ads/                    # tools_config.yaml, gaql_library.yaml & qahera_report_template.html
│   ├── doc-craft/                     # Multi-format PDF, HTML, DOCX & PPTX engine
│   ├── scout/                         # Social channel & SMTP email verification
│   ├── seo_landing_audit.py           # Deterministic HTML SEO, Schema JSON-LD & TTFB preflight
│   ├── safety_gate.py                 # PreToolUse destructive-command & secret blocker
│   ├── discover_prospects.py          # Unified Camoufox / Playwright / DDG discovery
│   ├── prospect_pipeline.py           # SQLite-backed prospect state & dedup pipeline
│   ├── merge_prospects_master.py      # Generic multi-CSV deduplicator & Excel merger
│   └── export_crm.py                  # HubSpot, Zoho, Salesforce & Google Contacts exporter
├── web/
│   └── app.py                         # Local FastAPI + Uvicorn discovery dashboard
└── data/
    └── examples/                      # Synthetic schema fixtures (runtime client data is git-ignored)
```

---

## Quickstart & Technical Setup

### 1. Environment Preparation
```powershell
git clone https://github.com/alwkala/Agent-Marketer.git
cd Agent-Marketer
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
```

### 2. Google Ads MCP (`googleads/google-ads-mcp` `v0.0.6`)
Requires **Python 3.11+** and **`uv`** (already verified with `Python 3.12.4` and `uv 0.13.5`):

```powershell
# Install persistent MCP binary
uv tool install "google-ads-mcp==0.0.6"

# Authenticate Application Default Credentials (OAuth Desktop JSON, no GCP billing required for OAuth)
gcloud auth application-default login --scopes="https://www.googleapis.com/auth/adwords,https://www.googleapis.com/auth/cloud-platform" --client-id-file="PATH_TO_DESKTOP_CLIENT.json"
```

> [!TIP]
> **GCP Access Levels & Port Safety:**
> - Creating an OAuth Desktop Client in Google Cloud requires **no Free Trial or Cloud Billing**; remember to add your Google Ads account email under **Test users** when your OAuth consent screen is in *Testing*.
> - Production Google Ads API access (`Explorer Access`) requires an active paid Google Cloud Billing account. When a project is limited to **Test Access**, use the read-only **Adspirer Marketing Analytics** plugin (`adspirer-analytics_analytics`) for live Google Ads & Meta Ads audits.
> - Port `8080` is reserved for `llama-cpp` in `.env.example`; if running `google-ads-mcp` in HTTP OAuth Proxy mode, set `PORT=8090` and `GOOGLE_ADS_MCP_BASE_URL=http://localhost:8090`.

### 3. Launch Local Discovery Dashboard
```powershell
uvicorn web.app:app --host 127.0.0.1 --port 8000 --reload
```
Open `http://127.0.0.1:8000` in your browser.

---

## Skills & Routing Matrix

| Domain | Primary Skill | Execution Layer | Key Deliverables |
|---|---|---|---|
| **Google Ads Growth** | [google-ads-performance](.agents/skills/google-ads-performance/SKILL.md) | `google-ads-mcp` + `pipeboard-ads` + Editor CSV | `data/reports/google_ads/*.html, *.md, *.csv` |
| **Meta Ads Growth** | [meta-ads-performance](.agents/skills/meta-ads-performance/SKILL.md) | `pipeboard-ads` + `adspirer-analytics` + Meta Ads Manager | `data/reports/meta_ads/*.html, *.md` |
| **Direct-Response Copy & CRO** | [tidyfactor-marketing](.agents/skills/tidyfactor-marketing/SKILL.md) | CDL Layer + 7-Axis Self-Critique (`P/H/E/S/R/V/D`) | Ad matrices, landing wireframes, email flows |
| **Market & Competitor Intel** | [market-research](.agents/skills/market-research/SKILL.md) | `crawl4ai` + `scrapegraphai` (`requirements.txt`) | `data/crawls/*.json`, `data/insights/*.json` |
| **B2B Lead Pipeline** | [prospect-pipeline](.agents/skills/prospect-pipeline/SKILL.md) | `tools/prospect_pipeline.py` + `tools/scout/` | `data/prospects/*.xlsx, *.sqlite3` |
| **Technical SEO & Landing Preflight** | [tidyfactor-seo](.agents/skills/tidyfactor-seo/SKILL.md) | `tools/seo_landing_audit.py` + Search Console MCP | SEO scorecards, Schema JSON-LD, XML sitemaps |
| **Plugin Harness & Safety Gates** | [`plugins/marketer`](.agents/plugins/marketer/plugin.json) | `auditor` · `guardian` · `operator` + `safety_gate.py` | Verified DoD checks & guarded tool execution |
| **Executive Documents** | [GEMINI.md](GEMINI.md) | `tools/google_ads/qahera_report_template.html` + `tools/doc-craft/` | `A4 HTML`, `PDF`, `DOCX`, `PPTX` |

---

## Governance & Quality Standards

- **Relative Paths Discipline**: All internal documentation, skills, and reports use project-relative links (`file:///` links are strictly prohibited inside repository files).
- **Data & Currency Integrity**: Every performance report explicitly declares currency, exact date window, attribution window, and read-only vs. mutated status; incompatible currencies are never merged.
- **Release Consistency**: Every functional or documentation change updates `VERSION`, `CHANGELOG.md`, `ROADMAP.md`, and `status.md` together under strict SemVer rules.

---

## Built On & Upstream Projects

`Agent-Marketer` builds on and integrates the following open-source projects, design kits, and MCP ecosystems:

| Project / Ecosystem | Repository / Link | Role in `Agent-Marketer` |
|---|---|---|
| **Qahera UI Kit (`مكتبة تصميم قاهرة`)** | [alwkala/Qahera-UI-Kit](https://github.com/alwkala/Qahera-UI-Kit) | Visual foundation and bilingual RTL/LTR A4 layout tokens powering `QAHERA-PRINT-001` executive reports ([`qahera_report_template.html`](tools/google_ads/qahera_report_template.html)). |
| **TidyFactor & TidyFactor Marketing** | [TidyFactor](https://github.com/TidyFactor) · [TidyFactor/Marketing](https://github.com/TidyFactor/Marketing) | Contextual Decision Layer (CDL), 7-Axis CRO self-critique, MENA direct-response copywriting skills ([`.agents/skills/tidyfactor-marketing/`](.agents/skills/tidyfactor-marketing/SKILL.md)), and repository/CI governance standards. |
| **Google Ads MCP** | [googleads/google-ads-mcp](https://github.com/googleads/google-ads-mcp) | Official Google Ads API MCP server (`v0.0.6`) for GAQL audits, metadata lookup, and guarded asset/label mutations. |
| **Pipeboard & Adspirer** | [Pipeboard](https://pipeboard.co/) · [Adspirer](https://www.adspirer.com/) | Unified All-Ads OAuth MCP (`ads.mcp.pipeboard.co`) and read-only cross-channel analytics & conversion audits. |
| **Scout, Crawl4AI & ScrapeGraphAI** | [kiryano/Scout](https://github.com/kiryano/Scout) · [Crawl4AI](https://github.com/unclecode/crawl4ai) · [ScrapeGraphAI](https://github.com/ScrapeGraphAI/Scrapegraph-ai) | Official channel discovery, DNS/SMTP email verification, Markdown crawling, and local-first LLM extraction. |
| **doc-craft** | [`tools/doc-craft/`](tools/doc-craft/pyproject.toml) | Multi-format document synthesis engine (`PDF`, `HTML`, `DOCX`, `PPTX`, MIT licensed). |

---

## Licensing (`Open-Core Dual License`)

`Agent-Marketer` is dual-licensed:
- **Open-Source (`AGPL-3.0`):** Available under [`LICENSE`](LICENSE) for open-source workflows, research, and AGPL-compliant deployments.
- **Commercial / OEM License:** Required for closed-source SaaS embedding or proprietary white-label agency distribution (see [`COMMERCIAL_LICENSE.md`](COMMERCIAL_LICENSE.md)).

---

<div align="center">

**Engineered & Maintained by [Alwkala Digital Agency](https://alwkala.com) — `الوكالة للحلول الرقمية`**
<br/>
<sub>Agent-Marketer `v0.15.0` • Marketing Intelligence, Paid Acquisition & Executive Reporting</sub>

</div>
