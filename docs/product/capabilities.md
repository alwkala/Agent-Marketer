# Capability and Maturity Matrix

<span class="status-badge status-implemented">IMPLEMENTED</span>

This matrix distinguishes code in this repository from skills, external connectors, and the long-term operating-system direction. Availability can depend on optional packages, credentials, provider account access, and host support.

| Capability | What exists now | Maturity / boundary |
| --- | --- | --- |
| **Agent runtime and host interfaces** | `MarketingRuntime`, Python SDK, CLI, MCP `stdio`, HTTP/OpenAPI Sidecar | `IMPLEMENTED`; local runtime does not orchestrate the host agent lifecycle |
| **Skill discovery and routing** | `SkillsRegistry` lists, inspects, loads references, and resolves intent from `.agents/skills/` | `IMPLEMENTED`; routing is lexical/metadata based, not an autonomous planner |
| **Technical SEO** | `tools/seo_landing_audit.py`, runtime SEO service, `tidyfactor-seo` skill | `IMPLEMENTED`; read-only checks, public URLs/files within configured boundaries |
| **B2B prospecting** | Discovery scripts, Scout, SQLite pipeline, runtime query/export | `IMPLEMENTED` across repository tools; external crawling depends on optional tools and public sources |
| **Google Ads** | Skill, GAQL templates, Google Ads MCP and Editor workflows | `EXTERNAL INTEGRATION` / `MANUAL WORKFLOW`; specific reads/writes depend on provider configuration and approval |
| **Meta Ads** | Skill, Pipeboard and Adspirer workflows | `EXTERNAL INTEGRATION`; access, analytics and write capability depend on external provider scopes |
| **OpenAI / ChatGPT Ads** | Planning skill, review checklist, exported-data analysis and reporting workflow | `MANUAL / EXPORT WORKFLOW`; no public API/MCP contract verified by this project |
| **Reports and document outputs** | QAHERA HTML, `doc-craft` PDF/DOCX/PPTX workflows | `IMPLEMENTED`; report rendering writes local artifacts |
| **Safety and approval primitives** | Read-only runtime mode, approval hook, SSRF/path checks, command safety hook | `IMPLEMENTED` primitives; host command sandbox and provider enforcement remain external responsibilities |
| **Durable audit and cross-host orchestration** | Event hook and limited in-process HTTP jobs | `PLANNED`; persistent audit history, durable scheduler, and run lifecycle are not yet provided |
| **Universal connector/capability registry** | Skills registry and provider-specific workflows | `PLANNED`; there is no normalized registry/credential lifecycle for all providers |
| **Agent evaluation and deployment lifecycle** | Unit tests and documentation workflows | `PLANNED`; no release-grade agent evaluation harness or unified deployment manager yet |

### Status vocabulary

- **IMPLEMENTED:** repository code exists and has a local verification path.
- **EXTERNAL INTEGRATION:** depends on an independently configured third-party service and its current product/API terms.
- **MANUAL / EXPORT WORKFLOW:** Agent-Marketer prepares or analyzes work, while the user applies changes in the provider UI.
- **PLANNED:** not available as a supported product capability today.

See [Product Vision](vision.md) for the target operating framework and [Product Roadmap](product-roadmap.md) for the sequence to close the gaps.
