# Community & Educational Usage

<span class="status-badge status-implemented">IMPLEMENTED</span>

**Community & Education** provides an open community edition and usage scope under **`AGPL-3.0`** for hands-on training, workshops, and academic/applied learning:

- **Agent-Marketer:** The technical product used as the hands-on lab environment.
- **[digital360.work](https://digital360.work):** The **Educational Track** delivering AI, digital marketing, and business education programs.
- **[ePlusWeb.com](https://eplusweb.com):** The **Technical Partner** within the educational and applied ecosystem.

*All community and educational usage follows standard `AGPL-3.0` open-source terms (`LICENSE`); no additional license exemptions are created beyond `LICENSE` and `COMMERCIAL_LICENSE.md`.*

## Community contribution paths

Contributors can help without first understanding every subsystem:

| Contribution | Start here | Review focus |
| --- | --- | --- |
| Fix a typo or improve a workflow | `docs/` or `.agents/skills/` | Factual accuracy, bilingual consistency, relative links |
| Add a vertical playbook | `.agents/skills/` and `config/` | Synthetic examples, evidence quality, no unsupported platform claims |
| Add a coding-agent adapter | `docs/integrations/` and host config | Thin packaging, runtime reuse, permission transparency |
| Add a provider integration | `src/agent_marketer/` and `docs/development/adding-integrations.md` | Official API contract, scopes, read/write separation, synthetic tests |
| Improve runtime behavior | `src/agent_marketer/` and `tests/` | Stable contracts, safety controls, regression tests |
| Help users | GitHub Discussions/issues | Reproducible steps, scrubbed diagnostics, no credentials/client exports |

### Suggested contribution journey

1. Search existing issues and docs; open an issue for a new capability or material design change before starting a large implementation.
2. Describe the user problem, expected outcome, supported hosts/providers, data involved, and permission effects.
3. Submit the smallest reviewable change with synthetic fixtures and bilingual documentation when user-facing behavior changes.
4. Run the documented tests and strict docs build. Include command results and known limitations in the pull request.
5. Respond to review by clarifying behavior and evidence; do not add secrets or real client data to reproduce a bug.

## Adoption and distribution

The recommended growth loop is: **useful workflow → reproducible example → user feedback → small contribution → released capability**. Start with a strong Codex quickstart and portable MCP/CLI workflows. Publish native agent packages only when they materially improve discovery, installation, updates, or host-native UX. Avoid claiming every agent/model combination is supported; maintain a tested host/version matrix instead.

Useful community assets include anonymized before/after workflow examples, synthetic demo workspaces, vertical skill packs, short setup videos, a clear release log, and issue templates for bugs and feature proposals. Do not publish customer results without permission and anonymization.
