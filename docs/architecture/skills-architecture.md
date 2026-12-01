# Skills Architecture

<span class="status-badge status-implemented">IMPLEMENTED</span>

Agent-Marketer skills are domain playbooks, not autonomous agents. They supply task selection guidance, evidence rules, operating procedures, and output expectations to a host agent.

The repository currently contains skills for Google Ads, Meta Ads, OpenAI Ads planning/export analysis, technical SEO, marketing strategy/copy, market research, prospect list building, prospect pipeline operations, and agency operations. `SkillsRegistry` discovers skill folders and can list/read references/resolve intent; intent resolution is lexical/metadata-based and does not orchestrate or execute a multi-step agent plan.

Use progressive disclosure: load names and descriptions first, then the relevant `SKILL.md`, followed by `references/commands/`, `references/workflows/`, and stable `references/memory/` or tool manifests only when needed. Keep external provider access and manual workflows explicit in each skill.
