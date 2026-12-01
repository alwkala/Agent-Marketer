"""
Color themes for Word and PPTX generators.
"""

from dataclasses import dataclass
from typing import Tuple

@dataclass(frozen=True)
class ThemeColor:
    r: int
    g: int
    b: int

    @property
    def rgb_tuple(self) -> Tuple[int, int, int]:
        return (self.r, self.g, self.b)

    @property
    def hex_code(self) -> str:
        return f"#{self.r:02X}{self.g:02X}{self.b:02X}"

class ExecutiveTheme:
    """Corporate Executive Palette (Navy & Crimson Accent)"""
    PRIMARY = ThemeColor(15, 52, 96)       # #0F3460 - Navy
    SECONDARY = ThemeColor(22, 33, 62)     # #16213E - Dark Navy
    ACCENT = ThemeColor(233, 69, 96)       # #E94560 - Crimson
    BG = ThemeColor(250, 250, 250)         # #FAFAFA - Off-white
    CARD_BG = ThemeColor(241, 245, 249)    # #F1F5F9 - Slate 100
    TEXT_MAIN = ThemeColor(31, 36, 33)     # #1F2421 - Dark Slate
    TEXT_MUTED = ThemeColor(100, 116, 139) # #64748B - Gray Muted
    BORDER = ThemeColor(203, 213, 225)     # #CBD5E1 - Slate 300

class ObsidianTheme:
    """Luxury Dark Deck Palette (Obsidian & Electric Blue)"""
    BG = ThemeColor(9, 13, 22)             # #090D16 - Deep Obsidian
    CARD_BG = ThemeColor(18, 26, 43)       # #121A2B - Slate Card
    PRIMARY = ThemeColor(243, 244, 246)    # #F3F4F6 - White Text
    TEXT_MAIN = ThemeColor(243, 244, 246)
    TEXT_MUTED = ThemeColor(148, 163, 184) # #94A3B8 - Slate
    ACCENT_BLUE = ThemeColor(59, 130, 246) # #3B82F6 - Electric Blue
    ACCENT_EMERALD = ThemeColor(16, 185, 129) # #10B981 - Emerald
    ACCENT_ALERT = ThemeColor(239, 68, 68) # #EF4444 - Crimson Alert

class AcademicTheme:
    """Academic Formal Palette (Burgundy & Forest)"""
    PRIMARY = ThemeColor(128, 0, 32)       # Burgundy
    SECONDARY = ThemeColor(44, 62, 80)     # Navy/Slate
    ACCENT = ThemeColor(217, 119, 6)       # Amber Gold
    BG = ThemeColor(253, 251, 247)         # Cream
    CARD_BG = ThemeColor(248, 246, 240)
    TEXT_MAIN = ThemeColor(33, 33, 33)
    TEXT_MUTED = ThemeColor(108, 117, 125)
    BORDER = ThemeColor(222, 226, 230)

class IslamicTheme:
    """GCC Mosque & Architectural Lighting Palette (Emerald & Islamic Gold)"""
    PRIMARY = ThemeColor(6, 95, 70)        # #065F46 - Deep Emerald
    SECONDARY = ThemeColor(180, 83, 9)     # #B45309 - Warm Islamic Gold
    ACCENT = ThemeColor(16, 185, 129)      # #10B981 - Light Jade
    BG = ThemeColor(248, 250, 252)         # #F8FAFC - Off-white Slate
    CARD_BG = ThemeColor(255, 255, 255)    # #FFFFFF - Pure White
    TEXT_MAIN = ThemeColor(15, 23, 42)     # #0F172A - Slate 900
    TEXT_MUTED = ThemeColor(100, 116, 139) # #64748B - Slate 500
    BORDER = ThemeColor(226, 232, 240)     # #E2E8F0 - Slate 200

