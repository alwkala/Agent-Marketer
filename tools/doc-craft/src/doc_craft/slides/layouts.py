"""
16:9 Widescreen slide geometry constants and bounding boxes.
"""

from pptx.util import Inches

class WidescreenLayout:
    WIDTH = Inches(13.333)
    HEIGHT = Inches(7.5)

    HEADER_LEFT = Inches(0.8)
    HEADER_TOP = Inches(0.5)
    HEADER_WIDTH = Inches(11.733)
    HEADER_HEIGHT = Inches(1.1)

    BODY_LEFT = Inches(0.8)
    BODY_TOP = Inches(1.8)
    BODY_WIDTH = Inches(11.733)
    BODY_HEIGHT = Inches(5.0)

    FOOTER_TOP = Inches(6.9)
    FOOTER_HEIGHT = Inches(0.4)
