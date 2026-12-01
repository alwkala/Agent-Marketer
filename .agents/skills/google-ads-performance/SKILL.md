---
name: google-ads-performance
description: >-
  Create, manage, and evaluate Google Ads performance marketing campaigns across any business model (E-Commerce, B2B Lead Gen, SaaS, Local Services) using google-ads-mcp (v0.0.6), Pipeboard All Ads MCP (google_ads_*), Adspirer read-only fallback, Google Ads Editor CSV build sheets, and QAHERA-PRINT-001 reporting.
---

# Google Ads Performance Marketing

Operational playbook connecting `google-ads-mcp` (`v0.0.6`) with `Agent-Marketer` paid acquisition workflows in `.agents/skills/tidyfactor-marketing/references/workflows/paid-acquisition.md`.

---

## Capability Boundary (`google-ads-mcp` `v0.0.6`)

| Capability | MCP Tool(s) | Scope & Guardrails |
| :--- | :--- | :--- |
| **Account Discovery** | `customers_list_accessible_customers` | Lists accessible Customer IDs (strip hyphens; supply `login_customer_id` for MCC accounts). |
| **Schema Lookup** | `metadata_get_resource_metadata` | Inspects queryable fields, metrics, and segments before building GAQL queries. |
| **Performance Evaluation** | `search_search` | Structured GAQL query (`customer_id`, `fields`, `resource`, `conditions`, `orderings`, `limit`). |
| **Asset Creation & Upload** | `assets_create_asset`, `assets_upload_video_asset` | Supports `TEXT`, `IMAGE`, `YOUTUBE_VIDEO`, `SITELINK`, `CALLOUT`, `STRUCTURED_SNIPPET`; guarded by **Propose & Confirm**. |
| **Label Management** | `labels_manage_labels`, `labels_manage_label_associations` | Create/update/remove labels and attach/detach on `CAMPAIGN`, `CUSTOMER`, `AD_GROUP`, `AD_GROUP_CRITERION`; guarded by **Propose & Confirm**. |
| **Campaign / AdGroup / RSA / Keyword Launch** | *Google Ads Editor CSV Export* | Not natively mutated by `google-ads-mcp` `v0.0.6`; generate validated Google Ads Editor CSV build sheets in `data/reports/google_ads/`. |

---

## Mandatory Execution Rules

1. **Always Discover Account Context First:**
   - Call `customers_list_accessible_customers` when no `customer_id` is supplied.
   - Strip hyphens from all IDs (use `1234567890`, never `123-456-7890`).
   - Run the `account_info` preset from `tools/google_ads/gaql_library.yaml` to verify `currency_code` and `time_zone` before calculating CPA, CPC, or ROAS.
2. **Respect `search_search` Query Rules:**
   - Pass structured arguments (`resource`, `fields`, `conditions`, `orderings`, `limit`), not raw `SELECT ...` strings.
   - Always use finite `YYYY-MM-DD` bounds (`segments.date BETWEEN 'YYYY-MM-DD' AND 'YYYY-MM-DD'`).
   - **Do not** filter historical metric queries by `campaign.status` or `ad_group.status`; filter zero-impression rows after retrieval so paused entities with spend are not omitted from totals.
   - Check unfamiliar fields with `metadata_get_resource_metadata` before querying.
3. **Never Bypass Propose & Confirm on Mutations:**
   - Step 1: Call the mutate tool with `validate_only=True` (default).
   - Step 2: Present the returned `change_items` and `checksum` to the user and wait for explicit approval.
   - Step 3: Re-invoke with the exact same `customer_id` and parameters plus `validate_only=False` and `checksum`.
4. **Workspace Relative Paths Only:**
   - Use project-relative paths inside all reports and markdown artifacts (never `file:///` links).
5. **Auth & Fallback Guardrails (`google-ads-mcp` vs. Adspirer):**
   - **Never run `google-ads-mcp --help`:** `ads_mcp.server:run_server` calls `mcp.run()` directly and blocks on `stdin`; verify via `mcp.client.stdio` handshake or FastMCP inspection. Allow ~15–20s for cold `google-ads` protobuf imports on Windows.
   - **GCP OAuth Without Unnecessary Billing:** Creating an OAuth Desktop Client and enabling `googleads.googleapis.com` is free—never direct users to `Try Google Cloud for free` / Cloud Billing just for OAuth setup. Remind users to add their Google Ads email under **Test users** when the OAuth app is in *Testing* (avoids `403: access_denied`).
   - **Test-Access Fallback & Pipeboard Multi-Platform Routing:**
     - When `google-ads-mcp` (`v0.0.6`) is restricted to **Test Access** (Explorer Access requires an active paid Cloud Billing profile), or when full campaign/ad-group/RSA/keyword/bid write tools are needed, use **Pipeboard (`pipeboard-ads` -> `google_ads_*` via `https://ads.mcp.pipeboard.co/`)** (`30` executions/week on Free, `2` account slots, no GCP billing required) or **Adspirer (`adspirer-analytics_analytics`)** for read-only scorecards and Keyword Planner (`15` calls/mo Free; always call `get_tool_schema` free before `execute`).
     - **Mandatory Pipeboard Write Gate:** Before calling any mutating `google_ads_*` tool on Pipeboard, present the exact `customer_id`, target entity, proposed parameters, daily budget, and `PAUSED` initial status, and wait for explicit user approval. Never activate (`ENABLED`) a newly created campaign without explicit confirmation.
6. **Business-Model Campaign & Bidding Selection:**
   - **First Check Tracking Maturity:** Audit conversion actions before choosing campaign type or Smart Bidding:
     - *E-Commerce / Retail (verified `Purchase` + revenue value + Enhanced Conversions / CAPI):* Favor **Shopping / Performance Max / Search** with `Maximize Conversion Value` (and `Target ROAS` once baseline volume exists).
     - *B2B / High-Ticket Services / Local (missing primary conversions or `PAGE_VIEW`-only tracking):* Fix primary conversion events (`Form Submit`, `WhatsApp/Call`, qualified `Lead`) first; launch **Search (`Exact` / `Phrase`)** with `Maximize clicks` + `Max CPC` cap (`Search Partners = Disabled`) until `15–30+` real conversions accumulate, then transition to `Maximize Conversions / tCPA`.
     - *SaaS / Self-Serve Apps (verified `Signup / Trial` or `App Install`):* Pair high-intent **Search** or **App/Video** with `Maximize Conversions / tCPA` aligned to trial-to-paid unit economics.
   - **Geo & Budget Tiering:** Never combine markets with vastly different CPCs, currencies, or buyer languages into a single shared budget; split campaigns by CPC/market tier and enforce **`Presence`** (not `Presence or interest`) unless cross-border traveler intent is explicitly desired.
7. **Google Ads Editor `v2.14.2` Export & Validation:**
   - Default exported campaigns to `Paused` for safe user review.
   - Programmatically validate character caps (`Headline <= 30`, `Description <= 90`, `Sitelink <= 25 / 35`, `Callout <= 25`) before writing CSVs.
   - Instruct the user to verify `EU political ads = No`, set `AI Max = Off` when using `Maximize clicks` (avoids `AI Max with wrong bidding`), and attach Audience Segments in **`Observation`** mode (never `Targeting`) unless intentionally building an audience-restricted campaign.
8. **Data-Driven Audit, Council & Two-Track Optimization:**
   - Report conversion counts, conversion values, `CPA`, and `ROAS` separately by primary vs. secondary conversion actions (never judge a non-value lead campaign by `0.00x ROAS`, and never blend incompatible currencies).
   - **Landing-Page Preflight (`tidyfactor-seo`):** Run `python tools/seo_landing_audit.py --url <FINAL_URL>` (read-only) before scaling spend to verify HTTP `200`, `TTFB < 800ms`, unique `<h1>`, and canonical health.
   - **Budget Council (`3` Scenarios + `±20%` Stress Test):** Compare **As-Is**, **Optimize** (negative pruning + `Presence` tightening), and **Hybrid Scale** (Google Search + Meta retargeting) with a `±20%` CPC/conversion sensitivity check.
   - **Two-Track Remediation:** Separate **Immediate Technical Ad Controls** (negative keywords, geo `Presence`, ad schedule, UTM/conversion fixes) from **Commercial/Operations Changes** (sales response SLAs, pricing, checkout redesign).
   - **Empirical Pruning (No Hardcoded Bias):** Evaluate keywords, search terms, geo locations, and observation audiences strictly by downstream `CPA / Qualified Rate / ROAS`—flagging high-CTR / poor-conversion curiosity traps before adding exclusions.
   - *(For Meta Ads audits and Facebook/Instagram campaign planning, use `.agents/skills/meta-ads-performance/SKILL.md`; for on-page SEO/Schema, use `.agents/skills/tidyfactor-seo/SKILL.md`.)*

---

## Workflows

### 1. Create (Campaign Architecture, Copy & Assets)

1. Load `.agents/skills/tidyfactor-marketing/references/workflows/paid-acquisition.md` to generate:
   - 3 psychological ad angles (Loss Aversion, Logic/ROI, Social Proof) with zero marketing clichés.
   - Google RSA Matrix: **15 unique headlines** (`<= 30` chars each), **4 descriptions** (`<= 90` chars each), and **10+ negative keywords**.
   - Sitelinks, callouts, and structured snippets aligned with the landing page wireframe.
2. Deploy supported assets directly to Google Ads via `assets_create_asset` (and `assets_upload_video_asset` for local video files in `stdio` mode) using the **Propose → Confirm** loop.
3. Export a ready-to-import **Google Ads Editor CSV** under `data/reports/google_ads/<campaign_slug>_editor_import.csv` containing:
   - `Campaign`, `Campaign Daily Budget`, `Campaign Type`, `Bid Strategy Type`, `Ad Group`, `Max CPC`, `Keyword`, `Criterion Type`, `Headline 1`..`Headline 15`, `Description 1`..`Description 4`, `Final URL`.

### 2. Manage (Labels, Experiments & Optimization Rules)

1. Use `labels_manage_labels` and `labels_manage_label_associations` (via **Propose → Confirm**) to tag campaigns, ad groups, and keywords by test cohort, market (`KSA`, `UAE`, `KWT`), or funnel stage.
2. Apply kill/scale thresholds from `paid-acquisition.md` when generating optimization actions:
   - **Kill / Pause Flag:** Creatives or keywords with `CTR < 1.0%` (after statistically meaningful impressions) or `CPA > 2x target CPA` or high spend with `0` conversions.
   - **Scale Recommendation:** Winning ad groups/campaigns hitting target CPA/ROAS (`+20%` budget step every `48h`).
   - **Negative Keyword Harvest:** Export zero-conversion wasteful search terms from `search_term_waste` into a Google Ads Editor negative-keyword CSV for rapid upload.

### 3. Evaluate (GAQL Performance Audits & Executive Reports)

- **Pipeboard Quota & Early-Month Fallback:** When using `pipeboard-ads`, inspect `tools/list` (`0` quota) before calling `google_ads_get_ad_metrics` (`customer_id`, `date_range="THIS_MONTH"` / `"LAST_30_DAYS"`). On days `1–3` of a month with zero/sparse `THIS_MONTH` impressions, pull `LAST_30_DAYS` as a separate comparison table without merging date ranges.
1. Execute presets from `tools/google_ads/gaql_library.yaml` via `search_search`:
   - `campaign_performance`
   - `ad_group_performance`
   - `search_term_waste`
   - `keyword_quality_audit`
   - `rsa_performance`
   - `conversion_actions`
2. Convert Google Ads micro-currency fields (`cost_micros / 1_000_000`, `average_cpc / 1_000_000`) and compute:
   - `CTR = clicks / impressions`
   - `CPA = cost / conversions` (when `conversions > 0`)
   - `ROAS = conversions_value / cost` (when `cost > 0`)
3. Diagnose lost impression share (`search_budget_lost_impression_share` vs. `search_rank_lost_impression_share`) to separate budget caps from Ad Rank / Quality Score bottlenecks.
4. Save structured audit reports to `data/reports/google_ads/<customer_id>_<start>_to_<end>_audit.md` **and** generate a print-ready `QAHERA-PRINT-001` A4 HTML dossier alongside it (`data/reports/google_ads/<slug>.html` or `data/reports/meta_ads/<slug>.html`) following `tools/google_ads/qahera_report_template.html`:
   - Strict `210mm × 297mm` `.qhr-print-sheet` pages with `@page { size: A4 portrait; margin: 0; }` and a floating print toolbar hidden on `@media print`.
   - Page 1 executive cover (dark gradient header + grid texture, document ref, 2×2 TOC, 4-column metadata grid).
   - `Alexandria`, `Cairo`, and `Inter` typography with `<bdi dir="ltr">` wrapping all Latin terms, numbers, currencies, and IDs.
   - Zero emojis; use inline Lucide-style SVGs only, and optionally convert to PDF/PPTX via `tools/doc-craft`.
