# Agent-Marketer Product & Engineering Roadmap

> **Arabic Translation:** [ROADMAP.ar.md](ROADMAP.ar.md)  
> **Product strategy:** [docs/product/product-roadmap.md](docs/product/product-roadmap.md)  
> **Current release:** `v0.17.0`

This roadmap tracks delivery toward the **open-source operating framework for marketing agents**. The current product is a framework/runtime with multiple host interfaces; it is not yet a complete agent operating system. Milestones below close that gap without overstating shipped capability.

## Shipped foundation (`v0.10`–`v0.16`)

- Paid acquisition skills and external MCP workflows for Google Ads and Meta Ads; guarded Google Ads Editor exports and QAHERA reporting.
- Public-source B2B discovery, SQLite prospect pipeline, channel checks, and CRM-format exports.
- Technical SEO preflight, marketing/research skills, report/document workflows, and local web UI.
- Python `MarketingRuntime`, `WorkspaceContext`, CLI, MCP `stdio`, HTTP/OpenAPI Sidecar, SQLite storage, skills discovery, and safety primitives.
- Codex and Claude Code MCP guides, bilingual OpenAI Ads planning/export boundary, host strategy, expanded contributor documentation.

## In progress (`v0.16.x` — Product and capability alignment)

- [x] Structured local audit logging and lifecycle summaries for runtime operations.
- [x] Strict docs and governance-link checks in CI.
- [x] Unified product category: open-source operating framework/runtime for marketing agents; reserve “Marketing Agent Operating System” as long-term direction.
- [x] Bilingual capability maturity matrix distinguishes native code, external provider access, manual/export workflows, and planned services.
- [x] OpenAI Ads classified as planning and export analysis until an official API/MCP contract is verified.

## Shipped (`v0.17.0` — AI Engine, Encrypted Channel Integrations & HTMX Dashboard)

- [x] **System-wide AI Engine (`src/agent_marketer/ai/`):** provider-agnostic `AIEngine` on `MarketingRuntime.ai` with `GeminiProvider` / `OpenAIProvider` / `LlamaCppProvider`, `ProviderRouter` failover + circuit breaker, SQLite `ai_request_log`, and bounded `AgentLoop`.
- [x] **Clean Architecture Settings & Encrypted `TokenVault`:** `SettingsRegistry` + `SettingsService`, Fernet-encrypted multi-platform SQLite `TokenVault` (`meta` and `google_ads`), OAuth routes (`/auth/{meta,google}/*`), and zero-storage PHP relay ([tools/oauth_bridge/callback.php](tools/oauth_bridge/callback.php)).
- [x] **Google Ads GAQL Client & Dual-Mode CSV Studio:** read-only `GoogleAdsClient` with enriched metrics and `GoogleAdsBuilder` (`Easy Mode` AI generation + `Advanced Mode` editor) compiling `Paused`-default Editor CSVs.
- [x] **Unified `FastAPI + HTMX` Dashboard (`web/htmx/`):** RTL/Dark-Mode/AR-EN workspace with platform-grouped navigation, sorting/search/column presets, and `run=1` zero-auto-fetch controls.

## In progress (`v0.17.x` — Versioned Runtime Contracts)

- [x] **Meta Ads Campaign Builder, Organic Publishing & Enhanced Automation (`Tracks 5 & 6`):** native `PAUSED`-default campaign creation, FB/IG publishing & batch scheduling, `adrules_library` schedule rules, `Watchdog` health checks, multi-vertical `config/meta_inbox_automation_pack.yaml`, and 7-track HTMX publishing UI.
- [ ] **Capability manifest:** versioned schemas, effects, permissions, provider needs, host compatibility, and limits for each runtime operation.
- [ ] **Skills/runtime reconciliation:** remove stale inferred routes and make callable actions explicit and verifiable.
- [ ] **Adapter contract tests:** prove MCP, CLI, and HTTP share behavior; standardize provenance, errors, pagination, and partial results.
- [ ] **Compatibility matrix:** dated host/provider versions; distinguish tested support from documented setup.

## Planned (`v0.18.0` — Governed Runs & Durable Audit)

- [ ] **Run lifecycle:** IDs, state transitions, timeout/cancellation, bounded retry, and idempotency where appropriate.
- [ ] **Persistent redacted audit:** record host/actor, capability, effect, approval, source references, and outcome without secrets or raw client payloads.
- [ ] **Policy hooks:** enforce workspace/provider scopes and human approval in the runtime, independent of host UX.
- [ ] **Preview/commit separation:** explicit dry-run and approval boundaries before supported external writes.
- [ ] **Retention/export controls:** allow operators to inspect and manage local audit history.

## Planned (`v0.19.0` — Workflow & Connector Services)

- [ ] **Connector registry:** discover configured providers, capabilities, health, scope needs, and manual/API boundaries.
- [ ] **Workflow manifests:** versioned inputs, steps, checkpoints, outputs, and approval gates reusable across hosts.
- [ ] **Resumable bounded runs:** resume local multi-step workflows with visible checkpoints and controlled async execution.
- [ ] **Evaluation scenarios:** synthetic tests for evidence quality, workflow correctness, and approval/refusal behavior.
- [ ] **Cross-channel analysis and vertical packs:** add only where official provider access and comparable measurement semantics are verified.

## Planned (`v1.0.0` — Marketing Agent Operating Framework)

- [ ] **Stable public runtime APIs:** compatibility policy, migration guidance, and provider-neutral contracts based on demonstrated shared needs.
- [ ] **Workspace lifecycle:** repeatable setup, upgrade, backup, recovery, and local/self-hosted deployment profiles.
- [ ] **Evaluated reference workflows:** tested end-to-end marketing workflows and vertical skills with explicit capability boundaries.
- [ ] **Optional native host packages:** ship only where native commands, hooks, discovery, marketplace installation, or lifecycle support justify maintenance cost.
- [ ] **Operations and community readiness:** observability, security disclosure, release discipline, contributor onboarding, and compatibility support.

The `v1.0` framework coordinates marketing capabilities; it does not replace foundation models, agent hosts, ad platforms, CRMs, analytics, or human budget owners. Do not call a provider fully integrated without tested official access and end-to-end verification.
