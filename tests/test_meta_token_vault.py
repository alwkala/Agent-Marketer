"""Unit tests for encrypted Meta TokenVault, CSRF OAuth state, and CapabilityProbe."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from agent_marketer.integrations.meta_credentials import MetaOAuthManager, probe_account
from agent_marketer.integrations.meta_token_vault import TokenVault


def test_token_vault_encrypts_and_audits_without_leaking_secret(tmp_path: Path) -> None:
    db_file = tmp_path / "tokens.db"
    vault = TokenVault(db_path=db_file, encryption_key="test-secret-key-for-fernet")
    raw_token = "EAAG_SUPER_SECRET_TOKEN_VALUE"

    vault.store_token(
        account_id="act_1702132926919975",
        access_token=raw_token,
        provider_type="partner_agency",
        scopes="ads_read,ads_management",
        page_id="100261266980530",
    )

    stored = vault.get_token("act_1702132926919975")
    assert stored is not None
    assert stored.access_token == raw_token
    assert stored.provider_type == "partner_agency"

    status = vault.list_status()
    assert len(status) == 1
    assert raw_token not in json.dumps(status)
    assert raw_token.encode("utf-8") not in db_file.read_bytes()


def test_oauth_state_csrf_validation(tmp_path: Path) -> None:
    vault = TokenVault(db_path=tmp_path / "tokens.db", encryption_key="test-key")
    oauth = MetaOAuthManager(vault=vault, app_id="111222333444555", app_secret="sec")

    url, state = oauth.create_login_url()
    assert "scope=ads_read" in url
    assert f"state={state}" in url
    assert oauth.verify_state(state) is True
    assert oauth.verify_state(state) is False  # single-use

    with pytest.raises(ValueError, match="Invalid or expired OAuth state"):
        oauth.exchange_code(code="abc", state="bad-state")


def test_capability_probe_success(tmp_path: Path) -> None:
    vault = TokenVault(db_path=tmp_path / "tokens.db", encryption_key="test-key")
    mock_resp = MagicMock()
    mock_resp.read.return_value = json.dumps(
        {"id": "act_1702132926919975", "name": "Ayman Abdel Maged", "currency": "EGP", "account_status": 1}
    ).encode("utf-8")
    mock_resp.__enter__.return_value = mock_resp

    with patch("urllib.request.urlopen", return_value=mock_resp):
        res = probe_account("1702132926919975", "tok", "partner_agency", vault=vault)

    assert res.ok is True
    assert res.account_id == "act_1702132926919975"
    assert res.currency == "EGP"
