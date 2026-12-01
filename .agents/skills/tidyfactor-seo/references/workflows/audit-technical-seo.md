# Workflow: audit-technical-seo

Procedures for auditing on-page metadata, canonicals, bilingual `hreflang`, OpenGraph, JSON-LD, and TTFB latency prior to scaling paid acquisition.

## Execution Sequence

### 1. Run Deterministic Landing-Page Preflight
Run read-only audit on local HTML files or authorized public URLs:
```bash
python tools/seo_landing_audit.py --url https://example.com
# Or offline/local HTML check:
python tools/seo_landing_audit.py --file path/to/landing.html
```

### 2. Verify Primary Metadata & Paid-Ads Readiness
- `<title>`: `50–60` chars (`~580px`), primary keyword left-loaded.
- `<meta name="description">`: `120–160` chars with clear offer/CTA.
- `<h1>`: Strictly `1` visible primary heading aligned with ad headline intent (Quality Score message match).
- `<link rel="canonical" href="...">`: Matches exact protocol and trailing slash policy.
- `robots`: Must not block indexing (`noindex`) on SEO/ads money pages.

### 3. Verify OpenGraph & Social Preview (`Meta Ads / LinkedIn`)
- `og:title`, `og:description`, `og:image` (`1200x630` recommended), `og:url`.
- `twitter:card` (`summary_large_image`).

### 4. Output Two-Track Remediation Scorecard
1. **Immediate Technical Fixes:** Meta tag lengths, canonical, JSON-LD, `og:image`, `TTFB < 800ms`.
2. **Content & Operational Fixes:** Headline alignment, bilingual localization (`ar`/`en`), CTA placement.

## Validation Checklist

- [ ] HTTP `200` status and `< 800ms` TTFB (or clean local HTML parse).
- [ ] Unique `<h1>`, valid `<title>` and `<meta name="description">`.
- [ ] Canonical URL and bidirectional `hreflang` verified.
- [ ] JSON-LD parses cleanly with zero syntax errors.
