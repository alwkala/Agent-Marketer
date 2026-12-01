---
name: tidyfactor-seo
description: >-
  Technical SEO, Schema.org JSON-LD structured data, multilingual hreflang XML sitemaps,
  OpenGraph validation, and paid-ads landing page readiness audits across any business model.
  Follows the command-dispatcher pattern (SKILL -> commands -> workflows -> memory + tools-manifest).
---

# Technical SEO, Structured Data & Landing Page Preflight

A lightweight command dispatcher for auditing landing pages before ad spend, validating Google Rich Results JSON-LD, and managing multilingual XML sitemaps (`ar` / `en`).

## Commands

| User Intent | Command File | Loads |
| :--- | :--- | :--- |
| "Audit technical SEO" / "landing page preflight" / "OpenGraph check" | `references/commands/meta-audit.md` | `workflows/audit-technical-seo.md` + `memory/seo-standards.md` |
| "Inject Schema" / "generate JSON-LD" / "Rich Snippets" | `references/commands/schema-inject.md` | `workflows/inject-schema-jsonld.md` + `memory/schema-templates.md` |
| "Generate XML Sitemap" / "sync sitemap" / "hreflang audit" | `references/commands/sitemap-sync.md` | `workflows/generate-xml-sitemaps.md` + `memory/seo-standards.md` |

Read only the command file matching the current request, and consult `references/memory/tools-manifest.md` before running scripts or MCP tools.
