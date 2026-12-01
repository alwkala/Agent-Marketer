# QAHERA-PRINT-001 Standard

<span class="status-badge status-implemented">IMPLEMENTED</span>

Built on **[Qahera UI Kit](https://github.com/alwkala/Qahera-UI-Kit)** (`tools/google_ads/qahera_report_template.html`):
- Fixed `210mm x 297mm` `.qhr-print-sheet` A4 pages with `@page { size: A4 portrait; margin: 0; }`.
- Executive Page 1 cover with `2x2` TOC and 4-column metadata grid.
- `Alexandria`, `Cairo`, and `Inter` fonts, `<bdi dir="ltr">` isolation for mixed Arabic/English text, pure inline SVGs, zero emojis, and a floating print toolbar hidden on `@media print`.
