"""Unit tests for MetaGraphClient, appsecret_proof, expires_soon, and portfolio sweep."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import MagicMock, patch

from agent_marketer.integrations.meta_client import MetaGraphClient
from agent_marketer.integrations.meta_credentials import compute_appsecret_proof
from agent_marketer.integrations.meta_token_vault import TokenVault


def test_appsecret_proof_computation() -> None:
    proof = compute_appsecret_proof("tok123", "sec456")
    assert proof is not None and len(proof) == 64
    assert compute_appsecret_proof("tok123", "") is None


def test_token_vault_expires_soon_flag(tmp_path: Path) -> None:
    vault = TokenVault(db_path=tmp_path / "tokens.db", encryption_key="test-key")
    soon = (datetime.now(timezone.utc) + timedelta(days=3)).isoformat()
    far = (datetime.now(timezone.utc) + timedelta(days=30)).isoformat()

    vault.store_token("act_1", "t1", "user_token", expires_at=soon, client_slug="Client Soon")
    vault.store_token("act_2", "t2", "user_token", expires_at=far, client_slug="Client Far")

    statuses = {row["account_id"]: row for row in vault.list_status()}
    assert statuses["act_1"]["expires_soon"] is True
    assert statuses["act_2"]["expires_soon"] is False


def test_sync_portfolio_and_sweep(tmp_path: Path) -> None:
    vault = TokenVault(db_path=tmp_path / "tokens.db", encryption_key="test-key")
    client = MetaGraphClient(vault=vault, app_secret="sec")

    def fake_urlopen(url: str, timeout: int = 20):
        resp = MagicMock()
        resp.headers = {"X-App-Usage": '{"call_count": 5}'}
        resp.__enter__.return_value = resp
        if "owned_ad_accounts" in url:
            resp.read.return_value = json.dumps({"data": [{"id": "act_100", "name": "Client A", "currency": "EGP", "account_status": 1}]}).encode()
        elif "client_ad_accounts" in url:
            resp.read.return_value = json.dumps({"data": [{"id": "act_200", "name": "Client B", "currency": "USD", "account_status": 1}]}).encode()
        elif "/insights" in url:
            if "level=campaign" in url:
                resp.read.return_value = json.dumps({
                    "data": [
                        {
                            "campaign_id": "camp_1",
                            "spend": "90.00",
                            "impressions": "5000",
                            "clicks": "120",
                            "ctr": "2.4",
                            "cpc": "0.75",
                            "cpm": "18.00",
                            "actions": [{"action_type": "lead", "value": "6"}],
                        }
                    ]
                }).encode()
            elif "level=ad" in url:
                resp.read.return_value = json.dumps({
                    "data": [
                        {
                            "ad_id": "ad_1",
                            "spend": "40.00",
                            "impressions": "2000",
                            "clicks": "50",
                            "ctr": "2.5",
                            "cpc": "0.80",
                            "cpm": "20.00",
                            "frequency": "1.5",
                            "actions": [{"action_type": "purchase", "value": "2"}],
                        }
                    ]
                }).encode()
            else:
                resp.read.return_value = json.dumps({
                    "data": [
                        {
                            "spend": "150.00",
                            "impressions": "10000",
                            "clicks": "250",
                            "ctr": "2.5",
                            "cpc": "0.60",
                            "cpm": "15.00",
                            "frequency": "4.6",
                            "actions": [{"action_type": "lead", "value": "10"}],
                        }
                    ]
                }).encode()
        elif "/campaigns" in url:
            resp.read.return_value = json.dumps({
                "data": [{"id": "camp_1", "name": "Lead Gen", "effective_status": "ACTIVE"}]
            }).encode()
        elif "/ads" in url:
            resp.read.return_value = json.dumps({
                "data": [{"id": "ad_1", "name": "Video Hook", "effective_status": "ACTIVE"}]
            }).encode()
        else:
            resp.read.return_value = json.dumps({"id": "act_100", "name": "Client A", "currency": "EGP", "account_status": 1, "spend_cap": "0"}).encode()
        return resp

    with patch("urllib.request.urlopen", side_effect=fake_urlopen):
        synced = client.sync_portfolio_accounts("935602326507574", "sys-tok")
        assert len(synced) == 2
        sweep = client.sweep_portfolio(date_preset="last_7d")
        assert len(sweep) == 2
        assert sweep[0]["fatigue_warning"] is True
        assert sweep[0]["results"] == 10
        assert sweep[0]["result_type"] == "lead"
        assert sweep[0]["cost_per_result"] == 15.0
        assert sweep[0]["cpc"] == 0.6
        assert sweep[0]["cpm"] == 15.0
        assert client.last_usage["X-App-Usage"]["call_count"] == 5

        camps = client.get_campaigns_with_insights("act_100", date_preset="last_7d")
        assert len(camps) == 1
        assert camps[0]["results"] == 6
        assert camps[0]["cost_per_result"] == 15.0
        assert camps[0]["cpc"] == 0.75
        assert camps[0]["cpm"] == 18.0

        ads = client.get_ads_with_insights("act_100", "camp_1", date_preset="last_7d")
        assert len(ads) == 1
        assert ads[0]["results"] == 2
        assert ads[0]["result_type"] == "purchase"
        assert ads[0]["cost_per_result"] == 20.0
        assert ads[0]["cpc"] == 0.8
        assert ads[0]["cpm"] == 20.0


def test_objective_aware_messaging_results_currency_and_adsets(tmp_path: Path) -> None:
    vault = TokenVault(db_path=tmp_path / "tokens.db", encryption_key="test-key")
    vault.store_token("act_1693", "tok-1693", "user_token", client_slug="PapaGendo_Fawry", platform="meta")
    client = MetaGraphClient(vault=vault, app_secret="sec")

    def fake_urlopen(url: str, timeout: int = 20):
        resp = MagicMock()
        resp.headers = {"X-App-Usage": '{"call_count": 12}'}
        resp.__enter__.return_value = resp
        if "/campaigns" in url:
            resp.read.return_value = json.dumps({
                "data": [
                    {
                        "id": "camp_msg",
                        "name": "PG_DonutCoffee_Messages",
                        "effective_status": "PAUSED",
                        "objective": "OUTCOME_ENGAGEMENT",
                        "adsets": {
                            "data": [
                                {"id": "set_1", "optimization_goal": "CONVERSATIONS", "daily_budget": "25000", "effective_status": "ACTIVE"}
                            ]
                        },
                    }
                ]
            }).encode()
        elif "/adsets" in url:
            resp.read.return_value = json.dumps({
                "data": [
                    {
                        "id": "set_1",
                        "name": "Damietta Messages",
                        "effective_status": "ACTIVE",
                        "daily_budget": "25000",
                        "optimization_goal": "CONVERSATIONS",
                        "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
                    }
                ]
            }).encode()
        elif "/insights" in url:
            if "level=campaign" in url:
                resp.read.return_value = json.dumps({
                    "data": [
                        {
                            "campaign_id": "camp_msg",
                            "spend": "777.70",
                            "impressions": "21778",
                            "reach": "10092",
                            "clicks": "972",
                            "ctr": "4.49",
                            "cpc": "0.80",
                            "cpm": "35.71",
                            "frequency": "2.16",
                            "actions": [
                                {"action_type": "lead", "value": "2"},
                                {"action_type": "onsite_conversion.messaging_conversation_started_7d", "value": "75"},
                            ],
                        }
                    ]
                }).encode()
            else:
                resp.read.return_value = json.dumps({
                    "data": [
                        {
                            "adset_id": "set_1",
                            "spend": "777.70",
                            "impressions": "21778",
                            "reach": "10092",
                            "clicks": "972",
                            "ctr": "4.49",
                            "frequency": "2.16",
                            "actions": [
                                {"action_type": "lead", "value": "2"},
                                {"action_type": "onsite_conversion.messaging_conversation_started_7d", "value": "75"},
                            ],
                        }
                    ]
                }).encode()
        else:
            resp.read.return_value = json.dumps({
                "id": "act_1693",
                "name": "PapaGendo_Fawry",
                "account_status": 1,
                "disable_reason": 0,
                "currency": "EGP",
                "timezone_name": "Africa/Cairo",
                "balance": "211340",
                "amount_spent": "150000",
                "spend_cap": "0",
                "funding_source_details": {"display_string": "Available funds (2,113.40 EGP)"},
            }).encode()
        return resp

    with patch("urllib.request.urlopen", side_effect=fake_urlopen):
        info = client.probe("act_1693")
        assert info["balance_major"] == 2113.4
        assert info["amount_spent_major"] == 1500.0
        assert info["remaining_cap"] is None
        assert info["account_status_label"] == "نشط"
        assert "2,113.40" in info["funding_display"]
        assert client._minor_to_major("5000", "JPY") == 5000.0

        camps = client.get_campaigns_with_insights("act_1693", date_preset="last_7d")
        assert len(camps) == 1
        assert camps[0]["results"] == 75
        assert camps[0]["result_type"] == "onsite_conversion.messaging_conversation_started_7d"
        assert camps[0]["result_label"] == "محادثات رسائل"
        assert camps[0]["cost_per_result"] == 10.37
        assert camps[0]["reach"] == 10092
        assert camps[0]["budget_mode"] == "ABO"
        assert camps[0]["abo_daily_budget"] == 250.0

        adsets = client.get_adsets_with_insights("act_1693", "camp_msg", date_preset="last_7d", objective="OUTCOME_ENGAGEMENT")
        assert len(adsets) == 1
        assert adsets[0]["results"] == 75
        assert adsets[0]["daily_budget"] == 250.0

