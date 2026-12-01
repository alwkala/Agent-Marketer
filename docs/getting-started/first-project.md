# First Project Walkthrough

<span class="status-badge status-implemented">IMPLEMENTED</span>

This walkthrough uses the included synthetic fixtures (`data/examples/`) so you can verify every core workflow without connecting live ad accounts.

## 1. Launch the Local Discovery Console

```bash
uvicorn web.app:app --host 127.0.0.1 --port 8000 --reload
```

Open `http://127.0.0.1:8000`. On startup, `web/app.py` runs `ensure_db()` to initialize `prospects`, `runs`, `search_log`, `jobs`, and `ui_notes` in SQLite automatically and loads categories from `config/vertical_preset.yaml`.

## 2. Run a Landing-Page SEO Preflight

```bash
python tools/seo_landing_audit.py --url https://example.com
```

The command outputs a read-only JSON scorecard covering `<title>`, `<meta description>`, `<h1>`, canonicals, `hreflang`, OpenGraph, JSON-LD, and `TTFB`.

## 3. Export Sample Prospects to CRM Formats

```bash
python tools/export_crm.py --input data/examples/sample_prospects.csv --format all
```

Generated CSV files for HubSpot, Zoho, Salesforce, and Google Contacts are written to `data/crm_exports/` (automatically git-ignored).
