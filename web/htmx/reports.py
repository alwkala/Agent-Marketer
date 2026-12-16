"""Reports Gallery with safe path-contained preview, download, and QAHERA render."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Form, Header, HTTPException, Query
from fastapi.responses import FileResponse, HTMLResponse

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.runtime import MarketingRuntime
from web.htmx.common import bdi, esc, pager_html, paginate, require_csrf


def _safe_report_file(workspace: Path, rel_path: str) -> Path:
    reports_root = (workspace / "reports").resolve()
    target = (reports_root / rel_path).resolve()
    if not target.is_relative_to(reports_root) or not target.is_file():
        raise HTTPException(status_code=403, detail="Invalid report path")
    return target


def render_reports_gallery(workspace: Path, page: int = 1, per_page: int = 9) -> str:
    reports_dir = workspace / "reports"
    files = sorted(reports_dir.rglob("*.html"), key=lambda p: p.stat().st_mtime, reverse=True) if reports_dir.exists() else []
    slice_files, safe_page, total_pages = paginate(files, page, per_page)

    cards = []
    for f in slice_files:
        rel = f.relative_to(reports_dir).as_posix()
        size_kb = round(f.stat().st_size / 1024, 1)
        mtime = datetime.fromtimestamp(f.stat().st_mtime, tz=timezone.utc).strftime("%Y-%m-%d")
        cards.append(
            "<div class='qhr-card'>"
            f"<div class='qhr-card-lbl'>{bdi(mtime)} · {bdi(size_kb)} KB</div>"
            f"<div style='font-weight:700;font-size:13px;margin-block:6px 10px;word-break:break-word;'>{bdi(rel)}</div>"
            "<div class='qhr-actions'>"
            f"<button class='qhr-btn' hx-get='/ui/partials/report-preview?path={esc(rel)}' hx-target='#report-viewer' hx-indicator='#global-spin'>معاينة</button>"
            f"<a class='qhr-btn qhr-btn-secondary' href='/ui/reports/download?path={esc(rel)}'>تحميل</a>"
            "</div></div>"
        )

    gallery_html = f"<div class='qhr-gallery-grid'>{''.join(cards)}</div>" if cards else "<div class='qhr-card'>لا توجد تقارير محفوظة</div>"
    return (
        "<div class='qhr-hero'><div><h1>معرض التقارير</h1><p>معاينة وتحميل وتوليد تقارير QAHERA التنفيذية</p></div></div>"
        "<form hx-post='/ui/actions/render-report' hx-target='#workspace' hx-indicator='#global-spin' class='qhr-card qhr-actions' style='margin-block-end:12px;'>"
        "<input class='qhr-input' type='text' name='title' placeholder='عنوان التقرير...' required style='flex:1;'>"
        "<select class='qhr-select' name='lang'><option value='ar'>ar</option><option value='en'>en</option></select>"
        "<button class='qhr-btn' type='submit' hx-disabled-elt='this'>توليد تقرير</button>"
        "</form>"
        f"{gallery_html}"
        f"<div style='margin-block-start:12px;'>{pager_html('/ui/partials/reports', safe_page, total_pages)}</div>"
        "<div id='report-viewer' style='margin-block-start:14px;'></div>"
    )


def register_report_routes(router: APIRouter, workspace: Path) -> None:
    @router.get("/partials/reports", response_class=HTMLResponse)
    def partial_reports(page: int = Query(default=1, ge=1)) -> HTMLResponse:
        return HTMLResponse(render_reports_gallery(workspace, page=page))

    @router.get("/partials/report-preview", response_class=HTMLResponse)
    def partial_report_preview(path: str) -> HTMLResponse:
        _safe_report_file(workspace, path)
        return HTMLResponse(
            "<div class='qhr-card'>"
            f"<div class='qhr-toolbar'><strong>معاينة: {bdi(path)}</strong>"
            "<button class='qhr-btn qhr-btn-secondary' onclick=\"document.getElementById('report-viewer').innerHTML=''\">إغلاق</button></div>"
            f"<iframe src='/ui/reports/view?path={esc(path)}' style='inline-size:100%;block-size:540px;border:1px solid var(--qhr-border);border-radius:10px;background:#fff;'></iframe>"
            "</div>"
        )

    @router.get("/reports/view", response_class=HTMLResponse)
    def view_report(path: str) -> HTMLResponse:
        target = _safe_report_file(workspace, path)
        return HTMLResponse(target.read_text(encoding="utf-8", errors="ignore"))

    @router.get("/reports/download")
    def download_report(path: str) -> FileResponse:
        target = _safe_report_file(workspace, path)
        return FileResponse(target, filename=target.name, media_type="text/html")

    @router.post("/actions/render-report", response_class=HTMLResponse)
    def action_render_report(title: str = Form(...), lang: str = Form("ar"), x_csrf_token: str | None = Header(default=None)) -> HTMLResponse:
        require_csrf(x_csrf_token)
        rt = MarketingRuntime(WorkspaceContext(workspace_dir=workspace, mode="read_only"))
        rt.reports.render_qahera_html(title=title.strip(), lang=lang)
        return HTMLResponse(render_reports_gallery(workspace, page=1))
