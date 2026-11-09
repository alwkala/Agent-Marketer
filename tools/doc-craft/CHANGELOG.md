# Changelog — doc-craft

All notable changes to this project will be documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-10-07
### Added
- Extracted core document and presentation generation engine from `research-writer`.
- Added `WordReportBuilder` supporting cover pages, styled tables, callouts, and academic referencing.
- Added `DeckBuilder` supporting 16:9 widescreen presentations, dark/light cards, KPI blocks, and speaker notes.
- Added centralized theme token system (`ExecutiveTheme`, `ObsidianTheme`, `AcademicTheme`).
- Added runnable demonstration scripts (`examples/demo_report.py`, `examples/demo_presentation.py`).
