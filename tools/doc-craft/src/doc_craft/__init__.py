"""
doc-craft: Enterprise Document & Presentation Generation Engine
"""

__version__ = "0.1.0"

from .theme.palette import ExecutiveTheme, ObsidianTheme, AcademicTheme
from .word.builder import WordReportBuilder
from .slides.builder import DeckBuilder

__all__ = [
    "ExecutiveTheme",
    "ObsidianTheme",
    "AcademicTheme",
    "WordReportBuilder",
    "DeckBuilder",
]
