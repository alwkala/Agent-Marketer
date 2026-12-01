# Agent-Marketer

<div class="qhr-hero-frame">
  <img src="assets/agent-marketer-hero.jpg" alt="Agent-Marketer — Marketing Intelligence & Growth Operations Platform">
</div>

**An AI-powered Marketing Intelligence and Growth Operations Platform that connects market research, paid acquisition, B2B prospecting, and executive decision-making in one auditable workflow.**

<span class="status-badge status-implemented">IMPLEMENTED v0.15.0</span>
<span class="status-badge status-external">MCP & LLM INTEGRATIONS</span>

- **From marketing data to commercial decisions.**
- **From disconnected tools to coordinated workflows.**
- **From generic AI outputs to evidence-backed execution.**

<div class="qhr-pillar-grid">
  <a class="qhr-pillar-card" href="marketing-intelligence/market-research/">
    <span class="qhr-pillar-title">Marketing Intelligence</span>
    <span class="qhr-pillar-desc">Research, competitor teardowns, ICP mapping, and technical SEO.</span>
  </a>
  <a class="qhr-pillar-card" href="paid-acquisition/google-ads/">
    <span class="qhr-pillar-title">Paid Acquisition</span>
    <span class="qhr-pillar-desc">Google Ads & Meta Ads audits, tracking checks, and Editor CSVs.</span>
  </a>
  <a class="qhr-pillar-card" href="prospecting/prospecting-overview/">
    <span class="qhr-pillar-title">B2B Prospecting</span>
    <span class="qhr-pillar-desc">3-layer discovery, SQLite deduplication, Scout enrichment, and CRM export.</span>
  </a>
  <a class="qhr-pillar-card" href="operations/daily-workflows/">
    <span class="qhr-pillar-title">Marketing Operations</span>
    <span class="qhr-pillar-desc">Role-scoped subagents, safety gates, and approval workflows.</span>
  </a>
  <a class="qhr-pillar-card" href="executive-intelligence/reporting/">
    <span class="qhr-pillar-title">Executive Intelligence</span>
    <span class="qhr-pillar-desc">QAHERA-PRINT-001 A4 HTML dossiers and doc-craft exports.</span>
  </a>
</div>

Engineered and maintained by **[Alwkala Digital Agency](https://alwkala.com)** in collaboration with educational and technology ecosystem partners **[digital360.work](https://digital360.work)** and **[ePlusWeb.com](https://eplusweb.com)**.

## Product vs. Services & Ecosystem Roles

To keep technical boundaries clear, **Agent-Marketer** separates the **software product** from **services, licensing, and education**:

| Entity / Track | Role | Scope |
| :--- | :--- | :--- |
| **Agent-Marketer** | **Technical Product** | Open-Core software platform, CLI tools, MCP connectors, skills, and `QAHERA-PRINT-001` engine |
| **Alwkala Digital Agency** | **Developer, Operator & Service Provider** | Maintains the product, operates it internally, and delivers agency & implementation services |
| **Commercial Licensing** | **Commercial Usage Rights** | Grants companies and agencies a commercial license to deploy and operate the platform (`COMMERCIAL_LICENSE.md`) |
| **Community & Education** | **Open Training & Learning Scope** | `AGPL-3.0` community usage for training & learning with **[digital360.work](https://digital360.work)** (*Educational Track*) and **[ePlusWeb.com](https://eplusweb.com)** (*Technical Partner*) |
| **Business Mentoring** | **Advisory Service** | Consulting & mentoring engagements that leverage `Agent-Marketer` capabilities for decision support |

## Platform Architecture at a Glance

```mermaid
flowchart LR
    U["Operator / Consultant / Agency"] --> AG["Agent-Marketer Workspace (agent.md + plugins/marketer)"]
    AG --> MI["Marketing Intelligence (tidyfactor-marketing + tidyfactor-seo)"]
    AG --> PA["Paid Acquisition (Google Ads + Meta Ads MCP)"]
    AG --> BP["B2B Prospecting (discover_prospects.py + Scout + SQLite)"]
    AG --> EX["Executive Reporting (QAHERA-PRINT-001 + doc-craft)"]
    PA --> G["Google Ads / Pipeboard / Adspirer"]
    BP --> CRM["HubSpot / Zoho / Salesforce / Google Contacts"]
```

## Quick Navigation by Role

| Audience | Primary Starting Point | Key Outcomes |
| :--- | :--- | :--- |
| **Founders & Business Owners** | [Product Vision](product/vision.md) · [Business Models](product/business-models.md) | Clear unit economics, KPI visibility, evidence-backed growth plans |
| **Performance Marketers** | [Google Ads](paid-acquisition/google-ads.md) · [Meta Ads](paid-acquisition/meta-ads.md) | Waste pruning, tracking audits, Editor CSVs, 3-scenario budget councils |
| **B2B Sales & Growth Teams** | [Prospecting Overview](prospecting/prospecting-overview.md) · [CRM Export](prospecting/crm-export.md) | Verified organization lists, SQLite dedup, HubSpot/Zoho/Salesforce CSVs |
| **Agencies & Consultants** | [Agency Workflows](operations/agency-workflows.md) · [Commercial License](commercial/commercial-license.md) | Multi-client SOPs, `QAHERA-PRINT-001` A4 deliverables, OEM deployment |
| **Educators & Students** | [Community Usage](education/community-usage.md) · [Learning Path](education/learning-path.md) | Practical AI marketing labs with `digital360.work` and `ePlusWeb.com` |
| **Engineers & Contributors** | [System Overview](architecture/system-overview.md) · [Development Setup](development/development-setup.md) | Modular skills, Python CLI tools, FastAPI UI, `pytest` & CI gates |

## Implementation Status Legend

Every page in this documentation explicitly labels component maturity based on verified repository code:

- <span class="status-badge status-implemented">IMPLEMENTED</span> Verified working in the repository codebase and tests.
- <span class="status-badge status-partial">PARTIALLY IMPLEMENTED</span> Core works; parts rely on optional presets or local data.
- <span class="status-badge status-external">EXTERNAL INTEGRATION</span> Requires external APIs, OAuth, or local LLM servers.
- <span class="status-badge status-manual">MANUAL WORKFLOW</span> Requires human review, approval, or manual platform upload.
- <span class="status-badge status-planned">PLANNED</span> Roadmap item not yet built in code.
