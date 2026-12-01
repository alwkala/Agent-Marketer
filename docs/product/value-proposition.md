# Value Proposition

Agent-Marketer is the marketing operations framework around a coding agent: it supplies domain skills, executable local capabilities, external-provider workflows, and safeguards through interfaces the host can use.

## What each layer contributes

| Layer | User value | Current implementation |
| --- | --- | --- |
| Marketing skills | Reusable operating procedures, decision criteria, and output standards | `.agents/skills/` with progressive loading |
| Runtime tools | Deterministic local capabilities for bounded marketing tasks | `MarketingRuntime`: skills, SEO, prospect queries/exports, safety checks, and report rendering |
| Agent interfaces | Connect capabilities to different hosts and automation | MCP `stdio`, CLI, Python SDK, HTTP/OpenAPI |
| Provider workflows | Use external platforms through documented providers or user exports | Google/Meta external MCP routes; manual/export analysis for OpenAI Ads |
| Operational governance | Reduce accidental writes and clarify who approves consequential changes | Read-only defaults, approval hooks, path/SSRF controls, repository safety gates |
| Outputs | Make work reviewable and useful to marketing and leadership teams | Source-aware reports, QAHERA A4, CRM-ready exports |

## Benefits by user

- **Marketing operators:** repeatable checklists and analysis grounded in platform data or supplied evidence.
- **Agencies:** reusable onboarding, audit, prospecting, and bilingual reporting workflows.
- **Agent developers:** one runtime and skill ecosystem exposed through several host-compatible interfaces.
- **Contributors:** bounded extension points for skills, runtime capabilities, provider adapters, and host packaging.

## Limits of the current value proposition

The host agent still performs general planning and orchestration. External ad and analytics data requires a separately configured provider or user-supplied export. The runtime does not yet provide a durable cross-host task scheduler, universal connector registry, unified credential manager, or full agent lifecycle management. Treat those as roadmap work, not shipped features.

## Message in one sentence

**Give coding agents reusable marketing skills and tools through a shared, auditable runtime—with explicit boundaries for external access and human approval.**

See [Product Vision](vision.md), [Verified Capabilities](capabilities.md), and [Adoption & Community](adoption-and-community.md).
