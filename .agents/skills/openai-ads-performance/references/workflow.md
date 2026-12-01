# OpenAI Ads Review and Reporting Workflow

Use the supported Ads Manager UI to obtain account data, or ask the user for an export. Record source, export time, account currency, account timezone, date range, objective, and attribution definition before analysis.

Normalize into review tables without inventing unsupported platform concepts:

- Account summary
- Campaigns (objective, status, schedule, budget, spend)
- Ad groups (only fields present in the source)
- Ads (creative/destination and status)
- Performance (impressions, clicks, spend, conversions, value, available costs/rates)

Validate totals against the source UI/export. Identify missing, delayed, or partial data. Compare like-for-like periods. Present proposed changes separately from observed facts and include currency and risk. Generate the executive report under `data/reports/openai_ads/` using the QAHERA template. No live write or launch is performed by this workflow.
