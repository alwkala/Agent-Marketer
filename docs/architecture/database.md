# SQLite Database Schema

<span class="status-badge status-implemented">IMPLEMENTED</span>

Both `tools/prospect_pipeline.py` and `web/app.py:ensure_db()` initialize five tables in `data/prospects/prospect_pipeline.sqlite3`:
- `prospects` (`entity_key` PK, `name`, `country`, `city`, `category`, `segment`, `website`, `email`, `phone`, `social`, `description`, `evidence_url`, `source`, `status`, `confidence`, `first_seen`, `last_seen`, `http_status`, `final_url`, `attempts`)
- `runs` (`run_id` PK, timestamps, `countries`, `categories`, `source`, counts)
- `search_log` (`run_id`, `country`, `query`, `source`, `fetched_at`, `result_count`, `status`)
- `jobs` (`job_id` PK, `run_id`, `status`, `progress`, `message`, `request_json`, `stdout`, `stderr`)
- `ui_notes` (`id` PK, `entity_key`, `note`, `created_at`)
