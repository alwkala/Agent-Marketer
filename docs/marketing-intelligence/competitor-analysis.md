# Competitor Analysis

<span class="status-badge status-implemented">IMPLEMENTED</span>
<span class="status-badge status-external">EXTERNAL INTEGRATION</span>

## Workflow
1. Capture competitor landing pages and pricing tiers via `crawl4ai` and `scrapegraphai`.
2. Run `python tools/seo_landing_audit.py --url <COMPETITOR_URL>` to inspect title positioning, H1 hooks, JSON-LD types, and OpenGraph social framing.
3. Map official social presence via `python tools/scout/run_scout.py`.
4. Synthesize differentiation angles inside `tidyfactor-marketing` (`Pain / ROI / Proof`) without copying competitor trademarks.

## Inputs, Outputs & KPIs
- **Inputs:** Target competitor URLs, market/language scope.
- **Outputs:** Comparative pricing & positioning matrix, `doc-craft` `.docx`/`.pptx` teardown.
- **KPIs:** Verified claim coverage (`100%` URL-cited), price-tier delta, messaging gap count.
