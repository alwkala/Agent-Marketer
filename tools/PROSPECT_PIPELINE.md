# Oman / Libya prospect pipeline

`prospect_pipeline.py` is the staging layer for repeated public-web discovery.
It stores organizations in SQLite, hashes the official domain (or normalized
organization + country), logs every run and exports only new/reviewable rows.

## One-time initialization

```powershell
python tools/prospect_pipeline.py --init-only
```

## Collect Google results with Python Discovery (Camoufox / Playwright)

```powershell
python tools/discover_prospects.py --limit=500 --out=data/discovery/oman-libya-google.json
```

The collector runs natively in Python with Camoufox stealth support (Firefox anti-detect) when installed, falls back to Playwright Python with anti-automation flags, and provides resilient DuckDuckGo direct retrieval. It uses Arabic and English queries for targeted countries, stores raw result evidence, and adheres to ethical data collection principles without solving CAPTCHAs.

## Enrich public social results (LinkedIn first)

```powershell
python tools/scout/batch_scout.py --input data/discovery/oman-libya-google.json --platform linkedin --limit 500
python tools/merge_discovery.py --google data/discovery/oman-libya-google.json --scout-dir data/discovery/scout --out data/discovery/oman-libya-merged.json
```

Run the same adapter for `instagram`, `youtube`, `tiktok`, `github`, `pinterest`,
or `linktree` when the result contains a public profile URL.

## Import a discovery batch

The input can be CSV or JSON. Use the fields in
`tools/prospect_pipeline_schema.csv`. The pipeline accepts up to 500 rows per
run; use 100 as the normal minimum batch size.

```powershell
python tools/prospect_pipeline.py --seed-file .\data\discovery\oman-libya-merged.json --batch-size 500 --verify
```

Only Oman and Libya are accepted by default. Unsupported countries are skipped.
`--verify` checks public websites concurrently, changes live candidates to
`review`, and marks failed sites as `rejected`.

## State and outputs

- `data/prospects/prospect_pipeline.sqlite3`: `prospects`, `runs`, and `search_log`.
- `data/prospects/General/prospect-review-oman-libya-YYYY-MM-DD.csv`: review queue.

The same organization is not inserted twice: an official domain is preferred;
otherwise a normalized organization/country key is used. Existing rows only
receive a new `last_seen` timestamp and an incremented attempt counter.

The discovery adapter is deliberately separate from staging so the same core
can consume Google/Playwright exports, government directories, Scout output, or
manual public-source exports without changing deduplication or audit logic.

## Governance

Collect organizations and public business contact channels only. Do not guess
emails, scrape private profiles, bypass CAPTCHA/login controls, or treat a
search snippet as final verification. Rows remain `candidate`/`review` until
the evidence URL and public contact details are checked.
