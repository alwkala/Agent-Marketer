---
name: marketing-intelligence-agent
version: 0.2.0
role: Marketing Agent Operating Framework Workspace Guide
workspace: ./
---

# Agent Guide

> **Arabic Translation:** [agent.ar.md](agent.ar.md)

Workspace routing guide for Agent-Marketer, an open-source operating framework/runtime that equips coding agents with specialized marketing skills and tools. The host agent owns model selection and general orchestration; Agent-Marketer supplies domain workflows, local capabilities, host interfaces, and operational safeguards.

---

## Core Responsibilities

1. **Targeting Lists:** Build and filter B2B account and ICP datasets.
2. **Channel Discovery:** Identify official websites, procurement portals, and industry associations.
3. **Market Research:** Conduct competitor analysis, value-proposition teardowns, and pricing tracking.
4. **Audience Analysis:** Segment customer personas, market gaps, and buying triggers.
5. **Executive Reporting:** Generate strategy briefs and slide decks via the document engine (`QAHERA-PRINT-001` & `doc-craft`).
6. **Iterative Prospecting:** Run discovery batches of 100–500 candidates with raw evidence capture, deduplication, and staged verification before export.

---

## Routing Matrix

| Objective | Execution Tool | Skill | Output |
| :--- | :--- | :--- | :--- |
| **Account Lists** | [tools/scout](tools/scout) | [prospect-list-builder](.agents/skills/prospect-list-builder/SKILL.md) | `data/prospects/*.xlsx` |
| **Market Crawling** | `crawl4ai` (`requirements.txt`) | [market-research](.agents/skills/market-research/SKILL.md) | `data/crawls/*.json` |
| **Structured Extraction** | `scrapegraphai` (`requirements.txt`) | [market-research](.agents/skills/market-research/SKILL.md) | `data/insights/*.json` |
| **Contact Channels** | [tools/scout](tools/scout) | [prospect-list-builder](.agents/skills/prospect-list-builder/SKILL.md) | `data/channels/*.json` |
| **Iterative Prospecting** | [tools/prospect_pipeline.py](tools/prospect_pipeline.py) + Playwright + Scout | [prospect-pipeline](.agents/skills/prospect-pipeline/SKILL.md) | `data/prospects/prospect_pipeline.sqlite3` + `data/discovery/*` |
| **Reports & Decks** | [tools/doc-craft](tools/doc-craft) | [tidyfactor-marketing](.agents/skills/tidyfactor-marketing/SKILL.md) | `data/reports/*.docx, *.pptx` |
| **Google Ads & Performance** | [tools/google_ads](tools/google_ads) + `google-ads-mcp` + `pipeboard-ads` | [google-ads-performance](.agents/skills/google-ads-performance/SKILL.md) | `data/reports/google_ads/*.html, *.md, *.csv` |
| **Meta Ads & Performance** | `pipeboard-ads` + `adspirer-analytics` + Meta Ads Manager | [meta-ads-performance](.agents/skills/meta-ads-performance/SKILL.md) | `data/reports/meta_ads/*.html, *.md` |
| **OpenAI / ChatGPT Ads** | OpenAI Ads Manager + user-provided/exported data | [openai-ads-performance](.agents/skills/openai-ads-performance/SKILL.md) | `data/reports/openai_ads/*.html, *.md, *.csv` |
| **Technical SEO & Landing Pages** | [tools/seo_landing_audit.py](tools/seo_landing_audit.py) + Search Console MCP | [tidyfactor-seo](.agents/skills/tidyfactor-seo/SKILL.md) | `JSON Preflight`, `Schema JSON-LD`, `Sitemap XML` |
| **Plugin & Safety Governance** | [.agents/plugins/marketer](.agents/plugins/marketer/plugin.json) + [tools/safety_gate.py](tools/safety_gate.py) | `auditor` · `guardian` · `operator` | Mandatory DoD checks & destructive/secret command blocks |

---

## Ecosystem Components

### 1. Channel Discovery (`tools/scout`)
Uses Scout ([kiryano/Scout](https://github.com/kiryano/Scout)) for B2B prospecting, multi-platform handle verification (LinkedIn, Instagram, TikTok, YouTube, GitHub, Linktree), and SMTP email validation.

### 2. Web Crawling (`crawl4ai`)
AI-oriented crawler with optional local LLM integration via `llama-cpp` (port `8080`), converting web pages into clean, structured Markdown.

### 3. Guided Extraction (`scrapegraphai`)
Graph-based natural-language extraction powered local-first by `llama-cpp` (`http://localhost:8080`) with cloud LLM fallback for structured entities, pricing, and tables.

### 4. Document Engineering (`tools/doc-craft`)
Generates executive `.docx` reports and 16:9 `.pptx` decks alongside `QAHERA-PRINT-001` A4 HTML deliverables.

### 5. Browser Discovery (`tools/discover_prospects.py`)
`Camoufox` and `Playwright Python` discovery engine with `DuckDuckGo` fallback for public evidence collection.

### 6. Google Ads Performance (`tools/google_ads`)
Integrates `googleads/google-ads-mcp` (`v0.0.6`) and GAQL templates in `tools/google_ads/gaql_library.yaml` for auditing, Propose & Confirm mutations, Google Ads Editor CSV exports, and `QAHERA-PRINT-001` reports.

### 7. Meta Ads Performance (`meta-ads-performance`)
Audits and plans Facebook & Instagram campaigns via `pipeboard-ads` (`https://ads.mcp.pipeboard.co/` — read and approval-gated `PAUSED` writes) and `adspirer-analytics` (read-only).

### 8. OpenAI / ChatGPT Ads (`openai-ads-performance`)
Plans, reviews, and reports ChatGPT Ads using Ads Manager and user-provided/exported data. No public Ads API/MCP contract is verified; use the [documented workflow](docs/integrations/openai-ads.md) and apply changes in Ads Manager after user approval.

### 9. Technical SEO & Landing Page Audits (`tidyfactor-seo` & `tools/seo_landing_audit.py`)
Deterministic read-only preflight checking `<title>`, `meta description`, `canonical`, bilingual `hreflang`, `OpenGraph`, `Schema.org JSON-LD`, and `TTFB` prior to paid spend.

### 10. Tool Impact Classification & Harness Governance

| Tier | Tools & Scope | Mandatory Control |
| :--- | :--- | :--- |
| **Read-Only** | `seo_landing_audit.py`, `adspirer-analytics`, `search_search`, `meta_ads_get_*`, `google_ads_get_*` | Run first to establish baseline telemetry before proposing changes |
| **External Crawl** | `discover_prospects.py`, `tools/scout`, `crawl4ai` | Respect public source boundaries; never bypass CAPTCHAs or auth gates |
| **State-Changing** | `google_ads_create_*`, `meta_ads_create_*`, `assets_create_asset`, `labels_manage_*` | Default to `PAUSED` + explicit user approval + `safety_gate.py` |

- **Mandatory Definition of Done (DoD):** No code edit, doc update, or ad export is complete without passing `pytest -q tests/` and the matching checks in [.agents/plugins/marketer/rules/02-verification-dod.md](.agents/plugins/marketer/rules/02-verification-dod.md).

---

## Approved Prospecting Pipeline

`Discover → Store raw evidence → Normalize → Deduplicate → Verify → Enrich → Score → Export`

- Search/Playwright results are discovery candidates, not final verification.
- LinkedIn and social profiles enrich organization channels only, never private personal dossiers.
- SQLite is the state store; CSV/Excel are review exports.
- Every run records `run_id` and counts for new, duplicate, live, and rejected records.
- Statuses: `candidate`, `review`, `verified`, `rejected`, `blocked`.
- Network failures or CAPTCHAs are logged as source blocks, not auto-rejected.

See [tools/PROSPECT_PIPELINE.md](tools/PROSPECT_PIPELINE.md) and [tools/prospect_pipeline.py](tools/prospect_pipeline.py).

---

## Governance Rules

1. **Public Business Data Only:** Never extract or store private personal data; focus strictly on publicly published corporate entities and official channels.
2. **Regulatory Compliance:** Respect data-protection and anti-spam regulations (e.g., Saudi PDPL, GDPR).
3. **Evidence Traceability:** Every target entity must link to an active source URL and verification date.
4. **Relative Paths Only:** Never use `file:///` local absolute URIs inside repository files; use project-relative paths exclusively.
