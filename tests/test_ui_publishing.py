"""Integration tests for the 7-track overview strip and HTMX publishing UI."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from agent_marketer.integrations.meta_token_vault import TokenVault
from web.htmx.common import UI_CSRF_TOKEN
from web.htmx_routes import create_htmx_router


def _build_client(tmp_path: Path) -> TestClient:
    vault = TokenVault(db_path=tmp_path / "meta_tokens.db", encryption_key="test-key")
    vault.store_token("act_100", "tok_test", "partner_agency", client_slug="TestClient")
    reports_dir = tmp_path / "reports" / "meta_ads"
    reports_dir.mkdir(parents=True, exist_ok=True)
    (tmp_path / "img.jpg").write_bytes(b"JPG")
    plan = {
        "account_id": "act_100",
        "campaign": {"name": "Test_Camp", "objective": "OUTCOME_ENGAGEMENT", "daily_budget_major": 150},
        "adsets": [{"name": "AS1", "optimization_goal": "CONVERSATIONS", "targeting": {"age_min": 18, "age_max": 45}, "ads": []}],
    }
    (reports_dir / "test_plan.json").write_text(json.dumps(plan), encoding="utf-8")

    app = FastAPI()
    app.include_router(create_htmx_router(tmp_path))
    return TestClient(app)


def test_overview_renders_7_tracks_and_publishing_tab(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", "test-key")
    client = _build_client(tmp_path)

    res_home = client.get("/ui/")
    assert res_home.status_code == 200
    assert "data-tab=\"publishing\"" in res_home.text
    assert "7 مسارات" in res_home.text
    assert "Sovereign" not in res_home.text

    res_pub = client.get("/ui/partials/publishing")
    assert res_pub.status_code == 200
    assert "النشر والجدولة" in res_pub.text
    assert "test_plan.json" in res_pub.text


def test_publishing_dry_run_and_csrf_enforcement(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", "test-key")
    client = _build_client(tmp_path)

    # Missing CSRF should be rejected
    bad = client.post(
        "/ui/actions/publish-post",
        data={"account_id": "act_100", "kind": "fb_photo", "media": "img.jpg", "page_id": "123", "dry_run": "1"},
    )
    assert bad.status_code == 403

    ok_post = client.post(
        "/ui/actions/publish-post",
        headers={"X-QHR-CSRF": UI_CSRF_TOKEN},
        data={"account_id": "act_100", "kind": "fb_photo", "media": "img.jpg", "page_id": "123", "dry_run": "1"},
    )
    assert ok_post.status_code == 200
    assert "dry_run" in ok_post.text

    ok_camp = client.post(
        "/ui/actions/publish-campaign",
        headers={"X-QHR-CSRF": UI_CSRF_TOKEN},
        data={"account_id": "act_100", "plan_path": "reports/meta_ads/test_plan.json", "dry_run": "1"},
    )
    assert ok_camp.status_code == 200
    assert "PAUSED" in ok_camp.text
