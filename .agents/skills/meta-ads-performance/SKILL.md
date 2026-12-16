---
name: meta-ads-performance
description: >-
  Audit, plan, and optimize Meta Ads (Facebook and Instagram) performance marketing across any business model (E-Commerce, B2B Lead Gen, SaaS, Local Services, Apps) using Official Meta Ads MCP (meta-ads), Pipeboard All Ads MCP (meta_ads_*), read-only Adspirer Meta analytics, tidyfactor-marketing creative frameworks, and QAHERA-PRINT-001 A4 HTML executive reporting.
---

# Meta Ads Performance Marketing

Operational playbook connecting **Official Meta Ads MCP** (`meta-ads` at `https://mcp.facebook.com/ads`), `adspirer-analytics_analytics` (`meta_ads_analytics`, `get_meta_campaign_performance`, `audit_conversion_tracking`, `diagnose_funnel`), and `pipeboard-ads` (`meta_ads_*`) with `Agent-Marketer` creative workflows in `.agents/skills/tidyfactor-marketing/references/workflows/paid-acquisition.md` and the workspace `QAHERA-PRINT-001` reporting standard (`GEMINI.md`).

---

## Capability Boundary & Provider Routing

1. **Official Meta Ads MCP (`meta-ads` -> `https://mcp.facebook.com/ads`):**
   - Meta-hosted remote MCP server (`Streamable HTTP` + `Facebook Login for Business` OAuth 2.0) for direct, quota-free read/write access to reporting, campaigns, ad sets, ads, creatives, product catalogs, signals/datasets, A/B tests, conversion lift studies, and activity logs.
   - **Local Auth (`~/.gemini/config/mcp_config.json`):** Supports interactive OAuth (`"serverUrl"` only) or token auth via `"headers": {"Authorization": "Bearer <META_ACCESS_TOKEN>"}` (kept strictly in local `mcp_config.json`, never in tracked files). System User tokens must have **Employee** role (Admin-role System User tokens are not supported) with `ads_read`, `ads_management`, `business_management`, `catalog_management`, and `pages_*` scopes.
   - Respect **Ads MCP Server Rules** configured on the account/asset and enforce the **Mandatory Write Gate**: always run read-only diagnostics first, default new campaigns/ad sets to `PAUSED`, and wait for explicit user approval before any mutating call.
   - Companion developer-setup server: **`whatsapp-business-tools`** (`https://mcp.facebook.com/whatsapp_business_tools`) for WABA onboarding, Cloud API phone registration, message templates, and webhook testing (developer setup only, not a customer live-chat inbox; requires `whatsapp_business_management`, `whatsapp_business_messaging`, `whatsapp_business_manage_events`).
2. **Read-Only Analytics (`adspirer-analytics_analytics`):**
   - `get_connections_status` & `get_usage_status` (always check connected `act_` / numeric Meta `ad_account_id` and remaining monthly calls first).
   - `meta_ads_analytics` router (`list_meta_campaigns`, `get_meta_campaign_details`, `analyze_meta_ad_performance`, `analyze_meta_wasted_spend`, `get_meta_audience_insights`, `detect_meta_creative_fatigue`, `optimize_meta_placements`, `list_meta_pixels`, `list_meta_lead_forms`, `analyze_meta_catalog_performance`).
   - Direct tools: `get_meta_campaign_performance`, `audit_conversion_tracking(platform="meta_ads")`, `diagnose_funnel`.
   - **Never claim a campaign, ad set, budget, or status was modified** by Adspirer; instruct the user to apply changes in **Meta Ads Manager** or via a write-enabled provider (`meta-ads` or `pipeboard-ads`).
3. **Pipeboard Multi-Platform Read + Write (`pipeboard-ads` -> `meta_ads_*`):**
   - Use `pipeboard-ads` (`https://ads.mcp.pipeboard.co/`) as a multi-platform fallback when `meta-ads` is not yet authenticated or when cross-platform ad tooling is needed (`30` weekly executions and `2` ad account slots on Pipeboard Free).
   - **Mandatory Write Gate:** Before invoking any mutating `meta_ads_*` tool, summarize the target `ad_account_id`, campaign/ad-set structure, daily budget, targeting, and `PAUSED` default status, and wait for explicit user approval. Never set a newly created campaign to `ACTIVE` without explicit confirmation.
4. **Quota Conservation:**
   - For Adspirer: call `get_tool_schema` (free) before every `meta_ads_analytics(action="execute", ...)` call; stop immediately if plan quota is reached and link `https://www.adspirer.com/pricing` without purchasing or upgrading.
   - For Pipeboard: inspect `tools/list` (`inputSchema` is free / `0` quota) before `tools/call` to stay within the `30`/week Free cap; note that `meta_ads_get_account_info` takes `account_id="act_<id>"` while `meta_ads_get_insights` takes `object_id="act_<id>"` (`time_range="this_month"` / `"last_30d"`, `level="ad"`), and campaign listing uses `meta_ads_get_campaigns`.
5. **Workspace Relative Paths Only:**
   - Use project-relative paths inside all reports and markdown files (never `file:///` links).

---

## API, Browser Fallback & Creative Execution Guardrails

1. **Messaging Campaign Objective & Destination Match:**
   - Use `objective="OUTCOME_ENGAGEMENT"` with `optimization_goal="CONVERSATIONS"` and `promoted_object={"page_id": "<PAGE_ID>"}`.
   - Single-CTA creatives (`MESSAGE_PAGE`) require a matching single `destination_type` (`MESSENGER` or `WHATSAPP`); multi-destination ad sets (`MESSAGING_INSTAGRAM_DIRECT_MESSENGER_WHATSAPP`) require `DOF_MESSAGING_DESTINATION` with `call_to_actions[]` (otherwise Meta rejects `create_ad` with `2446493`).
   - Configure localized qualifying `Ice Breakers` / `Message template` **at ad creation time** (or via Meta Business Suite Automations), as Meta locks template editing in Ads Manager after publishing.
2. **Media Upload & Dual-Quota Fallback:**
   - `meta_ads_upload_ad_image` expects `base64`, not a local file path. Check `meta_ads_list_ad_images` for existing assets first.
   - If `adspirer-analytics` (`15/mo`) or `pipeboard-ads` (`30/wk`) hits quota limits (and no account-scoped Graph API token is available), switch immediately to the `browser` subagent deep-linked to `https://adsmanager.facebook.com/adsmanager/manage/ads?act=<ID>&selected_campaign_ids=<CAMPAIGN_ID>&selected_adset_ids=<ADSET_ID>` for live audits or user-approved `PAUSED`/`OFF` ad creation (never fabricate API reads).
3. **Post-Edit Audience & Copy Hygiene:**
   - Verify `Advantage+ Audience` status in Ads Manager after manual UI edits and check `Breakdown -> Age` at `72h` to catch `18–24` / `65+` curiosity-trap leakage.
   - Never leave internal production/design notes inside customer-facing `Primary Text`, and never mix `B2B` and `B2C` copy across segmented ad sets.
4. **Client-Ready Visual Reports (`QAHERA-PRINT-001`):**
   - When embedding client visuals into `A4` HTML deliverables, copy curated assets into `data/reports/meta_ads/assets/<client>/` and reference them with project-relative paths only.

---

## Business-Model Campaign & Bidding Matrix

Adapt objectives, tracking checks, and KPI scorecards strictly to the business model and pixel/CAPI maturity:

| Business Model | Primary Meta Objective | Core KPIs (Scorecard) | Mandatory Tracking / Funnel Check |
| :--- | :--- | :--- | :--- |
| **E-Commerce / Retail** | `OUTCOME_SALES` (Advantage+ Shopping / Catalog DPA / Conversion Campaigns) | `Spend`, `Purchases`, `Revenue`, `ROAS`, `AOV`, `CPP` | Verify Pixel + CAPI deduplication, `Purchase` monetary value, catalog readiness (`validate_catalog_readiness`), and `ViewContent -> AddToCart -> Purchase` drop-off. |
| **B2B / High-Ticket Services / Local** | `OUTCOME_LEADS` (Instant Form with qualifying filters) & `MESSAGES` (Click-to-WhatsApp/Messenger) | `Spend`, `Conversations Started`, `Reply Rate`, `Cost/Reply`, `Qualified Leads`, `CPL` | Separate raw chat starts from qualified leads; add 2–3 qualifying questions in Instant Forms or WhatsApp greeting; pass CRM/offline lead values back via CAPI where possible. |
| **SaaS / Self-Serve** | `OUTCOME_LEADS` / `OUTCOME_SALES` | `Spend`, `Signups / Trials`, `CAC`, `Trial-to-Paid`, `Payback` | Verify `CompleteRegistration / StartTrial / Subscribe` events and separate free-tier curiosity signups from qualified accounts. |
| **Mobile Apps** | `OUTCOME_APP_PROMOTION` | `Spend`, `Installs`, `CPI`, `In-App Activation / ROAS` | Use `get_meta_app_summary`, `get_meta_app_campaigns`, and `get_meta_app_creatives` with SDK/SKAdNetwork attribution checks. |
| **Warm Retargeting (All Models)** | `OUTCOME_SALES` / `OUTCOME_LEADS` / `MESSAGES` | `Frequency`, `CPA / ROAS`, `Conversion Lift` | Pool `ThruPlay` / `50%+` video viewers, IG/FB engagers (`90d`), and `AddToCart` / website visitors (`30d`) with social-proof creatives. |

---

## Mandatory Audit & Optimization Rules

1. **Strict KPI Disambiguation (Never Double-Count Funnel Events):**
   - Never sum overlapping Meta action types (e.g., `messaging_conversation_started_7d + messaging_conversation_replied_7d + lead + lead_grouped`, or `add_to_cart + initiate_checkout + purchase`) into one blended conversion count or CPA.
   - Report each funnel milestone individually, explicitly name the **currency**, **exact date range**, **attribution window** (e.g., `7D`), **missing/partial history gaps**, and whether monetary conversion values are present (`ROAS` N/A when `0.00` value is tracked).
2. **Empirical Segment & Placement Pruning (Zero Hardcoded Bias):**
   - Never blindly exclude age brackets (e.g., `18–24`), genders, or placements (e.g., `Marketplace`, `Reels`, `Audience Network`) across accounts.
   - Evaluate every demographic and placement strictly on downstream **Cost per Qualified Outcome / ROAS**:
     - Flag **High-CTR / High-CPA Curiosity Traps** (ads or age segments with high CTR that generate unqualified clicks or zero-value chats).
     - Recommend excluding placements or demographic brackets **only** when supported by spend sample and verified conversion tracking.
3. **Account Hygiene & Auction Overlap:**
   - Check `list_meta_campaigns` for fragmented legacy `ACTIVE` boosted posts running concurrently with conversion campaigns; recommend pausing redundant legacy campaigns to prevent audience overlap and budget fragmentation.
4. **Video Funnel & Creative Fatigue Diagnostics:**
   - Track retention across `25% -> 50% -> 75% -> 100%` and `ThruPlay`. A steep drop between `25%` and `50%` indicates a weak post-hook body (move proof, product demonstration, or before/after payoff into seconds `3–10`).
   - Apply fatigue thresholds: cold traffic warning at `Frequency > 4.0x` (retargeting `> 7.0x`) or `CTR` decline `> 20%` vs. launch week.
5. **Landing-Page Preflight (`tidyfactor-seo`) & Two-Track Council:**
   - Run `python tools/seo_landing_audit.py --url <LANDING_URL>` before scaling link/conversion campaigns to confirm `og:title`, `og:image` (`1200x630`), and `TTFB < 800ms`.
   - Model budget reallocations across `3` scenarios (**As-Is / Optimize / Hybrid Scale**) with a `±20%` CPA/ROAS stress test, separating **Immediate Technical Ad Controls** from **Sales/CRM Operations Changes**.

---

## Workflows

### 1. Evaluate (Maximum-History Audit)

1. Check account readiness and currency: use `meta-ads` (Official Meta Ads MCP) reporting/account tools when authenticated, or `get_connections_status` and `list_meta_campaigns` (`ad_account_id`) via `adspirer-analytics` (falling back to `pipeboard-ads` `meta_ads_get_account_info` / `meta_ads_get_campaigns`).
2. Pull campaign performance over the widest stored history (`start_date` / `end_date` or `meta-ads` insights), noting any partial-period warning.
3. Pull ad-level video/creative metrics (`analyze_meta_ad_performance` with `include_video_metrics=true` or `meta-ads` ad insights), wasted spend / placements / fatigue (`analyze_meta_wasted_spend`), and audience breakdowns (`get_meta_audience_insights` with `breakdown_type="all"`) over the exact same verified date window.
4. If tracking anomalies appear (zero conversions or `0.00` value), inspect Signals/Datasets in `meta-ads` or run `audit_conversion_tracking(platform="meta_ads", account_id=...)`.
5. **Early-Month Fallback (`Days 1–3`):** When `this_month` returns sparse/zero data at the start of a month, pull `last_30d` as a separate comparison table (never merge date ranges) and surface **Cost per Messaging Conversation / Lead** when `purchase_roas` is empty.

### 2. Plan & Create (Next-Cycle Campaign Blueprint)

1. Audit active campaign sprawl (identify redundant boosted posts to pause) and seasonal/offer timing.
2. Structure consolidated campaigns aligned with the business model (Prospecting + Lead/Sales + Warm Retargeting of `ThruPlay`/engagers).
3. Load `.agents/skills/tidyfactor-marketing/references/workflows/paid-acquisition.md` and `references/memory/quality-bar.md` to draft **3 distinct creative angles** (Pain/Loss Aversion, Logic/Proof, Social Proof) calibrated to the target market's dialect/language with zero marketing clichés and a `7-Axis` self-critique stamp.

### 3. Manage (Weekly Kill / Scale Rules)

- **Kill / Pause:** Pause creatives after `72h` (or `>= 2x target CPA` spend) if `CTR < 1.0%` (for traffic/sales), `Reply Rate < 60%` (for messaging), or `CPA > 2x target CPA`.
- **Scale:** Increase budgets on winning ad sets/campaigns by `+20%` every `48h` without resetting learning, and rotate `3–5` fresh creative variations before `Frequency` crosses `4.0x` (cold) / `7.0x` (retargeting).

### 4. Output Deliverables (`QAHERA-PRINT-001`)

Save both outputs to `data/reports/meta_ads/<account_id>_<start>_to_<end>_<slug>`:
1. Structured Markdown report (`.md`) with deduplicated tables, currency, date range, attribution window, and action checklist.
2. Print-ready `QAHERA-PRINT-001` `A4` `HTML` dossier (`.html`) following `tools/google_ads/qahera_report_template.html` and `GEMINI.md` (`210mm × 297mm`, dark cover + `2×2` TOC, `Alexandria`/`Cairo`/`Inter` + `<bdi>`, pure inline SVGs, zero emojis, floating print toolbar).

---

## Direct Meta Graph API Fallback & Production Guardrails

1. **Direct Official Meta Graph API Fallback (`graph.facebook.com/v21.0`):**
   - When `adspirer-analytics` is unsigned-in/quota-limited or `pipeboard-ads` is scoped to a different account allowlist (and `meta-ads` remote OAuth MCP is not mounted in `<mcp_servers>`), always check the encrypted local `TokenVault` (`data/meta_tokens.db`, `TOKEN_ENCRYPTION_KEY` in `.env`, which holds `partner_agency` accounts under Agency Business `935602326507574` / App `1824459495493006`) via `MetaGraphClient` (`appsecret_proof` + `X-Business-Use-Case-Usage` awareness) or the read-only CLI.
   - **Windows CLI Invocation:** If `agent-marketer` is not installed globally in the active Python environment, run with `PYTHONPATH="src"` (or `.venv\Scripts\python.exe`):
     - `$env:PYTHONPATH="src"; py -3 -m agent_marketer.cli meta status`
     - `agent-marketer meta status` (lists stored accounts & `expires_soon` `< 7d` warnings)
     - `agent-marketer meta probe --account act_<id>` (checks `account_status`, `currency`, `spend_cap`, `balance`)
     - `agent-marketer meta insights --account act_<id> --range last_7d --level campaign`
     - `agent-marketer meta sweep --range last_7d` (portfolio-wide spend, CTR, and `Frequency > 4.0x` fatigue check)
     - `agent-marketer meta permissions --account act_<id>` (verifies granted scopes; if `Invalid appsecret_proof` occurs, verify `TokenVault` `META_APP_SECRET` matches the 32-char secret in `.env` and `GET /app` matches `1824459495493006`)
     - `agent-marketer meta publish-campaign --plan <json> --dry-run` (and `--yes` to create `PAUSED` campaigns/adsets/creatives/ads; relative `image_path` values resolve inside `data/`, e.g. `reports/meta_ads/...`)
     - `agent-marketer meta rules list --account act_<id>` & `meta rules create-schedule --account act_<id> --entities <ids> --start <HH:MM> --pause <HH:MM> [--days 0..6] --dry-run`
     - `agent-marketer meta watchdog --account act_<id> [--range last_3d] [--max-cpa <val>]` (checks `remaining_cap` runway, `Frequency`, `CTR`, and `Cost/Result`)
   - **Working-Hours Dayparting on Daily-Budget (`CBO`) Campaigns:** Meta `adset_schedule` only supports Lifetime Budgets. For Daily Budget campaigns tied to business hours or day-specific offers, create server-side `Meta Automated Rules` via `meta rules create-schedule` (`adrules_library`).
   - **Inbox Automation Hygiene (`config/meta_inbox_automation_pack.yaml`):** During messaging campaign onboarding, verify `Inbox > Automations` in Meta Business Suite (`Instant Reply`, `FAQ`, `Comment to message`, localized `Away message`, `Identify unanswered messages`) and disable stale `Location` (`smart_reply_location`) rules.
   - **Never print, log, or commit raw tokens.**
   - Always inspect `amount_spent,spend_cap,balance` on `act_<id>` during initial diagnostics; an `ACTIVE` campaign with `0` recent spend is frequently blocked by a reached `spend_cap`.
   - **Partner vs. Partial-Access Routing & Full-Asset Scopes:**
     - If the agency user only has `Partial access: Basic` on a client Business Portfolio (`System Users` hidden), use a scoped User Token (`ALWKALA Ads Platform` `1824459495493006`) for immediate access while requesting the client to add Agency Business ID `935602326507574` as a **Partner** for permanent `Employee System User` management.
     - `ads_read`/`ads_management` alone only access `me/adaccounts`; include `business_management`, `pages_show_list`, `pages_read_engagement`, `pages_manage_ads`, and `instagram_basic` to access Pages and Business Portfolios.
     - If a legacy Meta App lacks Marketing API (`"All available use cases have been added"`), create a new **Business** App under `935602326507574` using `https://alwkala.com/agency/{privacy,terms,data-deletion}` and `https://alwkala.com/auth/meta/callback`, and pursue **Business Verification** + staged **App Review** (`ads_read` first).
2. **Verified Meta Graph API Error Resolutions:**
   - **`error_subcode: 1487790` (`WITH_ISSUES` Creative on `create_ad`):** Always check `meta_ads_get_creative_details(creative_id)` first; if top-level `status` is `WITH_ISSUES`, never retry `create_ad`. For `CONVERSATIONS` Carousel creatives that flip to `WITH_ISSUES` despite valid `1080×1080` `image_hash` values, create the Carousel ad directly in Meta Ads Manager via the `browser` subagent instead of burning MCP quota on rebuild retries.
   - **`error_subcode: 1870189` (Advantage+ Audience Age):** When `targeting_automation: {"advantage_audience": 1}` is enabled, `age_max` must be `65`; pass the desired upper age in `"age_range": [min, max]` as a suggestion.
   - **`error_subcode: 1885183` (App Development Mode):** Development-mode Facebook Apps can upload `adimages` and create `PAUSED` campaigns/adsets, but `adcreatives` requires the App to be **Published (Live)** (with a Privacy Policy URL in `App Settings > Basic`).
   - **`error_subcode: 2446493` (Multi-destination vs Single CTA):** Either match `destination_type: "MESSENGER"` (or `WHATSAPP`) with `MESSAGE_PAGE`, or use `DOF_MESSAGING_DESTINATION` for multi-destination ad sets.
   - **Page Post Scheduling (`pages_manage_posts`) & `chrome_devtools` Upload Handoff:** Scheduling Facebook Page photo posts via `POST /<page_id>/photos` (`published=false`, `scheduled_publish_time=<unix>`) requires `pages_manage_posts` (under `Manage everything on your Page`), while Instagram API publishing requires a public `image_url`. If `chrome_devtools` `upload_file` fails with `Access denied: path ... is not within any of the configured workspace roots` (even after copying the asset into `data/`), leave the Media Upload dialog open in Chrome, ask the user to select the local file manually, and resume the **same** `browser` subagent via `send_message`.
3. **Creative Production & Brand Consistency Guardrails:**
   - **Official Brand Logo Integrity:** Whenever a client folder includes an official logo file (e.g., `lOGO fINAL.png`), pass it explicitly as reference or composite it directly via `Pillow` — never allow AI image generation to invent a substitute logo.
   - **Programmatic Arabic Rendering (`Pillow` + `arabic_reshaper` + `python-bidi`):** When `PIL.features.check('raqm')` is `False`, variable fonts such as `Alexandria` or `Cairo` may miss `U+FE70–U+FEFF` Arabic Presentation Forms-B glyphs (`▯` boxes). Use a complete-glyph font (`arialbd.ttf` / `arial.ttf` / `tahomabd.ttf`) and visually inspect every rendered PNG via `read_file` before delivery.
4. **Local-Market CBO Consolidation & Carousel Chunking:**
   - For local/city-level campaigns with multiple product categories (e.g., Gelato Sticks, Ice Drinks, Hot Drinks, Smoothies), prefer **1 consolidated `CBO` campaign** with separate `Ad Sets` per category rather than separate campaigns that fragment budget and overlap in the auction.
   - Meta Carousel ads accept a maximum of **`10` cards per ad**; when a product folder contains `> 10` images, split them into `Carousel_01` (`10` cards) + `Carousel_02` (remaining cards) inside the same Ad Set.
   - **Activation Cascade Check:** Activating a `PAUSED` Campaign in Ads Manager does not automatically activate `PAUSED` Ad Sets or Ads created via API; always verify and set `status="ACTIVE"` across Campaign, Ad Sets, **and** Ads when launching.
5. **AI-First Commercial F&B Creative Standard:**
   - For commercial F&B ad creatives (splashes, studio lighting, appetizing depth), always use `image-generator` with **both** the real product photo and the official brand logo file (`lOGO fINAL.png`) as explicit inputs. Reserve Python `Pillow` for deterministic post-processing (exact logo/badge compositing), not full commercial ad design.
   - **AI Capacity/Quota Fallback & Windows Helper Scripts:** If `image-generator` fails with `503 UNAVAILABLE` and fallback image APIs return `429`, stop retrying and immediately offer curated client-folder photography or user-uploaded creatives. Write one-off helper scripts with pure Python stdlib (`urllib.request`, `pathlib`) invoked via `py -3` on Windows rather than assuming `.venv` or third-party packages like `python-dotenv`.
