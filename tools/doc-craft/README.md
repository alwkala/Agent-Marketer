# doc-craft — Multi-Format Document & Deck Generation Engine (v0.2.0)

Enterprise-grade, automated multi-format document engine supporting **Print-Ready A4 PDF**, **Interactive HTML**, **Word (.docx)**, and **PowerPoint (.pptx)** generation with zero emojis and strict executive typography.

---

## Highlights
- **Strict A4 Print Layout**: Exact physical geometry (210mm x 297mm / 595.28pt x 841.89pt), executive margins, running headers, and `break-inside: avoid` page break protection.
- **Headless PDF Exporter**: Instant, deterministic PDF printing via built-in Chromium (Edge/Chrome) with complete CSS paged media support.
- **Multi-Format Synthesis**: Generate `.pdf`, `.html`, `.docx`, and `.pptx` simultaneously from a single Python specification or Markdown document.
- **Corporate & Islamic Palettes**: Pre-configured with `IslamicTheme` (Emerald & Gold for GCC architectural/mosque projects), `ExecutiveTheme`, and `ObsidianTheme`.
- **Zero Emojis & Clean Typography**: Pure executive and engineering-grade deliverables without filler or AI tropes.

---

## Quickstart

### 1. Multi-Format Python API
```python
from doc_craft import UniversalDocument, IslamicTheme

doc = UniversalDocument(
    title="كراسة المواصفات الفنية لثريات ووحدات إنارة المساجد الكبرى",
    subtitle="الدليل المعتمد لاشتراطات التوريد والتركيب — مشاريع 2026",
    organization="الوكالة — قطاع المشروعات الدينية",
    doc_reference="SPEC-GCC-MSQ-2026",
    theme=IslamicTheme,
    is_rtl=True
)

doc.add_kpi_row([
    {"metric": "الجهات المؤهلة", "value": "162 جهة", "sub": "موثقة 100%"},
    {"metric": "عمر التشغيل", "value": "50,000 ساعة", "sub": "LED عالي الكفاءة"}
])

doc.add_section("1.0 النطاق الهندسي والمعماري للتوريد")
doc.add_paragraph("يحدد هذا القسم المتطلبات الهندسية والتنفيذية لتصنيع وتوريد الثريات المركزية...")

doc.add_table(
    headers=["البند", "المواصفة", "المعيار"],
    rows=[
        ["الهيكل الرئيسي", "نحاس نقي مسبوك 100%", "ASTM B36"],
        ["درجة اللون", "3000 كلفن أبيض دافئ", "CIE 1931"]
    ]
)

# Export to all 4 formats simultaneously
doc.export_all("output/Mosque_Lighting_Spec")
# Outputs:
#   output/Mosque_Lighting_Spec.pdf
#   output/Mosque_Lighting_Spec.html
#   output/Mosque_Lighting_Spec.docx
#   output/Mosque_Lighting_Spec.pptx
```

### 2. Render from Markdown
```python
from doc_craft import UniversalDocument, IslamicTheme

doc = UniversalDocument.from_markdown("examples/sample_report.md", theme=IslamicTheme)
doc.export_all("output/From_Markdown_Report")
```

---

## Architecture

```
doc-craft/
├── src/
│   └── doc_craft/
│       ├── document.py       # UniversalDocument Unified API
│       ├── print/            # A4 Layout specifications & physical constants
│       ├── pdf/              # Headless Chromium PDF exporter
│       ├── html/             # A4 print HTML templates with @page CSS
│       ├── word/             # A4 Word document builder
│       ├── slides/           # 16:9 PowerPoint widescreen builder
│       ├── theme/            # Islamic, Executive, Obsidian palettes & typography
│       └── parser/           # Markdown & YAML frontmatter parser
├── examples/                 # Turnkey test and demo scripts
└── output/                   # Generated artifacts (.pdf, .html, .docx, .pptx)
```
