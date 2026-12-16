"""Unit tests for Core SettingsRegistry and Application SettingsService."""

from __future__ import annotations

from pathlib import Path

import pytest

from agent_marketer.core.settings_registry import (
    ALL_SPECS,
    GOOGLE_ADS_EDITOR_URL,
    SETTING_GROUPS,
    normalize_tab,
)
from agent_marketer.core.settings_service import SettingsService


def test_settings_registry_invariants() -> None:
    keys = [s.key for s in ALL_SPECS]
    assert len(keys) == len(set(keys)), "Duplicate setting keys detected"
    assert set(SETTING_GROUPS.keys()) == {"general", "ai", "integrations", "google", "meta"}
    assert normalize_tab("runtime") == "ai"
    assert normalize_tab("unknown_tab") == "general"
    assert "google-ads-editor" in GOOGLE_ADS_EDITOR_URL


def test_settings_service_validation_branding_and_integrations(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", "f" * 43 + "=")
    svc = SettingsService(tmp_path)

    # Allowlist validation rejects invalid accent color or unsafe logo URL
    with pytest.raises(ValueError):
        svc.save_category("general", {"APP_ACCENT_COLOR": "#000000;evil:1"})
    with pytest.raises(ValueError):
        svc.save_category("general", {"APP_LOGO_URL": "javascript:alert(1)"})

    saved = svc.save_category(
        "general",
        {
            "APP_NAME": "Qahera Growth",
            "AGENCY_NAME": "Nile Digital",
            "APP_LOCALE": "en",
            "APP_THEME": "dark",
            "APP_ACCENT_COLOR": "#2563eb",
        },
    )
    assert saved == 5
    branding = svc.get_branding()
    assert branding["app_name"] == "Qahera Growth"
    assert branding["agency_name"] == "Nile Digital"
    assert branding["locale"] == "en"
    assert branding["theme"] == "dark"
    assert branding["accent_color"] == "#2563eb"

    # Integrations persistence & readiness detection without secret leak
    assert svc.save_category("integrations", {"SERPER_API_KEY": "serp-secret-9988"}) == 1
    snap = svc.snapshot()
    assert snap.masked["SERPER_API_KEY"]["masked"] == "••••9988"
    serper_card = next(i for i in snap.integrations if i["id"] == "serper")
    assert serper_card["ready"] is True
    assert serper_card["source"] == "vault"
