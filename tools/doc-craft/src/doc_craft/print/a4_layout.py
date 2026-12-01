"""
A4 Print Layout Constants & Engineering Specifications.
Standard A4 (ISO 216): 210mm x 297mm (595.28pt x 841.89pt).
"""

from dataclasses import dataclass

@dataclass(frozen=True)
class A4PrintLayout:
    # Physical dimensions in millimeters
    WIDTH_MM: float = 210.0
    HEIGHT_MM: float = 297.0
    
    # Dimensions in inches (for python-docx)
    WIDTH_INCHES: float = 8.2677
    HEIGHT_INCHES: float = 11.6929
    
    # Dimensions in PostScript points (72 pt per inch, standard PDF points)
    WIDTH_PT: float = 595.28
    HEIGHT_PT: float = 841.89
    
    # Executive margins in millimeters
    MARGIN_TOP_MM: float = 20.0
    MARGIN_BOTTOM_MM: float = 20.0
    MARGIN_LEFT_MM: float = 15.0
    MARGIN_RIGHT_MM: float = 15.0
    
    # Executive margins in inches
    MARGIN_TOP_INCHES: float = 0.7874
    MARGIN_BOTTOM_INCHES: float = 0.7874
    MARGIN_LEFT_INCHES: float = 0.5906
    MARGIN_RIGHT_INCHES: float = 0.5906
    
    # Printable area in points
    PRINTABLE_WIDTH_PT: float = 510.24
    PRINTABLE_HEIGHT_PT: float = 728.50
    
    # Strict CSS @page rule for Chromium headless printing
    CSS_PAGE_RULE: str = """
    @page {
        size: A4 portrait;
        margin: 20mm 15mm 20mm 15mm;
        @top-center {
            content: "";
        }
        @bottom-right {
            content: "";
        }
    }
    """

