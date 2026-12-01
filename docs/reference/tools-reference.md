# Tools Reference

<span class="status-badge status-implemented">IMPLEMENTED</span>

- `web/app.py`: FastAPI console (`GET /`, `/api/meta`, `/api/dashboard`, `/api/prospects`, `PATCH /api/prospects/{entity_key}`, `POST /api/jobs/discover`, `GET /api/jobs/{job_id}`, `GET /api/export`).
- `tools/seo_landing_audit.py`: HTML parser & JSON-LD / OpenGraph / TTFB auditor.
- `tools/safety_gate.py`: Shell command & secret-staging blocker.
- `tools/prospect_pipeline.py`, `tools/discover_prospects.py`, `tools/merge_discovery.py`, `tools/merge_prospects_master.py`, `tools/export_crm.py`.
- `tools/scout/`: `run_scout.py`, `batch_scout.py` and platform scrapers.
- `tools/doc-craft/`: Multi-format PDF/HTML/DOCX/PPTX synthesis.
- `tools/google_ads/`: `gaql_library.yaml`, `tools_config.yaml`, `qahera_report_template.html`.
