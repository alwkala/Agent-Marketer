# CLI Reference

<span class="status-badge status-implemented">IMPLEMENTED</span>

| Command | Purpose |
| :--- | :--- |
| `uvicorn web.app:app --host 127.0.0.1 --port 8000 --reload` | Start local RTL Discovery Console |
| `python tools/seo_landing_audit.py --url https://example.com` | Run read-only SEO/Schema/TTFB preflight |
| `python tools/discover_prospects.py --limit=100 --out=data/discovery/batch.json` | Run 3-layer B2B discovery |
| `python tools/prospect_pipeline.py --seed-file <json> --verify` | Deduplicate into SQLite & verify HTTP |
| `python tools/merge_prospects_master.py --inputs a.csv b.csv` | Merge & deduplicate CSVs to CSV/XLSX |
| `python tools/export_crm.py --input <csv> --format all` | Export HubSpot, Zoho, Salesforce, Google CSVs |
| `python tools/safety_gate.py "<cmd>"` | Validate command against safety gate |
| `pytest -q tests/` | Run automated verification suite |
