# Market Research

<span class="status-badge status-implemented">IMPLEMENTED</span>
<span class="status-badge status-external">EXTERNAL INTEGRATION (Crawl4AI / ScrapeGraphAI / LLM)</span>

## Business Problem & Traditional Limitations
Manual market research relies on fragmented browser tabs, copy-pasted pricing notes, and unverified assumptions that become outdated before campaign launch.

## Agent-Marketer Solution
The [`market-research`](https://github.com/alwkala/Agent-Marketer/blob/main/.agents/skills/market-research/SKILL.md) skill combines `crawl4ai` (`crwl` / `AsyncWebCrawler`), `scrapegraphai` (`SmartScraperGraph` targeting local `llama-cpp` on port `8080`), `tools/scout/run_scout.py`, and `tools/seo_landing_audit.py` to produce evidence-backed market teardowns.

## End-to-End Scenario 1: Market Research -> ICP -> Competitor Analysis -> Acquisition Strategy

```mermaid
flowchart LR
    B["Business Brief"] --> C["Crawl4AI Markdown Capture"]
    C --> E["ScrapeGraphAI / Local LLM Extraction"]
    E --> S["SEO & Offer Audit (seo_landing_audit.py)"]
    S --> ICP["ICP & Channel Map"]
    ICP --> STR["Acquisition Strategy & Ad Angles"]
```

- **Required Integrations:** `crawl4ai`, `scrapegraphai`, `llama-cpp` (`http://localhost:8080`) or cloud fallback (`GEMINI_API_KEY` / `OPENAI_API_KEY`).
- **Human Approval Points:** Confirming target market geography, vertical preset (`config/vertical_preset.yaml`), and budget ceiling before ad creation.
- **Data Produced:** Clean Markdown captures, structured pricing JSON, `QAHERA-PRINT-001` market brief.
- **Success Metrics:** Source URL + timestamp attached to 100% of competitive claims; validated ICP buying roles.
- **Failure & Fallback Paths:** If local `llama-cpp` is offline, fall back to cloud LLM keys or deterministic HTML parsing via `tools/seo_landing_audit.py`.
