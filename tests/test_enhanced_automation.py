"""Unit and UI integration tests for Enhanced Automation (Rules, Batch Scheduler, Watchdog)."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.core.safety import SafetyManager, SafetyViolationError
from agent_marketer.integrations.meta_client import MetaGraphClient
from agent_marketer.integrations.meta_token_vault import TokenVault
from agent_marketer.modules.meta_publisher import MetaPublisherService
from web.htmx.common import UI_CSRF_TOKEN
from web.htmx_routes import create_htmx_router


def _setup(tmp_path: Path) -> tuple[TokenVault, MetaGraphClient, MetaPublisherService]:
    vault = TokenVault(db_path=tmp_path / "meta_tokens.db", encryption_key="test-key")
    vault.store_token("act_100", "tok_test", "partner_agency", page_id="999111")
    client = MetaGraphClient(vault=vault, app_secret="sec_test")
    ctx = WorkspaceContext(workspace_dir=tmp_path, mode="approval_gated", approval_hook=lambda _a: True)
    pub = MetaPublisherService(client=client, safety=SafetyManager(ctx))
    return vault, client, pub


def test_apply_schedule_rules_dry_run_and_execute(tmp_path: Path) -> None:
    _, _, pub = _setup(tmp_path)

    dry = pub.apply_schedule_rules(
        "act_100",
        entity_ids=["camp_1", "camp_2"],
        start_time="09:00",
        pause_time="22:00",
        days=[1, 2, 3, 4, 5],
        rule_prefix="BizHours",
        dry_run=True,
    )
    assert dry["mode"] == "dry_run"
    assert len(dry["rules"]) == 2
    assert dry["rules"][0]["name"] == "BizHours_Resume_0900"
    assert dry["rules"][1]["schedule_spec"]["schedule"][0]["start_minute"] == 22 * 60

    def fake_urlopen(req, timeout=20):
        resp = MagicMock()
        resp.headers = {}
        resp.__enter__.return_value = resp
        resp.read.return_value = json.dumps({"id": "rule_777"}).encode()
        return resp

    with patch("urllib.request.urlopen", side_effect=fake_urlopen):
        res = pub.apply_schedule_rules(
            "act_100",
            entity_ids=["camp_1"],
            start_time="10:30",
            pause_time="23:00",
            dry_run=False,
        )
    assert res["mode"] == "execute"
    assert res["rules"][0]["id"] == "rule_777"


def test_publish_content_batch_with_ig_media_bridge(tmp_path: Path) -> None:
    _, client, pub = _setup(tmp_path)
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets" / "promo.jpg").write_bytes(b"JPG")

    batch = {
        "account_id": "act_100",
        "page_id": "999111",
        "ig_user_id": "178400001",
        "items": [
            {"kind": "fb_photo", "media": "assets/promo.jpg", "caption": "FB"},
            {"kind": "ig_image", "media": "assets/promo.jpg", "caption": "IG"},
        ],
    }

    with pytest.raises(ValueError, match="public_media_base_url"):
        pub.publish_content_batch(batch, dry_run=True)

    dry = pub.publish_content_batch(batch, public_media_base_url="https://cdn.example.com/static", dry_run=True)
    assert dry["count"] == 2
    assert dry["items"][1]["media_url"] == "https://cdn.example.com/static/assets/promo.jpg"


def test_evaluate_account_health_watchdog_alerts(tmp_path: Path) -> None:
    _, client, _ = _setup(tmp_path)

    with (
        patch.object(client, "probe", return_value={"currency": "USD", "account_status_label": "نشط", "remaining_cap": 100.0}),
        patch.object(
            client,
            "get_campaigns_with_insights",
            return_value=[
                {
                    "id": "c1",
                    "name": "Generic_Campaign",
                    "effective_status": "ACTIVE",
                    "daily_budget": 50.0,
                    "spend": 80.0,
                    "ctr": 0.75,
                    "frequency": 4.6,
                    "cost_per_result": 25.0,
                }
            ],
        ),
    ):
        report = client.evaluate_account_health("act_100", max_cpa=20.0, min_ctr=1.0, max_frequency=4.0, min_cap_days=3.0)

    codes = {a["code"] for a in report["alerts"]}
    assert report["cap_runway_days"] == 2.0
    assert {"spend_cap_runway_low", "creative_fatigue", "low_ctr", "high_cost_per_result"} <= codes


def test_ui_publishing_is_brand_agnostic_and_supports_schedule_rules(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", "test-key")
    _setup(tmp_path)
    app = FastAPI()
    app.include_router(create_htmx_router(tmp_path))
    tc = TestClient(app)

    html = tc.get("/ui/partials/publishing").text
    assert "499380086601001" not in html
    assert "papagendo" not in html.lower()
    assert "999111" in html
    assert "قواعد التشغيل" in html

    bad = tc.post(
        "/ui/actions/rules-schedule",
        data={"account_id": "act_100", "entity_ids": "c1", "start_time": "09:00", "pause_time": "21:00", "dry_run": "1"},
    )
    assert bad.status_code == 403

    ok = tc.post(
        "/ui/actions/rules-schedule",
        headers={"X-QHR-CSRF": UI_CSRF_TOKEN},
        data={"account_id": "act_100", "entity_ids": "c1", "start_time": "09:00", "pause_time": "21:00", "dry_run": "1"},
    )
    assert ok.status_code == 200
    assert "AutoSchedule_Resume_0900" in ok.text
