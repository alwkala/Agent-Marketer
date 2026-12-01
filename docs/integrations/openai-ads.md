# OpenAI Ads (ChatGPT Ads)

Agent-Marketer supports ChatGPT Ads planning, campaign review, budget scenarios, optimization recommendations, and reporting workflows. OpenAI Ads Manager is the system of record for account access and campaign execution.

## Verified product capabilities

OpenAI's public [Ads overview](https://ads.openai.com/) describes Ads Manager workflows for creating an advertiser account and campaigns; setting campaign budgets and goals; adding ad details directly or through bulk upload; measuring results; editing campaigns; and optimizing performance. The public overview also links to [Ads Manager overview](https://help.openai.com/articles/20001206), [Quickstart](https://help.openai.com/articles/20001224), and [Account setup](https://help.openai.com/articles/20001213).

The public materials reviewed for this integration do not document a general-purpose Ads API, OAuth scopes, API schemas, or an MCP server. Therefore, this release does not claim direct programmatic account access or make live changes. Verify current availability in OpenAI's official Ads Manager documentation before relying on any API or bulk-import behavior; interface availability can change.

## Supported workflow in Agent-Marketer

1. Gather account, campaign, ad group, ad, targeting, budget, objective, and reporting details supplied by the user or exported from Ads Manager.
2. Build or review a campaign plan, targeting hypotheses, creative variants, budget allocation, and measurement plan. Label assumptions and unknown platform limits.
3. Present spend changes as proposals with currency, date range, objective, and expected impact. Obtain explicit user approval before the user applies a change in Ads Manager.
4. Use Ads Manager's supported controls for campaign creation, bulk upload, editing, and launch. Confirm the final status and budget in the account; pause campaigns by default in plans where the UI permits draft/paused setup.
5. Import or provide exported performance data for analysis. Generate QAHERA reports with source, date range, currency, attribution window where available, and missing metrics clearly identified.

No credentials are collected by Agent-Marketer for this workflow. Keep Ads Manager authentication in OpenAI's own account flow. Do not automate browser actions or scrape account data as an API substitute.

## Account and campaign review checklist

- **Account:** advertiser identity, account currency, timezone, billing status, access roles, and policy/eligibility notices.
- **Campaign:** objective, status, schedule, lifetime or daily budget, pacing, and change history.
- **Ad group:** audience/targeting configuration, exclusions, placements or delivery controls exposed by Ads Manager, and bid settings if available.
- **Ad:** copy, creative, destination URL, policy review, and preview.
- **Measurement:** impressions, clicks, spend, conversions, conversion value, attribution definition, reporting timezone, and export timestamp.
- **Optimization:** compare performance only across matching objectives, currencies, date ranges, and attribution settings. Distinguish platform-reported attribution from independently verified business outcomes.

Do not assume that familiar Meta/Google concepts, targeting options, metrics, or object names map directly to ChatGPT Ads. Record unavailable fields as `not exposed` instead of filling them with guesses.

## Sources

- [OpenAI Ads](https://ads.openai.com/)
- [Ads Manager overview](https://help.openai.com/articles/20001206)
- [Ads in ChatGPT: The basics](https://help.openai.com/articles/20001207)
- [OpenAI Ads Quickstart](https://help.openai.com/articles/20001224)
- [OpenAI Ads account setup](https://help.openai.com/articles/20001213)
