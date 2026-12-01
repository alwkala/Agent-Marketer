# Command: schema-inject

Runtime entry point for generating and validating Schema.org JSON-LD (`Organization`, `Product`, `SoftwareApplication`, `FAQPage`, `BreadcrumbList`) for any business model.

## Dispatch Steps

1. Load `../memory/schema-templates.md` — Validated Schema.org JSON-LD templates calibrated by business model (E-Commerce, B2B Services, SaaS).
2. Load `../workflows/inject-schema-jsonld.md` — Construct `<script type="application/ld+json">`, embed cleanly, and validate JSON syntax.

## Do Not

- Do not use legacy microdata/RDFa attributes when JSON-LD is the preferred standard.
- Do not invent aggregateRating, review counts, prices, or SKU values not visible on the page.
