"""Campaigns & nested Ads management with strict user-triggered loading (zero auto-fetch)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import APIRouter, Form, Header, Query
from fastapi.responses import HTMLResponse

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


def campaign_row_html(account_id: str, date_preset: str, c: dict[str, Any], cols: str = "all") -> str:
    cid = str(c["id"])
    is_active = c.get("effective_status") == "ACTIVE"
    next_status = "PAUSED" if is_active else "ACTIVE"
    toggle_label = "إيقاف" if is_active else "تشغيل"
    toggle_cls = "qhr-btn-warn" if is_active else "qhr-btn-ok"
    badge_cls = "qhr-ok" if is_active else "qhr-muted"
    budget_val = "" if c.get("daily_budget") is None else str(c.get("daily_budget"))
    objective = str(c.get("objective") or "")
    opt_goal = str(c.get("optimization_goal") or "")

    if c.get("budget_mode") == "ABO" and c.get("daily_budget") is None:
        abo_sum = c.get("abo_daily_budget")
        adset_cnt = c.get("adset_count", 0)
        abo_sub = f" · {bdi(abo_sum)} ({bdi(adset_cnt)} مجموعات)" if abo_sum else ""
        budget_cell = f"<span class='qhr-badge qhr-muted'>ميزانية المجموعات (ABO){abo_sub}</span>"
    else:
        budget_cell = (
            f"<form hx-post='/ui/actions/budget' hx-target='#camp-{esc(cid)}' hx-swap='outerHTML' hx-confirm='تأكيد تعديل الميزانية اليومية؟' hx-indicator='#global-spin' class='qhr-actions'>"
            f"<input type='hidden' name='account_id' value='{esc(account_id)}'>"
            f"<input type='hidden' name='campaign_id' value='{esc(cid)}'>"
            f"<input type='hidden' name='date_preset' value='{esc(date_preset)}'>"
            f"<input class='qhr-input' type='number' step='1' min='1' name='daily_budget' value='{esc(budget_val)}' style='inline-size:80px;'>"
            "<button class='qhr-btn qhr-btn-secondary' type='submit' hx-disabled-elt='this'>حفظ</button>"
            "</form>"
        )

    res_lbl = str(c.get("result_label") or "")
    res_sub = f"<div class='qhr-entity-sub'>{esc(res_lbl)}</div>" if res_lbl else ""

    extra_cells = ""
    if cols in ("all", "perf"):
        extra_cells += (
            f"<td>{bdi(c.get('reach', 0))}</td>"
            f"<td><strong>{bdi(c.get('results', 0))}</strong>{res_sub}</td>"
            f"<td>{bdi(c.get('cost_per_result', 0))}</td>"
            f"<td>{bdi(c.get('ctr', 0))}%</td>"
            f"<td>{bdi(c.get('frequency', 0))}</td>"
        )
    if cols in ("all", "cost"):
        extra_cells += f"<td>{bdi(c.get('cpc', 0))}</td><td>{bdi(c.get('cpm', 0))}</td>"

    colspan = 12 if cols == "all" else (10 if cols == "perf" else 7)
    return (
        f"<tr id='camp-{esc(cid)}'>"
        f"<td>{esc(c.get('name'))}</td>"
        f"<td><span class='qhr-badge {badge_cls}'>{bdi(c.get('effective_status'))}</span></td>"
        f"<td>{budget_cell}</td>"
        f"<td><strong>{bdi(c.get('spend', 0))}</strong></td>"
        f"{extra_cells}"
        "<td class='qhr-actions'>"
        f"<button class='qhr-btn {toggle_cls}' hx-post='/ui/actions/status' "
        f"hx-vals='{{\"account_id\":\"{esc(account_id)}\",\"entity_id\":\"{esc(cid)}\",\"status\":\"{next_status}\",\"kind\":\"campaign\",\"date_preset\":\"{esc(date_preset)}\"}}' "
        f"hx-target='#camp-{esc(cid)}' hx-swap='outerHTML' hx-confirm='تأكيد {toggle_label} الحملة؟' hx-disabled-elt='this'>{toggle_label}</button>"
        f"<button class='qhr-btn qhr-btn-secondary' hx-get='/ui/partials/adsets?account_id={esc(account_id)}&campaign_id={esc(cid)}&date_preset={esc(date_preset)}&objective={esc(objective)}' "
        f"hx-target='#ads-slot-{esc(cid)}' hx-indicator='#global-spin' "
        f"onclick=\"document.getElementById('ads-row-{esc(cid)}').style.display='table-row'\">المجموعات</button>"
        f"<button class='qhr-btn qhr-btn-secondary' hx-get='/ui/partials/ads?account_id={esc(account_id)}&campaign_id={esc(cid)}&date_preset={esc(date_preset)}&objective={esc(objective)}&optimization_goal={esc(opt_goal)}' "
        f"hx-target='#ads-slot-{esc(cid)}' hx-indicator='#global-spin' "
        f"onclick=\"document.getElementById('ads-row-{esc(cid)}').style.display='table-row'\">الإعلانات</button>"
        "</td></tr>"
        f"<tr id='ads-row-{esc(cid)}' class='qhr-nested-row' style='display:none;'><td colspan='{colspan}' id='ads-slot-{esc(cid)}'></td></tr>"
    )


def _account_telemetry_strip(info: dict[str, Any], usage: dict[str, Any]) -> str:
    if not info:
        return ""
    cur = str(info.get("currency") or "")
    st_lbl = info.get("account_status_label") or ("نشط" if info.get("account_status") == 1 else str(info.get("account_status") or "—"))
    st_tone = info.get("account_status_tone") or ("ok" if info.get("account_status") == 1 else "muted")
    dr_lbl = str(info.get("disable_reason_label") or "")
    dr_html = f"<span class='qhr-badge qhr-warn'>{esc(dr_lbl)}</span>" if dr_lbl else ""

    bal_val = info.get("balance_major") if info.get("balance_major") is not None else info.get("balance", 0.0)
    fund_txt = info.get("funding_display") or f"{bal_val} {cur}".strip()
    spent_val = info.get("amount_spent_major") if info.get("amount_spent_major") is not None else info.get("amount_spent", 0.0)
    cap_val = float(info.get("spend_cap_major") or 0)
    cap_txt = f"{cap_val} {cur}".strip() if cap_val > 0 else "بلا سقف"
    rem_txt = f" · المتبقي: {bdi(info['remaining_cap'])} {bdi(cur)}" if info.get("remaining_cap") is not None else ""
    tz_txt = f"<span class='qhr-badge qhr-muted'>{bdi(info['timezone_name'])}</span>" if info.get("timezone_name") else ""

    app_call = (usage.get("X-App-Usage") or {}).get("call_count")
    usage_html = f"<span class='qhr-badge qhr-muted'>API {bdi(app_call)}%</span>" if app_call is not None else ""

    return (
        "<div class='qhr-card qhr-toolbar' style='margin-block-end:12px;flex-wrap:wrap;gap:10px;'>"
        "<div class='qhr-actions' style='flex-wrap:wrap;'>"
        f"<span class='qhr-badge qhr-{esc(st_tone)}'>حالة الحساب: {esc(st_lbl)}</span>{dr_html}"
        f"<span>التمويل/الرصيد: <strong>{bdi(fund_txt)}</strong></span>"
        f"<span>المنصرف الكلي: <strong>{bdi(spent_val)} {bdi(cur)}</strong></span>"
        f"<span>سقف الإنفاق: <strong>{bdi(cap_txt)}</strong>{rem_txt}</span>"
        "</div>"
        f"<div class='qhr-actions'>{tz_txt}{usage_html}</div>"
        "</div>"
    )


def register_campaign_routes(router: APIRouter, workspace: Path) -> None:
    @router.get("/partials/campaigns", response_class=HTMLResponse)
    @router.get("/partials/insights", response_class=HTMLResponse)
    def partial_campaigns(
        account_id: str = Query(default=""),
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
            accounts = vault.list_status(platform="meta")
        except Exception:
            accounts = []

        selected = account_id or (str(accounts[0]["account_id"]) if accounts else "")
        options = "".join(
            f"<option value='{esc(a['account_id'])}' {'selected' if a['account_id'] == selected else ''}>{esc(a.get('client_slug') or a['account_id'])}</option>"
            for a in accounts
        )

        total_spend: str = "—"
        total_results: str | int = "—"
        avg_cpr: str = "—"
        avg_cpc: str = "—"
        telemetry_strip = ""
        rows_html = "<tr><td colspan='12' style='text-align:center;padding:24px;color:var(--qhr-muted);'>اختر الحساب الإعلاني واضغط <strong>تشغيل</strong> لجلب الحملات دون استهلاك Rate Limits تلقائياً.</td></tr>"
        pager = ""

        if run == 1 and selected and vault is not None:
            client = MetaGraphClient(vault=vault)
            acc_info: dict[str, Any] = {}
            try:
                acc_info = client.probe(selected)
            except Exception:
                acc_info = vault.get_sweep_cache(date_preset, platform="meta").get(selected, {})
            cur = str(acc_info.get("currency") or "")
            cur_suffix = f" {cur}" if cur else ""

            try:
                camps = client.get_campaigns_with_insights(selected, date_preset=date_preset)
                telemetry_strip = _account_telemetry_strip(acc_info, client.last_usage)
                spend_sum = round(sum(float(c.get("spend", 0) or 0) for c in camps), 2)
                res_sum = int(sum(float(c.get("results", 0) or 0) for c in camps))
                cpr_val = round(spend_sum / res_sum, 2) if res_sum > 0 else 0.0
                cpcs = [float(c.get("cpc", 0) or 0) for c in camps if float(c.get("cpc", 0) or 0) > 0]
                cpc_val = round(sum(cpcs) / len(cpcs), 2) if cpcs else 0.0
                total_spend = f"{spend_sum}{cur_suffix}"
                total_results = res_sum
                avg_cpr = f"{cpr_val}{cur_suffix}"
                avg_cpc = f"{cpc_val}{cur_suffix}"
                if status_filter in ("ACTIVE", "PAUSED"):
                    camps = [c for c in camps if c.get("effective_status") == status_filter]
                if q.strip():
                    ql = q.strip().lower()
                    camps = [c for c in camps if ql in str(c.get("name") or "").lower()]
                camps = sort_rows(camps, sort_by, sort_dir)
                slice_camps, safe_page, total_pages = paginate(camps, page, per_page)
                rows_html = "".join(campaign_row_html(selected, date_preset, c, cols=cols) for c in slice_camps) or "<tr><td colspan='12'>لا توجد حملات</td></tr>"
                pager = pager_html(
                    f"/ui/partials/campaigns?account_id={esc(selected)}&date_preset={esc(date_preset)}&status_filter={esc(status_filter)}&sort_by={esc(sort_by)}&sort_dir={esc(sort_dir)}&cols={esc(cols)}&q={esc(q)}&run=1",
                    safe_page,
                    total_pages,
                    per_page=per_page,
                )
            except Exception as exc:
                rows_html = f"<tr><td colspan='12'><span class='qhr-badge qhr-warn'>خطأ: {esc(exc)}</span></td></tr>"

        kpis = (
            kpi_card("إجمالي الإنفاق", total_spend, ICON_WALLET)
            + kpi_card("النتائج (Results)", total_results, ICON_CHART)
            + kpi_card("تكلفة النتيجة", avg_cpr, ICON_DOC)
            + kpi_card("متوسط CPC", avg_cpc, ICON_ALERT)
        )
        extra_ths = ""
        if cols in ("all", "perf"):
            extra_ths += "<th>الوصول</th><th>النتائج</th><th>تكلفة النتيجة</th><th>CTR</th><th>التكرار</th>"
        if cols in ("all", "cost"):
            extra_ths += "<th>CPC</th><th>CPM</th>"

        sort_opts = select_options(
            (("spend", "الإنفاق"), ("results", "النتائج"), ("reach", "الوصول"), ("cost_per_result", "تكلفة النتيجة"), ("cpc", "CPC"), ("cpm", "CPM"), ("ctr", "CTR"), ("name", "الاسم")),
            sort_by,
        )
        dir_opts = select_options((("desc", "تنازلي"), ("asc", "تصاعدي")), sort_dir)

        return HTMLResponse(
            f"<div class='qhr-hero'><div class='qhr-hero-title'><span class='qhr-hero-logo'>{platform_logo('meta', 22)}</span><div><h1>حملات <bdi dir='ltr'>Meta Ads</bdi></h1><p>تحكم مباشر في الحالة والميزانية ومؤشرات الأداء</p></div></div></div>"
            f"{telemetry_strip}"
            f"<div class='qhr-kpi-grid'>{kpis}</div>"
            "<form hx-get='/ui/partials/campaigns' hx-target='#workspace' hx-indicator='#global-spin' class='qhr-card qhr-actions' style='margin-block-end:12px;'>"
            "<input type='hidden' name='run' value='1'>"
            f"<select class='qhr-select' name='account_id'>{options}</select>"
            f"<select class='qhr-select' name='date_preset'>{date_preset_options(date_preset)}</select>"
            f"<select class='qhr-select' name='status_filter'>{select_options((('ALL', 'الكل'), ('ACTIVE', 'نشط'), ('PAUSED', 'متوقف')), status_filter)}</select>"
            f"<input class='qhr-input' type='text' name='q' value='{esc(q)}' placeholder='تصفية بالاسم...' style='inline-size:140px;'>"
            f"<select class='qhr-select' name='sort_by'>{sort_opts}</select>"
            f"<select class='qhr-select' name='sort_dir'>{dir_opts}</select>"
            f"<select class='qhr-select' name='cols'>{col_preset_options(cols)}</select>"
            "<button class='qhr-btn' type='submit' hx-disabled-elt='this'>تشغيل</button>"
            "</form>"
            f"<div class='qhr-table-wrap'><table><thead><tr><th>الحملة</th><th>الحالة</th><th>الميزانية اليومية</th><th>الإنفاق</th>{extra_ths}<th>إجراءات</th></tr></thead>"
            f"<tbody>{rows_html}</tbody></table>{pager}</div>"
        )

    @router.get("/partials/adsets", response_class=HTMLResponse)
    def partial_adsets(
        account_id: str,
        campaign_id: str,
        date_preset: str = Query(default="last_7d"),
        objective: str = Query(default=""),
    ) -> HTMLResponse:
        load_repo_env()
        try:
            vault = TokenVault(db_path=workspace / "meta_tokens.db")
            adsets = MetaGraphClient(vault=vault).get_adsets_with_insights(account_id, campaign_id, date_preset=date_preset, objective=objective)
        except Exception as exc:
            return HTMLResponse(f"<div class='qhr-card'>تعذر جلب المجموعات الإعلانية: {esc(exc)}</div>")

        body = "".join(
            f"<tr id='adset-{esc(s['id'])}'>"
            f"<td><div><strong>{esc(s.get('name'))}</strong></div><div class='qhr-entity-sub'>{bdi(s.get('optimization_goal') or '—')}</div></td>"
            f"<td><span class='qhr-badge {'qhr-ok' if s.get('effective_status') == 'ACTIVE' else 'qhr-muted'}'>{bdi(s.get('effective_status'))}</span></td>"
            f"<td>{bdi(s.get('daily_budget') if s.get('daily_budget') is not None else '—')}</td>"
            f"<td><strong>{bdi(s.get('spend', 0))}</strong></td>"
            f"<td>{bdi(s.get('reach', 0))}</td>"
            f"<td><strong>{bdi(s.get('results', 0))}</strong><div class='qhr-entity-sub'>{esc(s.get('result_label') or '')}</div></td>"
            f"<td>{bdi(s.get('cost_per_result', 0))}</td>"
            f"<td>{bdi(s.get('cpc', 0))}</td>"
            f"<td>{bdi(s.get('ctr', 0))}%</td>"
            f"<td>{bdi(s.get('frequency', 0))}</td>"
            f"<td><button class='qhr-btn {'qhr-btn-warn' if s.get('effective_status') == 'ACTIVE' else 'qhr-btn-ok'}' "
            f"hx-post='/ui/actions/status' hx-vals='{{\"account_id\":\"{esc(account_id)}\",\"entity_id\":\"{esc(s['id'])}\",\"status\":\"{'PAUSED' if s.get('effective_status') == 'ACTIVE' else 'ACTIVE'}\",\"kind\":\"adset\",\"date_preset\":\"{esc(date_preset)}\"}}' "
            f"hx-target='#adset-{esc(s['id'])}' hx-swap='outerHTML' hx-confirm='تأكيد تغيير حالة المجموعة الإعلانية؟' hx-disabled-elt='this'>"
            f"{'إيقاف' if s.get('effective_status') == 'ACTIVE' else 'تشغيل'}</button></td></tr>"
            for s in adsets
        ) or "<tr><td colspan='11'>لا توجد مجموعات إعلانية</td></tr>"

        return HTMLResponse(
            f"<div class='qhr-toolbar'><strong>المجموعات الإعلانية ({bdi(campaign_id)})</strong>"
            f"<button class='qhr-btn qhr-btn-secondary' onclick=\"document.getElementById('ads-row-{esc(campaign_id)}').style.display='none'\">إغلاق</button></div>"
            f"<div class='qhr-table-wrap'><table><thead><tr><th>المجموعة</th><th>الحالة</th><th>الميزانية اليومية</th><th>الإنفاق</th><th>الوصول</th><th>النتائج</th><th>تكلفة النتيجة</th><th>CPC</th><th>CTR</th><th>التكرار</th><th>إجراء</th></tr></thead><tbody>{body}</tbody></table></div>"
        )

    @router.get("/partials/ads", response_class=HTMLResponse)
    def partial_ads(
        account_id: str,
        campaign_id: str,
        date_preset: str = Query(default="last_7d"),
        objective: str = Query(default=""),
        optimization_goal: str = Query(default=""),
    ) -> HTMLResponse:
        load_repo_env()
        try:
            vault = TokenVault(db_path=workspace / "meta_tokens.db")
            ads = MetaGraphClient(vault=vault).get_ads_with_insights(
                account_id,
                campaign_id,
                date_preset=date_preset,
                objective=objective,
                optimization_goal=optimization_goal,
            )
        except Exception as exc:
            return HTMLResponse(f"<div class='qhr-card'>تعذر جلب الإعلانات: {esc(exc)}</div>")

        body = "".join(
            f"<tr id='ad-{esc(a['id'])}'><td>{esc(a.get('name'))}</td>"
            f"<td><span class='qhr-badge {'qhr-ok' if a.get('effective_status') == 'ACTIVE' else 'qhr-muted'}'>{bdi(a.get('effective_status'))}</span></td>"
            f"<td><strong>{bdi(a.get('spend', 0))}</strong></td>"
            f"<td>{bdi(a.get('reach', 0))}</td>"
            f"<td><strong>{bdi(a.get('results', 0))}</strong><div class='qhr-entity-sub'>{esc(a.get('result_label') or '')}</div></td>"
            f"<td>{bdi(a.get('cost_per_result', 0))}</td>"
            f"<td>{bdi(a.get('cpc', 0))}</td>"
            f"<td>{bdi(a.get('cpm', 0))}</td>"
            f"<td>{bdi(a.get('ctr', 0))}%</td>"
            f"<td>{bdi(a.get('frequency', 0))}</td>"
            f"<td><button class='qhr-btn {'qhr-btn-warn' if a.get('effective_status') == 'ACTIVE' else 'qhr-btn-ok'}' "
            f"hx-post='/ui/actions/status' hx-vals='{{\"account_id\":\"{esc(account_id)}\",\"entity_id\":\"{esc(a['id'])}\",\"status\":\"{'PAUSED' if a.get('effective_status') == 'ACTIVE' else 'ACTIVE'}\",\"kind\":\"ad\",\"date_preset\":\"{esc(date_preset)}\"}}' "
            f"hx-target='#ad-{esc(a['id'])}' hx-swap='outerHTML' hx-confirm='تأكيد تغيير حالة الإعلان؟' hx-disabled-elt='this'>"
            f"{'إيقاف' if a.get('effective_status') == 'ACTIVE' else 'تشغيل'}</button></td></tr>"
            for a in ads
        ) or "<tr><td colspan='11'>لا توجد إعلانات</td></tr>"

        return HTMLResponse(
            f"<div class='qhr-toolbar'><strong>الإعلانات ({bdi(campaign_id)})</strong>"
            f"<button class='qhr-btn qhr-btn-secondary' onclick=\"document.getElementById('ads-row-{esc(campaign_id)}').style.display='none'\">إغلاق</button></div>"
            f"<div class='qhr-table-wrap'><table><thead><tr><th>الإعلان</th><th>الحالة</th><th>الإنفاق</th><th>الوصول</th><th>النتائج</th><th>تكلفة النتيجة</th><th>CPC</th><th>CPM</th><th>CTR</th><th>التكرار</th><th>إجراء</th></tr></thead><tbody>{body}</tbody></table></div>"
        )

    @router.post("/actions/status", response_class=HTMLResponse)
    def action_set_status(
        account_id: str = Form(...),
        entity_id: str = Form(...),
        status: str = Form(...),
        kind: str = Form("campaign"),
        date_preset: str = Form("last_7d"),
        x_csrf_token: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_csrf_token)
        load_repo_env()
        vault = TokenVault(db_path=workspace / "meta_tokens.db")
        client = MetaGraphClient(vault=vault)
        target_id = f"camp-{esc(entity_id)}" if kind == "campaign" else (f"adset-{esc(entity_id)}" if kind == "adset" else f"ad-{esc(entity_id)}")
        try:
            client.set_entity_status(account_id, entity_id, status)
        except Exception as exc:
            return HTMLResponse(f"<tr id='{target_id}'><td colspan='7'><span class='qhr-badge qhr-warn'>خطأ: {esc(exc)}</span></td></tr>")
        if kind == "campaign":
            camps = client.get_campaigns_with_insights(account_id, date_preset=date_preset)
            match = next((c for c in camps if str(c["id"]) == entity_id), {"id": entity_id, "name": entity_id, "effective_status": status})
            return HTMLResponse(campaign_row_html(account_id, date_preset, match))
        is_active = status == "ACTIVE"
        return HTMLResponse(
            f"<tr id='{target_id}'><td>{bdi(entity_id)}</td>"
            f"<td><span class='qhr-badge {'qhr-ok' if is_active else 'qhr-muted'}'>{bdi(status)}</span></td>"
            "<td colspan='3'>تم التحديث</td><td>-</td></tr>"
        )

    @router.post("/actions/budget", response_class=HTMLResponse)
    def action_set_budget(
        account_id: str = Form(...),
        campaign_id: str = Form(...),
        daily_budget: float = Form(...),
        date_preset: str = Form("last_7d"),
        x_csrf_token: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_csrf_token)
        load_repo_env()
        vault = TokenVault(db_path=workspace / "meta_tokens.db")
        client = MetaGraphClient(vault=vault)
        try:
            client.update_campaign_budget(account_id, campaign_id, daily_budget)
        except Exception as exc:
            return HTMLResponse(f"<tr id='camp-{esc(campaign_id)}'><td colspan='7'><span class='qhr-badge qhr-warn'>خطأ: {esc(exc)}</span></td></tr>")
        camps = client.get_campaigns_with_insights(account_id, date_preset=date_preset)
        match = next((c for c in camps if str(c["id"]) == campaign_id), {"id": campaign_id, "name": campaign_id, "daily_budget": daily_budget})
        return HTMLResponse(campaign_row_html(account_id, date_preset, match))
