# System Architecture Overview

<span class="status-badge status-implemented">IMPLEMENTED</span>

```mermaid
flowchart TB
    OP["User / Agency Operator"] --> HARNESS["Plugin Harness (.agents/plugins/marketer/)"]
    HARNESS --> GATE["PreToolUse Hook (tools/safety_gate.py)"]
    HARNESS --> SKILLS["Modular Skills (.agents/skills/)"]
    SKILLS --> MCP["MCP Connectors (google-ads-mcp, pipeboard-ads, adspirer)"]
    SKILLS --> CLI["Python CLI Tools (tools/*.py)"]
    CLI --> DB[("SQLite (data/prospects/prospect_pipeline.sqlite3)")]
    CLI --> WEB["FastAPI Console (web/app.py)"]
    CLI --> REP["QAHERA-PRINT-001 & doc-craft"]
```
