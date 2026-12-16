"""Shared HTML fragment helpers, CSRF guard, pagination, and KPI cards."""

from __future__ import annotations

import html
import secrets
from pathlib import Path
from typing import Any

from fastapi import HTTPException

TEMPLATE_PATH = Path(__file__).resolve().parents[1] / "templates" / "dashboard.html"
UI_CSRF_TOKEN = secrets.token_urlsafe(24)


def esc(val: Any) -> str:
    return html.escape("" if val is None else str(val))


def bdi(val: Any) -> str:
    return f"<bdi dir='ltr'>{esc(val)}</bdi>"


def platform_logo(platform: str, size: int = 16) -> str:
    is_google = platform == "google_ads"
    src = "/static/logos/google-ads-icon.svg" if is_google else "/static/logos/meta.svg"
    alt = "Google Ads" if is_google else "Meta"
    return (
        f"<img src='{src}' alt='{alt}' class='qhr-plat-logo' "
        f"style='inline-size:{size}px;block-size:{size}px;' loading='lazy'>"
    )


def platform_badge(platform: str) -> str:
    is_google = platform == "google_ads"
    cls = "qhr-plat-google" if is_google else "qhr-plat-meta"
    label = "Google Ads" if is_google else "Meta"
    return f"<span class='qhr-badge qhr-plat-badge {cls}'>{platform_logo(platform, 14)}{bdi(label)}</span>"


def require_csrf(x_csrf_token: str | None) -> None:
    if not x_csrf_token or not secrets.compare_digest(x_csrf_token, UI_CSRF_TOKEN):
        raise HTTPException(status_code=403, detail="Invalid CSRF token")


def paginate(items: list[Any], page: int, per_page: int) -> tuple[list[Any], int, int]:
    total_pages = max(1, (len(items) + per_page - 1) // per_page)
    safe_page = max(1, min(page, total_pages))
    start = (safe_page - 1) * per_page
    return items[start : start + per_page], safe_page, total_pages


def pager_html(base_url: str, page: int, total_pages: int, per_page: int | None = None) -> str:
    sep = "&" if "?" in base_url else "?"
    prev_btn = (
        f"<button class='qhr-btn qhr-btn-secondary' hx-get='{base_url}{sep}page={page - 1}' hx-target='#workspace' hx-indicator='#global-spin'>السابق</button>"
        if page > 1
        else "<span></span>"
    )
    next_btn = (
        f"<button class='qhr-btn qhr-btn-secondary' hx-get='{base_url}{sep}page={page + 1}' hx-target='#workspace' hx-indicator='#global-spin'>التالي</button>"
        if page < total_pages
        else "<span></span>"
    )
    size_sel = ""
    if per_page is not None:
        opts = "".join(f"<option value='{n}' {'selected' if n == per_page else ''}>{n}</option>" for n in (5, 10, 25, 50))
        size_sel = (
            f"<select class='qhr-select' style='padding-block:3px;' hx-get='{base_url}' hx-target='#workspace' hx-indicator='#global-spin' name='per_page'>{opts}</select>"
        )
    return f"<div class='qhr-pagination'>{prev_btn}<div class='qhr-actions'><span>صفحة {bdi(page)} من {bdi(total_pages)}</span>{size_sel}</div>{next_btn}</div>"


def kpi_card(label: str, value: Any, icon_svg: str) -> str:
    return (
        "<div class='qhr-card qhr-kpi-card'>"
        f"<div><div class='qhr-card-lbl'>{esc(label)}</div><div class='qhr-card-val'>{bdi(value)}</div></div>"
        f"<span class='qhr-kpi-icon'>{icon_svg}</span>"
        "</div>"
    )


DATE_PRESETS: tuple[tuple[str, str], ...] = (
    ("today", "اليوم"),
    ("yesterday", "الأمس"),
    ("last_7d", "آخر 7 أيام"),
    ("last_14d", "آخر 14 يوماً"),
    ("last_30d", "آخر 30 يوماً"),
    ("this_month", "هذا الشهر"),
    ("last_month", "الشهر الماضي"),
)


def date_preset_options(selected: str = "last_7d") -> str:
    return "".join(
        f"<option value='{code}' {'selected' if code == selected else ''}>{label}</option>"
        for code, label in DATE_PRESETS
    )


def sort_rows(
    rows: list[dict[str, Any]],
    sort_by: str,
    sort_dir: str = "desc",
    *,
    numeric_keys: tuple[str, ...] = ("spend", "results", "cost_per_result", "cpc", "cpm", "ctr", "frequency", "clicks", "conversions"),
) -> list[dict[str, Any]]:
    reverse = sort_dir != "asc"

    def _key(row: dict[str, Any]) -> Any:
        val = row.get(sort_by)
        if sort_by in numeric_keys:
            try:
                return float(0 if val in (None, "", "—") else val)
            except (TypeError, ValueError):
                return 0.0
        return str(val or "").lower()

    return sorted(rows, key=_key, reverse=reverse)


def select_options(options: tuple[tuple[str, str], ...], selected: str) -> str:
    return "".join(
        f"<option value='{esc(code)}' {'selected' if code == selected else ''}>{esc(label)}</option>"
        for code, label in options
    )


def col_preset_options(selected: str = "all") -> str:
    return select_options(
        (("all", "كل الأعمدة"), ("perf", "النتائج والأداء"), ("cost", "التكلفة (CPC/CPM)")),
        selected,
    )


def audit_label(action: str) -> str:
    return {
        "store": "حفظ توكن",
        "probe": "فحص حساب",
        "mutation": "تعديل مباشر",
        "resolve": "قراءة توكن",
        "setting_update": "تحديث إعداد",
        "setting_delete": "حذف إعداد",
    }.get(action, action)


ICON_WALLET = "<svg width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'><path d='M21 12V7H5a2 2 0 0 1 0-4h14v4'/><path d='M3 5v14a2 2 0 0 0 2 2h16v-5'/></svg>"
ICON_CHART = "<svg width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'><path d='M3 3v18h18'/><path d='m19 9-5 5-4-4-3 3'/></svg>"
ICON_DOC = "<svg width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'><path d='M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z'/></svg>"
ICON_ALERT = "<svg width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'><circle cx='12' cy='12' r='10'/><path d='M12 8v4'/><path d='M12 16h.01'/></svg>"
ICON_USERS = "<svg width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'><path d='M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2'/><circle cx='9' cy='7' r='4'/></svg>"
