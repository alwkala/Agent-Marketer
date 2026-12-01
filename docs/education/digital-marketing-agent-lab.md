# Digital Marketing Agent Lab: Curriculum & Learning Design

**Status:** Proposed curriculum for delivery through Digital360.work using Agent-Marketer as a practical lab. This document maps the curriculum to published project capabilities; it does not claim to reproduce a private or unpublished Digital360 methodology.

## Program promise

Learners plan, execute in a safe training environment, measure, and improve a digital marketing program for one bounded business case. They learn marketing judgment first and use AI agents as supervised collaborators. Agent-Marketer provides selected workflows, skills, local tools, and provider bridges; it is not a complete marketing platform or autonomous campaign operator.

## Audience and format

- **Audience:** aspiring digital marketers, business owners, junior practitioners, and agency operators.
- **Prerequisites:** basic computer and web use. No coding prerequisite; the optional agent integration lab benefits from familiarity with a terminal.
- **Recommended delivery:** 30 guided hours across 10 workshops, plus 12–18 hours of guided project work. Instructors may stretch the sequence; preserve the dependency order and assessed outputs.
- **Class pattern:** brief concept input → instructor demonstration → learner practice → mentor review → reflection and next action.
- **Cohort setup:** teams of 2–4 work on a synthetic case or a business case with written authorization and scrubbed data.

## Learning outcomes

By the end, a learner can:

1. Turn a business goal into an audience, offer, funnel, and measurable marketing objective.
2. Gather and qualify public market evidence, distinguishing observations from assumptions.
3. Produce a channel plan, campaign brief, content assets, and landing-page improvements tied to a customer journey.
4. Read campaign and conversion data, diagnose limitations, and propose a prioritized test or budget plan.
5. Use Agent-Marketer skills and runtime paths with a coding agent, while verifying outputs and respecting capability boundaries.
6. Protect credentials and personal data, keep external changes paused until reviewed, and present a concise evidence-based report.

## Curriculum map

| # | Workshop | Practice and Agent-Marketer use | Learner artifact | Hours |
|---|---|---|---|---:|
| 0 | Orientation, baseline, and lab safety | Baseline quiz; define case; inspect capabilities matrix, setup and synthetic fixtures. Connect a host only if the lab is ready. | Learning contract, baseline, case card, data-safety checklist | 2 |
| 1 | Business, customer, and objective | Brief the business problem; define ICP/persona as a testable segment, value proposition, journey, and north-star outcome. Use `tidyfactor-marketing` where installed. | One-page marketing brief and assumptions log | 3 |
| 2 | Market and audience research | Research public sources, competitors, and demand; cite URLs and timestamps. Use `market-research` skill/workflow where available. | Evidence-backed market map and 3 validated/unvalidated hypotheses | 3 |
| 3 | Strategy, offer, and channel selection | Translate evidence into positioning, offer, funnel, channel roles, budget constraints, and test plan. Do not imply skills alone execute a plan. | Strategy canvas and channel test matrix | 3 |
| 4 | Content and creative system | Build message hierarchy, content pillars, platform-adapted copy, and creative test matrix. Use content/marketing skills; peer-review for factual and brand fit. | Two-week content plan, 3 copy variants, creative hypothesis | 3 |
| 5 | Landing page, SEO, and conversion readiness | Inspect a supplied/public page using `tidyfactor-seo` and `tools/seo_landing_audit.py`; prioritize technical findings and CRO questions. Changes are made by the learner in a sandbox. | Landing-page audit, prioritized backlog, revised wireframe/copy | 3 |
| 6 | Measurement and tracking foundations | Define event/KPI dictionary, source/medium conventions, funnel, attribution window, and data-quality limits; use `conversion-tracking` docs. | Measurement plan and tracking QA checklist | 3 |
| 7 | Paid acquisition: plan and diagnose | Work from synthetic/export data; use Google/Meta playbooks, GAQL presets or configured read-only provider. Calculate efficiency and waste; draft scenarios with campaigns defaulting to PAUSED. | Campaign structure, query/analysis notes, 3 budget scenarios | 4 |
| 8 | B2B demand generation and prospect workflow | Use public business data only; practice discovery → evidence → deduplication/verification → scoring → reviewed CSV export using `prospect_pipeline.py`. | Small documented prospect set, QA log, CRM-ready sample export | 3 |
| 9 | Agent workflow, reporting, and capstone defense | Connect skill/runtime/MCP capabilities; compare agent output to evidence; render a QAHERA report. Present recommendations and human approval gates. | Capstone report, demo, reflection, next-30-day plan | 3 |

**Total guided time: 30 hours.** Optional extension: 2–4 hours on advanced channel analytics or evaluation of agent workflows. Do not make access to paid provider accounts a prerequisite for passing.

## Signature capstone

Teams receive a fictional or authorized small-business brief, a source pack, a landing-page snapshot, and synthetic campaign data. They deliver:

1. Business objective, audience, offer, and funnel with assumptions separated from facts.
2. Evidence-backed market and competitor snapshot with source links and dates.
3. Channel and content plan with KPI definitions and a realistic test sequence.
4. SEO/CRO findings and a prioritized landing-page change proposal.
5. Paid-media diagnosis and three budget scenarios; any new campaign remains **PAUSED**.
6. A short Agent-Marketer workflow trace: host, skill, runtime/provider tools used, local/manual/external steps, and human review points.
7. Executive report and a 5-minute defense explaining one rejected agent recommendation and why.

Assessment must reward the quality of reasoning and evidence, not the volume of AI output or campaign spend.

## Assessment model

- **Diagnostic (ungraded):** 10–15 item baseline on funnel, KPIs, evidence, and safe AI use.
- **Formative:** exit ticket after every workshop: one decision, evidence, uncertainty, and next action.
- **Portfolio checkpoints:** brief (10%), research (15%), strategy and content (15%), measurement/SEO (15%), paid/prospect lab (15%), capstone (30%).
- **Pass recommendation:** 70/100 overall, at least 60% in every safety/evidence rubric row, and all capstone artifacts present.
- **Critical fail conditions:** exposing credentials/PII, presenting synthetic figures as real, fabricating sources, or activating external spend without explicit authorization. Remediate before certification.

### Capstone rubric (100 points)

| Dimension | Points | Strong evidence |
|---|---:|---|
| Business framing and audience fit | 15 | Specific objective, coherent segment and offer, assumptions made visible |
| Research and evidence quality | 15 | Relevant sources, dates, triangulation, confidence and gaps stated |
| Strategy and channel coherence | 15 | Channels serve funnel roles; priorities fit constraints |
| Content and conversion craft | 10 | Message-market fit, platform adaptation, clear testable hypotheses |
| Measurement and analytical reasoning | 15 | KPI definitions, data limitations, defensible interpretation |
| Safe, competent agent use | 15 | Correct tool choice, output verification, provenance and approval boundaries |
| Communication and iteration | 10 | Clear report, prioritization, response to mentor critique |
| Team process and reflection | 5 | Contribution trace, learning reflection, next steps |

## Agent-Marketer capability map

| Learner task | Project support today | Boundary to teach explicitly |
|---|---|---|
| SEO and landing-page preflight | `tidyfactor-seo`, `seo_landing_audit.py`, runtime SEO | Read-only audit; learner implements site changes |
| Google/Meta paid-media planning and analysis | Skills, docs, GAQL templates, configured independent providers, synthetic exports | Provider access depends on scopes/account; do not promise uniform direct integration or automatic optimization |
| OpenAI/ChatGPT Ads | Planning skill, manual checklist, exported-data analysis/report | No public API/MCP contract verified by project; use sandboxed sample/export and apply changes manually |
| Prospecting | Public discovery tools, SQLite pipeline, verification, reviewed CSV export | Public business data only; exported file is not live CRM sync |
| Reporting | QAHERA HTML and report/document workflows | Validate source data and assumptions before presenting results |
| Agent and MCP workflow | Skills registry, Python runtime, CLI, MCP, HTTP/OpenAPI | Skills registry is not an autonomous planner; host owns model selection and general orchestration |

## Delivery and mentoring loop

Use the repeating loop **Demonstrate → Practice → Review → Reflect → Retry**. Mentors ask learners to explain the business reason, evidence, uncertainty, metric, and permission effect behind each important recommendation. Give feedback against the rubric and one next action at a time. Track learner progress with artifact completion and rubric evidence, not opaque engagement scores.

## Preparation checklist

- Pin the repository version, host-agent version, Python version, optional dependencies, and provider configuration used by the cohort.
- Run `agent-marketer doctor`; confirm the chosen labs work in the actual classroom image.
- Use `data/examples/` or instructor-authored synthetic fixtures. Scrub all client exports; never commit `.env`, account exports, credentials, or student personal data.
- Provide fallback PDFs/CSV fixtures if internet, model, connector, or quota is unavailable.
- Put ad mutations behind read-only practice or an isolated authorized test account; all proposed new campaigns default to `PAUSED`.
- Explain the AGPL-3.0 and commercial-license boundaries using the project license documents; do not promise a classroom exception that the licenses do not provide.
- Capture feedback and version curriculum changes with source and date; review provider-specific instructions before every cohort.

## References

- [Digital360.work](https://digital360.work/) presents its training as practical skill-building with applied projects and AI tools. Use this as the public-facing alignment point and confirm internal mentor frameworks with the program owner before claiming equivalence.
- [Digital360.work digital marketing courses](https://digital360.work/courses?category=digital-marketing)
- [Agent-Marketer capability matrix](../product/capabilities.md)
- [Agent-Marketer learning path](learning-path.md), [practical workshops](practical-workshops.md), [instructor guide](instructor-guide.md), and [educational governance](educational-governance.md)
- [First project](../getting-started/first-project.md), [marketing strategy](../marketing-intelligence/marketing-strategy.md), [Google Ads](../paid-acquisition/google-ads.md), [Meta Ads](../paid-acquisition/meta-ads.md), [conversion tracking](../paid-acquisition/conversion-tracking.md), and [OpenAI Ads workflow](../integrations/openai-ads.md)
