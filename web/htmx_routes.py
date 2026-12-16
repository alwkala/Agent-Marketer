"""Slim FastAPI + HTMX dashboard router aggregating modular web.htmx sub-routers."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

from web.htmx.accounts import register_account_routes
from web.htmx.campaigns import register_campaign_routes
from web.htmx.common import TEMPLATE_PATH, UI_CSRF_TOKEN, esc
from web.htmx.google_ads import register_google_routes
from web.htmx.google_builder import register_google_builder_routes
from web.htmx.overview import register_overview_routes, render_overview_partial
from web.htmx.prospects import register_prospect_routes
from web.htmx.publishing import register_publishing_routes
from web.htmx.reports import register_report_routes
from web.htmx.seo import register_seo_routes
from web.htmx.settings import ALL_RUNTIME_SYNC_KEYS, register_system_routes


def render_dashboard_page(workspace: Path) -> str:
    """Render the unified FastAPI + HTMX dashboard shell with live branding & theme defaults."""
    from agent_marketer.core.settings_service import SettingsService

    branding = SettingsService(workspace).get_branding()
    brand_mark = (
        f"<img src='{esc(branding['logo_url'])}' alt='{esc(branding['app_name'])}' style='inline-size:20px;block-size:20px;border-radius:4px;object-fit:contain;'>"
        if branding["logo_url"]
        else (
            "<svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" aria-hidden=\"true\">"
            "<path d=\"M3 3v18h18\"/><path d=\"m19 9-5 5-4-4-3 3\"/></svg>"
        )
    )
    accent_style = (
        f"<style>:root{{--qhr-accent:{branding['accent_color']};"
        f"--qhr-accent-soft:{branding['accent_soft']};"
        f"--qhr-accent-hover:{branding['accent_hover']};}}</style>"
    )
    return (
        TEMPLATE_PATH.read_text(encoding="utf-8")
        .replace("{{CSRF_TOKEN}}", UI_CSRF_TOKEN)
        .replace("{{APP_NAME}}", esc(branding["app_name"]))
        .replace("{{AGENCY_NAME}}", esc(branding["agency_name"]))
        .replace("{{BRAND_MARK}}", brand_mark)
        .replace("{{ACCENT_STYLE}}", accent_style)
        .replace("{{DEFAULT_LOCALE}}", esc(branding["locale"]))
        .replace("{{DEFAULT_THEME}}", esc(branding["theme"]))
        .replace("{{INITIAL_CONTENT}}", render_overview_partial(workspace))
    )


def create_htmx_router(workspace: Path) -> APIRouter:
    """Create FastAPI APIRouter serving the modular HTMX dashboard at /ui."""
    try:
        from agent_marketer.integrations.meta_token_vault import TokenVault

        TokenVault(db_path=workspace / "meta_tokens.db").sync_settings_to_env(ALL_RUNTIME_SYNC_KEYS)
    except Exception:
        pass
    router = APIRouter(prefix="/ui", tags=["ui"])

    @router.get("", response_class=HTMLResponse)
    @router.get("/", response_class=HTMLResponse)
    def dashboard_home() -> HTMLResponse:
        return HTMLResponse(render_dashboard_page(workspace))

    register_overview_routes(router, workspace)
    register_account_routes(router, workspace)
    register_campaign_routes(router, workspace)
    register_publishing_routes(router, workspace)
    register_google_routes(router, workspace)
    register_google_builder_routes(router, workspace)
    register_report_routes(router, workspace)
    register_prospect_routes(router)
    register_seo_routes(router, workspace)
    register_system_routes(router, workspace)

    return router
