"""Unit tests for MetaGraphClient write/upload methods and MetaPublisherService."""

from __future__ import annotations

import json
import time
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.core.safety import SafetyManager, SafetyViolationError
from agent_marketer.integrations.meta_client import MetaAPIError, MetaGraphClient
from agent_marketer.integrations.meta_token_vault import TokenVault
from agent_marketer.modules.meta_publisher import MetaPublisherService


def _setup_client(tmp_path: Path) -> tuple[TokenVault, MetaGraphClient]:
    vault = TokenVault(db_path=tmp_path / "tokens.db", encryption_key="test-key")
    vault.store_token("act_100", "user_tok_123", "partner_agency", scopes="ads_management")
    client = MetaGraphClient(vault=vault, app_secret="app_sec_456")
    return vault, client


def test_major_to_minor_currency_conversion() -> None:
    assert MetaGraphClient._major_to_minor(150.0, "EGP") == 15000
    assert MetaGraphClient._major_to_minor(1500.0, "JPY") == 1500
    with pytest.raises(ValueError):
        MetaGraphClient._major_to_minor(0, "EGP")


def test_post_multipart_includes_appsecret_proof_and_file(tmp_path: Path) -> None:
    _, client = _setup_client(tmp_path)
    img = tmp_path / "banner.jpg"
    img.write_bytes(b"\xff\xd8\xff\xe0TESTJPG")

    captured: dict[str, object] = {}

    def fake_urlopen(req, timeout=90):
        captured["url"] = req.full_url
        captured["data"] = req.data
        captured["content_type"] = req.get_header("Content-type")
        resp = MagicMock()
        resp.headers = {}
        resp.__enter__.return_value = resp
        resp.read.return_value = json.dumps({"images": {"banner.jpg": {"hash": "abc123", "url": "https://fb/1.jpg"}}}).encode()
        return resp

    with patch("urllib.request.urlopen", side_effect=fake_urlopen):
        res = client.upload_ad_image("act_100", img)

    assert res["hash"] == "abc123"
    assert "multipart/form-data; boundary=" in str(captured["content_type"])
    assert b"appsecret_proof" in captured["data"]
    assert b"TESTJPG" in captured["data"]


def test_paused_default_and_advantage_plus_age_normalization(tmp_path: Path) -> None:
    _, client = _setup_client(tmp_path)

    with pytest.raises(ValueError, match="PAUSED"):
        client.create_campaign("act_100", "Camp", "OUTCOME_ENGAGEMENT", status="ACTIVE")

    sent_payloads: list[bytes] = []

    def fake_urlopen(req, timeout=20):
        sent_payloads.append(req.data)
        resp = MagicMock()
        resp.headers = {}
        resp.__enter__.return_value = resp
        resp.read.return_value = json.dumps({"id": "adset_99"}).encode()
        return resp

    with patch("urllib.request.urlopen", side_effect=fake_urlopen):
        res = client.create_adset(
            "act_100",
            "camp_1",
            "AdSet1",
            optimization_goal="CONVERSATIONS",
            targeting={"age_min": 18, "age_max": 45, "targeting_automation": {"advantage_audience": 1}},
        )

    assert res["id"] == "adset_99"
    body = sent_payloads[0].decode("utf-8")
    assert "age_max%22%3A+65" in body
    assert "age_range%22%3A+%5B18%2C+45%5D" in body


def test_create_ad_aborts_on_with_issues_creative(tmp_path: Path) -> None:
    _, client = _setup_client(tmp_path)

    def fake_urlopen(req_or_url, timeout=20):
        resp = MagicMock()
        resp.headers = {}
        resp.__enter__.return_value = resp
        resp.read.return_value = json.dumps({"id": "cr_1", "status": "WITH_ISSUES"}).encode()
        return resp

    with patch("urllib.request.urlopen", side_effect=fake_urlopen):
        with pytest.raises(MetaAPIError) as exc_info:
            client.create_ad("act_100", "adset_1", "Ad1", "cr_1")
    assert exc_info.value.subcode == 1487790


def test_schedule_validation_and_ig_polling(tmp_path: Path) -> None:
    _, client = _setup_client(tmp_path)
    img = tmp_path / "post.jpg"
    img.write_bytes(b"JPG")

    with pytest.raises(ValueError, match="10 minutes"):
        client.publish_fb_photo("act_100", "page_1", img, scheduled_publish_time=int(time.time()) + 60)

    with pytest.raises(ValueError, match="30 days"):
        client.publish_fb_photo("act_100", "page_1", img, scheduled_publish_time=int(time.time()) + 35 * 86400)

    calls: list[str] = []

    def fake_urlopen(req_or_url, timeout=20):
        url = req_or_url.full_url if hasattr(req_or_url, "full_url") else str(req_or_url)
        calls.append(url)
        resp = MagicMock()
        resp.headers = {}
        resp.__enter__.return_value = resp
        if "/media_publish" in url:
            resp.read.return_value = json.dumps({"id": "ig_post_1"}).encode()
        elif "/media" in url:
            resp.read.return_value = json.dumps({"id": "container_1"}).encode()
        else:
            resp.read.return_value = json.dumps({"status_code": "FINISHED"}).encode()
        return resp

    with patch("urllib.request.urlopen", side_effect=fake_urlopen):
        out = client.publish_ig_media(
            "act_100",
            "ig_1",
            media_url="https://cdn.example.com/reel.mp4",
            caption="Test",
            media_type="REELS",
            poll_interval=0.0,
        )
    assert out["id"] == "ig_post_1"
    assert any("container_1" in c for c in calls)


def test_publisher_dry_run_and_read_only_gate(tmp_path: Path) -> None:
    _, client = _setup_client(tmp_path)
    ctx_ro = WorkspaceContext(workspace_dir=tmp_path, mode="read_only")
    pub_ro = MetaPublisherService(client=client, safety=SafetyManager(ctx_ro))

    plan = {
        "account_id": "act_100",
        "campaign": {"name": "PG_Test", "objective": "OUTCOME_ENGAGEMENT", "daily_budget_major": 150},
        "adsets": [{"name": "AS1", "optimization_goal": "CONVERSATIONS", "targeting": {"age_min": 18, "age_max": 45}, "ads": []}],
    }
    dry = pub_ro.publish_campaign_plan(plan, dry_run=True)
    assert dry["mode"] == "dry_run"
    assert dry["campaign"]["status"] == "PAUSED"

    with pytest.raises(SafetyViolationError):
        pub_ro.publish_campaign_plan(plan, dry_run=False)
