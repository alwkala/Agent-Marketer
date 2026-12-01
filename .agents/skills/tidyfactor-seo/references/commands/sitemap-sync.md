# Command: sitemap-sync

Runtime entry point for generating standards-compliant XML sitemaps (`lastmod`, `changefreq`, `priority`) with bidirectional multilingual `xhtml:link rel="alternate" hreflang="..."` tags.

## Dispatch Steps

1. Load `../memory/seo-standards.md` — Canonical and bilingual `hreflang` alignment rules.
2. Load `../workflows/generate-xml-sitemaps.md` — Route collection, XML assembly, and `robots.txt` / Search Console verification.

## Do Not

- Do not include `noindex`, parameterized tracking (`utm_*`), or HTTP 3xx/4xx URLs in XML sitemaps.
- Do not exceed `50,000` URLs or `50 MB` per sitemap file (split via `sitemap_index.xml`).
