---
name: marketing-agency-ops
description: "Operational management engine for digital marketing agencies. Orchestrates 5 specialized subagents, client onboarding sprints, ad leak audits, weekly creative loops, and dual-market pricing. Use when onboarding new clients, conducting ad audits, running weekly production sprints, drafting high-ticket proposals, or managing remote agency SOPs."
safety_tier: approval_gated
runtime_actions:
  - seo.audit_url
  - prospects.query
  - reports.render_qahera_html
---

# Agency Operations Engine

Command dispatcher for performance marketing agencies operating **Agent-Marketer**. Routes client management, growth audits, sprint production, and pricing intents to dedicated workflows and memory modules.

## Commands

| User Intent | Command | What It Loads |
|---|---|---|
| **Onboarding**: 5-Day Client Kickoff & Setup | `references/commands/onboard.md` | `references/workflows/client-onboarding.md` + `references/memory/contract-templates.md` |
| **Audit**: Ad Account, Funnel & Lead-Leak Inspection | `references/commands/audit.md` | `references/workflows/lead-leak-audit.md` + `references/memory/icp-definitions.md` |
| **Sprint**: Weekly Creative & Performance Production Loop | `references/commands/sprint.md` | `references/workflows/weekly-production-loop.md` + `references/memory/slack-sop-handbook.md` |
| **Pricing**: Retainer Calculation & Proposal Generation | `references/commands/pricing.md` | `references/workflows/proposal-generation.md` + `references/memory/pricing-benchmarks.md` |

## Specialized Agent Roster

This skill coordinates the 5 specialized agency agent personas:
1. `marketing-director`: Strategy, Client Alignment & Loom Reviews.
2. `marketing-mediabuyer`: Performance Media Buying (Meta, Google, TikTok).
3. `marketing-creative`: Direct-Response Copywriting & UGC Video Scripts.
4. `marketing-revops`: Tracking (CAPI/GTM), Webhooks & Speed-to-Lead Automation.
5. `marketing-retention`: Looker Studio Live Dashboards & Lead Nurture Loops.

## Non-Negotiable Operational Constraints

1. **Dispatcher Discipline (Rule 1):** This file routes only. Execution steps live in `workflows/`, schemas and data live in `memory/`.
2. **Speed-to-Lead SLA:** All lead acquisition funnels must enforce < 15-minute sales response and < 2-minute automated WhatsApp trigger.
3. **Dual-Market Pricing:** Retainers in EGP for Egypt local operations; retainers in USD/SAR for GCC clients.
4. **Zero Agency Credit:** Ad budgets must be funded exclusively from client corporate cards.
5. **Freshness Tracking (Rule 11):** All memory files maintain active `<!-- last-verified: YYYY-MM-DD -->` timestamps.
6. **Client Onboarding Automation Pack (`Tracks 5 & 6`):** For every Meta client onboarding, deploy `config/meta_inbox_automation_pack.yaml` (`Instant Reply`, `FAQ`, `Comment to message`, `Custom keywords`, localized `Away message`, `Identify unanswered messages`, and disable stale `Location` rules), configure `meta rules create-schedule` for client business hours, and monitor `meta watchdog` at `72h`.
