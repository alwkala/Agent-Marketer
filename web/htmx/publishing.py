"""HTMX Meta Organic Publishing & PAUSED Campaign Builder routes."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Form, Header
from fastapi.responses import HTMLResponse

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.core.safety import SafetyManager
from agent_marketer.integrations.env_loader import load_repo_env
from agent_marketer.integrations.meta_client import MetaGraphClient
from agent_marketer.integrations.meta_token_vault import TokenVault
from agent_marketer.modules.meta_publisher import MetaPublisherService
from web.htmx.common import ICON_ALERT, ICON_CHART, ICON_DOC, bdi, esc, require_csrf, select_options


def _list_campaign_plans(workspace: Path) -> list[tuple[str, str]]:
    reports_dir = workspace / "reports" / "meta_ads"
    if not reports_dir.exists():
        return []
    plans = sorted(reports_dir.glob("*plan*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    return [(str(p.relative_to(workspace)).replace("\\", "/"), p.name) for p in plans]


def _render_result_box(title: str, payload: dict[str, Any], ok: bool = True) -> str:
    tone = "qhr-ok" if ok else "qhr-bad"
    pretty = json.dumps(payload, ensure_ascii=False, indent=2)
    return (
        f"<div class='qhr-card' style='margin-top:10px;'>"
        f"<div class='qhr-toolbar'><strong>{esc(title)}</strong><span class='qhr-badge {tone}'>{'ناجح' if ok else 'خطأ'}</span></div>"
        f"<pre dir='ltr' style='margin-top:8px;padding:10px;border-radius:8px;background:var(--qhr-surface-2,#0f172a);color:#e2e8f0;overflow:auto;max-height:260px;font-size:11.5px;'>{esc(pretty)}</pre>"
        f"</div>"
    )


def register_publishing_routes(router: APIRouter, workspace: Path) -> None:
    @router.get("/partials/publishing", response_class=HTMLResponse)
    def partial_publishing() -> HTMLResponse:
        load_repo_env()
        try:
            vault = TokenVault(db_path=workspace / "meta_tokens.db")
            accounts = vault.list_status(platform="meta")
        except Exception:
            accounts = []

        acc_opts = tuple((str(a["account_id"]), f"{a.get('client_slug') or a['account_id']} ({a['account_id']})") for a in accounts)
        acc_html = select_options(acc_opts, str(accounts[0]["account_id"]) if accounts else "")
        default_page_id = str(accounts[0].get("page_id") or "") if accounts else ""
        plan_opts = tuple(_list_campaign_plans(workspace))
        plan_html = select_options(plan_opts, plan_opts[0][0] if plan_opts else "")

        kind_opts = (
            ("fb_photo", "منشور صورة — فيسبوك"),
            ("fb_video", "فيديو / ريل — فيسبوك"),
            ("fb_story", "ستوري صورة — فيسبوك"),
            ("ig_image", "صورة — إنستغرام (HTTPS)"),
            ("ig_reel", "ريل — إنستغرام (HTTPS)"),
            ("ig_story", "ستوري — إنستغرام (HTTPS)"),
        )
        kind_html = select_options(kind_opts, "fb_photo")

        return HTMLResponse(
            "<div class='qhr-hero'><div><h1>النشر والحملات</h1><p>أتمتة النشر العضوي وإنشاء الحملات بوضع <bdi dir='ltr'>PAUSED</bdi></p></div>"
            "<span class='qhr-badge qhr-ok'>جاهز</span></div>"
            "<div class='qhr-dash-grid'>"
            "<div class='qhr-card'>"
            f"<div class='qhr-toolbar'><strong>النشر والجدولة</strong>{ICON_DOC}</div>"
            "<form hx-post='/ui/actions/publish-post' hx-target='#pub-post-result' hx-indicator='#global-spin' style='display:grid;gap:8px;margin-top:8px;'>"
            f"<label>الحساب<select class='qhr-input' name='account_id'>{acc_html}</select></label>"
            "<div style='display:grid;grid-template-columns:1fr 1fr;gap:8px;'>"
            f"<label>معرف الصفحة<input class='qhr-input' name='page_id' value='{esc(default_page_id)}' placeholder='Page ID' dir='ltr'></label>"
            "<label>معرف إنستغرام<input class='qhr-input' name='ig_user_id' placeholder='IG Business ID' dir='ltr'></label>"
            "</div>"
            f"<label>النوع<select class='qhr-input' name='kind'>{kind_html}</select></label>"
            "<label>الوسائط<input class='qhr-input' name='media' placeholder='reports/meta_ads/assets/... أو https://...' dir='ltr' required></label>"
            "<label>النص<textarea class='qhr-input' name='caption' rows='3' placeholder='نص المنشور أو الوصف...'></textarea></label>"
            "<label>الجدولة<input class='qhr-input' type='datetime-local' name='scheduled_at' dir='ltr'></label>"
            "<div class='qhr-actions'>"
            "<button class='qhr-btn qhr-btn-secondary' type='submit' name='dry_run' value='1'>معاينة</button>"
            "<button class='qhr-btn qhr-btn-ok' type='submit' name='dry_run' value='0' hx-confirm='تأكيد النشر أو الجدولة؟'>نشر</button>"
            "</div></form><div id='pub-post-result'></div></div>"
            "<div class='qhr-side-stack'>"
            "<div class='qhr-card'>"
            f"<div class='qhr-toolbar'><strong>إنشاء حملة</strong>{ICON_CHART}</div>"
            "<form hx-post='/ui/actions/publish-campaign' hx-target='#pub-camp-result' hx-indicator='#global-spin' style='display:grid;gap:8px;margin-top:8px;'>"
            f"<label>الحساب<select class='qhr-input' name='account_id'>{acc_html}</select></label>"
            f"<label>ملف الخطة<select class='qhr-input' name='plan_path'>{plan_html or '<option value=\"\">لا توجد خطط JSON</option>'}</select></label>"
            "<div class='qhr-actions'>"
            "<button class='qhr-btn qhr-btn-secondary' type='submit' name='dry_run' value='1'>معاينة</button>"
            "<button class='qhr-btn qhr-btn-ok' type='submit' name='dry_run' value='0' hx-confirm='تأكيد إنشاء الحملة بوضع PAUSED؟'>إنشاء</button>"
            "</div></form><div id='pub-camp-result'></div></div>"
            "<div class='qhr-card'>"
            f"<div class='qhr-toolbar'><strong>قواعد التشغيل</strong>{ICON_ALERT}</div>"
            "<form hx-post='/ui/actions/rules-schedule' hx-target='#pub-rules-result' hx-indicator='#global-spin' style='display:grid;gap:8px;margin-top:8px;'>"
            f"<label>الحساب<select class='qhr-input' name='account_id'>{acc_html}</select></label>"
            "<label>المعرفات<input class='qhr-input' name='entity_ids' placeholder='ID1, ID2' dir='ltr' required></label>"
            "<div style='display:grid;grid-template-columns:1fr 1fr;gap:8px;'>"
            "<label>بدء التشغيل<input class='qhr-input' type='time' name='start_time' value='12:00' dir='ltr' required></label>"
            "<label>الإيقاف<input class='qhr-input' type='time' name='pause_time' value='23:00' dir='ltr' required></label>"
            "</div>"
            "<label>الأيام (<bdi dir='ltr'>0=Sun..6=Sat</bdi>)<input class='qhr-input' name='days' value='0,1,2,3,4,5,6' dir='ltr'></label>"
            "<div class='qhr-actions'>"
            "<button class='qhr-btn qhr-btn-secondary' type='submit' name='dry_run' value='1'>معاينة</button>"
            "<button class='qhr-btn qhr-btn-ok' type='submit' name='dry_run' value='0' hx-confirm='تأكيد إنشاء قواعد الجدولة؟'>تفعيل</button>"
            "</div></form><div id='pub-rules-result'></div></div>"
            "</div></div>"
        )

    @router.post("/actions/publish-post", response_class=HTMLResponse)
    def action_publish_post(
        account_id: str = Form(...),
        kind: str = Form(...),
        media: str = Form(...),
        page_id: str = Form(default=""),
        ig_user_id: str = Form(default=""),
        caption: str = Form(default=""),
        scheduled_at: str = Form(default=""),
        dry_run: str = Form(default="1"),
        x_qhr_csrf: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_qhr_csrf)
        load_repo_env()
        is_dry = dry_run == "1"
        try:
            vault = TokenVault(db_path=workspace / "meta_tokens.db")
            client = MetaGraphClient(vault=vault)
            ctx = WorkspaceContext(
                workspace_dir=workspace.resolve(),
                mode="read_only" if is_dry else "approval_gated",
                approval_hook=None if is_dry else (lambda _act: True),
            )
            pub = MetaPublisherService(client=client, safety=SafetyManager(ctx))
            sched_iso = f"{scheduled_at}:00+02:00" if scheduled_at and len(scheduled_at) == 16 else (scheduled_at or None)
            out = pub.publish_organic_post(
                {
                    "account_id": account_id,
                    "kind": kind,
                    "media": media.strip(),
                    "page_id": page_id.strip() or None,
                    "ig_user_id": ig_user_id.strip() or None,
                    "caption": caption,
                    "scheduled_at": sched_iso,
                },
                dry_run=is_dry,
            )
            return HTMLResponse(_render_result_box("معاينة النشر" if is_dry else "نتيجة النشر", out, ok=True))
        except Exception as exc:
            return HTMLResponse(_render_result_box("خطأ في النشر", {"error": str(exc)}, ok=False), status_code=400)

    @router.post("/actions/publish-campaign", response_class=HTMLResponse)
    def action_publish_campaign(
        account_id: str = Form(...),
        plan_path: str = Form(...),
        dry_run: str = Form(default="1"),
        x_qhr_csrf: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_qhr_csrf)
        load_repo_env()
        is_dry = dry_run == "1"
        try:
            vault = TokenVault(db_path=workspace / "meta_tokens.db")
            client = MetaGraphClient(vault=vault)
            ctx = WorkspaceContext(
                workspace_dir=workspace.resolve(),
                mode="read_only" if is_dry else "approval_gated",
                approval_hook=None if is_dry else (lambda _act: True),
            )
            safety = SafetyManager(ctx)
            resolved = safety.validate_workspace_path(plan_path)
            plan_data = json.loads(resolved.read_text(encoding="utf-8"))
            if account_id:
                plan_data["account_id"] = account_id
            pub = MetaPublisherService(client=client, safety=safety)
            out = pub.publish_campaign_plan(plan_data, dry_run=is_dry)
            return HTMLResponse(_render_result_box("معاينة الحملة" if is_dry else "تم إنشاء الحملة", out, ok=True))
        except Exception as exc:
            return HTMLResponse(_render_result_box("خطأ في إنشاء الحملة", {"error": str(exc)}, ok=False), status_code=400)

    @router.post("/actions/rules-schedule", response_class=HTMLResponse)
    def action_rules_schedule(
        account_id: str = Form(...),
        entity_ids: str = Form(...),
        start_time: str = Form(...),
        pause_time: str = Form(...),
        days: str = Form(default="0,1,2,3,4,5,6"),
        dry_run: str = Form(default="1"),
        x_qhr_csrf: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_qhr_csrf)
        load_repo_env()
        is_dry = dry_run == "1"
        try:
            vault = TokenVault(db_path=workspace / "meta_tokens.db")
            client = MetaGraphClient(vault=vault)
            ctx = WorkspaceContext(
                workspace_dir=workspace.resolve(),
                mode="read_only" if is_dry else "approval_gated",
                approval_hook=None if is_dry else (lambda _act: True),
            )
            pub = MetaPublisherService(client=client, safety=SafetyManager(ctx))
            ids_list = [x.strip() for x in entity_ids.split(",") if x.strip()]
            days_list = [int(d.strip()) for d in days.split(",") if d.strip()]
            out = pub.apply_schedule_rules(
                account_id,
                entity_ids=ids_list,
                start_time=start_time,
                pause_time=pause_time,
                days=days_list,
                dry_run=is_dry,
            )
            return HTMLResponse(_render_result_box("معاينة القواعد" if is_dry else "تم تفعيل القواعد", out, ok=True))
        except Exception as exc:
            return HTMLResponse(_render_result_box("خطأ في القواعد", {"error": str(exc)}, ok=False), status_code=400)
