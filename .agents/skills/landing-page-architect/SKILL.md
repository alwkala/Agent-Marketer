---
name: landing-page-architect
description: "Conversion-first landing page orchestrator for Agent-Marketer. Connects market-research and paid acquisition (Google Ads, Meta Ads, OpenAI Ads) to UI design engines (qahera-ui, tidyfactor-design, tidyfactor-styler, tidyfactor-cinematic) and enforces tidyfactor-seo preflight before launch."
safety_tier: local
runtime_actions:
  - seo.audit_file
  - seo.audit_html_text
  - seo.audit_url
---

# Landing Page Architect — Conversion & Funnel Orchestrator

A lightweight orchestrator skill that bridges **Agent-Marketer** intelligence/acquisition workflows with host-level UI design engines and deterministic `tidyfactor-seo` preflight checks.

---

## 1. End-to-End Pipeline

1. **Gather Marketing Context (Inputs):**
   - Pull audience pain points, positioning, and offer angles from `market-research`.
   - Pull ad copy, keyword intent, and conversion KPIs (`ROAS / AOV` for E-commerce, `CPL / SQL` for B2B, `CAC / Trial-to-Paid` for SaaS) from `google-ads-performance`, `meta-ads-performance`, or `openai-ads-performance` to guarantee **Message Match**.
2. **Select & Lazy-Load ONE Design Engine:**
   - Route to the single best-fit design skill below and load **only that skill's `SKILL.md`** (never load all four simultaneously):
     - **`qahera-ui`**: Projects using Qahera UI Kit (`--qhr-*`) or requiring multi-target renderers (`HTML Native`, `React RSC`, `PHP`, `HTMX`, `Tailwind`).
     - **`tidyfactor-design`**: Rapid standalone clickable prototypes or brand-new zero-build design systems.
     - **`tidyfactor-styler`**: Adding or redesigning a landing page **inside an existing codebase** (`Next.js`, `WordPress`, `PHP`, `HTML`).
     - **`tidyfactor-cinematic`**: Luxury scroll-driven product launch pages (`GSAP`, `Lenis`, `<canvas>`).
   - **Standalone Fallback:** If the host environment does not have those external design skills installed, load `references/conversion-anatomy.md` and emit a clean, RTL-ready semantic HTML/CSS blueprint.
3. **Mandatory SEO & Technical Preflight Gate:**
   - Before marking any landing page ready for paid traffic, run `tidyfactor-seo` via `agent-marketer seo audit` (or `seo.audit_file` / `seo.audit_html_text` / `seo.audit_url`) to verify `<title>`, `meta description`, `canonical`, `OpenGraph`, `Schema.org JSON-LD`, and `TTFB`.

---

## 2. Non-Negotiable Guardrails

- **Message Match First:** Hero headline and primary CTA must directly mirror the originating ad group or campaign promise.
- **RTL & Arabic Discipline:** Enforce logical CSS properties (`margin-inline`, `padding-inline`), `<bdi dir="ltr">` for Latin terms/numbers in Arabic copy, and zero emojis (SVG icons only).
- **Read-Only Preflight:** Always run `seo.audit_*` before recommending live ad spend.
