# ADR-0001: Agent Core, Context Engineering & Redacted Audit

<span class="status-badge status-implemented">IMPLEMENTED</span>

## Context
As Agent-Marketer grows across multiple host interfaces (`CLI`, `HTTP Sidecar`, `MCP`, and future `TUI`/Desktop clients), loading full skill markdown bodies and references upfront bloats agent context windows, while unredacted runtime logs risk leaking provider tokens.

## Decision
1. **Progressive Disclosure in `SkillsRegistry`:** Expose `list_references(slug)` and `get_context_pack(slug, include_content=False)` so hosts load metadata and reference manifests first and read full markdown bodies only on demand.
2. **Redacted Local Audit Trail (`AuditLogger`):** Automatically intercept `WorkspaceContext.emit(...)` inside `MarketingRuntime` to persist `JSONL` lifecycle events in `<workspace_dir>/audit/runtime_audit.jsonl`, redacting sensitive keys (`token`, `api_key`, `secret`, `password`, `authorization`) and bearer/provider token patterns.
3. **Structured CLI Envelopes:** Standardize CLI output (`--format json|table`), expose `--version`, `prospects query`, `reports render`, and `audit tail|summary`, and convert runtime exceptions into structured `{"ok": false, "error": ...}` envelopes.
