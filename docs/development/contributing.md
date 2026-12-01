# Contributing

<span class="status-badge status-implemented">IMPLEMENTED</span>

Follow root [`CONTRIBUTING.md`](https://github.com/alwkala/Agent-Marketer/blob/main/CONTRIBUTING.md):
- Use feature branches (`feature/*`, `fix/*`, `docs/*`).
- Never commit `.env`, `?token=` links, `client_secret*.json`, or real client data under `data/`.
- Pass `pytest -q tests/` and `mkdocs build --strict` before opening a PR.

## Start with the right-sized contribution

- Improve a user workflow in `docs/` or `.agents/skills/` before adding a new abstraction.
- Add a skill for repeatable guidance; add a runtime method when deterministic behavior is missing.
- Add an MCP/CLI/HTTP exposure only when an agent needs an executable capability.
- Add a native host adapter only when it delivers host-native value beyond configuration reuse.
- Add provider code only against a verified official API/SDK or documented import/export contract.

Every proposal should name the user problem, capability boundary, host/provider versions, data and permission effects, test approach, and known limitations. Use synthetic examples and scrub all logs. Link both language versions of updated user-facing docs.

The default architecture is one `MarketingRuntime` with thin adapters. Host-specific packages must reuse core safety and approvals. See [Agent Orchestration](../architecture/agent-orchestration.md), [Host Integration Strategy](../integrations/agent-hosts.md), and [Adding Integrations](adding-integrations.md).
