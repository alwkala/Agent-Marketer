"""
Typography pairings for multi-lingual and corporate documents.
"""

from dataclasses import dataclass

@dataclass(frozen=True)
class TypographyPair:
    title_font: str
    body_font: str

class TypographyPreset:
    CORPORATE = TypographyPair(title_font="Arial", body_font="Calibri")
    ACADEMIC = TypographyPair(title_font="Times New Roman", body_font="Times New Roman")
    MODERN = TypographyPair(title_font="Helvetica", body_font="Arial")
    BILINGUAL_ARABIC = TypographyPair(title_font="Alexandria", body_font="Cairo")
