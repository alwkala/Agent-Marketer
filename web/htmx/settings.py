"""Thin FastAPI + HTMX adapter for System & Channel Settings.

Delegates domain schema to `agent_marketer.core.settings_registry`
and persistence/validation/probing to `agent_marketer.core.settings_service`.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Form, Header, Query, Request
from fastapi.responses import HTMLResponse

from agent_marketer.ai import ProviderRouter
from agent_marketer.core.settings_registry import (
    ALL_RUNTIME_SYNC_KEYS,
    EXTERNAL_TOOL_LINKS,
    SETTING_GROUPS,
    SettingGroup,
    SettingSpec,
    normalize_tab,
)
from agent_marketer.core.settings_service import SettingsService, SettingsSnapshot
from agent_marketer.integrations.google_ads_client import GoogleAdsClient
from web.htmx.common import ICON_ALERT, ICON_CHART, ICON_DOC, ICON_WALLET, bdi, esc, kpi_card, platform_logo, require_csrf

__all__ = ["ALL_RUNTIME_SYNC_KEYS", "register_system_routes", "render_settings_partial"]


def _source_badge(info: dict[str, Any]) -> str:
    src = info.get("source", "unset")
    if src == "vault":
        return f"<span class='qhr-badge qhr-ok'>Vault · {bdi(info.get('masked'))}</span>"
    if src == "env":
        return f"<span class='qhr-badge qhr-muted'>.env · {bdi(info.get('masked'))}</span>"
    return "<span class='qhr-badge qhr-muted'>غير مضبوط</span>"


def _ext_links_html(link_keys: tuple[str, ...]) -> str:
    parts = []
    for lk in link_keys:
        entry = EXTERNAL_TOOL_LINKS.get(lk)
        if not entry:
            continue
        lbl, href = entry
        parts.append(
            f"<a class='qhr-btn qhr-btn-secondary' href='{esc(href)}' target='_blank' rel='noopener noreferrer'>{esc(lbl)}</a>"
        )
    return "".join(parts)


def _guide_strip_html(group: SettingGroup) -> str:
    if not group.guide_steps:
        return ""
    items = "".join(f"<li>{esc(step)}</li>" for step in group.guide_steps)
    return (
        "<details style='margin-block:8px 12px;background:var(--qhr-surface-alt);padding:10px 14px;border-radius:8px;border:1px solid var(--qhr-border);'>"
        "<summary style='cursor:pointer;font-weight:700;font-size:13px;'>دليل الربط السريع</summary>"
        f"<ol style='margin:8px 0 0;padding-inline-start:20px;font-size:12.5px;color:var(--qhr-muted);display:flex;flex-direction:column;gap:4px;'>{items}</ol>"
        "</details>"
    )


def _field_row_html(spec: SettingSpec, info: dict[str, Any], tab: str) -> str:
    badge = _source_badge(info)
    current_val = str(info.get("masked") or spec.default or "")

    if spec.kind == "password":
        placeholder = f"مضبوط ({info['masked']}) — اتركه فارغاً للإبقاء" if info.get("configured") else f"أدخل {spec.label}..."
        input_html = (
            f"<input class='qhr-input' type='password' name='{esc(spec.key)}' value='' "
            f"placeholder='{esc(placeholder)}' autocomplete='new-password' style='inline-size:100%;'>"
        )
    elif spec.kind in ("select", "color_preset"):
        opts = "".join(
            f"<option value='{esc(ov)}' {'selected' if current_val == ov else ''}>{esc(ol)}</option>"
            for ov, ol in spec.options
        )
        input_html = f"<select class='qhr-select' name='{esc(spec.key)}' style='inline-size:100%;'>{opts}</select>"
    else:
        input_html = (
            f"<input class='qhr-input' type='text' name='{esc(spec.key)}' value='{esc(current_val)}' "
            f"placeholder='{esc(spec.default or spec.label)}' style='inline-size:100%;'>"
        )

    clear_btn = ""
    if info.get("source") == "vault":
        clear_btn = (
            f"<button class='qhr-btn qhr-btn-secondary' type='button' "
            f"hx-post='/ui/actions/settings/clear' hx-vals='{{\"setting_key\":\"{esc(spec.key)}\",\"tab\":\"{esc(tab)}\"}}' "
            "hx-target='#workspace' hx-confirm='تأكيد مسح هذا المفتاح من الخزينة؟' hx-indicator='#global-spin'>مسح</button>"
        )

    hint_html = f"<small style='color:var(--qhr-muted);font-size:11.5px;'>{esc(spec.hint)}</small>" if spec.hint else ""
    return (
        "<div style='display:flex;flex-direction:column;gap:5px;'>"
        f"<div class='qhr-toolbar' style='margin:0;'><label style='font-size:12px;font-weight:700;'>{esc(spec.label)}</label>{badge}</div>"
        f"<div class='qhr-actions'>{input_html}{clear_btn}</div>"
        f"{hint_html}"
        "</div>"
    )


def _tab_btn(tab_id: str, active: str, label_html: str) -> str:
    cls = "qhr-subtab active" if tab_id == active else "qhr-subtab"
    return (
        f"<button type='button' class='{cls}' "
        f"hx-get='/ui/partials/system?tab={tab_id}' hx-target='#workspace' hx-indicator='#global-spin'>"
        f"{label_html}</button>"
    )


def _render_general_panel(snap: SettingsSnapshot) -> str:
    group = SETTING_GROUPS["general"]
    identity_keys = {"APP_NAME", "AGENCY_NAME", "APP_LOGO_URL", "OAUTH_BRIDGE_BASE_URL"}
    id_fields = "".join(_field_row_html(s, snap.masked.get(s.key, {}), "general") for s in group.specs if s.key in identity_keys)
    ui_fields = "".join(_field_row_html(s, snap.masked.get(s.key, {}), "general") for s in group.specs if s.key not in identity_keys)

    logo_val = str(snap.masked.get("APP_LOGO_URL", {}).get("masked") or "").strip()
    logo_preview = (
        f"<img src='{esc(logo_val)}' alt='Logo' style='inline-size:28px;block-size:28px;border-radius:6px;object-fit:contain;'>"
        if logo_val.startswith(("https://", "http://", "/static/"))
        else ""
    )

    return (
        "<div class='qhr-card'>"
        f"<div class='qhr-toolbar'><div class='qhr-hero-title'>{logo_preview}<strong>{esc(group.title)}</strong></div>"
        f"<span class='qhr-badge qhr-muted'>{esc(group.subtitle)}</span></div>"
        f"{_guide_strip_html(group)}"
        "<form hx-post='/ui/actions/settings/general' hx-target='#workspace' hx-indicator='#global-spin'>"
        "<h4 style='margin:4px 0 10px;font-size:13px;'>هوية التطبيق والوكالة</h4>"
        f"<div class='qhr-settings-grid'>{id_fields}</div>"
        "<h4 style='margin:16px 0 10px;font-size:13px;'>اللغة والمظهر والألوان</h4>"
        f"<div class='qhr-settings-grid'>{ui_fields}</div>"
        "<div class='qhr-actions' style='margin-block-start:14px;'>"
        "<button class='qhr-btn' type='submit' hx-disabled-elt='this'>حفظ</button>"
        "</div></form></div>"
    )


def _render_ai_panel(snap: SettingsSnapshot) -> str:
    group = SETTING_GROUPS["ai"]
    fields = "".join(_field_row_html(s, snap.masked.get(s.key, {}), "ai") for s in group.specs)
    ai_health_rows = ""
    ai_log_rows = ""
    if snap.vault is not None:
        try:
            router = ProviderRouter(vault=snap.vault)
            ai_health_rows = "".join(
                f"<tr><td>{bdi(h.name)}</td><td>{bdi(h.model)}</td>"
                f"<td><span class='qhr-badge {'qhr-ok' if h.configured else 'qhr-muted'}'>{'مضبوط' if h.configured else 'غير مضبوط'}</span></td>"
                f"<td><span class='qhr-badge {'qhr-warn' if h.circuit_open else 'qhr-ok'}'>{'مفتوح' if h.circuit_open else 'نشط'}</span></td></tr>"
                for h in router.health()
            )
            ai_log_rows = "".join(
                f"<tr><td>{bdi(r['provider'])}</td><td>{bdi(r['model'])}</td><td>{bdi(r['task'])}</td>"
                f"<td><span class='qhr-badge {'qhr-ok' if r['status'] == 'ok' else 'qhr-warn'}'>{bdi(r['status'])}</span></td>"
                f"<td>{bdi(r['latency_ms'])} ms</td></tr>"
                for r in snap.vault.recent_ai_requests(limit=5)
            )
        except Exception:
            pass

    return (
        "<div class='qhr-card' style='margin-block-end:12px;'>"
        f"<div class='qhr-toolbar'><strong>{esc(group.title)} (<bdi dir='ltr'>LLM</bdi>)</strong>"
        f"<div class='qhr-actions'>{_ext_links_html(group.link_keys)}</div></div>"
        f"{_guide_strip_html(group)}"
        "<form hx-post='/ui/actions/settings/ai' hx-target='#workspace' hx-indicator='#global-spin'>"
        f"<div class='qhr-settings-grid'>{fields}</div>"
        "<div class='qhr-actions' style='margin-block-start:14px;'>"
        "<button class='qhr-btn' type='submit' hx-disabled-elt='this'>حفظ</button>"
        "<button class='qhr-btn qhr-btn-secondary' type='button' hx-post='/ui/actions/settings/ai-test' hx-target='#ai-test-result' hx-indicator='#global-spin' hx-disabled-elt='this'>اختبار AI</button>"
        "</div></form><div id='ai-test-result' style='margin-block-start:10px;'></div></div>"
        "<div class='qhr-settings-grid'>"
        "<div class='qhr-card'><strong>صحة المزودين (<bdi dir='ltr'>AI Engine</bdi>)</strong>"
        "<div class='qhr-table-wrap' style='margin-block-start:8px;'><table><thead><tr><th>المزود</th><th>النموذج</th><th>التهيئة</th><th>الدائرة</th></tr></thead>"
        f"<tbody>{ai_health_rows or '<tr><td colspan=4>—</td></tr>'}</tbody></table></div></div>"
        "<div class='qhr-card'><strong>آخر طلبات الذكاء الاصطناعي</strong>"
        "<div class='qhr-table-wrap' style='margin-block-start:8px;'><table><thead><tr><th>المزود</th><th>النموذج</th><th>المهمة</th><th>الحالة</th><th>الزمن</th></tr></thead>"
        f"<tbody>{ai_log_rows or '<tr><td colspan=5>لا توجد طلبات مسجلة</td></tr>'}</tbody></table></div></div>"
        "</div>"
    )


def _render_integrations_panel(snap: SettingsSnapshot) -> str:
    group = SETTING_GROUPS["integrations"]
    fields = "".join(_field_row_html(s, snap.masked.get(s.key, {}), "integrations") for s in group.specs)

    cards = []
    for item in snap.integrations:
        badge_cls = "qhr-ok" if item["ready"] else "qhr-muted"
        badge_txt = f"متاح ({item['source']})" if item["ready"] else "غير مضبوط"
        _, href = EXTERNAL_TOOL_LINKS.get(item["link_key"], ("", "#"))
        cards.append(
            "<div class='qhr-card' style='padding:12px;'>"
            f"<div class='qhr-toolbar' style='margin-block-end:6px;'><strong>{bdi(item['name'])}</strong>"
            f"<span class='qhr-badge {badge_cls}'>{esc(badge_txt)}</span></div>"
            f"<div style='font-size:12px;color:var(--qhr-muted);margin-block-end:8px;'>{esc(item['role'])}</div>"
            f"<a class='qhr-btn qhr-btn-secondary' href='{esc(href)}' target='_blank' rel='noopener noreferrer'>فتح الموقع ↗</a>"
            "</div>"
        )

    return (
        f"<div class='qhr-kpi-grid' style='margin-block-end:12px;'>{''.join(cards)}</div>"
        "<div class='qhr-card'>"
        f"<div class='qhr-toolbar'><strong>{esc(group.title)}</strong>"
        f"<div class='qhr-actions'>{_ext_links_html(group.link_keys)}</div></div>"
        f"{_guide_strip_html(group)}"
        "<form hx-post='/ui/actions/settings/integrations' hx-target='#workspace' hx-indicator='#global-spin'>"
        f"<div class='qhr-settings-grid'>{fields}</div>"
        "<div class='qhr-actions' style='margin-block-start:14px;'><button class='qhr-btn' type='submit' hx-disabled-elt='this'>حفظ</button></div>"
        "</form></div>"
    )


def _render_google_panel(snap: SettingsSnapshot) -> str:
    group = SETTING_GROUPS["google"]
    fields = "".join(_field_row_html(s, snap.masked.get(s.key, {}), "google") for s in group.specs)
    oauth_ready = bool(
        snap.masked.get("GOOGLE_ADS_CLIENT_ID", {}).get("configured")
        and snap.masked.get("GOOGLE_ADS_CLIENT_SECRET", {}).get("configured")
    )
    has_refresh = bool(snap.masked.get("GOOGLE_ADS_REFRESH_TOKEN", {}).get("configured"))
    dev_ready = bool(snap.masked.get("GOOGLE_ADS_DEVELOPER_TOKEN", {}).get("configured"))
    open_attr = "" if (oauth_ready and dev_ready) else " open"

    if has_refresh and dev_ready:
        g_pill = "<span class='qhr-badge qhr-ok'>مربوط عبر OAuth</span>"
    elif oauth_ready:
        g_pill = "<span class='qhr-badge qhr-warn'>جاهز للربط</span>"
    else:
        g_pill = "<span class='qhr-badge qhr-muted'>يتطلب إعداد المطور</span>"

    return (
        "<div class='qhr-card'>"
        f"<div class='qhr-toolbar'><div class='qhr-hero-title'>{platform_logo('google_ads', 22)}<strong>الربط السريع — <bdi dir='ltr'>Google Ads</bdi></strong>{g_pill}</div>"
        "<div class='qhr-actions'>"
        f"<a class='qhr-btn' href='/auth/google/login'>{platform_logo('google_ads', 15)}<span>ربط عبر OAuth</span></a>"
        "<button class='qhr-btn qhr-btn-secondary' type='button' hx-post='/ui/actions/google/sync' hx-target='#google-test-result' hx-indicator='#global-spin' hx-disabled-elt='this'>مزامنة الحسابات</button>"
        "<button class='qhr-btn qhr-btn-secondary' type='button' hx-post='/ui/actions/settings/google-test' hx-target='#google-test-result' hx-indicator='#global-spin' hx-disabled-elt='this'>اختبار الاتصال</button>"
        "</div></div>"
        f"{_guide_strip_html(group)}"
        "<div id='google-test-result' style='margin-block:10px;'></div>"
        f"<details{open_attr} style='margin-block-start:8px;'>"
        "<summary style='cursor:pointer;font-weight:700;font-size:13px;'>إعدادات متقدمة (للمطورين)</summary>"
        f"<div class='qhr-actions' style='margin-block:10px;'>{_ext_links_html(group.link_keys)}</div>"
        "<form hx-post='/ui/actions/settings/google' hx-target='#workspace' hx-indicator='#global-spin'>"
        f"<div class='qhr-settings-grid'>{fields}</div>"
        "<div class='qhr-actions' style='margin-block-start:12px;'><button class='qhr-btn' type='submit' hx-disabled-elt='this'>حفظ</button></div>"
        "</form></details></div>"
    )


def _render_meta_panel(snap: SettingsSnapshot) -> str:
    group = SETTING_GROUPS["meta"]
    fields = "".join(_field_row_html(s, snap.masked.get(s.key, {}), "meta") for s in group.specs)
    meta_ready = snap.masked.get("META_APP_ID", {}).get("configured") and snap.masked.get("META_APP_SECRET", {}).get("configured")
    status_pill = "<span class='qhr-badge qhr-ok'>جاهز للربط</span>" if meta_ready else "<span class='qhr-badge qhr-warn'>أدخل مفاتيح المطور أولاً</span>"
    open_attr = "" if meta_ready else " open"

    return (
        "<div class='qhr-card'>"
        f"<div class='qhr-toolbar'><div class='qhr-hero-title'>{platform_logo('meta', 22)}<strong>الربط السريع — <bdi dir='ltr'>Meta Ads</bdi></strong>{status_pill}</div>"
        "<div class='qhr-actions'>"
        f"<a class='qhr-btn' href='/auth/meta/login'>{platform_logo('meta', 15)}<span>ربط عبر OAuth</span></a>"
        "<button class='qhr-btn qhr-btn-secondary' type='button' onclick=\"activateTab('vault')\">الحسابات</button>"
        "</div></div>"
        f"{_guide_strip_html(group)}"
        f"<details{open_attr} style='margin-block-start:10px;'>"
        "<summary style='cursor:pointer;font-weight:700;font-size:13px;'>إعدادات متقدمة (للمطورين)</summary>"
        f"<div class='qhr-actions' style='margin-block:10px;'>{_ext_links_html(group.link_keys)}</div>"
        "<form hx-post='/ui/actions/settings/meta' hx-target='#workspace' hx-indicator='#global-spin'>"
        f"<div class='qhr-settings-grid'>{fields}</div>"
        "<div class='qhr-actions' style='margin-block-start:12px;'><button class='qhr-btn' type='submit' hx-disabled-elt='this'>حفظ</button></div>"
        "</form></details></div>"
    )


def _render_active_panel(active_tab: str, snap: SettingsSnapshot) -> str:
    if active_tab == "general":
        return _render_general_panel(snap)
    if active_tab == "ai":
        return _render_ai_panel(snap)
    if active_tab == "integrations":
        return _render_integrations_panel(snap)
    if active_tab == "meta":
        return _render_meta_panel(snap)
    if active_tab == "doctor":
        return (
            "<div class='qhr-card'>"
            "<div class='qhr-toolbar'><strong>تشخيص البيئة (<bdi dir='ltr'>doctor</bdi>)</strong>"
            "<span class='qhr-badge qhr-ok'>للقراءة فقط</span></div>"
            f"<pre>{esc(json.dumps(snap.doctor, ensure_ascii=False, indent=2))}</pre></div>"
        )
    return _render_google_panel(snap)


def render_settings_partial(workspace: Path, tab: str = "general", notice: str = "", error: str = "") -> str:
    active_tab = normalize_tab(tab)
    snap = SettingsService(workspace).snapshot()

    ui_token_set = bool(snap.doctor.get("env", {}).get("AGENT_MARKETER_UI_TOKEN"))
    g_ready, g_total = snap.counts.get("google", (0, 7))
    m_ready, m_total = snap.counts.get("meta", (0, 4))
    ai_ready, ai_total = snap.counts.get("ai", (0, 7))
    int_ready = sum(1 for i in snap.integrations if i["ready"])

    kpis = (
        kpi_card("تشفير الخزينة", "نشط" if snap.vault_ready else "غير مفعّل", ICON_WALLET)
        + kpi_card("القنوات الإعلانية", f"G {g_ready}/{g_total} · M {m_ready}/{m_total}", ICON_CHART)
        + kpi_card("النماذج والتكاملات", f"AI {ai_ready}/{ai_total} · Int {int_ready}/4", ICON_DOC)
        + kpi_card("حماية الواجهة", "مفعّلة" if ui_token_set else "محلي", ICON_ALERT)
    )

    alerts = []
    if notice:
        alerts.append(f"<div class='qhr-card' style='margin-block-end:12px;'><span class='qhr-badge qhr-ok'>{esc(notice)}</span></div>")
    if error or snap.vault_error:
        alerts.append(f"<div class='qhr-card' style='margin-block-end:12px;'><span class='qhr-badge qhr-warn'>{esc(error or snap.vault_error)}</span></div>")

    sec_badge = "<span class='qhr-badge qhr-ok'>تشفير Fernet</span>" if ui_token_set else "<span class='qhr-badge qhr-warn'>وضع محلي فقط</span>"
    subtabs = (
        "<nav class='qhr-subtabs' aria-label='تبويبات النظام'>"
        + _tab_btn("general", active_tab, "<span>إعدادات عامة</span>")
        + _tab_btn("ai", active_tab, f"<span>النماذج والمزودون</span><bdi dir='ltr'>({ai_ready}/{ai_total})</bdi>")
        + _tab_btn("integrations", active_tab, f"<span>التكاملات</span><bdi dir='ltr'>({int_ready}/4)</bdi>")
        + _tab_btn("google", active_tab, f"{platform_logo('google_ads', 15)}<bdi dir='ltr'>Google Ads</bdi>")
        + _tab_btn("meta", active_tab, f"{platform_logo('meta', 15)}<bdi dir='ltr'>Meta Ads</bdi>")
        + _tab_btn("doctor", active_tab, "<span>تشخيص البيئة</span>")
        + "</nav>"
    )

    return (
        "<div class='qhr-hero'><div><h1>إعدادات النظام والقنوات</h1>"
        "<p>تخصيص التطبيق · إدارة النماذج · التكاملات · ربط <bdi dir='ltr'>1-Click OAuth</bdi></p></div>"
        f"{sec_badge}</div>"
        f"{''.join(alerts)}"
        f"<div class='qhr-kpi-grid'>{kpis}</div>"
        f"{subtabs}"
        f"{_render_active_panel(active_tab, snap)}"
    )


def register_system_routes(router: APIRouter, workspace: Path) -> None:
    svc = SettingsService(workspace)

    @router.get("/partials/system", response_class=HTMLResponse)
    @router.get("/partials/settings", response_class=HTMLResponse)
    def partial_system(tab: str = Query(default="general")) -> HTMLResponse:
        return HTMLResponse(render_settings_partial(workspace, tab=tab))

    async def _handle_save(group_id: str, request: Request, x_csrf_token: str | None, label: str) -> HTMLResponse:
        require_csrf(x_csrf_token)
        form = await request.form()
        try:
            count = svc.save_category(group_id, dict(form))
            return HTMLResponse(render_settings_partial(workspace, tab=group_id, notice=f"تم حفظ {count} من {label}."))
        except Exception as exc:
            return HTMLResponse(render_settings_partial(workspace, tab=group_id, error=str(exc)))

    @router.post("/actions/settings/general", response_class=HTMLResponse)
    async def action_save_general_settings(request: Request, x_csrf_token: str | None = Header(default=None)) -> HTMLResponse:
        return await _handle_save("general", request, x_csrf_token, "الإعدادات العامة")

    @router.post("/actions/settings/ai", response_class=HTMLResponse)
    async def action_save_ai_settings(request: Request, x_csrf_token: str | None = Header(default=None)) -> HTMLResponse:
        return await _handle_save("ai", request, x_csrf_token, "إعدادات النماذج")

    @router.post("/actions/settings/integrations", response_class=HTMLResponse)
    async def action_save_integrations_settings(request: Request, x_csrf_token: str | None = Header(default=None)) -> HTMLResponse:
        return await _handle_save("integrations", request, x_csrf_token, "إعدادات التكاملات")

    @router.post("/actions/settings/runtime", response_class=HTMLResponse)
    async def action_save_runtime_legacy(request: Request, x_csrf_token: str | None = Header(default=None)) -> HTMLResponse:
        return await _handle_save("ai", request, x_csrf_token, "إعدادات النماذج")

    @router.post("/actions/settings/google", response_class=HTMLResponse)
    async def action_save_google_settings(request: Request, x_csrf_token: str | None = Header(default=None)) -> HTMLResponse:
        return await _handle_save("google", request, x_csrf_token, "إعدادات Google Ads")

    @router.post("/actions/settings/meta", response_class=HTMLResponse)
    async def action_save_meta_settings(request: Request, x_csrf_token: str | None = Header(default=None)) -> HTMLResponse:
        return await _handle_save("meta", request, x_csrf_token, "إعدادات Meta Ads")

    @router.post("/actions/settings/google-test", response_class=HTMLResponse)
    def action_test_google_settings(x_csrf_token: str | None = Header(default=None)) -> HTMLResponse:
        require_csrf(x_csrf_token)
        try:
            count = svc.test_google().get("count", 0)
            return HTMLResponse(f"<span class='qhr-badge qhr-ok'>متصل بنجاح — الحسابات المتاحة: {bdi(count)}</span>")
        except Exception as exc:
            msg = GoogleAdsClient.friendly_error_message(exc)
            csv_btn = " <button class='qhr-btn qhr-btn-secondary' type='button' onclick=\"activateTab('google-csv')\">أدوات CSV</button>" if "Test" in msg else ""
            return HTMLResponse(f"<div class='qhr-actions'><span class='qhr-badge qhr-warn'>{esc(msg)}</span>{csv_btn}</div>")

    @router.post("/actions/settings/ai-test", response_class=HTMLResponse)
    def action_test_ai(x_csrf_token: str | None = Header(default=None)) -> HTMLResponse:
        require_csrf(x_csrf_token)
        try:
            res = svc.test_ai()
            return HTMLResponse(f"<span class='qhr-badge qhr-ok'>متصل: {bdi(res['provider'])} ({bdi(res['model'])}) · {bdi(res['latency_ms'])} ms</span>")
        except Exception as exc:
            return HTMLResponse(f"<span class='qhr-badge qhr-warn'>فشل اختبار AI: {esc(exc)}</span>")

    @router.post("/actions/settings/clear", response_class=HTMLResponse)
    def action_clear_setting(
        setting_key: str = Form(...),
        tab: str = Form("general"),
        x_csrf_token: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_csrf_token)
        try:
            svc.clear_setting(setting_key)
            return HTMLResponse(render_settings_partial(workspace, tab=tab, notice=f"تم مسح {setting_key} من الخزينة."))
        except Exception as exc:
            return HTMLResponse(render_settings_partial(workspace, tab=tab, error=str(exc)))
