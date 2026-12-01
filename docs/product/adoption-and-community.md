# Adoption and Community Growth

Agent-Marketer should grow through useful, inspectable workflows rather than claims of universal autonomy. The product's strongest adoption story is the combination of marketing playbooks, local-first tools, evidence traceability, and explicit human control over external changes.

## Positioning

**For:** marketing operators, agencies, and technical teams using coding agents to research, audit, plan, and report on growth work.

**Need:** marketing operations span research, acquisition, SEO, prospecting, and reporting. Agent hosts need domain workflows, callable tools, provider boundaries, and review controls to support these tasks consistently.

**Promise:** Agent-Marketer is the reusable operating framework around a marketing agent: shared skills and runtime capabilities, multiple host interfaces, documented provider workflows, and human control over consequential external changes.

**Proof:** runnable examples, synthetic fixtures, documented provider boundaries, repeatable outputs, and test results. Avoid claims such as “fully autonomous ads management” where a provider has no verified API.

## Audience and first-use paths

| Audience | First useful task | Onboarding asset |
| --- | --- | --- |
| Solo marketer | Audit one landing page or review an exported campaign report | Quickstart and sample input/output |
| Agency operator | Produce a client-ready bilingual report from supplied data | QAHERA example and privacy checklist |
| Growth engineer | Connect local MCP and resolve a task to a skill | Codex/Claude Code setup guide and MCP tool reference |
| Contributor | Add a small skill, provider adapter, or documentation fix | Contribution map, synthetic fixtures, and definition of done |
| Educator | Teach a repeatable workflow with safe sample data | Lab guide and disposable demo workspace |

Let users reach a first result before asking them to configure optional ad accounts, crawlers, browser automation, or cloud LLMs. Explain which capabilities work locally and which require external services.

## Message hierarchy

1. **Outcome:** repeatable marketing work agents can explain and show.
2. **Trust:** evidence-linked analysis, local-first options, and human approval for spend/account changes.
3. **Compatibility:** shared runtime through MCP, CLI, SDK, and HTTP; host guides for Codex and Claude Code.
4. **Extensibility:** canonical skills and thin adapters that the community can review and improve.
5. **Boundaries:** clearly label manual, external, and unavailable capabilities.

## Distribution plan

### Stage 1: make the repository easy to evaluate

- Keep README focused on audiences, supported outcomes, compatibility, and a short quickstart.
- Provide synthetic demo data and copyable Codex and Claude Code configurations.
- Show one working example each for SEO audit, exported ads analysis, prospect review, and bilingual reporting.
- Keep a dated integration matrix with tested host versions and verified provider access boundaries.

### Stage 2: make first use repeatable

- Add a guided local demo that does not require credentials or network writes.
- Offer optional capability profiles so users install only the extras they need.
- Provide troubleshooting that maps symptoms to the correct layer: host, transport, runtime, provider, or input data.
- Capture no telemetry by default; use opt-in feedback and public issues/discussions for learning.

### Stage 3: grow the contributor loop

- Label issues by newcomer readiness, skill, docs, provider, host adapter, and security review.
- Maintain example contributions with tests, docs, and synthetic data.
- Publish releases with compatibility notes and a clear migration path.
- Recognize useful contributions through release notes and demos, with contributor consent.
- Share anonymized case studies only with client permission and enough detail to reproduce the method.

## Community health measures

Track adoption without collecting private user activity. Use public and opt-in signals:

- Time and steps to complete the first local workflow.
- Quickstart completion feedback and unresolved setup issues.
- Number of repeat contributors and contribution types.
- Time to first maintainer response and issue resolution.
- Percentage of supported host guides verified on a current version.
- Release cadence, regression rate, and documentation build status.
- Number of examples with reproducible synthetic inputs.

Do not optimize for stars or download counts alone. Sustainable adoption means users understand limitations, can get value safely, and can contribute without needing private maintainer knowledge.
