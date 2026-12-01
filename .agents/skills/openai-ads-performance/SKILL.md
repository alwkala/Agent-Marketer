---
name: openai-ads-performance
safety_tier: external
runtime_actions:
  - reports.render_qahera_html
description: >-
  Plan, review, optimize, and report on OpenAI ChatGPT Ads using OpenAI Ads Manager and user-provided or exported data. Direct API/MCP account access is not verified; do not claim live reads or writes.
---

# OpenAI Ads Performance

Use this playbook for ChatGPT Ads campaign planning, account/campaign review, budget scenarios, measurement design, optimization recommendations, and executive reporting.

## Capability boundary

- OpenAI's public [Ads overview](https://ads.openai.com/) describes Ads Manager capabilities for account and campaign setup, budgets and goals, ad details and bulk upload, performance measurement, editing, and optimization.
- No general-purpose public Ads API, OAuth contract, or MCP server is verified by this project. Do not claim that Agent-Marketer can connect to, read, create, edit, pause, or activate a live OpenAI Ads account.
- Use only information the user provides or exports from Ads Manager. Keep authentication in OpenAI's own account flow. Do not scrape account pages or automate browser actions as an API substitute.
- Never infer that Google or Meta object models, targeting controls, metrics, or policies apply to ChatGPT Ads.

## Workflow

1. Establish advertiser/account, currency, timezone, exact date range, campaign objective, and attribution/reporting definitions.
2. Inventory available campaign, ad group, ad, targeting, budget, schedule, status, creative, and performance fields. Mark unavailable values `not exposed`; preserve source and export timestamp.
3. Audit account and campaign structure, pacing, targeting assumptions, creative, destination, policy notices, measurement coverage, and data gaps.
4. Recommend changes with rationale, expected impact, uncertainty, and a budget range. Keep every spend change as a proposal until the user explicitly approves applying it in Ads Manager.
5. Provide a user-ready setup checklist or bulk-upload preparation only when the current Ads Manager interface documents that format. Do not present an unverified CSV schema as upload-ready.
6. Compare results only across consistent currencies, objectives, date ranges, timezones, and attribution settings. Distinguish platform-attributed conversions from verified business outcomes.
7. Produce Markdown analysis and the required QAHERA A4 HTML report under `data/reports/openai_ads/`, including source, date range, currency, attribution window where available, data freshness, and missing fields.

## Review dimensions

- **Account:** currency, timezone, billing/account status, user access, eligibility/policy notices.
- **Campaign:** objective, status, schedule, budget type/value, spend pacing, and history.
- **Ad group:** audience/targeting, exclusions, delivery controls, placements, and bidding only when exposed in the source data.
- **Ad:** text, creative, destination URL, review status, and preview.
- **Performance:** impressions, clicks, spend, conversions, conversion value, and available rates/costs. Do not calculate a metric when its numerator, denominator, or currency is missing.
- **Optimization:** prioritize validated business outcomes and controlled budget changes; avoid unsupported targeting or auction claims.

## Approval and reporting

- Read-only analysis may proceed from supplied/exported data.
- Account writes and spend changes happen in Ads Manager only after explicit user approval. Show account, objective, exact budget, currency, schedule, and intended status in the proposal.
- Prefer draft/paused states if the platform offers them; verify the final state in Ads Manager.
- If the user requests creation or editing, prepare the plan and instructions, then clearly identify the manual Ads Manager steps. Never claim the external change succeeded without user-provided confirmation or a verified official integration.

See [OpenAI Ads integration guide](../../../docs/integrations/openai-ads.md) and [QAHERA reporting standard](../../../GEMINI.md).
