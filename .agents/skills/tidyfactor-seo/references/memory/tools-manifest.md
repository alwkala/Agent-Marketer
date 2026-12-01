---
skill: tidyfactor-seo
tools:
  - path: tools/seo_landing_audit.py
    type: cli-entry
    status: active
    risk: read-only
    invoked_by: [meta-audit, schema-inject]
    purpose: Deterministic HTML metadata, canonical, hreflang, OpenGraph, JSON-LD, and TTFB preflight auditor
  - path: pipeboard-ads:google_search_console_inspect_url
    type: mcp-tool
    status: active
    risk: read-only
    invoked_by: [meta-audit]
    purpose: Live Google indexation and canonical inspection via Pipeboard MCP
  - path: pipeboard-ads:google_search_console_submit_sitemap
    type: mcp-tool
    status: active
    risk: mutate
    invoked_by: [sitemap-sync]
    purpose: Submit XML sitemap to Search Console (requires explicit user confirmation)
---

# Memory: tools-manifest

Source-of-truth contract mapping `tidyfactor-seo` workflows to verified scripts and MCP tools.

| Script / Tool | Type | Status | Risk | Invoked By | Purpose |
| :--- | :---: | :---: | :---: | :--- | :--- |
| `tools/seo_landing_audit.py` | `cli-entry` | `active` | `read-only` | `meta-audit`, `schema-inject` | On-page metadata, JSON-LD, hreflang & TTFB preflight |
| `google_search_console_inspect_url` | `mcp-tool` | `active` | `read-only` | `meta-audit` | Live Google Search Console URL indexation inspection |
| `google_search_console_submit_sitemap` | `mcp-tool` | `active` | `mutate` | `sitemap-sync` | Submit sitemap XML after explicit confirmation |
