---
name: market-research
description: "Conducts deep market research, competitor teardowns, pricing benchmarking, and audience segmentation using Crawl4AI, ScrapeGraphAI (llama-cpp port 8080 local first), and doc-craft executive reporting."
---

# Market Research Engine

Dispatches market intelligence, competitive teardowns, pricing intelligence, and executive research synthesis.

## Tooling Matrix

- **Web Crawling:** `crawl4ai` (`requirements.txt` Python API / `crwl` CLI for clean Markdown extraction).
- **Entity & Price Extraction:** `scrapegraphai` (`requirements.txt`, powered by local `llama-cpp` on port `8080`).
- **Channel Discovery:** `tools/scout/run_scout.py` (Public presence and platform tracking).
- **Executive Output:** `tools/doc-craft/` (Generates formatted `.docx` reports and `.pptx` presentations).

## Core Workflows

### 1. Competitor Teardown

- Crawl target competitor domains with Python `crawl4ai` (`AsyncWebCrawler`) or `crwl <URL> -o markdown`.
- Extract core value propositions, feature sets, target segments, and messaging angles.
- Map strengths, weaknesses, and differentiation opportunities.

### 2. Pricing Intelligence

- Run a `scrapegraphai` (`SmartScraperGraph`) extraction script against `<URL>/pricing` targeting `http://localhost:8080` (`llama-cpp`) to extract pricing plans, monthly/annual fees, and feature limits.
- Store extracted structured JSON in `data/insights/`.
- Build comparative pricing tables across direct competitors.

### 3. Audience & Channel Mapping

- Identify digital hubs where target ICP gathers (industry portals, forums, social channels).
- Use `tools/scout/run_scout.py` to identify engagement levels and verified contact channels.
- Save findings to `data/channels/`.

### 4. Executive Reporting

- Compile findings into executive briefs or decks using `tools/doc-craft`:
  - Word report: `python tools/doc-craft/examples/demo_report.py` (customized to research topic).
  - Presentation: `python tools/doc-craft/examples/demo_presentation.py`.
- Save final deliverables to `data/reports/`.

## Output Standards

1. **Evidence-Based:** Every competitive assertion must cite the exact page URL and extraction timestamp.
2. **Local-First Processing:** Perform entity synthesis and LLM summaries via local llama-cpp server (port 8080) to protect confidential client briefs.
3. **Executive Clarity:** Deliver summaries with high-level KPI cards, clear tables, and actionable next steps.
