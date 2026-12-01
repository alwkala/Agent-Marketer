"""
UniversalDocument: Unified High-Level Python API for Multi-Format Executive Synthesis.
Supports simultaneous export to A4 Print PDF, A4 HTML, A4 DOCX, and 16:9 PPTX.
"""

from pathlib import Path
from typing import List, Dict, Any, Optional, Union

from .theme.palette import IslamicTheme, ExecutiveTheme, ObsidianTheme
from .theme.typography import TypographyPreset
from .html.builder import HTMLReportBuilder
from .pdf.exporter import PDFExporter
from .word.builder import WordReportBuilder
from .slides.builder import DeckBuilder
from .parser.md_parser import parse_markdown_document

class UniversalDocument:
    """Unified Document Builder supporting A4 Print PDF, HTML, Word, and Presentation Decks."""

    def __init__(
        self,
        title: str,
        subtitle: str = "",
        category: str = "",
        organization: str = "",
        doc_reference: str = "",
        metadata: Optional[Dict[str, str]] = None,
        theme=IslamicTheme,
        is_rtl: bool = True
    ):
        self.title = title
        self.subtitle = subtitle
        self.category = category
        self.organization = organization
        self.doc_reference = doc_reference
        self.metadata = metadata or {}
        self.theme = theme
        self.is_rtl = is_rtl

        # Internal sequence of structured blocks
        self.elements: List[Dict[str, Any]] = []

    def add_section(self, title: str, level: int = 1):
        self.elements.append({"type": "heading", "level": level, "text": title})
        return self

    def add_paragraph(self, text: str):
        self.elements.append({"type": "paragraph", "text": text})
        return self

    def add_kpi_row(self, kpis: List[Dict[str, str]]):
        self.elements.append({"type": "kpi_row", "kpis": kpis})
        return self

    def add_table(self, headers: List[str], rows: List[List[Any]]):
        self.elements.append({"type": "table", "headers": headers, "rows": rows})
        return self

    def add_callout(self, title: str, text: str, is_gold: bool = False):
        self.elements.append({"type": "callout", "title": title, "text": text, "is_gold": is_gold})
        return self

    def add_two_column_cards(self, col1: Dict[str, Any], col2: Dict[str, Any]):
        self.elements.append({"type": "two_columns", "col1": col1, "col2": col2})
        return self

    def add_page_break(self):
        self.elements.append({"type": "page_break"})
        return self

    # --- Builders & Exporters ---

    def to_html_builder(self) -> HTMLReportBuilder:
        builder = HTMLReportBuilder(theme=self.theme, is_rtl=self.is_rtl)
        builder.set_running_header(self.organization, self.doc_reference)
        builder.set_cover(
            title=self.title,
            subtitle=self.subtitle,
            category=self.category,
            metadata=self.metadata
        )

        for el in self.elements:
            t = el["type"]
            if t == "heading":
                builder.add_heading(el["text"], level=el["level"])
            elif t == "paragraph":
                builder.add_paragraph(el["text"])
            elif t == "kpi_row":
                builder.add_kpi_row(el["kpis"])
            elif t == "table":
                builder.add_table(el["headers"], el["rows"])
            elif t == "callout":
                builder.add_callout(el["title"], el["text"], is_gold=el.get("is_gold", False))
            elif t == "two_columns":
                builder.add_two_column_cards(el["col1"], el["col2"])
            elif t == "page_break":
                builder.add_page_break()

        return builder

    def export_html(self, filepath: Union[str, Path]) -> Path:
        """Exports to standalone print-ready A4 HTML."""
        builder = self.to_html_builder()
        return builder.save(str(filepath))

    def export_pdf(self, filepath: Union[str, Path]) -> Path:
        """Exports to high-precision A4 PDF via headless Chromium."""
        html_builder = self.to_html_builder()
        rendered_html = html_builder.render()
        return PDFExporter.export_html_to_pdf(rendered_html, filepath)

    def export_docx(self, filepath: Union[str, Path]) -> Path:
        """Exports to A4 formatted Microsoft Word document."""
        out_path = Path(filepath).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)

        wb = WordReportBuilder(
            theme=self.theme,
            typography=TypographyPreset.ISLAMIC_ARCHITECTURAL if self.is_rtl else TypographyPreset.CORPORATE,
            is_rtl=self.is_rtl
        )

        wb.add_cover_page(self.title, self.subtitle, self.metadata)

        for el in self.elements:
            t = el["type"]
            if t == "heading":
                wb.add_heading(el["text"], level=el["level"])
            elif t == "paragraph":
                wb.add_paragraph(el["text"])
            elif t == "callout":
                wb.add_callout(f"{el['title']}: {el['text']}")
            elif t == "table":
                wb.add_zebra_table(el["headers"], el["rows"])
            elif t == "page_break":
                wb.doc.add_page_break()

        wb.save(str(out_path))
        return out_path

    def export_pptx(self, filepath: Union[str, Path]) -> Path:
        """Exports core insights and tables to a 16:9 Presentation Deck."""
        out_path = Path(filepath).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)

        deck = DeckBuilder(theme=self.theme)

        # Title Slide / Intro
        s1 = deck.add_slide(title=self.title, category=self.category, subtitle=self.subtitle)

        # Group KPIs or key sections into slides
        kpi_blocks = [el for el in self.elements if el["type"] == "kpi_row"]
        for block in kpi_blocks:
            s_kpi = deck.add_slide(title=self.title, category="مؤشرات الأداء الرئيسية", subtitle=self.subtitle)
            deck.add_kpi_cards(s_kpi, block["kpis"])

        # Tables or comparisons
        col_blocks = [el for el in self.elements if el["type"] == "two_columns"]
        for block in col_blocks:
            s_col = deck.add_slide(title=self.title, category="المقارنة والمواصفات", subtitle="")
            deck.add_two_column_cards(s_col, block["col1"], block["col2"])

        deck.save(str(out_path))
        return out_path

    def export_all(self, base_filepath_no_ext: Union[str, Path]) -> Dict[str, Path]:
        """Exports to all 4 formats (.pdf, .html, .docx, .pptx) simultaneously."""
        base = Path(base_filepath_no_ext).resolve()
        return {
            "pdf": self.export_pdf(base.with_suffix(".pdf")),
            "html": self.export_html(base.with_suffix(".html")),
            "docx": self.export_docx(base.with_suffix(".docx")),
            "pptx": self.export_pptx(base.with_suffix(".pptx"))
        }

    @classmethod
    def from_markdown(
        cls,
        filepath_or_text: Union[str, Path],
        theme=IslamicTheme,
        is_rtl: bool = True
    ) -> "UniversalDocument":
        """Factory constructor that builds a UniversalDocument from a Markdown file or string."""
        path = Path(filepath_or_text)
        if path.exists() and path.is_file():
            raw_text = path.read_text(encoding="utf-8")
        else:
            raw_text = str(filepath_or_text)

        parsed = parse_markdown_document(raw_text)
        meta = parsed["metadata"]
        
        doc = cls(
            title=parsed["title"] or meta.get("title", "وثيقة رسمية"),
            subtitle=meta.get("subtitle", ""),
            category=meta.get("category", ""),
            organization=meta.get("organization", meta.get("org", "")),
            doc_reference=meta.get("reference", meta.get("ref", "")),
            metadata=meta,
            theme=theme,
            is_rtl=is_rtl
        )

        for b in parsed["blocks"]:
            t = b["type"]
            if t == "heading":
                doc.add_section(b["text"], level=b["level"])
            elif t == "paragraph":
                doc.add_paragraph(b["text"])
            elif t == "table":
                doc.add_table(b["headers"], b["rows"])
            elif t == "callout":
                doc.add_callout(b["title"], b["text"])
            elif t == "page_break":
                doc.add_page_break()

        return doc

