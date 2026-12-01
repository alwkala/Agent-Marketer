# Role-Scoped Permissions (`.agents/plugins/marketer/`)

<span class="status-badge status-implemented">IMPLEMENTED</span>

| Role | Mode | Scope |
| :--- | :--- | :--- |
| **`auditor`** | `read_only` | GAQL queries, Meta insights, `seo_landing_audit.py`, tracking audits |
| **`guardian`** | `read_only` | Reviews write gates, `git check-ignore`, PII/secret checks, budget stress tests |
| **`operator`** | `execute_with_approval` | Writes `PAUSED` drafts, Editor CSVs, CRM exports, and `QAHERA-PRINT-001` reports |
