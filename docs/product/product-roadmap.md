# Product Roadmap

<span class="status-badge status-planned">PRODUCT ROADMAP</span>

This roadmap aligns engineering and product marketing around the goal of an **open-source operating framework for marketing agents**. “Operating system” is the long-term direction; milestones below distinguish current foundations from features required to make that claim complete.

## Shipped foundation (`v0.10`–`v0.16`)

- Marketing skills for research, paid media, SEO, prospecting, marketing operations, and reporting.
- Python `MarketingRuntime`, CLI, MCP server, HTTP/OpenAPI Sidecar, SQLite persistence, and safety primitives.
- Local SEO, prospecting query/export, skill discovery, report rendering, and external-provider workflows.
- Codex and Claude Code MCP setup guidance; OpenAI Ads planning/export analysis boundaries.
- Bilingual documentation and repository-level governance.

## Stage 1 — Runtime contracts (`v0.17`)

**Goal:** Make capabilities discoverable, typed, and consistent across host adapters.

- Define a versioned capability manifest: input/output schemas, effect tier, permissions, provider requirements, and supported hosts.
- Reconcile `SkillsRegistry` metadata with actual Runtime capabilities; remove stale or inferred mappings.
- Standardize errors, provenance, timestamps, pagination, and partial-result behavior across CLI/MCP/HTTP.
- Add contract tests proving adapters call the same underlying operations.
- Maintain a dated host/provider compatibility matrix.

**Exit criteria:** A host can discover a capability and know its inputs, effects, permissions, limitations, and version before calling it; unsupported live access is never implied.

## Stage 2 — Governed runs and auditability (`v0.18`)

**Goal:** Give each operation an explainable lifecycle and durable local record.

- Introduce run IDs, lifecycle states, cancellation/timeouts, bounded retries, and idempotency where applicable.
- Persist redacted audit events with actor/host, capability, effect, approval decision, source references, and result status.
- Add policy hooks for approval requirements and workspace/provider scope without storing secrets in the project database.
- Separate dry-run/preview from commit for supported external writes.
- Add retention and export controls for audit data.

**Exit criteria:** A user can inspect what ran, which data it used, what approval occurred, and whether any external effect happened; denied or failed runs leave no ambiguous success state.

## Stage 3 — Workflow and connector services (`v0.19`)

**Goal:** Compose multi-step marketing workflows without embedding orchestration into each host adapter.

- Add a provider-neutral connector registry with capability discovery, health/status, least-privilege requirements, and manual-vs-API boundary.
- Define versioned workflow manifests for inputs, steps, checkpoints, outputs, and approval gates.
- Support resumable local workflows and bounded asynchronous execution.
- Normalize only data fields shared by real providers; preserve provider-specific data and attribution definitions.
- Add evaluation scenarios for workflow correctness, evidence quality, and refusal/approval behavior.

**Exit criteria:** One workflow can run through more than one host adapter with consistent checkpoints and safety behavior, using synthetic fixtures in CI.

## Stage 4 — Marketing Agent Operating Framework (`v1.0`)

**Goal:** Deliver a stable, self-hostable operating layer that teams can extend and support.

- Stable public runtime/manifest APIs and compatibility policy.
- Workspace profiles and repeatable install, upgrade, backup, and recovery paths.
- Evaluated reference workflows and vertical packs with verified capability boundaries.
- Optional thin host packages only where native commands, hooks, discovery, or lifecycle features provide clear value.
- Deployment and observability guidance for local and agency-hosted environments.
- Community governance, security disclosure, release cadence, and contribution maturity.

**v1.0 boundary:** The framework coordinates marketing capabilities; it does not replace foundation models, ad platforms, CRMs, analytics systems, or human budget owners. No provider is called “fully integrated” without tested official access, documented scopes, and end-to-end verification.

## Workstreams that fit across stages

- Cross-channel GA4/Search Console/ad analysis where official access and comparable attribution are available.
- Vertical packs for e-commerce, B2B services, SaaS, and local businesses.
- OpenAI Ads connection only if an official, documented API or MCP contract becomes available; otherwise continue the manual/export workflow.
- Community examples, first-run demo, issue labels, and a release compatibility matrix.

See root `ROADMAP.md` for engineering delivery tracking and [Verified Capabilities](capabilities.md) for what is currently shipped.
