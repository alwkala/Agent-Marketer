# System Architecture Overview

<span class="status-badge status-implemented">CURRENT IMPLEMENTATION</span>

```mermaid
flowchart TB
    OP["User / Agency Operator"] --> HOST["Agent Host: Codex, Claude Code, MCP client, CI"]
    HOST --> RULES["Host instructions & skills (.agents/)"]
    HOST --> ADAPTERS["Thin adapters: MCP / CLI / HTTP"]
    RULES --> RUNTIME["MarketingRuntime"]
    ADAPTERS --> GATE["Shared safety & approval gates"]
    GATE --> RUNTIME
    RUNTIME --> SERVICES["SEO / Prospecting / Reports / Skills"]
    SERVICES --> DB[("SQLite workspace data")]
    SERVICES --> PROVIDERS["External providers (separately configured)"]
    SERVICES --> WEB["FastAPI Console"]
    SERVICES --> REP["QAHERA-PRINT-001 & doc-craft"]
```

The supported direction is one runtime with thin host adapters. Repository guidance lives in `AGENTS.md` and related policy files; `.agents/plugins/marketer/` is an optional Antigravity-compatible host package, not a required product plugin. See [Coding Agent Integration Strategy](../integrations/agent-hosts.md).

This diagram describes the shipped component boundaries, not a completed agent operating system. Durable run orchestration, a universal connector registry, and a persistent policy/audit service remain roadmap items.
