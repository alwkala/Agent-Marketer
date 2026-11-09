# Roadmap — doc-craft

## Phase 1: Foundation (v0.1.0) — [COMPLETED]
- [x] Decouple Word (`python-docx`) and Presentation (`python-pptx`) engines.
- [x] Centralize color palettes and typography pairings.
- [x] Provide turnkey builder APIs for executive documents.
- [x] Create standalone demo scripts.

## Phase 2: Schema-Driven Engine (v0.2.0) — [PLANNED]
- [ ] YAML/JSON schema parser (`doccraft render --config report.yaml`).
- [ ] Jinja2-style variable interpolation for automated bulk document synthesis.
- [ ] Charts and vector sparkline generator inside presentation slides.

## Phase 3: Export & Integrations (v0.3.0) — [PLANNED]
- [ ] Headless PDF export bridge (LibreOffice / docx2pdf).
- [ ] PyPI package distribution as `doc-craft`.
