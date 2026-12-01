"""
doc-craft — Multi-Format Document & Deck Generation Engine (v0.2.0)
Specialized for A4 Print PDF, HTML, Word (.docx), and Presentation Decks (.pptx).
"""

from .theme.palette import IslamicTheme, ExecutiveTheme, ObsidianTheme, AcademicTheme, ThemeColor
from .theme.typography import TypographyPreset, TypographyPair
from .print.a4_layout import A4PrintLayout
from .html.builder import HTMLReportBuilder
from .pdf.exporter import PDFExporter
from .word.builder import WordReportBuilder
from .slides.builder import DeckBuilder
from .document import UniversalDocument

__version__ = "0.2.0"

__all__ = [
    "UniversalDocument",
    "IslamicTheme",
    "ExecutiveTheme",
    "ObsidianTheme",
    "AcademicTheme",
    "ThemeColor",
    "TypographyPreset",
    "TypographyPair",
    "A4PrintLayout",
    "HTMLReportBuilder",
    "PDFExporter",
    "WordReportBuilder",
    "DeckBuilder",
]
