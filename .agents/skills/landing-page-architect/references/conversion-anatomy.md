# Conversion Landing Page Anatomy (Standalone Fallback)

Use this reference when external host design skills (`qahera-ui`, `tidyfactor-design`, `tidyfactor-styler`, `tidyfactor-cinematic`) are unavailable.

## 1. Page Structure (Above-the-Fold to Footer)
1. **Hero Section:**
   - Eyebrow / Kicker matching ad campaign intent.
   - `<h1>` mirroring the ad headline (`Message Match`).
   - Concise value proposition + single primary `CTA` button.
   - Trust strip (client logos, rating, or key proof metric).
2. **Problem & Solution Bridge:**
   - 3 concise pain points from `market-research` paired with concrete outcomes.
3. **Social Proof & Case Metrics:**
   - Testimonials, quantified results, or before/after comparison adapted to the business model (`ROAS`, `CPL`, `CAC`).
4. **Offer / Pricing / Tiers & Objection Handling:**
   - Clear deliverables, guarantee/risk-reversal, and concise `FAQ` accordion.
5. **Final Conversion Fold & Footer:**
   - Repeated primary `CTA` + minimal navigation to prevent exit leaks.

## 2. Technical & RTL Checklist
- Set `lang="ar" dir="rtl"` (or `lang="en" dir="ltr"`) on `<html>`.
- Use CSS logical properties (`margin-inline-start`, `padding-inline-end`).
- Include `<title>`, `<meta name="description">`, `<link rel="canonical">`, OpenGraph tags, and `Schema.org` JSON-LD (`WebPage`, `Product`, or `Service` + `FAQPage`).
- Zero emojis; use inline `<svg>` with explicit `width`, `height`, and `viewBox`.
