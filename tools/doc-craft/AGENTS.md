# AGENTS.md — doc-craft Governance & Operating Contract

## 1. Operating Rules
- **Code Editor Role Only**: All work is restricted to code and file authoring and editing.
- **Strictly No Browser Preview**: Never attempt to preview or run browser sessions interactively.
- **Strictly No Screenshots**: Visual verification is solely the responsibility of the human user.
- **Feedback Loop**: Conclude code deliverables cleanly and await user verification.
- **Zero Emojis & AI Slop**: Under no circumstances should emojis or synthetic placeholder buzzwords be injected into document templates, headings, callout boxes, or generated outputs.

## 2. Core Architectural Invariants
1. **Decoupled Multi-Format Modules**: Word generation (`src/doc_craft/word/`), Slides generation (`src/doc_craft/slides/`), HTML generation (`src/doc_craft/html/`), and PDF export (`src/doc_craft/pdf/`) share unified design tokens (`src/doc_craft/theme/`) and are coordinated by `UniversalDocument`.
2. **Deterministic A4 Print Layouts**: All physical measurements must use explicit millimetres, inches (`Inches`), or PostScript points (`Pt`). Standard ISO A4 dimensions (`210mm x 297mm` / `595.28pt x 841.89pt`) and margins (`20mm` top/bottom, `15mm` left/right) are strictly enforced.
3. **Print Break Invariants**: Tables, KPI rows, and callout containers must enforce `page-break-inside: avoid` / `break-inside: avoid` to prevent mid-card page splits. Paragraphs must declare `orphans: 3; widows: 3;`.
4. **Headless Execution**: PDF export is achieved via silent headless Chromium (`PDFExporter`) without external desktop Office dependencies.
5. **SemVer & Roadmap Consistency**: Follow Semantic Versioning strictly. Implementation + Version + Changelog + Roadmap = One Change Set.
