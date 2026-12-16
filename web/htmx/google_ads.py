"""Modular Google Ads HTMX routes: accounts, GAQL campaigns, search term waste, and Editor CSV tools."""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Form, Header, Query
from fastapi.responses import HTMLResponse, StreamingResponse

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.core.settings_registry import GOOGLE_ADS_EDITOR_URL
from agent_marketer.integrations.env_loader import load_repo_env
from agent_marketer.integrations.google_ads_client import GoogleAdsClient, normalize_customer_id
from agent_marketer.integrations.meta_token_vault import TokenVault
from agent_marketer.modules.google_ads_builder import suggest_negative_keywords_with_ai
from agent_marketer.runtime import MarketingRuntime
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


def _google_account_row_html(row: dict[str, Any], cached_campaigns: list[dict[str, Any]]) -> str:
    cid = str(row["account_id"])
    name = str(row.get("client_slug") or f"GAds {cid}")
    provider = str(row.get("provider_type") or "oauth_token")
    exp_badge = (
        "<span class='qhr-badge qhr-warn'>قرب الانتهاء</span>"
        if row.get("expires_soon")
        else "<span class='qhr-badge qhr-ok'>صالح</span>"
    )
    camp_count = len(cached_campaigns) if cached_campaigns else "—"
    return (
        f"<tr id='gacc-{esc(cid)}'>"
        "<td><div class='qhr-entity-cell'>"
        f"<span class='qhr-avatar qhr-avatar-plat'>{platform_logo('google_ads', 20)}</span>"
        f"<div><div><strong>{esc(name)}</strong></div><div class='qhr-entity-sub'>{bdi(cid)}</div></div>"
        "</div></td>"
        f"<td><span class='qhr-badge qhr-muted'>{bdi(provider)}</span></td>"
        f"<td>{bdi(camp_count)}</td>"
        f"<td>{exp_badge}</td>"
        "<td class='qhr-actions'>"
        f"<button class='qhr-btn qhr-btn-secondary' hx-get='/ui/partials/google/probe?customer_id={esc(cid)}' "
        f"hx-target='#gprobe-{esc(cid)}' hx-indicator='#global-spin' hx-disabled-elt='this' "
        f"onclick=\"document.getElementById('gprobe-row-{esc(cid)}').style.display='table-row'\">فحص</button>"
        f"<button class='qhr-btn' hx-get='/ui/partials/google/campaigns?customer_id={esc(cid)}&run=1' "
        "hx-target='#workspace' hx-indicator='#global-spin'>الحملات</button>"
        "</td></tr>"
        f"<tr id='gprobe-row-{esc(cid)}' class='qhr-nested-row' style='display:none;'><td colspan='5' id='gprobe-{esc(cid)}'></td></tr>"
    )


def render_google_accounts_partial(workspace: Path, notice: str = "", page: int = 1, per_page: int = 8) -> str:
    load_repo_env()
    try:
        vault = TokenVault(db_path=workspace / "meta_tokens.db")
        rows = vault.list_status(platform="google_ads")
        csv_cache = vault.get_sweep_cache("csv_import", platform="google_ads")
        live_cache = vault.get_sweep_cache("last_7d", platform="google_ads")
    except Exception as exc:
        return f"<div class='qhr-card'>تعذر قراءة الخزينة: {esc(exc)}</div>"

    csv_count = sum(1 for r in rows if r.get("provider_type") == "editor_csv")
    cached_count = sum(
        1
        for r in rows
        if isinstance((live_cache.get(str(r["account_id"]), {}) or csv_cache.get(str(r["account_id"]), {})).get("campaigns"), list)
    )
    expiring = sum(1 for r in rows if r.get("expires_soon"))
    slice_rows, safe_page, total_pages = paginate(rows, page, per_page)

    body_parts = []
    for r in slice_rows:
        cid = str(r["account_id"])
        cached = (live_cache.get(cid, {}) or csv_cache.get(cid, {})).get("campaigns")
        body_parts.append(_google_account_row_html(r, cached if isinstance(cached, list) else []))
    body = "".join(body_parts) or "<tr><td colspan='5'>لا توجد حسابات Google Ads مسجلة</td></tr>"

    kpis = (
        kpi_card("الحسابات", len(rows), ICON_WALLET)
        + kpi_card("نشطة بالكاش", cached_count, ICON_CHART)
        + kpi_card("استيراد CSV", csv_count, ICON_DOC)
        + kpi_card("تنبيهات التوكن", expiring, ICON_ALERT)
    )
    notice_html = f"<div class='qhr-card' style='margin-block-end:12px;'><span class='qhr-badge qhr-ok'>{esc(notice)}</span></div>" if notice else ""

    return (
        f"<div class='qhr-hero'><div class='qhr-hero-title'><span class='qhr-hero-logo'>{platform_logo('google_ads', 22)}</span><div><h1>حسابات <bdi dir='ltr'>Google Ads</bdi></h1><p>مراقبة المعرفات · فحص <bdi dir='ltr'>GAQL</bdi> · ربط موحّد</p></div></div>"
        "<div class='qhr-actions'>"
        f"<a class='qhr-btn' href='/auth/google/login'>{platform_logo('google_ads', 15)}<span>ربط عبر OAuth</span></a>"
        "<button class='qhr-btn qhr-btn-secondary' type='button' hx-post='/ui/actions/google/sync' hx-target='#workspace' hx-indicator='#global-spin' hx-disabled-elt='this'>مزامنة الحسابات</button>"
        "<button class='qhr-btn qhr-btn-secondary' hx-get='/ui/partials/google/csv' hx-target='#workspace' hx-indicator='#global-spin'>أدوات CSV</button>"
        f"<a class='qhr-btn qhr-btn-secondary' href='{esc(GOOGLE_ADS_EDITOR_URL)}' target='_blank' rel='noopener noreferrer'>تحميل Ads Editor ↗</a>"
        "</div></div>"
        f"{notice_html}"
        f"<div class='qhr-kpi-grid'>{kpis}</div>"
        "<form hx-post='/ui/actions/google/connect' hx-target='#workspace' hx-indicator='#global-spin' class='qhr-card qhr-actions' style='margin-block-end:12px;'>"
        "<input class='qhr-input' type='text' name='customer_id' placeholder='Customer ID (123-456-7890)' required style='inline-size:200px;'>"
        "<input class='qhr-input' type='text' name='client_slug' placeholder='اسم العميل (اختياري)' style='inline-size:180px;'>"
        "<input class='qhr-input' type='password' name='access_token' placeholder='OAuth Token (اختياري)' style='flex:1;min-inline-size:160px;'>"
        "<button class='qhr-btn' type='submit' hx-disabled-elt='this'>ربط الحساب</button>"
        "</form>"
        "<div class='qhr-table-wrap'><table><thead><tr><th>الحساب</th><th>المصدر</th><th>حملات الكاش</th><th>التوكن</th><th>إجراءات</th></tr></thead>"
        f"<tbody>{body}</tbody></table>{pager_html('/ui/partials/google/accounts', safe_page, total_pages, per_page=per_page)}</div>"
    )


def _google_campaign_row_html(customer_id: str, date_preset: str, c: dict[str, Any], cols: str = "all") -> str:
    cid = str(c.get("id", ""))
    status = str(c.get("status", "UNKNOWN")).upper()
    badge_cls = "qhr-ok" if status in ("ENABLED", "ACTIVE") else "qhr-muted"
    extra = ""
    if cols in ("all", "perf"):
        extra += f"<td><strong>{bdi(c.get('results', c.get('conversions', 0)))}</strong></td><td>{bdi(c.get('cost_per_result', 0))}</td><td>{bdi(c.get('clicks', 0))}</td><td>{bdi(c.get('ctr', 0))}%</td>"
    if cols in ("all", "cost"):
        extra += f"<td>{bdi(c.get('cpc', 0))}</td><td>{bdi(c.get('cpm', 0))}</td>"
    colspan = 10 if cols == "all" else (8 if cols == "perf" else 6)
    return (
        f"<tr id='gcamp-{esc(cid)}'>"
        f"<td><div><strong>{esc(c.get('name'))}</strong></div><div class='qhr-entity-sub'>{bdi(c.get('channel'))}</div></td>"
        f"<td><span class='qhr-badge {badge_cls}'>{bdi(status)}</span></td>"
        f"<td><strong>{bdi(c.get('spend', 0))}</strong></td>"
        f"{extra}"
        "<td class='qhr-actions'>"
        f"<button class='qhr-btn qhr-btn-secondary' hx-get='/ui/partials/google/ad-groups?customer_id={esc(customer_id)}&campaign_id={esc(cid)}&date_preset={esc(date_preset)}' "
        f"hx-target='#gag-slot-{esc(cid)}' hx-indicator='#global-spin' "
        f"onclick=\"document.getElementById('gag-row-{esc(cid)}').style.display='table-row'\">المجموعات</button>"
        "</td></tr>"
        f"<tr id='gag-row-{esc(cid)}' class='qhr-nested-row' style='display:none;'><td colspan='{colspan}' id='gag-slot-{esc(cid)}'></td></tr>"
    )


def register_google_routes(router: APIRouter, workspace: Path) -> None:
    @router.get("/partials/google/accounts", response_class=HTMLResponse)
    def partial_google_accounts(
        page: int = Query(default=1, ge=1),
        per_page: int = Query(default=8, ge=5, le=50),
    ) -> HTMLResponse:
        return HTMLResponse(render_google_accounts_partial(workspace, page=page, per_page=per_page))

    @router.post("/actions/google/connect", response_class=HTMLResponse)
    def action_google_connect(
        customer_id: str = Form(...),
        client_slug: str = Form(""),
        access_token: str = Form(""),
        x_csrf_token: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_csrf_token)
        norm = normalize_customer_id(customer_id)
        if not norm:
            return HTMLResponse("<div class='qhr-card'><span class='qhr-badge qhr-warn'>معرف العميل غير صالح</span></div>")
        vault = TokenVault(db_path=workspace / "meta_tokens.db")
        tok = access_token.strip()
        provider = "oauth_token" if tok else "env_adc"
        vault.store_token(
            norm,
            tok or "env-adc",
            provider_type=provider,
            scopes="adwords",
            client_slug=client_slug.strip() or f"GAds {norm}",
            platform="google_ads",
        )
        return HTMLResponse(render_google_accounts_partial(workspace, notice=f"تم حفظ الحساب {norm}"))

    @router.post("/actions/google/sync", response_class=HTMLResponse)
    def action_google_sync(x_csrf_token: str | None = Header(default=None)) -> HTMLResponse:
        require_csrf(x_csrf_token)
        load_repo_env()
        try:
            vault = TokenVault(db_path=workspace / "meta_tokens.db")
            synced = GoogleAdsClient(vault=vault).sync_accessible_accounts()
            return HTMLResponse(render_google_accounts_partial(workspace, notice=f"تمت مزامنة {len(synced)} من حسابات Google Ads."))
        except Exception as exc:
            msg = GoogleAdsClient.friendly_error_message(exc)
            return HTMLResponse(
                "<div class='qhr-card qhr-toolbar'>"
                f"<span class='qhr-badge qhr-warn'>{esc(msg)}</span>"
                "<button class='qhr-btn qhr-btn-secondary' type='button' onclick=\"activateTab('google-csv')\">أدوات CSV</button>"
                "</div>"
            )

    @router.get("/partials/google/probe", response_class=HTMLResponse)
    def partial_google_probe(customer_id: str) -> HTMLResponse:
        load_repo_env()
        cid = normalize_customer_id(customer_id)
        try:
            vault = TokenVault(db_path=workspace / "meta_tokens.db")
            info = GoogleAdsClient(vault=vault).probe_account(cid)
            return HTMLResponse(
                "<div class='qhr-toolbar' style='margin:0;'>"
                f"<div><span class='qhr-badge qhr-ok'>متصل</span> "
                f"<strong>{esc(info.get('name'))}</strong> · "
                f"العملة: {bdi(info.get('currency'))} · "
                f"المنطقة: {bdi(info.get('time_zone'))}</div>"
                f"<button class='qhr-btn qhr-btn-secondary' onclick=\"document.getElementById('gprobe-row-{esc(cid)}').style.display='none'\">إغلاق</button>"
                "</div>"
            )
        except Exception as exc:
            msg = GoogleAdsClient.friendly_error_message(exc)
            return HTMLResponse(
                "<div class='qhr-toolbar' style='margin:0;'>"
                f"<span class='qhr-badge qhr-warn'>{esc(msg)}</span>"
                f"<button class='qhr-btn qhr-btn-secondary' onclick=\"document.getElementById('gprobe-row-{esc(cid)}').style.display='none'\">إغلاق</button>"
                "</div>"
            )

    @router.get("/partials/google/campaigns", response_class=HTMLResponse)
    def partial_google_campaigns(
        customer_id: str = Query(default=""),
        date_preset: str = Query(default="last_7d"),
        status_filter: str = Query(default="ALL"),
        sort_by: str = Query(default="spend"),
        sort_dir: str = Query(default="desc"),
        cols: str = Query(default="all"),
        q: str = Query(default=""),
        run: int = Query(default=0),
        page: int = Query(default=1, ge=1),
        per_page: int = Query(default=10, ge=5, le=50),
    ) -> HTMLResponse:
        load_repo_env()
        vault: TokenVault | None = None
        try:
            vault = TokenVault(db_path=workspace / "meta_tokens.db")
            accounts = vault.list_status(platform="google_ads")
        except Exception:
            accounts = []

        selected = normalize_customer_id(customer_id) or (str(accounts[0]["account_id"]) if accounts else "")
        options = "".join(
            f"<option value='{esc(a['account_id'])}' {'selected' if a['account_id'] == selected else ''}>{esc(a.get('client_slug') or a['account_id'])}</option>"
            for a in accounts
        ) or "<option value=''>لا توجد حسابات</option>"

        total_spend: str | float = "—"
        total_results: str | float = "—"
        avg_cpr: str | float = "—"
        avg_cpc: str | float = "—"
        rows_html = "<tr><td colspan='10' style='text-align:center;padding:24px;color:var(--qhr-muted);'>اختر حساب Google Ads واضغط <strong>تشغيل</strong> لجلب الحملات دون استهلاك حصص <bdi dir='ltr'>API</bdi> تلقائياً.</td></tr>"
        pager = ""

        if run == 1 and selected and vault is not None:
            try:
                camps = GoogleAdsClient(vault=vault).get_campaigns(selected, date_preset=date_preset)
                total_spend = round(sum(float(c.get("spend", 0) or 0) for c in camps), 2)
                total_results = round(sum(float(c.get("results", c.get("conversions", 0)) or 0) for c in camps), 2)
                avg_cpr = round(total_spend / total_results, 2) if total_results > 0 else 0.0
                cpcs = [float(c.get("cpc", 0) or 0) for c in camps if float(c.get("cpc", 0) or 0) > 0]
                avg_cpc = round(sum(cpcs) / len(cpcs), 2) if cpcs else 0.0
                if status_filter in ("ENABLED", "PAUSED"):
                    camps = [c for c in camps if str(c.get("status", "")).upper() == status_filter]
                if q.strip():
                    ql = q.strip().lower()
                    camps = [c for c in camps if ql in str(c.get("name") or "").lower()]
                camps = sort_rows(camps, sort_by, sort_dir)
                slice_camps, safe_page, total_pages = paginate(camps, page, per_page)
                rows_html = "".join(_google_campaign_row_html(selected, date_preset, c, cols=cols) for c in slice_camps) or "<tr><td colspan='10'>لا توجد حملات مطابقة</td></tr>"
                pager = pager_html(
                    f"/ui/partials/google/campaigns?customer_id={esc(selected)}&date_preset={esc(date_preset)}&status_filter={esc(status_filter)}&sort_by={esc(sort_by)}&sort_dir={esc(sort_dir)}&cols={esc(cols)}&q={esc(q)}&run=1",
                    safe_page,
                    total_pages,
                    per_page=per_page,
                )
            except Exception as exc:
                msg = GoogleAdsClient.friendly_error_message(exc)
                rows_html = f"<tr><td colspan='10'><span class='qhr-badge qhr-warn'>{esc(msg)}</span></td></tr>"

        kpis = (
            kpi_card("الإنفاق", total_spend, ICON_WALLET)
            + kpi_card("النتائج (Conversions)", total_results, ICON_CHART)
            + kpi_card("تكلفة النتيجة", avg_cpr, ICON_DOC)
            + kpi_card("متوسط CPC", avg_cpc, ICON_ALERT)
        )
        extra_ths = ""
        if cols in ("all", "perf"):
            extra_ths += "<th>النتائج</th><th>تكلفة النتيجة</th><th>النقرات</th><th>CTR</th>"
        if cols in ("all", "cost"):
            extra_ths += "<th>CPC</th><th>CPM</th>"

        sort_opts = select_options(
            (("spend", "الإنفاق"), ("results", "النتائج"), ("cost_per_result", "تكلفة النتيجة"), ("cpc", "CPC"), ("cpm", "CPM"), ("ctr", "CTR"), ("name", "الاسم")),
            sort_by,
        )
        dir_opts = select_options((("desc", "تنازلي"), ("asc", "تصاعدي")), sort_dir)
        export_href = f"/ui/export/google/campaigns?customer_id={esc(selected)}&date_preset={esc(date_preset)}"
        return HTMLResponse(
            f"<div class='qhr-hero'><div class='qhr-hero-title'><span class='qhr-hero-logo'>{platform_logo('google_ads', 22)}</span><div><h1>حملات <bdi dir='ltr'>Google Ads</bdi></h1><p>استعلامات <bdi dir='ltr'>GAQL</bdi> للقراءة فقط · مؤشرات الأداء والتكلفة</p></div></div>"
            "<div class='qhr-actions'>"
            f"<a class='qhr-btn qhr-btn-secondary' href='{export_href}'>تصدير CSV</a>"
            "<button class='qhr-btn qhr-btn-secondary' hx-post='/ui/actions/google/report' "
            f"hx-vals='{{\"customer_id\":\"{esc(selected)}\",\"date_preset\":\"{esc(date_preset)}\"}}' "
            "hx-target='#google-report-banner' hx-indicator='#global-spin' hx-disabled-elt='this'>تقرير QAHERA</button>"
            "</div></div>"
            "<div id='google-report-banner'></div>"
            f"<div class='qhr-kpi-grid'>{kpis}</div>"
            "<form hx-get='/ui/partials/google/campaigns' hx-target='#workspace' hx-indicator='#global-spin' class='qhr-card qhr-actions' style='margin-block-end:12px;'>"
            "<input type='hidden' name='run' value='1'>"
            f"<select class='qhr-select' name='customer_id'>{options}</select>"
            f"<select class='qhr-select' name='date_preset'>{date_preset_options(date_preset)}</select>"
            f"<select class='qhr-select' name='status_filter'>{select_options((('ALL', 'الكل'), ('ENABLED', 'نشط'), ('PAUSED', 'متوقف')), status_filter)}</select>"
            f"<input class='qhr-input' type='text' name='q' value='{esc(q)}' placeholder='تصفية بالاسم...' style='inline-size:140px;'>"
            f"<select class='qhr-select' name='sort_by'>{sort_opts}</select>"
            f"<select class='qhr-select' name='sort_dir'>{dir_opts}</select>"
            f"<select class='qhr-select' name='cols'>{col_preset_options(cols)}</select>"
            "<button class='qhr-btn' type='submit' hx-disabled-elt='this'>تشغيل</button>"
            "</form>"
            f"<div class='qhr-table-wrap'><table><thead><tr><th>الحملة</th><th>الحالة</th><th>الإنفاق</th>{extra_ths}<th>إجراءات</th></tr></thead>"
            f"<tbody>{rows_html}</tbody></table>{pager}</div>"
        )

    @router.get("/partials/google/ad-groups", response_class=HTMLResponse)
    def partial_google_ad_groups(customer_id: str, campaign_id: str, date_preset: str = Query(default="last_7d")) -> HTMLResponse:
        load_repo_env()
        cid = normalize_customer_id(customer_id)
        try:
            vault = TokenVault(db_path=workspace / "meta_tokens.db")
            groups = GoogleAdsClient(vault=vault).get_ad_groups(cid, campaign_id, date_preset=date_preset)
        except Exception as exc:
            return HTMLResponse(f"<div class='qhr-card'>تعذر جلب المجموعات: {esc(exc)}</div>")

        body = "".join(
            f"<tr><td>{esc(g.get('name'))}</td>"
            f"<td><span class='qhr-badge {'qhr-ok' if str(g.get('status')).upper() == 'ENABLED' else 'qhr-muted'}'>{bdi(g.get('status'))}</span></td>"
            f"<td><strong>{bdi(g.get('spend'))}</strong></td><td><strong>{bdi(g.get('results', g.get('conversions', 0)))}</strong></td>"
            f"<td>{bdi(g.get('cost_per_result', 0))}</td><td>{bdi(g.get('cpc', 0))}</td>"
            f"<td>{bdi(g.get('clicks'))}</td><td>{bdi(g.get('ctr'))}%</td></tr>"
            for g in groups
        ) or "<tr><td colspan='8'>لا توجد مجموعات إعلانية</td></tr>"

        return HTMLResponse(
            f"<div class='qhr-toolbar'><strong>المجموعات ({bdi(campaign_id)})</strong>"
            f"<button class='qhr-btn qhr-btn-secondary' onclick=\"document.getElementById('gag-row-{esc(campaign_id)}').style.display='none'\">إغلاق</button></div>"
            f"<div class='qhr-table-wrap'><table><thead><tr><th>المجموعة</th><th>الحالة</th><th>الإنفاق</th><th>النتائج</th><th>تكلفة النتيجة</th><th>CPC</th><th>النقرات</th><th>CTR</th></tr></thead><tbody>{body}</tbody></table></div>"
        )

    @router.get("/partials/google/keywords", response_class=HTMLResponse)
    def partial_google_keywords(
        customer_id: str = Query(default=""),
        date_preset: str = Query(default="last_30d"),
        run: int = Query(default=0),
        page: int = Query(default=1, ge=1),
        per_page: int = Query(default=10, ge=5, le=50),
    ) -> HTMLResponse:
        load_repo_env()
        vault: TokenVault | None = None
        try:
            vault = TokenVault(db_path=workspace / "meta_tokens.db")
            accounts = vault.list_status(platform="google_ads")
        except Exception:
            accounts = []

        selected = normalize_customer_id(customer_id) or (str(accounts[0]["account_id"]) if accounts else "")
        options = "".join(
            f"<option value='{esc(a['account_id'])}' {'selected' if a['account_id'] == selected else ''}>{esc(a.get('client_slug') or a['account_id'])}</option>"
            for a in accounts
        ) or "<option value=''>لا توجد حسابات</option>"

        rows_html = "<tr><td colspan='6' style='text-align:center;padding:24px;color:var(--qhr-muted);'>اختر الحساب واضغط <strong>تشغيل</strong> لفحص عبارات البحث المهدرة دون استهلاك <bdi dir='ltr'>API</bdi> تلقائياً.</td></tr>"
        pager = ""
        waste_count: str | int = "—"
        waste_spend: str | float = "—"

        if run == 1 and selected and vault is not None:
            try:
                waste = GoogleAdsClient(vault=vault).get_search_term_waste(selected, date_preset=date_preset)
                waste_count = len(waste)
                waste_spend = round(sum(float(w.get("spend", 0) or 0) for w in waste), 2)
                slice_w, safe_page, total_pages = paginate(waste, page, per_page)
                rows_html = "".join(
                    f"<tr><td><strong>{esc(w.get('search_term'))}</strong></td>"
                    f"<td>{esc(w.get('campaign'))}</td><td>{esc(w.get('ad_group'))}</td>"
                    f"<td>{bdi(w.get('clicks'))}</td><td><strong>{bdi(w.get('spend'))}</strong></td><td>{bdi(w.get('conversions'))}</td></tr>"
                    for w in slice_w
                ) or "<tr><td colspan='6'>لا توجد عبارات مهدرة مطابقة</td></tr>"
                pager = pager_html(
                    f"/ui/partials/google/keywords?customer_id={esc(selected)}&date_preset={esc(date_preset)}&run=1",
                    safe_page,
                    total_pages,
                    per_page=per_page,
                )
            except Exception as exc:
                rows_html = f"<tr><td colspan='6'><span class='qhr-badge qhr-warn'>خطأ: {esc(exc)}</span></td></tr>"

        kpis = kpi_card("عبارات مهدرة", waste_count, ICON_ALERT) + kpi_card("إنفاق مهدر", waste_spend, ICON_WALLET)
        neg_href = f"/ui/export/google/negative-keywords?customer_id={esc(selected)}&date_preset={esc(date_preset)}"

        return HTMLResponse(
            f"<div class='qhr-hero'><div class='qhr-hero-title'><span class='qhr-hero-logo'>{platform_logo('google_ads', 22)}</span><div><h1>كلمات البحث</h1><p>رصد الهدر بدون تحويلات · تصدير كلمات سلبية</p></div></div>"
            "<div class='qhr-actions'>"
            "<button type='button' class='qhr-btn qhr-btn-secondary' hx-post='/ui/actions/google/keywords-ai' "
            f"hx-vals='{{\"customer_id\":\"{esc(selected)}\",\"date_preset\":\"{esc(date_preset)}\"}}' "
            "hx-target='#kw-ai-box' hx-indicator='#global-spin' hx-disabled-elt='this'>تحليل بالـ AI</button>"
            f"<a class='qhr-btn qhr-btn-secondary' href='{neg_href}'>تصدير سلبيات CSV</a></div></div>"
            "<div id='kw-ai-box' style='margin-block-end:10px;'></div>"
            f"<div class='qhr-kpi-grid'>{kpis}</div>"
            "<form hx-get='/ui/partials/google/keywords' hx-target='#workspace' hx-indicator='#global-spin' class='qhr-card qhr-actions' style='margin-block-end:12px;'>"
            "<input type='hidden' name='run' value='1'>"
            f"<select class='qhr-select' name='customer_id'>{options}</select>"
            f"<select class='qhr-select' name='date_preset'>{date_preset_options(date_preset)}</select>"
            "<button class='qhr-btn' type='submit' hx-disabled-elt='this'>تشغيل</button>"
            "</form>"
            "<div class='qhr-table-wrap'><table><thead><tr><th>عبارة البحث</th><th>الحملة</th><th>المجموعة</th><th>النقرات</th><th>الإنفاق</th><th>التحويلات</th></tr></thead>"
            f"<tbody>{rows_html}</tbody></table>{pager}</div>"
        )

    @router.post("/actions/google/keywords-ai", response_class=HTMLResponse)
    def action_google_keywords_ai(
        customer_id: str = Form(""),
        date_preset: str = Form("last_30d"),
        x_csrf_token: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_csrf_token)
        load_repo_env()
        cid = normalize_customer_id(customer_id)
        if not cid:
            return HTMLResponse("<div class='qhr-card'><span class='qhr-badge qhr-warn'>اختر حساب Google Ads أولاً.</span></div>")
        try:
            vault = TokenVault(db_path=workspace / "meta_tokens.db")
            waste = GoogleAdsClient(vault=vault).get_search_term_waste(cid, date_preset=date_preset)
            if not waste:
                return HTMLResponse("<div class='qhr-card'><span class='qhr-badge qhr-muted'>لا توجد عبارات مهدرة لتحليلها.</span></div>")
            rt = MarketingRuntime(WorkspaceContext(workspace_dir=workspace, mode="read_only"))
            _, sug = suggest_negative_keywords_with_ai(rt.ai, waste)
            pills = " ".join(f"<span class='qhr-badge qhr-muted'>{esc(k.text)} ({bdi(k.match_type)})</span>" for k in sug.keywords[:15])
            return HTMLResponse(f"<div class='qhr-card'><strong>توصيات الـ AI:</strong> {esc(sug.summary)}<div class='qhr-actions' style='margin-block-start:8px;'>{pills}</div></div>")
        except Exception as exc:
            return HTMLResponse(f"<div class='qhr-card'><span class='qhr-badge qhr-warn'>{esc(GoogleAdsClient.friendly_error_message(exc))}</span></div>")

    @router.post("/actions/google/report", response_class=HTMLResponse)
    def action_google_report(
        customer_id: str = Form(...),
        date_preset: str = Form("last_7d"),
        x_csrf_token: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_csrf_token)
        load_repo_env()
        cid = normalize_customer_id(customer_id)
        vault = TokenVault(db_path=workspace / "meta_tokens.db")
        try:
            camps = GoogleAdsClient(vault=vault).get_campaigns(cid, date_preset=date_preset) if cid else []
        except Exception:
            camps = []
        spend = round(sum(float(c.get("spend", 0) or 0) for c in camps), 2)
        clicks = sum(int(c.get("clicks", 0) or 0) for c in camps)
        conv = round(sum(float(c.get("conversions", 0) or 0) for c in camps), 2)
        rt = MarketingRuntime(WorkspaceContext(workspace_dir=workspace, mode="read_only"))
        res = rt.reports.render_qahera_html(
            title=f"تقرير Google Ads — {cid or 'Portfolio'}",
            subtitle=f"الفترة: {date_preset}",
            lang="ar",
            summary=f"ملخص أداء الحملات لعدد {len(camps)} حملة.",
            kpis=[
                {"label": "الحملات", "value": str(len(camps))},
                {"label": "الإنفاق", "value": str(spend)},
                {"label": "النقرات", "value": str(clicks)},
                {"label": "التحويلات", "value": str(conv)},
            ],
        )
        rel = Path(str(res.get("output_path", ""))).name
        return HTMLResponse(
            "<div class='qhr-card qhr-toolbar' style='margin-block-end:12px;'>"
            f"<span class='qhr-badge qhr-ok'>تم حفظ تقرير <bdi dir='ltr'>QAHERA</bdi>: {bdi(rel)}</span>"
            "<button class='qhr-btn qhr-btn-secondary' onclick=\"activateTab('reports')\">معرض التقارير</button></div>"
        )

    @router.get("/export/google/campaigns")
    def export_google_campaigns(customer_id: str = Query(default=""), date_preset: str = Query(default="last_7d")) -> StreamingResponse:
        load_repo_env()
        cid = normalize_customer_id(customer_id)
        vault = TokenVault(db_path=workspace / "meta_tokens.db")
        rows: list[dict[str, Any]] = []
        if cid:
            try:
                rows = GoogleAdsClient(vault=vault).get_campaigns(cid, date_preset=date_preset)
            except Exception:
                rows = []
        csv_data = GoogleAdsClient.export_editor_csv(rows)
        stream = io.BytesIO(csv_data.encode("utf-8-sig"))
        return StreamingResponse(
            iter([stream.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=google-editor-{cid or 'all'}-{date_preset}.csv"},
        )

    @router.get("/export/google/negative-keywords")
    def export_google_negative_keywords(customer_id: str = Query(default=""), date_preset: str = Query(default="last_30d")) -> StreamingResponse:
        load_repo_env()
        cid = normalize_customer_id(customer_id)
        vault = TokenVault(db_path=workspace / "meta_tokens.db")
        waste: list[dict[str, Any]] = []
        if cid:
            try:
                waste = GoogleAdsClient(vault=vault).get_search_term_waste(cid, date_preset=date_preset)
            except Exception:
                waste = []
        csv_data = GoogleAdsClient.export_negative_keywords_csv(waste)
        stream = io.BytesIO(csv_data.encode("utf-8-sig"))
        return StreamingResponse(
            iter([stream.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=google-negative-keywords-{cid or 'all'}.csv"},
        )
