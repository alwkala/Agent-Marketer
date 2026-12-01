# Product Vision

<span class="status-badge status-planned">PRODUCT DIRECTION</span>

## Product category

**Agent-Marketer is an open-source operating framework and runtime that equips coding agents with specialized marketing skills, tools, integrations, and operational safeguards.**

It lets a host agent such as Codex or Claude Code discover marketing workflows, use local deterministic capabilities through MCP, CLI, SDK, or HTTP, and produce traceable outputs. The host remains responsible for model selection, conversation, and agent orchestration. External platforms remain responsible for their accounts, permissions, and execution APIs.

## The problem it addresses

General-purpose coding agents can reason and act, but they need reliable domain workflows, carefully scoped tools, source-aware outputs, and clear permission boundaries to do marketing operations safely. Marketing teams also need repeatable execution across research, acquisition, SEO, prospecting, and reporting.

Agent-Marketer provides the reusable marketing operations layer between an agent host and concrete marketing tasks. It does not replace ad managers, CRMs, analytics platforms, or the host agent.

## Product promise

Equip compatible coding agents to perform defined marketing workflows with reusable playbooks and tools, auditable local state, provider-aware integrations, and human approval for consequential external changes.

## Current product and long-term direction

Today, Agent-Marketer is a **framework/runtime toolkit**: a Python `MarketingRuntime`, skills registry, MCP server, CLI, HTTP/OpenAPI sidecar, domain modules, repository governance, and external provider workflows. These components provide useful operating-system foundations, but they do not yet constitute a complete agent operating system.

The long-term **Marketing Agent Operating System** direction is to add reliable lifecycle management around those foundations: capability and connector registry, durable run/task orchestration, policy and approval services, persistent audit history, provider-neutral data contracts, evaluations, and repeatable deployment/upgrade paths. Each layer must earn its place through real use cases and stable contracts.

## Product principles

1. **One shared core, multiple hosts:** business logic belongs in the runtime; Codex, Claude Code, and other hosts use thin adapters.
2. **Capability truth:** label native, external, manual, and planned operations separately.
3. **Human control:** default to read-only analysis; gate external writes and spend changes.
4. **Traceable work:** preserve sources, assumptions, time ranges, currencies, and limitations.
5. **Local-first where practical:** keep client data and runtime artifacts in the user's workspace unless an external provider is explicitly used.
6. **Composable, not monolithic:** workflows combine skills, tools, and providers without requiring one universal plugin package.
7. **Community-readable:** architecture, contribution rules, examples, and roadmaps make the project understandable without maintainer-only knowledge.

## Success measures

- A new user can connect a supported host and complete a local workflow without ad platform credentials.
- Agents can discover the right skill and call the matching runtime capability with consistent schemas.
- The proportion of user-visible capabilities with tests, evidence, and explicit effect classification increases.
- State-changing operations are reviewable, attributable, and denied without approval.
- Contributors can add a workflow or adapter without duplicating core behavior.

See [Product Roadmap](product-roadmap.md), [System Architecture](../architecture/system-overview.md), and [Agent Host Strategy](../integrations/agent-hosts.md).
