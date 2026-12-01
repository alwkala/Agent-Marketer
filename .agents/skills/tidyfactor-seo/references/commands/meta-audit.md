# Command: meta-audit

Runtime entry point for auditing on-page HTML metadata, title tags, meta descriptions, canonical URLs, OpenGraph, hreflang, and landing-page TTFB before launching Paid Search or Meta Ads campaigns.

## Dispatch Steps

1. Load `../memory/seo-standards.md` — Character budgets (`<title>` 50–60 chars, `<meta description>` 120–160 chars), OpenGraph tags, and canonical/hreflang rules.
2. Load `../memory/tools-manifest.md` — Verify read-only execution bindings (`tools/seo_landing_audit.py` and `google_search_console_*`).
3. Load `../workflows/audit-technical-seo.md` — Run preflight audit, extract gaps, and produce a two-track remediation scorecard.

## Do Not

- Do not launch paid traffic to a landing page with broken canonicals, `noindex`, missing `<h1>`, or HTTP `>= 400`.
- Do not fabricate Search Console metrics; run `google_search_console_inspect_url` / `google_search_console_query_analytics` when available.
