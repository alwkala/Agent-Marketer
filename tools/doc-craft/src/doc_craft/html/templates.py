"""
Print-ready A4 HTML/CSS templates for executive reports.
Enforces exact A4 geometry, zero emojis, high-contrast typography, and strict page-break control.
"""

from ..theme.palette import IslamicTheme, ThemeColor
from ..print.a4_layout import A4PrintLayout

def get_a4_css(theme=IslamicTheme, is_rtl: bool = True) -> str:
    """Returns CSS styles optimized for A4 print and PDF rendering."""
    dir_str = "rtl" if is_rtl else "ltr"
    align_start = "right" if is_rtl else "left"
    align_end = "left" if is_rtl else "right"
    
    primary_hex = theme.PRIMARY.hex_code
    secondary_hex = theme.SECONDARY.hex_code
    bg_hex = theme.BG.hex_code
    card_bg_hex = theme.CARD_BG.hex_code
    text_main_hex = theme.TEXT_MAIN.hex_code
    text_muted_hex = theme.TEXT_MUTED.hex_code
    border_hex = theme.BORDER.hex_code

    return f"""
    @page {{
        size: 210mm 297mm;
        margin: 20mm 15mm 20mm 15mm;
        @bottom-center {{
            content: counter(page);
            font-family: 'Segoe UI', Arial, sans-serif;
            font-size: 8pt;
            color: {text_muted_hex};
        }}
    }}

    *, *::before, *::after {{
        box-sizing: border-box;
        margin: 0;
        padding: 0;
    }}

    body {{
        direction: {dir_str};
        text-align: {align_start};
        font-family: 'Segoe UI', 'Cairo', Arial, Tahoma, sans-serif;
        font-size: 10pt;
        line-height: 1.45;
        color: {text_main_hex};
        background-color: #FFFFFF;
        -webkit-print-color-adjust: exact;
        print-color-adjust: exact;
    }}

    /* Print Break Utilities */
    .page-break {{
        page-break-before: always;
        break-before: page;
    }}

    .no-break {{
        page-break-inside: avoid;
        break-inside: avoid;
    }}

    h1, h2, h3, h4 {{
        page-break-after: avoid;
        break-after: avoid;
        color: {primary_hex};
        font-weight: 700;
    }}

    p {{
        orphans: 3;
        widows: 3;
        margin-bottom: 8pt;
        color: {text_main_hex};
    }}

    /* Document Header & Metadata */
    .doc-running-header {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1.5pt solid {primary_hex};
        padding-bottom: 6pt;
        margin-bottom: 16pt;
        font-size: 8.5pt;
        color: {text_muted_hex};
    }}

    .doc-running-header .org-title {{
        font-weight: 700;
        color: {primary_hex};
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}

    .doc-running-header .ref-code {{
        font-family: 'Consolas', monospace;
        font-size: 8pt;
        color: {secondary_hex};
    }}

    /* Cover / Header Hero */
    .cover-hero {{
        padding: 24pt 0 16pt 0;
        border-bottom: 0.75pt solid {border_hex};
        margin-bottom: 20pt;
    }}

    .doc-category-badge {{
        display: inline-block;
        font-size: 8.5pt;
        font-weight: 700;
        color: {secondary_hex};
        text-transform: uppercase;
        margin-bottom: 6pt;
        letter-spacing: 0.5px;
    }}

    .doc-title {{
        font-size: 19pt;
        line-height: 1.25;
        margin-bottom: 6pt;
        color: {primary_hex};
    }}

    .doc-subtitle {{
        font-size: 11pt;
        color: {text_muted_hex};
        font-weight: 400;
        margin-bottom: 12pt;
    }}

    .doc-meta-grid {{
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 8pt;
        background-color: {bg_hex};
        border: 0.5pt solid {border_hex};
        border-radius: 4pt;
        padding: 8pt 12pt;
        margin-top: 10pt;
    }}

    .meta-item {{
        font-size: 8.5pt;
    }}

    .meta-item .meta-label {{
        color: {text_muted_hex};
        margin-bottom: 2pt;
    }}

    .meta-item .meta-value {{
        font-weight: 600;
        color: {text_main_hex};
    }}

    /* Section Headings */
    .section-title {{
        font-size: 12.5pt;
        border-bottom: 0.75pt solid {secondary_hex};
        padding-bottom: 3pt;
        margin-top: 16pt;
        margin-bottom: 10pt;
        display: flex;
        justify-content: space-between;
        align-items: baseline;
    }}

    .sub-section-title {{
        font-size: 10.5pt;
        margin-top: 12pt;
        margin-bottom: 6pt;
        color: {primary_hex};
    }}

    /* KPI Row */
    .kpi-row {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(110pt, 1fr));
        gap: 8pt;
        margin: 12pt 0;
        page-break-inside: avoid;
        break-inside: avoid;
    }}

    .kpi-card {{
        border: 0.75pt solid {border_hex};
        border-top: 2.5pt solid {primary_hex};
        background: {card_bg_hex};
        padding: 8pt 10pt;
        border-radius: 3pt;
    }}

    .kpi-card.gold-accent {{
        border-top-color: {secondary_hex};
    }}

    .kpi-card .kpi-label {{
        font-size: 8pt;
        color: {text_muted_hex};
        font-weight: 600;
        margin-bottom: 3pt;
    }}

    .kpi-card .kpi-value {{
        font-size: 14pt;
        font-weight: 700;
        color: {primary_hex};
        line-height: 1.15;
        margin-bottom: 3pt;
    }}

    .kpi-card .kpi-subtext {{
        font-size: 7.5pt;
        color: {text_muted_hex};
    }}

    /* Data Tables */
    table.executive-table {{
        width: 100%;
        border-collapse: collapse;
        margin: 10pt 0 14pt 0;
        font-size: 8.5pt;
        page-break-inside: avoid;
        break-inside: avoid;
    }}

    table.executive-table th {{
        background-color: {primary_hex};
        color: #FFFFFF;
        font-weight: 600;
        text-align: {align_start};
        padding: 6pt 8pt;
        border: 0.5pt solid {primary_hex};
    }}

    table.executive-table td {{
        padding: 5.5pt 8pt;
        border: 0.5pt solid {border_hex};
        color: {text_main_hex};
        vertical-align: top;
    }}

    table.executive-table tr:nth-child(even) td {{
        background-color: {bg_hex};
    }}

    /* Callout & Note Blocks */
    .callout-box {{
        background-color: {bg_hex};
        border: 0.75pt solid {border_hex};
        border-{align_start}: 3.5pt solid {primary_hex};
        padding: 8pt 12pt;
        margin: 10pt 0;
        border-radius: 2pt;
        page-break-inside: avoid;
        break-inside: avoid;
    }}

    .callout-box.gold-callout {{
        border-{align_start}-color: {secondary_hex};
    }}

    .callout-box .callout-title {{
        font-weight: 700;
        font-size: 9pt;
        color: {primary_hex};
        margin-bottom: 3pt;
    }}

    .callout-box p {{
        font-size: 8.5pt;
        margin-bottom: 0;
    }}

    /* Two-Column Comparison Cards */
    .two-column-grid {{
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 10pt;
        margin: 12pt 0;
        page-break-inside: avoid;
        break-inside: avoid;
    }}

    .column-card {{
        border: 0.75pt solid {border_hex};
        border-radius: 3pt;
        padding: 10pt;
        background: {card_bg_hex};
    }}

    .column-card .card-heading {{
        font-size: 9.5pt;
        font-weight: 700;
        color: {primary_hex};
        border-bottom: 0.5pt solid {border_hex};
        padding-bottom: 4pt;
        margin-bottom: 6pt;
    }}

    .column-card ul {{
        list-style-type: square;
        padding-{align_start}: 14pt;
        font-size: 8.5pt;
        color: {text_main_hex};
    }}

    .column-card li {{
        margin-bottom: 4pt;
    }}

    /* Footer */
    .doc-running-footer {{
        margin-top: 24pt;
        border-top: 0.5pt solid {border_hex};
        padding-top: 6pt;
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 7.5pt;
        color: {text_muted_hex};
    }}
    """

