"""
Word document builder with executive cover page, zebra tables, and callouts.
"""

import os
from typing import List, Dict, Any, Optional
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

from ..theme.palette import ExecutiveTheme
from ..theme.typography import TypographyPreset
from .elements import set_cell_background, set_cell_margins

class WordReportBuilder:
    """Builder for executive and academic Word (.docx) documents."""

    def __init__(self, theme=ExecutiveTheme, typography=TypographyPreset.ACADEMIC, is_rtl: bool = False):
        self.doc = docx.Document()
        self.theme = theme
        self.typography = typography
        self.is_rtl = is_rtl
        self._configure_page()

    def _configure_page(self):
        """Sets strict ISO A4 dimensions (210mm x 297mm) and executive margins."""
        for section in self.doc.sections:
            section.page_width = Inches(8.2677)
            section.page_height = Inches(11.6929)
            section.top_margin = Inches(0.7874)
            section.bottom_margin = Inches(0.7874)
            section.left_margin = Inches(0.5906)
            section.right_margin = Inches(0.5906)

    def add_paragraph(
        self,
        text: str = "",
        bold: bool = False,
        italic: bool = False,
        size: float = 10.5,
        align: Optional[WD_ALIGN_PARAGRAPH] = None,
        space_after: float = 6.0,
        color_rgb: Optional[RGBColor] = None,
    ):
        p = self.doc.add_paragraph()
        if align is None:
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if self.is_rtl else WD_ALIGN_PARAGRAPH.LEFT
        else:
            p.alignment = align

        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        if text:
            run = p.add_run(text)
            run.font.name = self.typography.body_font
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.italic = italic
            if color_rgb:
                run.font.color.rgb = color_rgb
            else:
                run.font.color.rgb = RGBColor(*self.theme.TEXT_MAIN.rgb_tuple)
        return p

    def add_heading(self, text: str, level: int = 1):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if self.is_rtl else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True

        run = p.add_run(text)
        run.font.name = self.typography.title_font
        run.font.bold = True
        run.font.size = Pt(14 if level == 1 else 12)
        if level == 1:
            run.font.color.rgb = RGBColor(*self.theme.PRIMARY.rgb_tuple)
        else:
            run.font.color.rgb = RGBColor(*self.theme.SECONDARY.rgb_tuple)
        return p

    def add_cover_page(self, title: str, subtitle: str, metadata: Dict[str, str]):
        """Adds a polished executive/academic cover page."""
        self.add_paragraph("", space_after=36) # Spacer
        self.add_paragraph(
            title,
            bold=True,
            size=18,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            space_after=12,
            color_rgb=RGBColor(*self.theme.PRIMARY.rgb_tuple)
        )
        if subtitle:
            self.add_paragraph(
                subtitle,
                bold=False,
                size=13,
                align=WD_ALIGN_PARAGRAPH.CENTER,
                space_after=30,
                color_rgb=RGBColor(*self.theme.TEXT_MUTED.rgb_tuple)
            )

        # Metadata block
        for k, v in metadata.items():
            self.add_paragraph(
                f"{k}: {v}",
                bold=False,
                size=11,
                align=WD_ALIGN_PARAGRAPH.CENTER,
                space_after=4
            )

        self.doc.add_page_break()

    def add_callout(self, text: str, title: Optional[str] = None):
        """Adds a highlighted callout container box without emojis."""
        table = self.doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        cell = table.cell(0, 0)
        cell.width = Inches(7.0)

        set_cell_background(cell, self.theme.CARD_BG.hex_code)
        set_cell_margins(cell, top=140, bottom=140, left=200, right=200)

        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if self.is_rtl else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(2)
        if title:
            r_title = p.add_run(f"{title}\n")
            r_title.bold = True
            r_title.font.name = self.typography.title_font
            r_title.font.size = Pt(10.5)
            r_title.font.color.rgb = RGBColor(*self.theme.PRIMARY.rgb_tuple)

        r_text = p.add_run(text)
        r_text.font.name = self.typography.body_font
        r_text.font.size = Pt(10)
        r_text.font.color.rgb = RGBColor(*self.theme.TEXT_MAIN.rgb_tuple)

        self.add_paragraph("", space_after=6) # Spacer

    def add_styled_table(self, headers: List[str], rows: List[List[Any]], col_widths: Optional[List[float]] = None):
        """Adds a styled data table with colored header and zebra rows."""
        table = self.doc.add_table(rows=len(rows) + 1, cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER

        align_dir = WD_ALIGN_PARAGRAPH.RIGHT if self.is_rtl else WD_ALIGN_PARAGRAPH.LEFT

        # Style header
        hdr_cells = table.rows[0].cells
        for i, h in enumerate(headers):
            cell = hdr_cells[i]
            cell.text = str(h)
            set_cell_background(cell, self.theme.PRIMARY.hex_code)
            set_cell_margins(cell, top=120, bottom=120, left=150, right=150)
            p = cell.paragraphs[0]
            p.alignment = align_dir
            for r in p.runs:
                r.font.name = self.typography.title_font
                r.font.bold = True
                r.font.size = Pt(10)
                r.font.color.rgb = RGBColor(255, 255, 255)

        # Style data rows
        for r_idx, row_data in enumerate(rows):
            row_cells = table.rows[r_idx + 1].cells
            bg_hex = self.theme.BG.hex_code if r_idx % 2 == 1 else "FFFFFF"
            for c_idx, val in enumerate(row_data):
                cell = row_cells[c_idx]
                cell.text = str(val)
                set_cell_background(cell, bg_hex)
                set_cell_margins(cell, top=100, bottom=100, left=150, right=150)
                p = cell.paragraphs[0]
                p.alignment = align_dir
                for r in p.runs:
                    r.font.name = self.typography.body_font
                    r.font.size = Pt(9.5)
                    r.font.color.rgb = RGBColor(*self.theme.TEXT_MAIN.rgb_tuple)

        # Apply column widths if provided
        if col_widths:
            for row in table.rows:
                for c_idx, w in enumerate(col_widths):
                    row.cells[c_idx].width = Inches(w)

        self.add_paragraph("", space_after=8) # Spacer

    add_zebra_table = add_styled_table

    def save(self, filepath: str) -> str:
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        self.doc.save(filepath)
        return filepath
