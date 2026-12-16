"""Application Use-Case Service for system & channel settings.

Encapsulates validation, TokenVault persistence, env sync, OAuth cache
invalidation, integration readiness detection, and live connection probes.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

from agent_marketer.ai import AIRequest, Message, ProviderRouter
from agent_marketer.core.context import WorkspaceContext
from agent_marketer.core.settings_registry import (
    ACCENT_COLOR_VARIANTS,
    ALL_RUNTIME_SYNC_KEYS,
    ALL_SPECS,
    SETTING_GROUPS,
    SettingSpec,
)
from agent_marketer.integrations.env_loader import load_repo_env
from agent_marketer.integrations.google_ads_client import GoogleAdsClient
from agent_marketer.integrations.meta_token_vault import TokenVault
from agent_marketer.runtime import MarketingRuntime


@dataclass
class SettingsSnapshot:
    """Read-only view model passed to presentation adapters."""

    masked: dict[str, dict[str, Any]]
    vault: TokenVault | None
    vault_ready: bool
    vault_error: str
    doctor: dict[str, Any]
    integrations: list[dict[str, Any]]
    counts: dict[str, tuple[int, int]]


def _is_safe_logo_url(value: str) -> bool:
    low = value.strip().lower()
    if not low:
        return True
    return low.startswith(("https://", "http://", "/static/"))


def _read_mcp_server_names() -> set[str]:
    """Read configured MCP server names from user config without reading secrets."""
    cfg_path = Path.home() / ".gemini" / "config" / "mcp_config.json"
    if not cfg_path.is_file():
        return set()
    try:
        data = json.loads(cfg_path.read_text(encoding="utf-8"))
        servers = data.get("mcpServers") or {}
        return {str(k).lower() for k in servers.keys()}
    except Exception:
        return set()


def _plugin_installed(plugin_slug: str) -> bool:
    plugin_dir = Path.home() / ".gemini" / "config" / "plugins" / plugin_slug
    return plugin_dir.is_dir()


class SettingsService:
    """Application service orchestrating settings reads, validated writes, and tests."""

    def __init__(self, workspace: Path) -> None:
        self.workspace = workspace

    def _vault(self) -> TokenVault:
        return TokenVault(db_path=self.workspace / "meta_tokens.db")

    def snapshot(self) -> SettingsSnapshot:
        load_repo_env()
        rt = MarketingRuntime(WorkspaceContext(workspace_dir=self.workspace, mode="read_only"))
        doc = rt.doctor()
        masked: dict[str, dict[str, Any]] = {}
        vault: TokenVault | None = None
        vault_ready = True
        vault_error = ""

        try:
            vault = self._vault()
            masked = vault.list_settings_masked([(s.key, s.is_secret) for s in ALL_SPECS])
        except Exception as exc:
            vault_ready = False
            vault_error = str(exc)
            masked = {
                s.key: {
                    "configured": bool(os.getenv(s.key)),
                    "source": "env" if os.getenv(s.key) else "unset",
                    "masked": "••••" if s.is_secret else os.getenv(s.key, ""),
                }
                for s in ALL_SPECS
            }

        counts: dict[str, tuple[int, int]] = {}
        for gid, group in SETTING_GROUPS.items():
            total = len(group.specs)
            ready = sum(1 for spec in group.specs if masked.get(spec.key, {}).get("configured"))
            counts[gid] = (ready, total)

        integrations = self.detect_integrations_status(masked)
        return SettingsSnapshot(
            masked=masked,
            vault=vault,
            vault_ready=vault_ready,
            vault_error=vault_error,
            doctor=doc,
            integrations=integrations,
            counts=counts,
        )

    def detect_integrations_status(self, masked: Mapping[str, dict[str, Any]] | None = None) -> list[dict[str, Any]]:
        """Check readiness of search APIs and external analytics/ads bridges."""
        if masked is None:
            masked = {}
        mcp_names = _read_mcp_server_names()
        adspirer_plugin = _plugin_installed("adspirer-analytics")

        def _configured(key: str) -> bool:
            return bool(masked.get(key, {}).get("configured") or os.getenv(key, "").strip())

        return [
            {
                "id": "serper",
                "name": "Serper Search",
                "role": "Google SERP & Prospect Discovery",
                "ready": _configured("SERPER_API_KEY"),
                "source": masked.get("SERPER_API_KEY", {}).get("source", "unset"),
                "link_key": "serper_key",
            },
            {
                "id": "tavily",
                "name": "Tavily AI Search",
                "role": "Deep Research & Company Enrichment",
                "ready": _configured("TAVILY_API_KEY"),
                "source": masked.get("TAVILY_API_KEY", {}).get("source", "unset"),
                "link_key": "tavily_key",
            },
            {
                "id": "pipeboard",
                "name": "Pipeboard Ads",
                "role": "Cross-Platform Ads MCP Bridge",
                "ready": _configured("PIPEBOARD_API_TOKEN") or any("pipeboard" in n for n in mcp_names),
                "source": "mcp" if any("pipeboard" in n for n in mcp_names) else masked.get("PIPEBOARD_API_TOKEN", {}).get("source", "unset"),
                "link_key": "pipeboard",
            },
            {
                "id": "adspirer",
                "name": "Adspirer Analytics",
                "role": "Read-Only Attribution & Funnel Plugin",
                "ready": _configured("ADSPIRER_API_KEY") or adspirer_plugin or any("adspirer" in n for n in mcp_names),
                "source": "plugin" if adspirer_plugin else ("mcp" if any("adspirer" in n for n in mcp_names) else masked.get("ADSPIRER_API_KEY", {}).get("source", "unset")),
                "link_key": "adspirer",
            },
        ]

    def _validate_spec_value(self, spec: SettingSpec, raw: str) -> str:
        if spec.options:
            allowed = {opt_val for opt_val, _ in spec.options}
            if raw not in allowed:
                raise ValueError(f"قيمة غير مسموحة للحقل {spec.label}: {raw}")
        if spec.key == "APP_LOGO_URL" and not _is_safe_logo_url(raw):
            raise ValueError("رابط الشعار يجب أن يبدأ بـ https:// أو http:// أو /static/")
        return raw

    def save_category(self, group_id: str, form_data: Mapping[str, Any]) -> int:
        """Validate and persist submitted fields for a bounded setting group."""
        group = SETTING_GROUPS.get(group_id)
        if group is None:
            raise ValueError(f"تصنيف إعدادات غير معروف: {group_id}")

        vault = self._vault()
        saved = 0
        for spec in group.specs:
            raw = str(form_data.get(spec.key) or "").strip()
            if not raw:
                continue
            validated = self._validate_spec_value(spec, raw)
            vault.set_setting(spec.key, validated, category=spec.category, is_secret=spec.is_secret)
            saved += 1

        if group_id == "google" and any(
            str(form_data.get(k) or "").strip()
            for k in ("GOOGLE_ADS_CLIENT_ID", "GOOGLE_ADS_CLIENT_SECRET", "GOOGLE_ADS_REFRESH_TOKEN")
        ):
            vault.delete_setting("GOOGLE_ADS_OAUTH_ACCESS_TOKEN")
            vault.delete_setting("GOOGLE_ADS_OAUTH_EXPIRES_AT")

        if group_id in ("general", "ai", "integrations"):
            vault.sync_settings_to_env(ALL_RUNTIME_SYNC_KEYS)
        return saved

    def clear_setting(self, key: str) -> None:
        vault = self._vault()
        vault.delete_setting(key)

    def get_branding(self) -> dict[str, str]:
        """Return resolved app branding, locale, theme, and accent tokens."""
        defaults = {
            "app_name": "Agent-Marketer",
            "agency_name": "Alwkala",
            "logo_url": "",
            "locale": "ar",
            "theme": "light",
            "accent_color": "#dc2626",
            "accent_soft": "#fef2f2",
            "accent_hover": "#b91c1c",
        }
        try:
            vault = self._vault()
            app_name = vault.get_setting("APP_NAME", defaults["app_name"]) or defaults["app_name"]
            agency_name = vault.get_setting("AGENCY_NAME", defaults["agency_name"]) or defaults["agency_name"]
            logo_url = vault.get_setting("APP_LOGO_URL", "") or ""
            if not _is_safe_logo_url(logo_url):
                logo_url = ""
            locale = vault.get_setting("APP_LOCALE", defaults["locale"]) or defaults["locale"]
            if locale not in ("ar", "en"):
                locale = "ar"
            theme = vault.get_setting("APP_THEME", defaults["theme"]) or defaults["theme"]
            if theme not in ("light", "dark"):
                theme = "light"
            accent = vault.get_setting("APP_ACCENT_COLOR", defaults["accent_color"]) or defaults["accent_color"]
            if accent not in ACCENT_COLOR_VARIANTS:
                accent = defaults["accent_color"]
            c_main, c_soft, c_hover = ACCENT_COLOR_VARIANTS[accent]
            return {
                "app_name": app_name,
                "agency_name": agency_name,
                "logo_url": logo_url,
                "locale": locale,
                "theme": theme,
                "accent_color": c_main,
                "accent_soft": c_soft,
                "accent_hover": c_hover,
            }
        except Exception:
            return defaults

    def test_ai(self) -> dict[str, Any]:
        vault = self._vault()
        res = ProviderRouter(vault=vault).complete(
            AIRequest(messages=[Message(role="user", content="Reply with OK")], max_tokens=16, task="settings_probe")
        )
        return {"provider": res.provider, "model": res.model, "latency_ms": res.latency_ms}

    def test_google(self) -> dict[str, Any]:
        vault = self._vault()
        return GoogleAdsClient(vault=vault).test_connection()
