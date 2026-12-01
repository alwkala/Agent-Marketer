# Data Flow

<span class="status-badge status-implemented">IMPLEMENTED</span>

```mermaid
flowchart LR
    RAW["Raw Discovery / API Metrics"] --> NORM["Normalize & Deduplicate (SHA-256)"]
    NORM --> VER["Live HTTP / Tracking Verification"]
    VER --> ENR["Public Channel Enrichment"]
    ENR --> OUT["QAHERA HTML / CRM CSV / SQLite"]
```

All runtime data directories (`data/*` except `data/examples/`) remain git-ignored (`data/reports/`, `data/prospects/`, `data/crm_exports/`, `data/discovery/`).
