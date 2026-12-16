"""Unit tests for GoogleAdsClient, GAQL preset loading, Editor CSV tools, and TokenVault platform migration."""

from __future__ import annotations

import csv
import io
import sqlite3
from pathlib import Path
from unittest.mock import patch

from cryptography.fernet import Fernet

from agent_marketer.integrations.google_ads_client import (
    GoogleAdsClient,
    build_gaql_from_preset,
    normalize_customer_id,
)
from agent_marketer.integrations.meta_token_vault import TokenVault


def test_token_vault_legacy_migration_and_platform_isolation(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("META_VAULT_KEY", Fernet.generate_key().decode("ascii"))
    db_path = tmp_path / "meta_tokens.db"
    # Create legacy schema without `platform` columns.
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE meta_tokens (
                account_id TEXT PRIMARY KEY,
                client_slug TEXT,
                page_id TEXT,
                provider_type TEXT NOT NULL,
                encrypted_token BLOB NOT NULL,
                scopes TEXT NOT NULL,
                expires_at TEXT,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE meta_token_audit (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id TEXT NOT NULL,
                action TEXT NOT NULL,
                provider_type TEXT,
                detail TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE meta_sweep_cache (
                account_id TEXT NOT NULL,
                date_preset TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                cached_at TEXT NOT NULL,
                PRIMARY KEY (account_id, date_preset)
            )
            """
        )

    vault = TokenVault(db_path=db_path)
    vault.store_token("act_100", "meta-tok", provider_type="user_token", client_slug="Meta Co", platform="meta")
    vault.store_token("3445667890", "gads-tok", provider_type="oauth_token", client_slug="Google Co", platform="google_ads")

    meta_rows = vault.list_status(platform="meta")
    gads_rows = vault.list_status(platform="google_ads")
    assert [r["account_id"] for r in meta_rows] == ["act_100"]
    assert [r["account_id"] for r in gads_rows] == ["3445667890"]
    assert len(vault.list_status()) == 2

    vault.save_sweep_cache("last_7d", [{"account_id": "act_100", "spend": 12.5}], platform="meta")
    vault.save_sweep_cache("last_7d", [{"account_id": "3445667890", "campaigns": []}], platform="google_ads")
    assert "act_100" in vault.get_sweep_cache("last_7d", platform="meta")
    assert "3445667890" not in vault.get_sweep_cache("last_7d", platform="meta")
    assert "3445667890" in vault.get_sweep_cache("last_7d", platform="google_ads")


def test_gaql_presets_and_normalization(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("META_VAULT_KEY", Fernet.generate_key().decode("ascii"))
    assert normalize_customer_id("344-566-7890") == "3445667890"

    q_camp = build_gaql_from_preset("campaign_performance", date_preset="last_7d")
    assert "FROM campaign" in q_camp
    assert "segments.date BETWEEN" in q_camp

    q_waste = build_gaql_from_preset("search_term_waste", date_preset="last_30d")
    assert "FROM search_term_view" in q_waste

    vault = TokenVault(db_path=tmp_path / "tokens.db")
    client = GoogleAdsClient(vault=vault)
    fake_rows = [
        {
            "campaign": {"id": "901", "name": "Search Core", "status": "ENABLED", "advertisingChannelType": "SEARCH"},
            "metrics": {
                "costMicros": "12500000",
                "averageCpc": "500000",
                "impressions": "1000",
                "clicks": "25",
                "ctr": 0.025,
                "conversions": 3.0,
                "searchImpressionShare": 0.72,
            },
        }
    ]
    with patch.object(client, "search", return_value=fake_rows):
        camps = client.get_campaigns("344-566-7890", date_preset="last_7d")
    assert len(camps) == 1
    assert camps[0]["spend"] == 12.5
    assert camps[0]["cpc"] == 0.5
    assert camps[0]["cpm"] == 12.5
    assert camps[0]["ctr"] == 2.5
    assert camps[0]["clicks"] == 25
    assert camps[0]["results"] == 3
    assert camps[0]["cost_per_result"] == 4.17

    fake_waste = [
        {
            "searchTermView": {"searchTerm": "free glass repair"},
            "campaign": {"name": "Search Core"},
            "adGroup": {"name": "Generic"},
            "metrics": {"clicks": "14", "costMicros": "42000000", "conversions": 0},
        }
    ]
    with patch.object(client, "search", return_value=fake_waste):
        waste = client.get_search_term_waste("344-566-7890", date_preset="last_30d")
    assert waste[0]["search_term"] == "free glass repair"
    assert waste[0]["spend"] == 42.0


def test_editor_csv_import_and_paused_export(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("META_VAULT_KEY", Fernet.generate_key().decode("ascii"))
    vault = TokenVault(db_path=tmp_path / "tokens.db")
    client = GoogleAdsClient(vault=vault)

    sample = "Campaign,Campaign Status,Campaign Type,Cost,Clicks,CTR,Conversions\nGlass Search,Enabled,Search,145.50,320,4.8%,18\nTotal: all,Enabled,Search,145.50,320,4.8%,18\n"
    imported = client.import_editor_csv(sample, "344-566-7890", client_slug="Alnozom Google")
    assert len(imported) == 1
    assert imported[0]["name"] == "Glass Search"
    assert imported[0]["spend"] == 145.5

    exported = client.export_editor_csv(imported)
    rows = list(csv.DictReader(io.StringIO(exported)))
    assert len(rows) == 1
    assert rows[0]["Campaign Status"] == "Paused"

    neg_csv = client.export_negative_keywords_csv([{"search_term": "cheap diy", "campaign": "Glass Search", "ad_group": "AG1"}])
    neg_rows = list(csv.DictReader(io.StringIO(neg_csv)))
    assert neg_rows[0]["Criterion Type"] == "Negative Exact"
    assert neg_rows[0]["Keyword"] == "cheap diy"


def test_cli_google_status_and_campaigns(tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.setenv("META_VAULT_KEY", Fernet.generate_key().decode("ascii"))
    from agent_marketer.cli import main

    vault = TokenVault(db_path=tmp_path / "meta_tokens.db")
    GoogleAdsClient(vault=vault).import_editor_csv(
        "Campaign,Campaign Status,Campaign Type,Cost,Clicks,CTR,Conversions\nCLI Test,Enabled,Search,20,10,5%,1",
        "9998887777",
        client_slug="CLI Co",
    )

    rc = main(["--workspace", str(tmp_path), "google", "status"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "9998887777" in out

    rc_camps = main(["--workspace", str(tmp_path), "google", "campaigns", "--account", "999-888-7777"])
    assert rc_camps == 0
    out_camps = capsys.readouterr().out
    assert "CLI Test" in out_camps


def test_token_vault_settings_encryption_and_masking(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", Fernet.generate_key().decode("ascii"))
    monkeypatch.setenv("GOOGLE_ADS_DEVELOPER_TOKEN", "env-dev-0000")
    vault = TokenVault(db_path=tmp_path / "meta_tokens.db")

    vault.set_setting("GOOGLE_ADS_DEVELOPER_TOKEN", "vault-dev-9876", category="google_ads", is_secret=True)
    vault.set_setting("GOOGLE_ADS_LOGIN_CUSTOMER_ID", "111-222-3333", category="google_ads", is_secret=False)

    assert vault.get_setting("GOOGLE_ADS_DEVELOPER_TOKEN") == "vault-dev-9876"
    assert vault.get_setting("GOOGLE_ADS_LOGIN_CUSTOMER_ID") == "111-222-3333"

    masked = vault.list_settings_masked(
        [("GOOGLE_ADS_DEVELOPER_TOKEN", True), ("GOOGLE_ADS_LOGIN_CUSTOMER_ID", False)]
    )
    assert masked["GOOGLE_ADS_DEVELOPER_TOKEN"]["source"] == "vault"
    assert masked["GOOGLE_ADS_DEVELOPER_TOKEN"]["masked"] == "••••9876"
    assert "vault-dev-9876" not in str(masked)
    assert masked["GOOGLE_ADS_LOGIN_CUSTOMER_ID"]["masked"] == "111-222-3333"

    audits = vault.recent_audit(limit=5)
    assert any(a["action"] == "setting_update" for a in audits)
    assert "vault-dev-9876" not in str(audits)


def test_google_ads_oauth_refresh_and_connection_test(tmp_path: Path, monkeypatch) -> None:
    import json
    from unittest.mock import MagicMock

    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", Fernet.generate_key().decode("ascii"))
    vault = TokenVault(db_path=tmp_path / "meta_tokens.db")
    vault.set_setting("GOOGLE_ADS_DEVELOPER_TOKEN", "dev-tok-1234", category="google_ads", is_secret=True)
    vault.set_setting("GOOGLE_ADS_CLIENT_ID", "cid-1", category="google_ads", is_secret=False)
    vault.set_setting("GOOGLE_ADS_CLIENT_SECRET", "csec-1", category="google_ads", is_secret=True)
    vault.set_setting("GOOGLE_ADS_REFRESH_TOKEN", "rtok-1", category="google_ads", is_secret=True)

    calls: list[str] = []

    def fake_urlopen(req, timeout=15):
        calls.append(req.full_url)
        resp = MagicMock()
        resp.__enter__.return_value = resp
        if "oauth2.googleapis.com/token" in req.full_url:
            resp.read.return_value = json.dumps({"access_token": "fresh-tok-xyz", "expires_in": 3600}).encode("utf-8")
        else:
            resp.read.return_value = json.dumps({"resourceNames": ["customers/3445667890"]}).encode("utf-8")
        return resp

    client = GoogleAdsClient(vault=vault)
    with patch("urllib.request.urlopen", side_effect=fake_urlopen):
        res1 = client.test_connection()
        res2 = client.test_connection()

    assert res1["ok"] is True
    assert res1["count"] == 1
    assert res2["ok"] is True
    # OAuth endpoint hit only once; second call uses encrypted cached token.
    assert sum(1 for u in calls if "oauth2.googleapis.com/token" in u) == 1

    from agent_marketer.integrations.meta_client import MetaGraphClient

    vault.set_setting("META_APP_SECRET", "meta-sec-abc", category="meta", is_secret=True)
    assert MetaGraphClient(vault=vault)._proof("tok-1") is not None


def test_sync_accessible_accounts_and_friendly_errors(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", Fernet.generate_key().decode("ascii"))
    vault = TokenVault(db_path=tmp_path / "meta_tokens.db")
    client = GoogleAdsClient(vault=vault)

    with (
        patch.object(client, "list_accessible_customer_ids", return_value=["1234567890", "3948181042"]),
        patch.object(
            client,
            "probe_account",
            side_effect=lambda cid, access_token=None: {"account_id": cid, "name": f"Acc {cid}", "currency": "USD", "time_zone": "UTC"},
        ),
    ):
        synced = client.sync_accessible_accounts(access_token="tok-1")

    assert len(synced) == 2
    stored_ids = {r["account_id"] for r in vault.list_status(platform="google_ads")}
    assert stored_ids == {"1234567890", "3948181042"}

    # Ensure synced placeholder ("oauth-vault") falls through to real cached OAuth access token.
    from datetime import datetime, timedelta, timezone

    vault.set_setting("GOOGLE_ADS_OAUTH_ACCESS_TOKEN", "real-oauth-tok", category="google_ads", is_secret=True)
    vault.set_setting("GOOGLE_ADS_OAUTH_EXPIRES_AT", (datetime.now(timezone.utc) + timedelta(minutes=30)).isoformat(), category="google_ads", is_secret=False)
    assert client._resolve_access_token("1234567890") == "real-oauth-tok"

    msg = GoogleAdsClient.friendly_error_message(RuntimeError("CLOUD_PROJECT_NOT_APPROVED_FOR_PRODUCTION"))
    assert "Test" in msg and "Editor CSV" in msg



