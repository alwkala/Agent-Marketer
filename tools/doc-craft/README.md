# 🎨 doc-craft — Document & Deck Generation Engine

Enterprise-grade, automated document (`.docx`) and presentation (`.pptx`) generation engine built on top of `python-docx` and `python-pptx`.

---

## 🌟 Highlights
- **16:9 Widescreen Presentations**: Professional layouts, dark obsidian cards, KPI highlights, multi-column blocks, and speaker notes.
- **Executive Word Reports**: Beautiful cover pages, zebra-striped styled tables, callout blocks, custom typography, and academic reference lists.
- **Theme-Driven**: Consistent design tokens (`ExecutiveTheme`, `ObsidianTheme`, `AcademicTheme`).
- **Zero Heavy Dependencies**: Pure Python, fast, and completely deterministic.

---

## 🚀 Quickstart

### 1. Installation
```bash
pip install -r requirements.txt
```

### 2. Generate an Executive Presentation
```bash
python examples/demo_presentation.py
```
Outputs `output/Executive_Deck_Demo.pptx`.

### 3. Generate a Formatted Word Report
```bash
python examples/demo_report.py
```
Outputs `output/Executive_Report_Demo.docx`.

---

## 🏛️ Architecture

```
doc-craft/
├── src/
│   └── doc_craft/
│       ├── theme/           # Color palettes & typography pairings
│       ├── word/            # Word report builder & table/callout elements
│       └── slides/          # PowerPoint widescreen builder & card components
├── examples/                # Turnkey demo scripts
└── output/                  # Generated artifacts
```
