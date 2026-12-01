# Agent-Marketer Product & Engineering Roadmap

> **Arabic Translation:** [ROADMAP.ar.md](ROADMAP.ar.md)  
> **Changelog:** [CHANGELOG.md](CHANGELOG.md)  
> **Current Version:** `v0.15.0`

This document tracks the forward-looking product and engineering roadmap for **Agent-Marketer**. Completed release history is maintained in [CHANGELOG.md](CHANGELOG.md).

---

## Status Legend

- **Completed** — Shipped and verified in `main`.
- **In Progress** — Actively under development.
- **Planned** — Scoped for an upcoming release.
- **Postponed / Cancelled** — Explicitly deferred or superseded.

---

## Completed Foundation (`v0.10.0` – `v0.15.0`)

- **Paid Acquisition & MCP Integrations (`v0.10.0` – `v0.12.1`):** Integrated `google-ads-mcp`, `pipeboard-ads`, and `adspirer-analytics` with read-only audit discipline, `PAUSED` campaign defaults, and `QAHERA-PRINT-001` A4 HTML reporting.
- **Open-Source Release (`v0.13.0` – `v0.14.0`):** Published under `AGPL-3.0` + [COMMERCIAL_LICENSE.md](COMMERCIAL_LICENSE.md), scrubbed repository history, added `config/vertical_preset.yaml`, `tests/test_core.py`, and CI security checks.
- **SEO Auditing, Plugin Harness & Bilingual Docs (`v0.15.0`):** Added `tidyfactor-seo` (`tools/seo_landing_audit.py`), `.agents/plugins/marketer/` (`auditor`, `guardian`, `operator`, `tools/safety_gate.py`), budget scenario stress-testing, and the 15-section bilingual MkDocs Material documentation portal.

---

## In Progress (`v0.16.0` — Ecosystem & Governance Hardening)

- [x] **Governance Language Standardization:** Unify root governance & technical files (`GEMINI.md`, `agent.md`, `ROADMAP.md`, `CHANGELOG.md`, `status.md`) in English with `.ar.md` companion translations.
- [x] **IDE & CLI Ergonomics:** Standardize `.vscode/settings.json` (`yaml.customTags`, `python.analysis.extraPaths`), `.vscode/tasks.json`, and PowerShell-safe verification gates.
- [x] **Safety Gate Expansion:** Block destructive PowerShell `Remove-Item` patterns in `tools/safety_gate.py` with unit test coverage in `tests/test_safety_gate.py`.
- [ ] **Structured Audit Logging:** Persist read-only vs. approval-gated MCP execution summaries in local gitignored `data/logs/` for agency review.
- [ ] **CI Docs Strictness:** Enforce `mkdocs build --strict` and governance link checks in `.github/workflows/ci-security.yml`.

---

## Planned (`v0.17.0` — Cross-Channel Intelligence & Vertical Packs)

- [ ] **Search Console & GA4 Correlation:** Automated cross-referencing between `google_search_console`, `google_analytics`, and `google-ads-mcp` search term reports.
- [ ] **Multi-Vertical Preset Packs:** Ready-to-use `config/vertical_preset.yaml` templates for E-commerce, B2B Services, SaaS, and Local Clinics.
- [ ] **Extended Test Coverage:** Add integration test suites for `discover_prospects.py`, `export_crm.py`, and `doc-craft` report builders using synthetic fixtures.

---

## Planned (`v1.0.0` — Production Agency & Educational Ecosystem)

- [ ] **Unified CLI Entrypoint:** Single `agent-marketer` CLI wrapper for research, SEO audits, prospecting runs, and `QAHERA-PRINT-001` report generation.
- [ ] **Containerized Self-Hosted Profile:** Optional Docker Compose setup for agencies running `web/app.py` and local LLM endpoints (`llama-cpp`).
- [ ] **Educational Lab Curriculum:** Hands-on workshop labs aligned with **digital360.work** and **ePlusWeb** for community training.
