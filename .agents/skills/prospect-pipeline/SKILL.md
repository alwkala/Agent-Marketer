---
name: prospect-pipeline
description: "Runs repeatable public-web prospect discovery with Camoufox/Playwright, public search capture, Scout social enrichment, SQLite WAL state, deduplication, verification, and auditable exports. Use for configurable multi-country batches, refreshes, or any B2B prospect workflow using config/vertical_preset.yaml."
safety_tier: read_only
runtime_actions:
  - prospects.query
  - prospects.export_csv
---

# Prospect Pipeline

Use this skill when the request is operational or repeated rather than a single small prospect list. Configure countries and categories via `config/vertical_preset.yaml` or `WorkspaceContext`.

## Required flow

1. Create a run with a country scope and batch size (100–500).
2. Discover through public Google/Playwright queries and save raw JSON.
3. Normalize organization, country, website, evidence URL, and source.
4. Deduplicate by official domain first, then normalized organization + country.
5. Enrich only public organization profiles with Scout; prioritize official LinkedIn company pages, then other public platforms.
6. Verify website reachability and identity. Keep network failures separate from confirmed rejection.
7. Export a review queue and metrics for the run.

## State model

- `candidate`: discovered but not verified.
- `review`: public website responds and needs human confirmation.
- `verified`: organization identity, relevance, evidence, and public contact are confirmed.
- `rejected`: duplicate, irrelevant, demonstrably dead, or fabricated.
- `blocked`: source blocked or requires login/CAPTCHA; never infer failure.

SQLite is authoritative. CSV/XLSX files are snapshots. Preserve raw discovery artifacts under `data/discovery/` and retain `run_id` metrics.

## Source discipline

Use government/nonprofit directories and official websites before search pages. Google snippets discover candidates but cannot prove phone, email, license, or activity. Never guess emails. Never collect private donor or staff data. A named professional contact is allowed only when the organization publishes it in a business context.

## Project commands

```powershell
python tools/discover_prospects.py --limit 100 --out data/discovery/candidates.json
python tools/scout/batch_scout.py --input data/discovery/candidates.json --platform linkedin --limit 100
python tools/merge_discovery.py --google data/discovery/candidates.json --scout-dir data/discovery/scout --out data/discovery/merged.json
python tools/prospect_pipeline.py --seed-file data/discovery/merged.json --batch-size 100 --verify
agent-marketer skills inspect prospect-pipeline
```

If a source returns too few results, report the shortfall and source error; do not pad the batch with invented or copied records.
