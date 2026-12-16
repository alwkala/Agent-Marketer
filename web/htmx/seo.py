"""Visual SEO Preflight Scorecard routes."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Query
from fastapi.responses import HTMLResponse

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.runtime import MarketingRuntime
from web.htmx.common import ICON_ALERT, ICON_CHART, ICON_DOC, ICON_WALLET, bdi, esc, kpi_card


def _check_pill(label: str, ok: bool, detail: Any) -> str:
    cls = "qhr-ok" if ok else "qhr-warn"
    st = "ناجح" if ok else "تحذير"
    return (
        "<div class='qhr-card'>"
        f"<div class='qhr-toolbar'><strong>{esc(label)}</strong><span class='qhr-badge {cls}'>{st}</span></div>"
        f"<div class='qhr-card-lbl' style='word-break:break-word;'>{bdi(detail or 'غير موجود')}</div>"
        "</div>"
    )


def register_seo_routes(router: APIRouter, workspace: Path) -> None:
    @router.get("/partials/seo", response_class=HTMLResponse)
    def partial_seo(url: str = Query(default="")) -> HTMLResponse:
        body_html = "<div class='qhr-card' style='color:var(--qhr-muted);'>أدخل رابط صفحة الهبوط واضغط <strong>فحص</strong> لعرض بطاقة التقييم الفني الكاملة.</div>"
        if url.strip():
            rt = MarketingRuntime(WorkspaceContext(workspace_dir=workspace, mode="read_only"))
            try:
                res: dict[str, Any] = rt.seo.audit_url(url.strip())
                status_code = res.get("status_code") or res.get("http_status") or 200
                ttfb = res.get("ttfb_ms") or res.get("load_ms") or "—"
                title = res.get("title") or res.get("meta", {}).get("title")
                desc = res.get("description") or res.get("meta", {}).get("description")
                og_img = res.get("og_image") or res.get("opengraph", {}).get("og:image")
                schemas = res.get("json_ld") or res.get("schemas") or []
                canonical = res.get("canonical")

                kpis = (
                    kpi_card("HTTP Status", status_code, ICON_WALLET)
                    + kpi_card("TTFB (ms)", ttfb, ICON_CHART)
                    + kpi_card("Schema JSON-LD", len(schemas) if isinstance(schemas, list) else (1 if schemas else 0), ICON_DOC)
                    + kpi_card("OpenGraph", "OK" if og_img else "Missing", ICON_ALERT)
                )
                checks = (
                    "<div class='qhr-seo-grid'>"
                    + _check_pill("Title", bool(title), title)
                    + _check_pill("Meta Description", bool(desc), desc)
                    + _check_pill("OG Image", bool(og_img), og_img)
                    + _check_pill("Canonical", bool(canonical), canonical)
                    + "</div>"
                )
                raw_json = f"<details style='margin-block-start:12px;'><summary style='cursor:pointer;font-size:12px;'>عرض JSON التفصيلي</summary><pre>{esc(json.dumps(res, ensure_ascii=False, indent=2))}</pre></details>"
                body_html = f"<div class='qhr-kpi-grid'>{kpis}</div>{checks}{raw_json}"
            except Exception as exc:
                body_html = f"<div class='qhr-card'><span class='qhr-badge qhr-warn'>خطأ: {esc(exc)}</span></div>"

        return HTMLResponse(
            "<div class='qhr-hero'><div><h1>فحص السيو التقني</h1><p>TTFB · OpenGraph · Schema.org JSON-LD</p></div></div>"
            "<form hx-get='/ui/partials/seo' hx-target='#workspace' hx-indicator='#global-spin' class='qhr-card qhr-actions' style='margin-block-end:12px;'>"
            f"<input class='qhr-input' type='url' name='url' value='{esc(url)}' placeholder='https://alwkala.com' style='flex:1;' required>"
            "<button class='qhr-btn' type='submit' hx-disabled-elt='this'>فحص</button></form>"
            f"{body_html}"
        )
