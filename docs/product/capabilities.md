# Verified Capabilities Matrix

<span class="status-badge status-implemented">IMPLEMENTED</span>

| Capability | Implementation | Status |
| :--- | :--- | :--- |
| **Google Ads GAQL & Asset Management** | `google-ads-mcp` + `tools/google_ads/gaql_library.yaml` | `IMPLEMENTED` + `EXTERNAL INTEGRATION` |
| **Google Ads Editor `v2.14.2` Export** | Skill workflow exporting validated PAUSED CSV sheets | `IMPLEMENTED` + `MANUAL WORKFLOW` |
| **Multi-Platform Paid Ads via Pipeboard** | `https://ads.mcp.pipeboard.co/` (`google_ads_*`, `meta_ads_*`) | `EXTERNAL INTEGRATION` |
| **Read-Only Analytics & Audits (Adspirer)** | `adspirer-analytics_analytics` MCP plugin | `EXTERNAL INTEGRATION` |
| **Landing-Page SEO & JSON-LD Preflight** | `tools/seo_landing_audit.py` + `tidyfactor-seo` | `IMPLEMENTED` |
| **3-Layer B2B Discovery & SQLite Pipeline** | `tools/discover_prospects.py` + `tools/prospect_pipeline.py` | `IMPLEMENTED` |
| **Social Channel & SMTP Verification** | `tools/scout/` (`run_scout.py`, `batch_scout.py`) | `IMPLEMENTED` |
| **CRM Export (HubSpot, Zoho, Salesforce, Google)** | `tools/export_crm.py` | `IMPLEMENTED` |
| **Local FastAPI Discovery Console** | `web/app.py` (`http://127.0.0.1:8000`) | `IMPLEMENTED` |
| **Executive A4 HTML, PDF, DOCX & PPTX** | `qahera_report_template.html` + `tools/doc-craft/` | `IMPLEMENTED` |
| **Direct Automated CRM API Sync (Live Webhooks)** | Planned future enhancement | `PLANNED` |
