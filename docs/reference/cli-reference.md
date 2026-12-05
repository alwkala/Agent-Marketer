# CLI Reference

<span class="status-badge status-implemented">IMPLEMENTED</span>

| Command | Purpose |
| :--- | :--- |
| `agent-marketer doctor` | Check Python, extras, `.env`, SQLite DB, skills, and MCP server-name readiness |
| `agent-marketer --version` / `--format table` | Print runtime version or render `rich` tables instead of JSON |
| `agent-marketer skills refs <slug>` / `inspect --compact` | Progressive-disclosure reference listing and compact metadata pack |
| `agent-marketer prospects query` / `reports render` | Query SQLite prospects or render QAHERA A4 HTML reports |
| `agent-marketer audit tail` / `summary` | Inspect redacted local runtime audit logs and lifecycle summary |
| `agent-marketer sync [--source <url-or-path>] [--dry-run]` | Safely update code/skills from GitHub or local repo without overwriting `data/` or `.env` |
| `uvicorn web.app:app --host 127.0.0.1 --port 8000 --reload` | Start local RTL Discovery Console |
| `python tools/seo_landing_audit.py --url https://example.com` | Run read-only SEO/Schema/TTFB preflight |
| `python tools/discover_prospects.py --limit=100 --out=data/discovery/batch.json` | Run 3-layer B2B discovery |
| `python tools/prospect_pipeline.py --seed-file <json> --verify` | Deduplicate into SQLite & verify HTTP |
| `python tools/merge_prospects_master.py --inputs a.csv b.csv` | Merge & deduplicate CSVs to CSV/XLSX |
| `python tools/export_crm.py --input <csv> --format all` | Export HubSpot, Zoho, Salesforce, Google CSVs |
| `python tools/safety_gate.py "<cmd>"` | Validate command against safety gate |
| `pytest -q tests/` | Run automated verification suite |
