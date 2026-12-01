# Contributing to Agent-Marketer

Thank you for contributing to `Agent-Marketer`.

## Quick Local Setup

```bash
git clone https://github.com/alwkala/Agent-Marketer.git
cd Agent-Marketer
python -m venv .venv
# Linux/macOS: source .venv/bin/activate | Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

## Contribution Rules

1. **Branch Naming:** Use `feature/<topic>`, `fix/<topic>`, `docs/<topic>`, or `chore/<topic>`.
2. **No Sensitive Data or Client Outputs:**
   - Never commit `.env`, API tokens, `?token=` MCP links, `client_secret*.json`, or real client data under `data/`.
   - Use only synthetic sample fixtures under `data/examples/` for tests and demos.
3. **Relative Paths & Reporting Standards:**
   - Keep all links inside Markdown files relative to the repository root (never `file:///` links).
   - Follow [`GEMINI.md`](GEMINI.md) and synchronize `VERSION`, [`CHANGELOG.md`](CHANGELOG.md), [`ROADMAP.md`](ROADMAP.md), and [`status.md`](status.md) for meaningful releases.
4. **Verification:** Ensure CI security and Python checks pass before opening a Pull Request.

## Choose a contribution path

- **Documentation or workflow:** edit `docs/` or the relevant `.agents/skills/` guidance. Keep user-facing documentation available in English and Arabic where the page has a translation.
- **New skill or vertical pack:** add a progressive-disclosure skill with synthetic examples and register its route in `agent.md`.
- **New agent host:** add a thin host guide/adapter that reuses `MarketingRuntime`, MCP, CLI, or HTTP. Do not fork domain logic for Codex, Claude Code, or another host.
- **New external provider:** verify an official API, SDK, or export format first. Document effect classification, scopes, limitations, data handling, and approval gates before exposing operations.
- **Core behavior:** update the runtime, tests, and relevant adapter contracts together.

## Pull request expectations

Describe the user problem, proposed behavior, supported hosts/providers, permissions and data involved, verification commands, and known limitations. Link the relevant issue or design discussion. Use synthetic fixtures; redact logs; do not attach real account exports, credentials, or client reports.

Keep changes reviewable and state clearly whether each capability is implemented, depends on a third-party account, requires manual steps, or is planned. Any external write or spend change needs an explicit approval design and must never be exercised against a live account during unit verification.

## Host adapter principle

The project's default is one shared runtime with thin adapters. A native plugin is appropriate when it adds host-specific value such as native commands, hooks, marketplace discovery, or simpler lifecycle management. A wrapper that only duplicates MCP configuration is not enough reason to create and maintain a separate package. See [Coding Agent Integration Strategy](docs/integrations/agent-hosts.md).

## Licensing

By submitting a contribution, you agree that your contributions will be licensed under the repository's dual-license terms ([`LICENSE`](LICENSE) `AGPL-3.0` and [`COMMERCIAL_LICENSE.md`](COMMERCIAL_LICENSE.md)).
