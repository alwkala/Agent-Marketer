"""Overview dashboard partial backed by SQLite cache."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from fastapi import APIRouter, Query
from fastapi.responses import HTMLResponse

from agent_marketer.integrations.env_loader import load_repo_env
from agent_marketer.integrations.meta_token_vault import TokenVault
from web.htmx.common import (
    ICON_ALERT,
    ICON_CHART,
    ICON_DOC,
    ICON_WALLET,
    audit_label,
    bdi,
    esc,
    kpi_card,
    pager_html,
    paginate,
    platform_badge,
    platform_logo,
)


def _to_float(val: object) -> float:
    if isinstance(val, (int, float)):
        return float(val)
    if isinstance(val, str):
        try:
            return float(val)
        except ValueError:
            return 0.0
    return 0.0


def _build_overview_chart_svg(cache: dict[str, dict[str, object]]) -> str:
    spenders = sorted(
        [
            (str(v.get("name") or k), _to_float(v.get("spend")), _to_float(v.get("ctr")))
            for k, v in cache.items()
            if _to_float(v.get("spend")) > 0
        ],
        key=lambda x: x[1],
        reverse=True,
    )[:6]
    if not spenders:
        return (
            "<svg viewBox='0 0 600 120' width='100%' height='120' aria-label='الأداء'>"
            "<defs><linearGradient id='qhrGrad' x1='0' y1='0' x2='0' y2='1'>"
            "<stop offset='0%' stop-color='#dc2626' stop-opacity='0.24'/>"
            "<stop offset='100%' stop-color='#dc2626' stop-opacity='0.0'/>"
            "</linearGradient></defs>"
            "<line x1='10' y1='30' x2='590' y2='30' stroke='#e2e8f0' stroke-dasharray='3 3'/>"
            "<line x1='10' y1='70' x2='590' y2='70' stroke='#e2e8f0' stroke-dasharray='3 3'/>"
            "<line x1='10' y1='110' x2='590' y2='110' stroke='#e2e8f0'/>"
            "<path d='M10,98 C90,82 150,88 220,64 C290,42 360,60 430,36 C500,20 550,28 590,16 L590,110 L10,110 Z' fill='url(#qhrGrad)'/>"
            "<path d='M10,98 C90,82 150,88 220,64 C290,42 360,60 430,36 C500,20 550,28 590,16' fill='none' stroke='#dc2626' stroke-width='2.5'/>"
            "</svg>"
        )
    max_spend = max(s[1] for s in spenders) or 1.0
    bars = []
    step = 560 // len(spenders)
    for idx, (name, spend, ctr) in enumerate(spenders):
        h = max(8, int((spend / max_spend) * 80))
        x = 25 + idx * step
        y = 95 - h
        bars.append(
            f"<g><title>{esc(name)}: {spend} ({ctr}% CTR)</title>"
            f"<rect x='{x}' y='{y}' width='{max(24, step - 24)}' height='{h}' rx='6' fill='#dc2626' opacity='0.88'/>"
            f"<text x='{x + max(12, (step - 24) // 2)}' y='112' text-anchor='middle' font-size='10' fill='currentColor'>{esc(name[:10])}</text>"
            "</g>"
        )
    return f"<svg viewBox='0 0 600 120' width='100%' height='120' aria-label='أعلى الحسابات إنفاقاً'><line x1='10' y1='96' x2='590' y2='96' stroke='#cbd5e1'/>{''.join(bars)}</svg>"


def render_overview_partial(workspace: Path, page: int = 1, per_page: int = 4) -> str:
    load_repo_env()
    try:
        vault = TokenVault(db_path=workspace / "meta_tokens.db")
        accounts = vault.list_status()
        audits = vault.recent_audit(limit=4)
        cache = vault.get_sweep_cache("last_7d")
        g_csv_cache = vault.get_sweep_cache("csv_import", platform="google_ads")
    except Exception:
        accounts, audits, cache, g_csv_cache = [], [], {}, {}

    def _acc_spend(acc: Mapping[str, Any]) -> float:
        aid = str(acc["account_id"])
        if acc.get("platform") == "google_ads":
            entry = cache.get(aid) or g_csv_cache.get(aid) or {}
            camps = entry.get("campaigns")
            if isinstance(camps, list):
                return round(sum(_to_float(c.get("spend")) for c in camps), 2)
            return 0.0
        return _to_float(cache.get(aid, {}).get("spend"))

    accounts.sort(key=_acc_spend, reverse=True)
    name_map = {str(a["account_id"]): str(a.get("client_slug") or a["account_id"]) for a in accounts}
    meta_count = sum(1 for a in accounts if a.get("platform", "meta") == "meta")
    google_count = sum(1 for a in accounts if a.get("platform") == "google_ads")
    expiring = sum(1 for a in accounts if a.get("expires_soon"))
    reports_dir = workspace / "reports"
    report_count = len(list(reports_dir.rglob("*.html"))) if reports_dir.exists() else 0
    slice_accs, safe_page, total_pages = paginate(accounts, page, per_page)

    acc_rows_parts = []
    for a in slice_accs:
        aid = str(a["account_id"])
        plat = str(a.get("platform") or "meta")
        is_google = plat == "google_ads"
        plat_badge = platform_badge(plat)
        spend_val = _acc_spend(a) if is_google else cache.get(aid, {}).get("spend", "—")
        bal_val = "—" if is_google else cache.get(aid, {}).get("balance", "—")
        ctr_val = "—" if is_google else cache.get(aid, {}).get("ctr", "—")
        btn_url = f"/ui/partials/google/campaigns?customer_id={esc(aid)}&run=1" if is_google else f"/ui/partials/campaigns?account_id={esc(aid)}&run=1"
        acc_rows_parts.append(
            f"<tr><td><div class='qhr-entity-cell'>"
            f"<span class='qhr-avatar qhr-avatar-plat'>{platform_logo(plat, 20)}</span>"
            f"<div><div><strong>{esc(a.get('client_slug') or aid)}</strong></div>"
            f"<div class='qhr-entity-sub'>{bdi(aid)}</div></div></div></td>"
            f"<td>{plat_badge}</td>"
            f"<td><strong>{bdi(spend_val if spend_val not in (0, 0.0) or not is_google else '—')}</strong></td>"
            f"<td>{bdi(bal_val)}</td>"
            f"<td><strong>{bdi('—' if is_google else cache.get(aid, {}).get('results', '—'))}</strong></td>"
            f"<td>{bdi('—' if is_google else cache.get(aid, {}).get('cost_per_result', '—'))}</td>"
            f"<td>{bdi('—' if is_google else cache.get(aid, {}).get('cpc', '—'))}</td>"
            f"<td>{bdi(ctr_val)}</td>"
            f"<td><span class='qhr-badge {'qhr-warn' if a.get('expires_soon') else 'qhr-ok'}'>{'قرب الانتهاء' if a.get('expires_soon') else 'صالح'}</span></td>"
            f"<td><button class='qhr-btn qhr-btn-secondary' hx-get='{btn_url}' hx-target='#workspace' hx-indicator='#global-spin'>الحملات</button></td></tr>"
        )
    acc_rows = "".join(acc_rows_parts) or "<tr><td colspan='10'>لا توجد حسابات مسجلة</td></tr>"

    audit_items = "".join(
        f"<div class='qhr-activity-item'>"
        f"<div><div><strong>{esc(audit_label(ev['action']))}</strong></div>"
        f"<div class='qhr-entity-sub'>{esc(name_map.get(ev['account_id'], ev['account_id'])[:18])}</div></div>"
        f"<span class='qhr-muted qhr-badge'>{bdi(ev['detail'][:18])}</span></div>"
        for ev in audits
    ) or "<div class='qhr-card-lbl'>لا توجد نشاطات مسجلة</div>"

    chart_svg = _build_overview_chart_svg(cache)

    kpis = (
        kpi_card("الحسابات", len(accounts), ICON_WALLET)
        + kpi_card("تقارير جاهزة", report_count, ICON_DOC)
        + kpi_card("تنبيهات التوكن", expiring, ICON_ALERT)
        + kpi_card("أحداث التدقيق", len(audits), ICON_CHART)
    )

    tracks_html = (
        "<div class='qhr-card' style='margin-bottom:12px;'>"
        "<div class='qhr-toolbar'><strong>مسارات النظام</strong><span class='qhr-badge qhr-ok'>7 مسارات</span></div>"
        "<div class='qhr-quick-grid' style='grid-template-columns:repeat(auto-fit,minmax(130px,1fr));margin-top:8px;'>"
        "<button class='qhr-quick-btn' onclick=\"activateTab('prospects')\">1. البحوث <span class='qhr-badge qhr-ok'>نشط</span></button>"
        "<button class='qhr-quick-btn' onclick=\"activateTab('seo')\">2. الاستراتيجية <span class='qhr-badge qhr-ok'>نشط</span></button>"
        "<button class='qhr-quick-btn' onclick=\"activateTab('system')\">3. الهوية <span class='qhr-badge qhr-warn'>مخطط</span></button>"
        "<button class='qhr-quick-btn' onclick=\"activateTab('publishing')\">4. المحتوى <span class='qhr-badge qhr-warn'>جزئي</span></button>"
        "<button class='qhr-quick-btn' onclick=\"activateTab('publishing')\">5. النشر <span class='qhr-badge qhr-ok'>نشط</span></button>"
        "<button class='qhr-quick-btn' onclick=\"activateTab('campaigns')\">6. الحملات <span class='qhr-badge qhr-ok'>نشط</span></button>"
        "<button class='qhr-quick-btn' onclick=\"activateTab('reports')\">7. التقارير <span class='qhr-badge qhr-ok'>نشط</span></button>"
        "</div></div>"
    )

    return (
        f"<div class='qhr-hero'><div><h1>نظام التسويق</h1><p><bdi dir='ltr'>Meta: {meta_count} · Google: {google_count}</bdi> · تقارير تنفيذية</p></div>"
        "<span class='qhr-badge qhr-ok'>متصل</span></div>"
        f"<div class='qhr-kpi-grid'>{kpis}</div>"
        f"{tracks_html}"
        "<div class='qhr-dash-grid'>"
        f"<div class='qhr-card'><div class='qhr-toolbar'><strong>أداء الحسابات</strong><div class='qhr-chart-legend'><span><i class='qhr-dot' style='background:#dc2626'></i>الإنفاق</span><span><i class='qhr-dot' style='background:#94a3b8'></i>الاتجاه</span></div></div>{chart_svg}</div>"
        "<div class='qhr-side-stack'>"
        "<div class='qhr-card'><strong>إجراءات سريعة</strong>"
        "<div class='qhr-quick-grid'>"
        f"<button class='qhr-quick-btn qhr-plat-badge' onclick=\"activateTab('publishing')\">{platform_logo('meta', 15)}<span>النشر</span></button>"
        f"<button class='qhr-quick-btn qhr-plat-badge' onclick=\"activateTab('campaigns')\">{platform_logo('meta', 15)}<span>الحملات</span></button>"
        f"<button class='qhr-quick-btn qhr-plat-badge' onclick=\"activateTab('google-campaigns')\">{platform_logo('google_ads', 15)}<span>الحملات</span></button>"
        "<button class='qhr-quick-btn' onclick=\"activateTab('reports')\">التقارير</button>"
        "</div></div>"
        f"<div class='qhr-card'><strong>أحدث النشاطات</strong><div class='qhr-activity-list'>{audit_items}</div></div>"
        "</div></div>"
        "<div class='qhr-table-wrap'><table><thead><tr><th>الحساب</th><th>المنصة</th><th>الإنفاق</th><th>الرصيد</th><th>النتائج</th><th>تكلفة النتيجة</th><th>CPC</th><th>CTR</th><th>التوكن</th><th>إجراء</th></tr></thead>"
        f"<tbody>{acc_rows}</tbody></table>{pager_html('/ui/partials/overview', safe_page, total_pages, per_page=per_page)}</div>"
    )


def register_overview_routes(router: APIRouter, workspace: Path) -> None:
    @router.get("/partials/overview", response_class=HTMLResponse)
    def partial_overview(page: int = Query(default=1, ge=1), per_page: int = Query(default=4, ge=4, le=50)) -> HTMLResponse:
        return HTMLResponse(render_overview_partial(workspace, page=page, per_page=per_page))
