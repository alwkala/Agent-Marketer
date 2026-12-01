"""
HTML Executive Report Builder for A4 Print and Headless PDF generation.
"""

import html
from pathlib import Path
from typing import List, Dict, Any, Optional
from ..theme.palette import IslamicTheme
from .templates import get_a4_css

class HTMLReportBuilder:
    """Builds clean, print-ready A4 HTML documents with zero emojis."""

    def __init__(self, theme=IslamicTheme, is_rtl: bool = True):
        self.theme = theme
        self.is_rtl = is_rtl
        self.running_org = ""
        self.running_ref = ""
        self.cover_html = ""
        self.sections_html: List[str] = []
        self.footer_left = "وثيقة رسمية معتمدة — للاستخدام المهني"
        self.footer_right = "نظام توثيق المستندات doc-craft v0.2.0"

    def set_running_header(self, org_title: str, ref_code: str = ""):
        self.running_org = org_title
        self.running_ref = ref_code

    def set_cover(
        self,
        title: str,
        subtitle: str = "",
        category: str = "",
        metadata: Optional[Dict[str, str]] = None
    ):
        cat_badge = f'<div class="doc-category-badge">{html.escape(category)}</div>' if category else ""
        sub_p = f'<div class="doc-subtitle">{html.escape(subtitle)}</div>' if subtitle else ""
        
        meta_html = ""
        if metadata:
            meta_items = []
            for k, v in metadata.items():
                meta_items.append(
                    f'<div class="meta-item"><div class="meta-label">{html.escape(k)}</div><div class="meta-value">{html.escape(v)}</div></div>'
                )
            meta_html = f'<div class="doc-meta-grid">{"".join(meta_items)}</div>'

        self.cover_html = f"""
        <div class="cover-hero no-break">
            {cat_badge}
            <h1 class="doc-title">{html.escape(title)}</h1>
            {sub_p}
            {meta_html}
        </div>
        """

    def add_heading(self, text: str, level: int = 1):
        clean_text = html.escape(text)
        if level == 1:
            self.sections_html.append(f'<div class="section-title"><span>{clean_text}</span></div>')
        elif level == 2:
            self.sections_html.append(f'<h3 class="sub-section-title">{clean_text}</h3>')
        else:
            self.sections_html.append(f'<h4 style="margin: 8pt 0 4pt 0; font-size: 9.5pt;">{clean_text}</h4>')

    def add_paragraph(self, text: str):
        self.sections_html.append(f'<p>{html.escape(text)}</p>')

    def add_kpi_row(self, kpis: List[Dict[str, str]]):
        cards = []
        for i, kpi in enumerate(kpis):
            gold_cls = " gold-accent" if i % 2 == 1 else ""
            label = html.escape(kpi.get("label", kpi.get("metric", "")))
            val = html.escape(kpi.get("value", ""))
            sub = html.escape(kpi.get("sub", kpi.get("subtext", "")))
            sub_html = f'<div class="kpi-subtext">{sub}</div>' if sub else ""
            
            cards.append(f"""
            <div class="kpi-card{gold_cls}">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{val}</div>
                {sub_html}
            </div>
            """)
        
        self.sections_html.append(f'<div class="kpi-row no-break">{"".join(cards)}</div>')

    def add_table(self, headers: List[str], rows: List[List[str]]):
        th_cells = "".join([f'<th>{html.escape(h)}</th>' for h in headers])
        tr_rows = []
        for row in rows:
            td_cells = "".join([f'<td>{html.escape(str(cell))}</td>' for cell in row])
            tr_rows.append(f'<tr>{td_cells}</tr>')

        table_html = f"""
        <table class="executive-table no-break">
            <thead>
                <tr>{th_cells}</tr>
            </thead>
            <tbody>
                {"".join(tr_rows)}
            </tbody>
        </table>
        """
        self.sections_html.append(table_html)

    def add_callout(self, title: str, text: str, is_gold: bool = False):
        gold_cls = " gold-callout" if is_gold else ""
        self.sections_html.append(f"""
        <div class="callout-box{gold_cls} no-break">
            <div class="callout-title">{html.escape(title)}</div>
            <p>{html.escape(text)}</p>
        </div>
        """)

    def add_two_column_cards(self, col1: Dict[str, Any], col2: Dict[str, Any]):
        def build_card(col):
            t = html.escape(col.get("title", ""))
            bullets = col.get("bullets", [])
            li_items = "".join([f'<li>{html.escape(b)}</li>' for b in bullets])
            return f"""
            <div class="column-card">
                <div class="card-heading">{t}</div>
                <ul>{li_items}</ul>
            </div>
            """

        self.sections_html.append(f"""
        <div class="two-column-grid no-break">
            {build_card(col1)}
            {build_card(col2)}
        </div>
        """)

    def add_page_break(self):
        self.sections_html.append('<div class="page-break"></div>')

    def render(self) -> str:
        css = get_a4_css(self.theme, self.is_rtl)
        header_bar = ""
        if self.running_org or self.running_ref:
            header_bar = f"""
            <div class="doc-running-header">
                <span class="org-title">{html.escape(self.running_org)}</span>
                <span class="ref-code">{html.escape(self.running_ref)}</span>
            </div>
            """

        footer_bar = f"""
        <div class="doc-running-footer">
            <span>{html.escape(self.footer_left)}</span>
            <span>{html.escape(self.footer_right)}</span>
        </div>
        """

        body_content = "".join(self.sections_html)

        return f"""<!DOCTYPE html>
<html lang="{'ar' if self.is_rtl else 'en'}" dir="{'rtl' if self.is_rtl else 'ltr'}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(self.running_org or 'Executive Report')}</title>
    <style>
{css}
    </style>
</head>
<body>
    {header_bar}
    {self.cover_html}
    {body_content}
    {footer_bar}
</body>
</html>
"""

    def save(self, filepath: str):
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        content = self.render()
        path.write_text(content, encoding="utf-8")
        return path

