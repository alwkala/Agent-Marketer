# Testing & CI Verification

<span class="status-badge status-implemented">IMPLEMENTED</span>

`tests/test_core.py` verifies:
1. `web/app.py` fresh SQLite schema creation and FastAPI endpoints (`/`, `/api/meta`, `/api/dashboard`, `/api/prospects`).
2. `tools/merge_prospects_master.py` deduplication and Excel/CSV export.
3. `tools/export_crm.py` HubSpot/Zoho/Salesforce/Google Contacts CSV generation.
4. `tools/google_ads/gaql_library.yaml` and `qahera_report_template.html` validity.
5. `tools/seo_landing_audit.py` HTML metadata and JSON-LD validation.
6. `tools/safety_gate.py` destructive-command and inline-token blocking.

CI (`.github/workflows/ci-security.yml`) also checks secrets, broken relative Markdown links, and unexpected public IPv4 literals.
