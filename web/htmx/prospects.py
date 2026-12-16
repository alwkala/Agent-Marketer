"""Business-model-agnostic B2B/B2C Prospects console wired to web.app pipeline."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Form, Header, Query
from fastapi.responses import HTMLResponse

from web.htmx.common import ICON_ALERT, ICON_CHART, ICON_USERS, ICON_WALLET, bdi, esc, kpi_card, pager_html, paginate, require_csrf


def _prospect_row_html(r: dict[str, Any]) -> str:
    ekey = str(r.get("entity_key") or r.get("id") or "")
    st = str(r.get("status") or "review")
    badge = "qhr-ok" if st == "verified" else ("qhr-warn" if st in ("rejected", "blocked") else "qhr-muted")
    return (
        f"<tr id='pros-{esc(ekey)}'>"
        f"<td><strong>{esc(r.get('name') or r.get('company_name'))}</strong></td>"
        f"<td>{esc(r.get('country'))}</td>"
        f"<td>{esc(r.get('category'))}</td>"
        f"<td><span class='qhr-badge {badge}'>{bdi(st)}</span></td>"
        f"<td>{bdi(r.get('website'))}</td>"
        "<td class='qhr-actions'>"
        f"<button class='qhr-btn qhr-btn-ok' hx-post='/ui/actions/prospect-status' hx-vals='{{\"entity_key\":\"{esc(ekey)}\",\"status\":\"verified\"}}' hx-target='#pros-{esc(ekey)}' hx-swap='outerHTML' hx-disabled-elt='this'>تأكيد</button>"
        f"<button class='qhr-btn qhr-btn-warn' hx-post='/ui/actions/prospect-status' hx-vals='{{\"entity_key\":\"{esc(ekey)}\",\"status\":\"rejected\"}}' hx-target='#pros-{esc(ekey)}' hx-swap='outerHTML' hx-disabled-elt='this'>رفض</button>"
        "</td></tr>"
    )


def render_prospects_partial(
    country: str = "",
    status: str = "",
    search: str = "",
    page: int = 1,
    per_page: int = 10,
) -> str:
    from web.app import CATEGORIES, COUNTRIES, dashboard, prospects

    try:
        dash = dashboard()
        stats = dash.get("stats", {})
        runs = dash.get("runs", [])
        data = prospects(
            country=[country] if country else None,
            category=None,
            status=[status] if status else None,
            search=search,
            limit=250,
            offset=0,
        )
        items = data.get("items", [])
        total = int(data.get("total", len(items)))
    except Exception as exc:
        return f"<div class='qhr-card'>تعذر تحميل العملاء: {esc(exc)}</div>"

    slice_rows, safe_page, total_pages = paginate(items, page, per_page)
    country_checks = "".join(
        f"<label style='display:inline-flex;align-items:center;gap:4px;font-size:12px;'><input type='checkbox' name='countries' value='{esc(c['code'])}' {'checked' if c['code'] in ('OM', 'LY', 'EG') else ''}>{esc(c['name_ar'])}</label>"
        for c in COUNTRIES
    )
    cat_checks = "".join(
        f"<label style='display:inline-flex;align-items:center;gap:4px;font-size:12px;'><input type='checkbox' name='categories' value='{esc(c[0])}'>{esc(c[1])}</label>"
        for c in CATEGORIES
    )
    country_opts = "<option value=''>كل الدول</option>" + "".join(
        f"<option value='{esc(c['code'])}' {'selected' if c['code'] == country else ''}>{esc(c['name_ar'])}</option>"
        for c in COUNTRIES
    )
    status_opts = "<option value=''>كل الحالات</option>" + "".join(
        f"<option value='{st}' {'selected' if st == status else ''}>{st}</option>"
        for st in ("candidate", "review", "verified", "rejected", "blocked")
    )

    body_rows = "".join(_prospect_row_html(r) for r in slice_rows) or "<tr><td colspan='6'>لا توجد نتائج</td></tr>"
    runs_rows = "".join(
        f"<tr><td>{bdi(r.get('run_id'))}</td><td>{esc(r.get('countries'))}</td><td>{esc(r.get('status'))}</td><td>{bdi(r.get('created_at'))}</td></tr>"
        for r in runs[:5]
    ) or "<tr><td colspan='4'>لا توجد تشغيلات سابقة</td></tr>"

    kpis = (
        kpi_card("إجمالي السجلات", total, ICON_USERS)
        + kpi_card("مؤكد", stats.get("verified", 0), ICON_CHART)
        + kpi_card("قيد المراجعة", stats.get("review", 0), ICON_ALERT)
        + kpi_card("الدول", len(dash.get("countries", [])), ICON_WALLET)
    )

    return (
        "<div class='qhr-hero'><div><h1>العملاء المحتملون</h1><p>بحث مرن لجميع نماذج الأعمال والأسواق (B2B / E-Commerce / Services / SaaS)</p></div>"
        f"<a class='qhr-btn qhr-btn-secondary' href='/api/export{f'?country={esc(country)}' if country else ''}'>تصدير CSV</a></div>"
        f"<div class='qhr-kpi-grid'>{kpis}</div>"
        "<form hx-post='/ui/actions/prospect-discover' hx-target='#discover-job' hx-indicator='#global-spin' class='qhr-card' style='margin-block-end:12px;display:flex;flex-direction:column;gap:10px;'>"
        "<div class='qhr-actions'><strong>تشغيل مهمة اكتشاف مرنة</strong></div>"
        f"<div class='qhr-actions'>{country_checks}<input class='qhr-input' type='text' name='custom_country' placeholder='دولة أخرى (اختياري)'></div>"
        f"<div class='qhr-actions'>{cat_checks}</div>"
        "<div class='qhr-actions'>"
        "<input class='qhr-input' type='text' name='custom_query' placeholder='نشاط أو كلمات مفتاحية مخصصة (مثلاً: عيادات، زجاج معماري، متاجر عطور...)' style='flex:1;min-inline-size:240px;'>"
        "<label style='display:inline-flex;align-items:center;gap:4px;font-size:12px;'><input type='checkbox' name='sources' value='google_playwright' checked>Google</label>"
        "<label style='display:inline-flex;align-items:center;gap:4px;font-size:12px;'><input type='checkbox' name='sources' value='linkedin'>LinkedIn</label>"
        "<label style='display:inline-flex;align-items:center;gap:4px;font-size:12px;'><input type='checkbox' name='sources' value='local_archive'>أرشيف محلي</label>"
        "<select class='qhr-select' name='batch_size'><option value='100'>100</option><option value='250'>250</option><option value='500'>500</option></select>"
        "<button class='qhr-btn' type='submit' hx-disabled-elt='this'>تشغيل</button>"
        "</div></form><div id='discover-job' style='margin-block-end:10px;'></div>"
        "<form hx-get='/ui/partials/prospects' hx-target='#workspace' hx-indicator='#global-spin' class='qhr-toolbar'>"
        "<div class='qhr-actions'>"
        f"<select class='qhr-select' name='country'>{country_opts}</select>"
        f"<select class='qhr-select' name='status'>{status_opts}</select>"
        f"<input class='qhr-input' type='text' name='search' value='{esc(search)}' placeholder='اسم أو موقع...'>"
        "<button class='qhr-btn qhr-btn-secondary' type='submit'>تصفية</button>"
        "</div></form>"
        "<div class='qhr-table-wrap'><table><thead><tr><th>الشركة</th><th>الدولة</th><th>القطاع</th><th>الحالة</th><th>الموقع</th><th>إجراءات</th></tr></thead>"
        f"<tbody>{body_rows}</tbody></table>{pager_html(f'/ui/partials/prospects?country={esc(country)}&status={esc(status)}&search={esc(search)}', safe_page, total_pages, per_page=per_page)}</div>"
        "<div class='qhr-card' style='margin-block-start:12px;'><strong>آخر التشغيلات</strong>"
        f"<div class='qhr-table-wrap' style='margin-block-start:8px;'><table><thead><tr><th>ID</th><th>الدول</th><th>الحالة</th><th>التاريخ</th></tr></thead><tbody>{runs_rows}</tbody></table></div></div>"
    )


def register_prospect_routes(router: APIRouter) -> None:
    @router.get("/partials/prospects", response_class=HTMLResponse)
    def partial_prospects(
        country: str = Query(default=""),
        status: str = Query(default=""),
        search: str = Query(default=""),
        page: int = Query(default=1, ge=1),
        per_page: int = Query(default=10, ge=5, le=50),
    ) -> HTMLResponse:
        return HTMLResponse(render_prospects_partial(country=country, status=status, search=search, page=page, per_page=per_page))

    @router.post("/actions/prospect-status", response_class=HTMLResponse)
    def action_prospect_status(
        entity_key: str = Form(...),
        status: str = Form(...),
        x_csrf_token: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_csrf_token)
        from web.app import db, update_prospect

        update_prospect(entity_key, {"status": status})
        with db() as conn:
            row = conn.execute("SELECT * FROM prospects WHERE entity_key=?", (entity_key,)).fetchone()
        if row:
            return HTMLResponse(_prospect_row_html(dict(row)))
        badge = "qhr-ok" if status == "verified" else "qhr-warn"
        return HTMLResponse(f"<tr id='pros-{esc(entity_key)}'><td>{bdi(entity_key)}</td><td colspan='2'>تم التحديث</td><td><span class='qhr-badge {badge}'>{bdi(status)}</span></td><td colspan='2'>-</td></tr>")

    @router.post("/actions/prospect-discover", response_class=HTMLResponse)
    def action_prospect_discover(
        countries: list[str] = Form(default=[]),
        categories: list[str] = Form(default=[]),
        sources: list[str] = Form(default=[]),
        custom_country: str = Form(""),
        custom_query: str = Form(""),
        batch_size: int = Form(100),
        x_csrf_token: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_csrf_token)
        from web.app import JobRequest, discover

        req = JobRequest(
            countries=countries or (["EG"] if custom_country.strip() else ["OM", "LY"]),
            categories=categories,
            sources=sources or ["local_archive"],
            batch_size=max(100, min(batch_size, 500)),
            custom_query=custom_query,
            custom_country=custom_country,
        )
        res = discover(req)
        jid = esc(res["job_id"])
        return HTMLResponse(
            f"<div class='qhr-card' hx-get='/ui/partials/job/{jid}' hx-trigger='load, every 2s' hx-swap='outerHTML'>"
            f"جارٍ تشغيل المهمة {bdi(jid)}...</div>"
        )

    @router.get("/partials/job/{job_id}", response_class=HTMLResponse)
    def partial_job_status(job_id: str) -> HTMLResponse:
        from web.app import job

        info: dict[str, Any] = job(job_id)
        st = str(info.get("status", ""))
        done = st in ("completed", "failed", "partial")
        poll_attr = "" if done else f"hx-get='/ui/partials/job/{esc(job_id)}' hx-trigger='every 2s' hx-swap='outerHTML'"
        badge = "qhr-ok" if st == "completed" else ("qhr-warn" if st == "failed" else "qhr-muted")
        return HTMLResponse(
            f"<div class='qhr-card' {poll_attr}>"
            f"<span class='qhr-badge {badge}'>{bdi(st)}</span> "
            f"التقدم: {bdi(info.get('progress', 0))}% · {esc(info.get('message', ''))}"
            "</div>"
        )
