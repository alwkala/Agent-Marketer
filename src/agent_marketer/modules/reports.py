"""QAHERA-PRINT-001 executive report rendering using packaged assets."""
from __future__ import annotations

import html
from datetime import datetime, timezone
from importlib import resources
from pathlib import Path
from typing import Any

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.core.safety import SafetyManager


def load_qahera_template() -> str:
    """Loads the packaged QAHERA-PRINT-001 HTML template via importlib.resources."""
    return resources.files("agent_marketer.assets").joinpath("qahera_report_template.html").read_text(encoding="utf-8")


class ReportService:
    """Renders print-ready bilingual QAHERA-PRINT-001 HTML deliverables."""

    def __init__(self, context: WorkspaceContext, safety: SafetyManager) -> None:
        self.context = context
        self.safety = safety

    def render_qahera_html(
        self,
        *,
        title: str,
        subtitle: str = "",
        lang: str = "en",
        summary: str = "",
        kpis: list[dict[str, str]] | None = None,
        sections: list[dict[str, str]] | None = None,
        output_filename: str | None = None,
    ) -> dict[str, Any]:
        direction = "rtl" if lang == "ar" else "ltr"
        kpi_cards = "\n".join(
            f'<div style="border:1px solid #cbd5e1;border-radius:10px;padding:12px;background:#fff;">'
            f'<div style="font-size:11px;color:#475569;">{html.escape(k.get("label", ""))}</div>'
            f'<div style="font-size:20px;font-weight:800;color:#081B33;">'
            f'<bdi>{html.escape(k.get("value", ""))}</bdi></div></div>'
            for k in (kpis or [])
        )
        section_blocks = "\n".join(
            f'<section style="margin-top:16px;"><h3>{html.escape(s.get("heading", ""))}</h3>'
            f'<p>{html.escape(s.get("body", ""))}</p></section>'
            for s in (sections or [])
        )
        template = load_qahera_template()
        rendered = (
            template.replace("{{LANG}}", html.escape(lang))
            .replace("{{DIR}}", direction)
            .replace("{{TITLE}}", html.escape(title))
            .replace("{{SUBTITLE}}", html.escape(subtitle))
            .replace("{{SUMMARY}}", html.escape(summary))
            .replace("{{KPIS}}", kpi_cards)
            .replace("{{SECTIONS}}", section_blocks)
        )
        # Fallback injection if template placeholders differ across revisions.
        if title not in rendered:
            rendered = (
                f'<!DOCTYPE html><html lang="{html.escape(lang)}" dir="{direction}">'
                f'<head><meta charset="utf-8"><title>{html.escape(title)}</title></head>'
                f'<body class="qhr-print-sheet" style="width:210mm;margin:auto;font-family:Cairo,Inter,sans-serif;">'
                f'<h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p>'
                f'<p>{html.escape(summary)}</p>'
                f'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px;">{kpi_cards}</div>'
                f'{section_blocks}</body></html>'
            )

        out_path: str | None = None
        if output_filename:
            self.context.reports_dir.mkdir(parents=True, exist_ok=True)
            safe_file = self.safety.validate_workspace_path(self.context.reports_dir / Path(output_filename).name)
            safe_file.write_text(rendered, encoding="utf-8")
            out_path = str(safe_file)
        self.context.emit("reports.rendered", {"title": title, "output_path": out_path, "ts": datetime.now(timezone.utc).isoformat()})
        return {"html": rendered, "output_path": out_path, "lang": lang, "dir": direction}
