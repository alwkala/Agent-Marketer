"""Redesigned Accounts page with KPI cards, stacked entity cells, hidden probe rows, and single control bar."""

from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Form, Header, Query
from fastapi.responses import HTMLResponse, StreamingResponse

from agent_marketer.integrations.env_loader import load_repo_env
from agent_marketer.integrations.meta_client import MetaGraphClient
from agent_marketer.integrations.meta_token_vault import TokenVault
from web.htmx.common import (
    ICON_ALERT,
    ICON_CHART,
    ICON_DOC,
    ICON_WALLET,
    bdi,
    col_preset_options,
    date_preset_options,
    esc,
    kpi_card,
    pager_html,
    paginate,
    platform_logo,
    require_csrf,
    select_options,
    sort_rows,
)


def _account_row_html(row: dict[str, Any], cached: dict[str, Any], cols: str = "all") -> str:
    acc_id = str(row["account_id"])
    name = str(row.get("client_slug") or acc_id)
    exp_badge = "<span class='qhr-badge qhr-warn'>قرب الانتهاء</span>" if row.get("expires_soon") else "<span class='qhr-badge qhr-ok'>صالح</span>"
    spend = cached.get("spend", "—")
    balance = cached.get("balance", "—")
    reach = cached.get("reach", "—")
    results = cached.get("results", "—")
    result_lbl = cached.get("result_label", "")
    cpr = cached.get("cost_per_result", "—")
    cpc = cached.get("cpc", "—")
    cpm = cached.get("cpm", "—")
    ctr = f"{cached['ctr']}%" if cached.get("ctr") not in (None, "", "0", 0) else cached.get("ctr", "—")
    freq = cached.get("frequency", "—")
    status_val = cached.get("account_status", "—")
    st_label = cached.get("account_status_label") or ("نشط" if status_val == 1 else ("متوقف" if status_val not in ("—", None) else "كاش"))
    st_tone = cached.get("account_status_tone") or ("ok" if status_val == 1 else "muted")
    st_badge = f"<span class='qhr-badge qhr-{esc(st_tone)}'>{esc(st_label)}</span>"
    res_sub = f"<div class='qhr-entity-sub'>{esc(result_lbl)}</div>" if result_lbl and results != "—" else ""

    extra_cells = ""
    if cols in ("all", "perf"):
        extra_cells += f"<td>{bdi(reach)}</td><td><strong>{bdi(results)}</strong>{res_sub}</td><td>{bdi(cpr)}</td><td>{bdi(ctr)}</td><td>{bdi(freq)}</td>"
    if cols in ("all", "cost"):
        extra_cells += f"<td>{bdi(balance)}</td><td>{bdi(cpc)}</td><td>{bdi(cpm)}</td>"

    colspan = 15 if cols == "all" else (12 if cols == "perf" else 10)
    return (
        f"<tr id='acc-{esc(acc_id)}'>"
        "<td><div class='qhr-entity-cell'>"
        f"<span class='qhr-avatar qhr-avatar-plat'>{platform_logo('meta', 20)}</span>"
        f"<div><div><strong>{esc(name)}</strong></div><div class='qhr-entity-sub'>{bdi(acc_id)}</div></div>"
        "</div></td>"
        f"<td>{bdi(cached.get('currency', '—'))}</td>"
        f"<td><strong>{bdi(spend)}</strong></td>"
        f"{extra_cells}"
        f"<td>{st_badge}</td>"
        f"<td>{exp_badge}</td>"
        "<td class='qhr-actions'>"
        f"<button class='qhr-btn qhr-btn-secondary' hx-get='/ui/partials/account-probe?account_id={esc(acc_id)}' "
        f"hx-target='#probe-{esc(acc_id)}' hx-indicator='#global-spin' hx-disabled-elt='this' "
        f"onclick=\"document.getElementById('probe-row-{esc(acc_id)}').style.display='table-row'\">فحص</button>"
        f"<button class='qhr-btn' hx-get='/ui/partials/campaigns?account_id={esc(acc_id)}&run=1' hx-target='#workspace' hx-indicator='#global-spin'>الحملات</button>"
        "</td></tr>"
        f"<tr id='probe-row-{esc(acc_id)}' class='qhr-nested-row' style='display:none;'><td colspan='{colspan}' id='probe-{esc(acc_id)}'></td></tr>"
    )


def render_accounts_partial(
    workspace: Path,
    filter_by: str = "ALL",
    date_preset: str = "last_7d",
    sort_by: str = "spend",
    sort_dir: str = "desc",
    cols: str = "all",
    q: str = "",
    page: int = 1,
    per_page: int = 8,
) -> str:
    load_repo_env()
    try:
        vault = TokenVault(db_path=workspace / "meta_tokens.db")
        rows = vault.list_status(platform="meta")
        cache = vault.get_sweep_cache(date_preset, platform="meta")
        default_biz = vault.get_setting("META_DEFAULT_BUSINESS_ID", "935602326507574")
    except Exception as exc:
        return f"<div class='qhr-card'>تعذر قراءة الخزينة: {esc(exc)}</div>"

    merged: list[dict[str, Any]] = []
    for r in rows:
        c = cache.get(str(r["account_id"]), {})
        merged.append({**r, **c, "account_id": r["account_id"], "client_slug": r.get("client_slug"), "expires_soon": r.get("expires_soon")})

    total_all = len(merged)
    active_spend_count = sum(1 for r in merged if float(r.get("spend", 0) or 0) > 0)
    expiring_count = sum(1 for r in merged if r.get("expires_soon"))
    total_results = int(sum(float(r.get("results", 0) or 0) for r in merged))

    if filter_by == "EXPIRING":
        merged = [r for r in merged if r.get("expires_soon")]
    elif filter_by == "SPEND":
        merged = [r for r in merged if float(r.get("spend", 0) or 0) > 0]
    if q.strip():
        ql = q.strip().lower()
        merged = [r for r in merged if ql in str(r.get("client_slug") or "").lower() or ql in str(r.get("account_id") or "").lower()]

    merged = sort_rows(merged, sort_by, sort_dir)
    slice_rows, safe_page, total_pages = paginate(merged, page, per_page)
    body = "".join(_account_row_html(r, cache.get(str(r["account_id"]), {}), cols=cols) for r in slice_rows) or "<tr><td colspan='12'>لا توجد حسابات مطابقة</td></tr>"

    kpis = (
        kpi_card("إجمالي الحسابات", total_all, ICON_WALLET)
        + kpi_card("نشطة بالإنفاق", active_spend_count, ICON_CHART)
        + kpi_card("إجمالي النتائج", total_results, ICON_DOC)
        + kpi_card("تنبيهات التوكن", expiring_count, ICON_ALERT)
    )

    extra_ths = ""
    if cols in ("all", "perf"):
        extra_ths += "<th>الوصول</th><th>النتائج</th><th>تكلفة النتيجة</th><th>CTR</th><th>التكرار</th>"
    if cols in ("all", "cost"):
        extra_ths += "<th>الرصيد</th><th>CPC</th><th>CPM</th>"

    sort_opts = select_options(
        (("spend", "الإنفاق"), ("balance", "الرصيد"), ("reach", "الوصول"), ("results", "النتائج"), ("cost_per_result", "تكلفة النتيجة"), ("cpc", "CPC"), ("cpm", "CPM"), ("ctr", "CTR"), ("client_slug", "الاسم")),
        sort_by,
    )
    dir_opts = select_options((("desc", "تنازلي"), ("asc", "تصاعدي")), sort_dir)
    base_url = f"/ui/partials/vault?filter_by={esc(filter_by)}&date_preset={esc(date_preset)}&sort_by={esc(sort_by)}&sort_dir={esc(sort_dir)}&cols={esc(cols)}&q={esc(q)}"

    return (
        f"<div class='qhr-hero'><div class='qhr-hero-title'><span class='qhr-hero-logo'>{platform_logo('meta', 22)}</span><div><h1>حسابات <bdi dir='ltr'>Meta Ads</bdi></h1><p>مراقبة المحفظة · فحص فوري · مزامنة الشركاء</p></div></div>"
        "<div class='qhr-actions'>"
        f"<a class='qhr-btn qhr-btn-secondary' href='/auth/meta/login'>{platform_logo('meta', 15)}<span>ربط عبر OAuth</span></a>"
        "<form hx-get='/ui/partials/sweep' hx-target='#workspace' hx-indicator='#global-spin' class='qhr-actions'>"
        f"<select class='qhr-select' name='date_preset'>{date_preset_options(date_preset)}</select>"
        "<button class='qhr-btn' type='submit' hx-disabled-elt='this'>تحديث حي</button></form>"
        f"<a class='qhr-btn qhr-btn-secondary' href='/ui/export/sweep?date_preset={esc(date_preset)}'>تصدير CSV</a>"
        "</div></div>"
        f"<div class='qhr-kpi-grid'>{kpis}</div>"
        "<div class='qhr-card qhr-toolbar' style='margin-block-end:12px;'>"
        "<form hx-get='/ui/partials/vault' hx-target='#workspace' hx-indicator='#global-spin' class='qhr-actions'>"
        f"<input class='qhr-input' type='text' name='q' value='{esc(q)}' placeholder='بحث بالاسم أو المعرف...' style='inline-size:160px;'>"
        f"<select class='qhr-select' name='filter_by'>{select_options((('ALL', 'الكل'), ('SPEND', 'نشط بالإنفاق'), ('EXPIRING', 'قرب الانتهاء')), filter_by)}</select>"
        f"<select class='qhr-select' name='sort_by'>{sort_opts}</select>"
        f"<select class='qhr-select' name='sort_dir'>{dir_opts}</select>"
        f"<select class='qhr-select' name='cols'>{col_preset_options(cols)}</select>"
        "<button class='qhr-btn qhr-btn-secondary' type='submit'>تطبيق</button></form>"
        "<form hx-post='/ui/actions/sync-portfolio' hx-target='#workspace' hx-indicator='#global-spin' class='qhr-actions'>"
        f"<input class='qhr-input' type='text' name='business_id' value='{esc(default_biz)}' placeholder='Business ID' style='inline-size:150px;'>"
        "<button class='qhr-btn qhr-btn-secondary' type='submit' hx-disabled-elt='this'>مزامنة المحفظة</button>"
        "</form></div>"
        f"<div class='qhr-table-wrap'><table><thead><tr><th>الحساب</th><th>العملة</th><th>الإنفاق</th>{extra_ths}<th>الحالة</th><th>التوكن</th><th>إجراءات</th></tr></thead>"
        f"<tbody>{body}</tbody></table>{pager_html(base_url, safe_page, total_pages, per_page=per_page)}</div>"
    )


def register_account_routes(router: APIRouter, workspace: Path) -> None:
    @router.get("/partials/vault", response_class=HTMLResponse)
    def partial_vault(
        filter_by: str = Query(default="ALL"),
        date_preset: str = Query(default="last_7d"),
        sort_by: str = Query(default="spend"),
        sort_dir: str = Query(default="desc"),
        cols: str = Query(default="all"),
        q: str = Query(default=""),
        page: int = Query(default=1, ge=1),
        per_page: int = Query(default=8, ge=5, le=50),
    ) -> HTMLResponse:
        return HTMLResponse(
            render_accounts_partial(workspace, filter_by=filter_by, date_preset=date_preset, sort_by=sort_by, sort_dir=sort_dir, cols=cols, q=q, page=page, per_page=per_page)
        )

    @router.get("/partials/account-probe", response_class=HTMLResponse)
    def partial_account_probe(account_id: str) -> HTMLResponse:
        load_repo_env()
        try:
            vault = TokenVault(db_path=workspace / "meta_tokens.db")
            info = MetaGraphClient(vault=vault).probe(account_id)
            cur = str(info.get("currency") or "")
            st_lbl = info.get("account_status_label") or str(info.get("account_status") or "—")
            st_tone = info.get("account_status_tone") or "ok"
            dr_lbl = info.get("disable_reason_label") or ""
            cap_val = float(info.get("spend_cap_major") or 0)
            cap_txt = f"{cap_val} {cur}" if cap_val > 0 else "بلا سقف"
            rem_txt = f" · المتبقي: {bdi(info['remaining_cap'])} {bdi(cur)}" if info.get("remaining_cap") is not None else ""
            fund_txt = info.get("funding_display") or f"{info.get('balance_major', 0.0)} {cur}"
            tz_txt = f" · {bdi(info['timezone_name'])}" if info.get("timezone_name") else ""
            dr_badge = f" <span class='qhr-badge qhr-warn'>{esc(dr_lbl)}</span>" if dr_lbl else ""
            return HTMLResponse(
                "<div class='qhr-toolbar' style='margin:0;flex-wrap:wrap;gap:8px;'>"
                f"<div><span class='qhr-badge qhr-{esc(st_tone)}'>{esc(st_lbl)}</span>{dr_badge} "
                f"<strong>{esc(info.get('name'))}</strong> · "
                f"التمويل/الرصيد: <strong>{bdi(fund_txt)}</strong> · "
                f"المنصرف الكلي: {bdi(info.get('amount_spent_major', 0.0))} {bdi(cur)} · "
                f"السقف: {bdi(cap_txt)}{rem_txt}{tz_txt}</div>"
                f"<button class='qhr-btn qhr-btn-secondary' onclick=\"document.getElementById('probe-row-{esc(account_id)}').style.display='none'\">إغلاق</button>"
                "</div>"
            )
        except Exception as exc:
            return HTMLResponse(f"<span class='qhr-badge qhr-warn'>خطأ: {esc(exc)}</span>")

    @router.get("/partials/sweep", response_class=HTMLResponse)
    def partial_sweep(date_preset: str = Query(default="last_7d"), page: int = Query(default=1, ge=1)) -> HTMLResponse:
        load_repo_env()
        try:
            vault = TokenVault(db_path=workspace / "meta_tokens.db")
            MetaGraphClient(vault=vault).sweep_portfolio(date_preset=date_preset)
        except Exception as exc:
            return HTMLResponse(f"<div class='qhr-card'>تعذر التحديث الحي: {esc(exc)}</div>")
        return HTMLResponse(render_accounts_partial(workspace, date_preset=date_preset, page=page))

    @router.post("/actions/sync-portfolio", response_class=HTMLResponse)
    def action_sync_portfolio(business_id: str = Form(...), x_csrf_token: str | None = Header(default=None)) -> HTMLResponse:
        require_csrf(x_csrf_token)
        load_repo_env()
        try:
            vault = TokenVault(db_path=workspace / "meta_tokens.db")
            accounts = vault.list_status(platform="meta")
            if accounts:
                tok_rec = vault.get_token(str(accounts[0]["account_id"]))
                if tok_rec:
                    MetaGraphClient(vault=vault).sync_portfolio_accounts(business_id.strip(), tok_rec.access_token)
        except Exception as exc:
            return HTMLResponse(f"<div class='qhr-card'>خطأ المزامنة: {esc(exc)}</div>")
        return HTMLResponse(render_accounts_partial(workspace))

    @router.get("/export/sweep")
    def export_sweep_csv(date_preset: str = Query(default="last_7d")) -> StreamingResponse:
        load_repo_env()
        vault = TokenVault(db_path=workspace / "meta_tokens.db")
        cache = vault.get_sweep_cache(date_preset, platform="meta")
        rows = list(cache.values()) if cache else MetaGraphClient(vault=vault).sweep_portfolio(date_preset=date_preset)
        stream = io.StringIO()
        if rows:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        stream.seek(0)
        return StreamingResponse(
            iter([stream.getvalue().encode("utf-8-sig")]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=meta-sweep-{date_preset}.csv"},
        )
