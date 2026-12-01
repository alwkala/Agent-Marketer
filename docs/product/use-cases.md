# Use Cases

These scenarios show how a host agent uses Agent-Marketer's skills, runtime, external providers, and human review. They describe supported workflows, not a claim that every step is automated.

1. **Landing-page readiness review:** Ask the host to use `tidyfactor-seo`, run the local SEO audit on a public URL or workspace file, explain findings, and render a report. The audit is read-only; the user edits the site.
2. **Paid-media performance review:** Connect an approved Google/Meta analytics MCP or supply an export, define currency/date range/attribution, review the matching skill, and prepare findings and proposed changes. Account updates remain subject to provider capabilities and explicit approval.
3. **OpenAI Ads planning and report:** Use the `openai-ads-performance` skill to review user-supplied Ads Manager data, prepare a budget/campaign proposal, and generate a report. Apply changes manually in Ads Manager; no general public account API/MCP is verified.
4. **Regional B2B prospect workflow:** Discover public business candidates, capture evidence, deduplicate/verify through the repository pipeline, review records, then export a CRM-formatted CSV for user review and import. This is not live CRM synchronization.
5. **Agency onboarding and growth plan:** Combine research and marketing skills with user-supplied business context, identify evidence gaps, prepare a staged plan, and produce a bilingual executive report.
6. **Agent-host extension:** Connect a supported host using MCP/CLI and add a skill or narrow adapter. Keep domain logic in the shared runtime and run the documented safety and contract checks.

For each workflow, report which steps used local code, external providers, manual user actions, and which assumptions remain unverified.
