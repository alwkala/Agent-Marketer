"""
PowerPoint presentation builder with 16:9 widescreen and rich executive cards.
"""

import os
from typing import List, Dict, Any, Optional
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

from ..theme.palette import ObsidianTheme
from ..theme.typography import TypographyPreset
from .layouts import WidescreenLayout
from .components import draw_card

class DeckBuilder:
    """Builder for 16:9 executive presentation decks."""

    def __init__(self, theme=ObsidianTheme, typography=TypographyPreset.BILINGUAL_ARABIC):
        self.prs = Presentation()
        self.prs.slide_width = WidescreenLayout.WIDTH
        self.prs.slide_height = WidescreenLayout.HEIGHT
        self.blank_layout = self.prs.slide_layouts[6]
        self.theme = theme
        self.typography = typography

    def _accent_color(self):
        for attr in ["ACCENT_BLUE", "SECONDARY", "ACCENT", "PRIMARY"]:
            if hasattr(self.theme, attr):
                return getattr(self.theme, attr)
        return self.theme.PRIMARY

    def _accent_highlight(self):
        for attr in ["ACCENT_EMERALD", "PRIMARY", "ACCENT", "SECONDARY"]:
            if hasattr(self.theme, attr):
                return getattr(self.theme, attr)
        return self.theme.PRIMARY

    def add_slide(self, title: str, category: str = "", subtitle: str = ""):
        """Creates a new slide with dark obsidian background and structured header."""
        slide = self.prs.slides.add_slide(self.blank_layout)

        # Apply background
        bg = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, self.prs.slide_width, self.prs.slide_height
        )
        bg.fill.solid()
        bg.fill.fore_color.rgb = RGBColor(*self.theme.BG.rgb_tuple)
        bg.line.fill.background()

        # Header Box
        header_box = slide.shapes.add_textbox(
            WidescreenLayout.HEADER_LEFT,
            WidescreenLayout.HEADER_TOP,
            WidescreenLayout.HEADER_WIDTH,
            WidescreenLayout.HEADER_HEIGHT
        )
        tf = header_box.text_frame
        tf.word_wrap = True
        tf.margin_top = tf.margin_bottom = tf.margin_left = tf.margin_right = 0

        # Category Tag
        if category:
            p_cat = tf.paragraphs[0]
            p_cat.text = category.upper()
            p_cat.font.name = self.typography.title_font
            p_cat.font.size = Pt(10)
            p_cat.font.bold = True
            p_cat.font.color.rgb = RGBColor(*self._accent_color().rgb_tuple)

        # Main Title
        p_title = tf.add_paragraph() if category else tf.paragraphs[0]
        p_title.text = title
        p_title.font.name = self.typography.title_font
        p_title.font.size = Pt(22)
        p_title.font.bold = True
        p_title.font.color.rgb = RGBColor(*self.theme.PRIMARY.rgb_tuple)

        # Optional Subtitle
        if subtitle:
            p_sub = tf.add_paragraph()
            p_sub.text = subtitle
            p_sub.font.name = self.typography.body_font
            p_sub.font.size = Pt(12)
            p_sub.font.color.rgb = RGBColor(*self.theme.TEXT_MUTED.rgb_tuple)

        return slide

    def add_kpi_cards(self, slide, kpis: List[Dict[str, str]]):
        """Draws a row of KPI stat cards (e.g., metric, value, label)."""
        count = len(kpis)
        gap = Inches(0.3)
        total_width = WidescreenLayout.BODY_WIDTH
        card_width = (total_width - (gap * (count - 1))) / count
        card_height = Inches(2.2)
        top = WidescreenLayout.BODY_TOP

        for i, kpi in enumerate(kpis):
            left = WidescreenLayout.BODY_LEFT + i * (card_width + gap)
            draw_card(
                slide,
                left,
                top,
                card_width,
                card_height,
                RGBColor(*self.theme.CARD_BG.rgb_tuple),
            )

            # Text frame inside card
            tb = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.2), card_width - Inches(0.4), card_height - Inches(0.4))
            tf = tb.text_frame
            tf.word_wrap = True

            # Number
            p_val = tf.paragraphs[0]
            p_val.text = kpi.get("value", "")
            p_val.font.name = self.typography.title_font
            p_val.font.size = Pt(28)
            p_val.font.bold = True
            p_val.font.color.rgb = RGBColor(*self._accent_color().rgb_tuple)

            # Label
            p_lbl = tf.add_paragraph()
            p_lbl.text = kpi.get("label", kpi.get("metric", ""))
            p_lbl.font.name = self.typography.body_font
            p_lbl.font.size = Pt(12)
            p_lbl.font.color.rgb = RGBColor(*self.theme.TEXT_MAIN.rgb_tuple)
            p_lbl.space_before = Pt(4)

    def add_two_column_cards(self, slide, col1: Dict[str, Any], col2: Dict[str, Any]):
        """Draws a balanced 2-column comparison layout with cards."""
        width = Inches(5.7)
        gap = Inches(0.33)
        height = Inches(4.7)
        top = WidescreenLayout.BODY_TOP

        for i, col in enumerate([col1, col2]):
            left = WidescreenLayout.BODY_LEFT + i * (width + gap)
            draw_card(
                slide,
                left,
                top,
                width,
                height,
                RGBColor(*self.theme.CARD_BG.rgb_tuple)
            )

            tb = slide.shapes.add_textbox(left + Inches(0.3), top + Inches(0.3), width - Inches(0.6), height - Inches(0.6))
            tf = tb.text_frame
            tf.word_wrap = True

            # Column Title
            p_title = tf.paragraphs[0]
            p_title.text = col.get("title", "")
            p_title.font.name = self.typography.title_font
            p_title.font.size = Pt(16)
            p_title.font.bold = True
            p_title.font.color.rgb = RGBColor(*self._accent_highlight().rgb_tuple)
            p_title.space_after = Pt(12)

            # Bullets
            for b in col.get("bullets", []):
                p = tf.add_paragraph()
                p.text = f"•  {b}"
                p.font.name = self.typography.body_font
                p.font.size = Pt(13)
                p.font.color.rgb = RGBColor(*self.theme.TEXT_MAIN.rgb_tuple)
                p.space_after = Pt(8)

    def add_notes(self, slide, notes_text: str):
        if slide.has_notes_slide:
            notes_tf = slide.notes_slide.notes_text_frame
            notes_tf.text = notes_text

    def add_footer(self, slide, page_num: int, total_pages: int, watermark: str = "DocuMaster doc-craft"):
        tb = slide.shapes.add_textbox(
            WidescreenLayout.BODY_LEFT,
            WidescreenLayout.FOOTER_TOP,
            WidescreenLayout.BODY_WIDTH,
            WidescreenLayout.FOOTER_HEIGHT
        )
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = f"{watermark}  |  Slide {page_num:02d} / {total_pages:02d}"
        p.font.name = self.typography.body_font
        p.font.size = Pt(10)
        p.font.color.rgb = RGBColor(*self.theme.TEXT_MUTED.rgb_tuple)

    def save(self, filepath: str) -> str:
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        self.prs.save(filepath)
        return filepath
