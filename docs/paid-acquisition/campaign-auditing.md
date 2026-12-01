# Campaign Auditing Standards

<span class="status-badge status-implemented">IMPLEMENTED</span>

Every Google Ads and Meta Ads audit enforces `GEMINI.md` and `tools/google_ads/gaql_library.yaml` rules:
1. Declare **currency**, **exact date bounds (`YYYY-MM-DD`)**, **attribution window**, and **Read-Only vs. Mutated** status.
2. Never filter historical GAQL queries by `campaign.status` or `ad_group.status` (prevents omitting historical spend from paused entities).
3. Inspect `search_budget_lost_impression_share` vs. `search_rank_lost_impression_share` before recommending budget increases.
4. Run `python tools/seo_landing_audit.py --url <FINAL_URL>` to verify landing-page readiness.
