# Changelog — doc-craft

All notable changes to this project will be documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [0.2.0] - 2026-11-09
### Added
- Multi-format document synthesis engine supporting simultaneous generation of PDF, HTML, Word (.docx), and PowerPoint (.pptx).
- Strict ISO A4 print layout geometry (210mm x 297mm / 595.28pt x 841.89pt) with executive running headers, dynamic footers, and page-break invariants (`break-inside: avoid`).
- Headless Chromium PDF exporter (`PDFExporter`) producing high-precision printable PDFs with zero external Office dependencies.
- Print-ready A4 HTML report builder (`HTMLReportBuilder`) with responsive RTL/LTR bidirectional support.
- Unified High-Level Python API (`UniversalDocument`) and Markdown / YAML Frontmatter parser.
- Added `IslamicTheme` (Deep Emerald `#065F46` & Islamic Gold `#B45309`) optimized for GCC mosque and architectural lighting documentation.
- Strict anti-emoji policy and corporate executive typography enforcement.

## [0.1.0] - 2026-10-07
### Added
- Extracted core document and presentation generation engine from `research-writer`.
- Added `WordReportBuilder` supporting cover pages, styled tables, callouts, and academic referencing.
- Added `DeckBuilder` supporting 16:9 widescreen presentations, dark/light cards, KPI blocks, and speaker notes.
- Added centralized theme token system (`ExecutiveTheme`, `ObsidianTheme`, `AcademicTheme`).
- Added runnable demonstration scripts (`examples/demo_report.py`, `examples/demo_presentation.py`).
