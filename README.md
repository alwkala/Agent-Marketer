<div align="center">

# Agent-Marketer `v0.12.0`
### Autonomous Marketing Intelligence, Paid Performance Growth & B2B Acquisition Suite

**Built by Alwkala Digital Agency (`الوكالة للحلول الرقمية`) — Engineered for Measurable Pipeline, Lower Acquisition Costs, and Print-Ready Executive Reporting.**

[![Version](https://img.shields.io/badge/Version-v0.12.0-6D28D9?style=for-the-badge)](VERSION)
[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](.env.example)
[![MCP Ready](https://img.shields.io/badge/MCP-Google%20Ads%20%7C%20Pipeboard%20%7C%20Adspirer-0284C7?style=for-the-badge)](tools/google_ads/tools_config.yaml)
[![Reports](https://img.shields.io/badge/Reports-QAHERA--PRINT--001%20A4-059669?style=for-the-badge)](tools/google_ads/qahera_report_template.html)
[![RTL & LTR](https://img.shields.io/badge/BiDi-English%20%26%20Arabic%20RTL-4F46E5?style=for-the-badge)](README.ar.md)

[ English ](README.md) • [ العربية ](README.ar.md)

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
| **Executive `QAHERA-PRINT-001` Dossiers**: Produces exact `210mm × 297mm` `A4` HTML print packages, Word specs, PowerPoint decks, and PDFs with zero emojis and crisp inline SVGs. | **Real-Time Conversion Audits**: Flags broken `PAGE_VIEW`-only goals, missing Enhanced Conversions/CAPI, mid-video retention drops, and audience overlap before scaling spend. | **Full Release Governance**: Synchronized `VERSION`, `CHANGELOG.md`, `ROADMAP.md`, `status.md`, and relative-path discipline enforced across every update. |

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
- **AI Crawling & Extraction (`tools/crawl4ai/` & `tools/scrapegraphai/`)**: Clean Markdown conversion and structured entity/pricing extraction powered by local `llama-cpp` (`http://localhost:8080`) with cloud fallback.

### 3. Vendor Portal Automation & Local Mission Control WebUI
- **Pre-Qualification & Portal Automation (`tools/vendor_portal_automator.py` & `tools/portal_form_filler.py`)**: Matches bilingual (Arabic/English) supplier registration forms via token-based matching, traverses `iframes`, highlights auto-filled fields visually, and pauses in safe Human-in-the-Loop mode before submission.
- **Local Discovery Dashboard (`web/app.py`)**: FastAPI + Uvicorn RTL web interface (`http://127.0.0.1:8000`) for filtering prospects by country/category/status, running async discovery jobs, and exporting CSVs.
- **CRM Export Ready (`tools/export_crm.py`)**: Synchronized import packs for **HubSpot**, **Zoho**, **Salesforce**, and **Google Contacts**.

### 4. Executive Print & Document Engineering (`QAHERA-PRINT-001` & `doc-craft`)
- **`QAHERA-PRINT-001` A4 HTML Standard (`tools/google_ads/qahera_report_template.html`)**: Fixed `210mm × 297mm` `.qhr-print-sheet` layout, dark executive cover with `2×2` TOC, `Alexandria` / `Cairo` / `Inter` typography, `<bdi dir="ltr">` isolation, zero emojis, pure inline SVGs, and floating `A4 PDF` print toolbar hidden on `@media print`.
- **Multi-Format `doc-craft` Engine (`tools/doc-craft/`)**: Programmatic synthesis from Python or Markdown into **A4 PDF**, **Interactive HTML**, **Word (`.docx`)**, and **16:9 Widescreen PowerPoint (`.pptx`)**.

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

    SKILLS --> INTEL["B2B Intelligence & Automation"]
    INTEL --> DISC["discover_prospects.py (Camoufox / Playwright / DDG)"]
    INTEL --> SCOUT["tools/scout + crawl4ai + scrapegraphai"]
    INTEL --> PORTAL["vendor_portal_automator.py + portal_form_filler.py"]
    INTEL --> SQLITE[("data/prospects/prospect_pipeline.sqlite3")]

    AG --> OUT["Deliverables"]
    OUT --> QAHERA["data/reports/**/*.html (QAHERA-PRINT-001 A4)"]
    OUT --> DOCCRAFT["tools/doc-craft (.pdf, .docx, .pptx)"]
    OUT --> WEB["web/app.py (Local FastAPI UI)"]
```

---

## Repository Structure

```text
Agent-Marketer/
├── GEMINI.md                          # Workspace rules: QAHERA-PRINT-001 & data integrity
├── agent.md                           # Master routing matrix & governance rules
├── VERSION                            # Authoritative SemVer version (0.11.1)
├── CHANGELOG.md                       # Semantic release history
├── ROADMAP.md                         # Project milestones & release tracking
├── status.md                          # Operational status snapshot
├── .env.example                       # Environment variables template (no secrets)
├── .agents/
│   └── skills/
│       ├── google-ads-performance/    # Google Ads MCP, GAQL & Editor CSV skill
│       ├── meta-ads-performance/      # Meta Ads audit, funnel & planning skill
│       ├── tidyfactor-marketing/      # Direct-response copywriting & 7-Axis CRO suite
│       ├── market-research/           # Competitor teardowns & pricing intelligence
│       ├── prospect-list-builder/     # B2B account qualification & enrichment
│       ├── prospect-pipeline/         # Iterative SQLite discovery pipeline
│       └── agency-ops/                # Client onboarding, audits & sprint workflows
├── tools/
│   ├── google_ads/
│   │   ├── tools_config.yaml          # Namespace enable/disable policy for google-ads-mcp
│   │   ├── gaql_library.yaml          # 8 structured GAQL query presets for search_search
│   │   └── qahera_report_template.html# Reusable QAHERA-PRINT-001 A4 HTML base template
│   ├── doc-craft/                     # Multi-format PDF, HTML, DOCX & PPTX engine
│   ├── crawl4ai/                      # High-speed markdown web crawler
│   ├── scrapegraphai/                 # LLM-guided structured extraction
│   ├── scout/                         # Social channel & SMTP email verification
│   ├── discover_prospects.py          # Unified Camoufox / Playwright / DDG discovery
│   ├── prospect_pipeline.py           # SQLite-backed prospect state & dedup pipeline
│   ├── vendor_portal_automator.py     # Supplier portal registry & auto-fill payloads
│   └── portal_form_filler.py          # Bilingual DOM form matcher & safe filler
├── web/
│   └── app.py                         # Local FastAPI + Uvicorn discovery dashboard
└── data/
    ├── prospects/                     # Verified B2B master sheets, SQLite DB & portals
    ├── vendor_profile/                # Company pre-qualification dossier JSON
    └── reports/
        ├── google_ads/                # Google Ads audits, blueprints & Editor CSVs
        └── meta_ads/                  # Meta Ads performance audits & campaign plans
```

---

## Quickstart & Technical Setup

### 1. Environment Preparation
```powershell
# Clone repository and configure local environment variables
cp .env.example .env
# Edit .env with optional local LLM (llama-cpp on port 8080) or search keys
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
| **Market & Competitor Intel** | [market-research](.agents/skills/market-research/SKILL.md) | `tools/crawl4ai/` + `tools/scrapegraphai/` | `data/crawls/*.json`, `data/insights/*.json` |
| **B2B Lead Pipeline** | [prospect-pipeline](.agents/skills/prospect-pipeline/SKILL.md) | `tools/prospect_pipeline.py` + `tools/scout/` | `data/prospects/*.xlsx, *.sqlite3` |
| **Executive Documents** | [GEMINI.md](GEMINI.md) | `tools/google_ads/qahera_report_template.html` + `tools/doc-craft/` | `A4 HTML`, `PDF`, `DOCX`, `PPTX` |

---

## Governance & Quality Standards

- **Relative Paths Discipline**: All internal documentation, skills, and reports use project-relative links (`file:///` links are strictly prohibited inside repository files).
- **Data & Currency Integrity**: Every performance report explicitly declares currency, exact date window, attribution window, and read-only vs. mutated status; incompatible currencies are never merged.
- **Release Consistency**: Every functional or documentation change updates `VERSION`, `CHANGELOG.md`, `ROADMAP.md`, and `status.md` together under strict SemVer rules.

---

<div align="center">

**Engineered & Maintained by [Alwkala Digital Agency](https://alwkala.com) — `الوكالة للحلول الرقمية`**
<br/>
<sub>Agent-Marketer `v0.12.0` • Marketing Intelligence, Paid Acquisition & Executive Reporting</sub>

</div>
