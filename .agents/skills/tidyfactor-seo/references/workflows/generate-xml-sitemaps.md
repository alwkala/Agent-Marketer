# Workflow: generate-xml-sitemaps

Sequence for building crawlable XML sitemaps with canonicals and bidirectional multilingual `hreflang` annotations.

## Execution Sequence

1. Collect all public indexable URLs (excluding `noindex`, redirects, and `utm_*` URLs).
2. Assemble `urlset` XML with `xmlns:xhtml="http://www.w3.org/1999/xhtml"`:
   ```xml
   <?xml version="1.0" encoding="UTF-8"?>
   <urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
           xmlns:xhtml="http://www.w3.org/1999/xhtml">
     <url>
       <loc>https://example.com/</loc>
       <lastmod>2026-12-01T00:00:00+00:00</lastmod>
       <changefreq>weekly</changefreq>
       <priority>1.0</priority>
       <xhtml:link rel="alternate" hreflang="ar" href="https://example.com/ar/" />
       <xhtml:link rel="alternate" hreflang="en" href="https://example.com/en/" />
       <xhtml:link rel="alternate" hreflang="x-default" href="https://example.com/en/" />
     </url>
   </urlset>
   ```
3. Declare `Sitemap: https://example.com/sitemap.xml` inside `robots.txt`.
4. Optionally submit/verify via `google_search_console_submit_sitemap` (requires explicit user confirmation).

## Validation Checklist

- [ ] Valid XML well-formedness (`urlset` root).
- [ ] Bidirectional `hreflang` entries (`ar`, `en`, `x-default`).
- [ ] Declared in `robots.txt`.
