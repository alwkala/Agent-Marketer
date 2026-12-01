# Workflow: inject-schema-jsonld

Sequence for generating, embedding, and verifying Schema.org JSON-LD markup across business models.

## Execution Sequence

1. **Select Business-Model Entity Type:**
   - **E-Commerce:** `Product` + `Offer` + `BreadcrumbList`
   - **B2B / Agency / Services:** `Organization` / `Service` + `FAQPage`
   - **SaaS / Apps:** `SoftwareApplication` + `FAQPage`
2. **Format Valid JSON-LD:**
   Embed inside `<script type="application/ld+json">` inside `<head>` using strictly verified page values (never fabricate prices or reviews).
3. **Validate Syntax:**
   Run `python tools/seo_landing_audit.py --file <page.html>` (or `--url`) to verify JSON-LD blocks parse cleanly without syntax errors.

## Validation Checklist

- [ ] JSON-LD parses without errors.
- [ ] `@context` and `@type` present and accurate for the page.
- [ ] All values match visible page copy.
