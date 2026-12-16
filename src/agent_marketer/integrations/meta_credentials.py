"""Meta credential provider interface, capability probe, and OAuth MVP manager."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Literal, Protocol

from agent_marketer.integrations.meta_token_vault import TokenVault

ProviderType = Literal["system_user_token", "user_token", "partner_agency", "pipeboard", "adspirer"]

META_READ_SCOPES = "ads_read"
META_ADS_WRITE_SCOPES = "ads_read,ads_management,business_management,pages_show_list,pages_read_engagement,pages_manage_ads"
META_FULL_SCOPES = f"{META_ADS_WRITE_SCOPES},pages_manage_posts,instagram_basic,instagram_content_publish"


@dataclass(frozen=True)
class ProbeResult:
    """Result of a live read-only capability probe on a Meta ad account."""

    ok: bool
    account_id: str
    provider_type: str
    name: str | None = None
    currency: str | None = None
    account_status: int | None = None
    error: str | None = None


class MetaCredentialProvider(Protocol):
    """Unified credential resolution interface for Meta Ads."""

    provider_type: ProviderType

    def get_access_token(self, account_id: str) -> str | None: ...


class VaultCredentialProvider:
    """Resolves encrypted credentials from TokenVault."""

    def __init__(self, vault: TokenVault, provider_type: ProviderType = "partner_agency") -> None:
        self.vault = vault
        self.provider_type = provider_type

    def get_access_token(self, account_id: str) -> str | None:
        record = self.vault.get_token(account_id)
        return record.access_token if record else None


def compute_appsecret_proof(access_token: str, app_secret: str | None = None) -> str | None:
    """Compute HMAC-SHA256 appsecret_proof when META_APP_SECRET is configured."""
    secret = (app_secret if app_secret is not None else os.getenv("META_APP_SECRET", "")).strip()
    if not secret:
        return None
    return hmac.new(secret.encode("utf-8"), access_token.encode("utf-8"), hashlib.sha256).hexdigest()


def probe_account(account_id: str, access_token: str, provider_type: str, vault: TokenVault | None = None) -> ProbeResult:
    """Run a read-only capability probe against Meta Graph API v21.0."""
    norm_id = account_id if account_id.startswith("act_") else f"act_{account_id}"
    params: dict[str, str] = {"fields": "name,account_status,currency", "access_token": access_token}
    secret = vault.get_setting("META_APP_SECRET") if vault else None
    proof = compute_appsecret_proof(access_token, secret or None)
    if proof:
        params["appsecret_proof"] = proof
    url = f"https://graph.facebook.com/v21.0/{norm_id}?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        result = ProbeResult(
            ok=True,
            account_id=norm_id,
            provider_type=provider_type,
            name=data.get("name"),
            currency=data.get("currency"),
            account_status=data.get("account_status"),
        )
        if vault:
            vault.record_probe(norm_id, provider_type, f"ok:currency={result.currency}")
        return result
    except Exception as exc:
        if vault:
            vault.record_probe(norm_id, provider_type, f"error:{type(exc).__name__}")
        return ProbeResult(ok=False, account_id=norm_id, provider_type=provider_type, error=str(exc))


class MetaOAuthManager:
    """Handles Facebook Login for Business OAuth 2.0 MVP (ads_read by default)."""

    def __init__(
        self,
        vault: TokenVault,
        app_id: str | None = None,
        app_secret: str | None = None,
        redirect_uri: str | None = None,
        scopes: str = META_READ_SCOPES,
    ) -> None:
        self.vault = vault
        self.app_id = (app_id or vault.get_setting("META_APP_ID", "1824459495493006")).strip()
        self.app_secret = (app_secret or vault.get_setting("META_APP_SECRET")).strip()
        bridge = vault.get_setting("OAUTH_BRIDGE_BASE_URL").rstrip("/")
        default_redir = f"{bridge}/auth/meta/callback" if bridge else "https://alwkala.com/auth/meta/callback"
        self.redirect_uri = (redirect_uri or vault.get_setting("META_REDIRECT_URI", default_redir)).strip()
        self.scopes = scopes
        self._pending_states: set[str] = set()

    def create_login_url(self) -> tuple[str, str]:
        """Generate an OAuth authorization URL and CSRF state token."""
        state = secrets.token_urlsafe(24)
        self._pending_states.add(state)
        query = urllib.parse.urlencode(
            {
                "client_id": self.app_id,
                "redirect_uri": self.redirect_uri,
                "state": state,
                "scope": self.scopes,
                "response_type": "code",
            }
        )
        return f"https://www.facebook.com/v21.0/dialog/oauth?{query}", state

    def verify_state(self, state: str) -> bool:
        """Consume and validate a CSRF state token."""
        if state in self._pending_states:
            self._pending_states.remove(state)
            return True
        return False

    def exchange_code(self, code: str, state: str) -> list[str]:
        """Exchange authorization code for a Long-Lived Token and store linked ad accounts."""
        if not self.verify_state(state):
            raise ValueError("Invalid or expired OAuth state.")
        if not self.app_secret:
            raise ValueError("META_APP_SECRET is required to exchange OAuth codes.")

        token_url = "https://graph.facebook.com/v21.0/oauth/access_token?" + urllib.parse.urlencode(
            {
                "client_id": self.app_id,
                "redirect_uri": self.redirect_uri,
                "client_secret": self.app_secret,
                "code": code,
            }
        )
        with urllib.request.urlopen(token_url, timeout=20) as resp:
            short_data = json.loads(resp.read().decode("utf-8"))
        short_token = short_data["access_token"]

        long_url = "https://graph.facebook.com/v21.0/oauth/access_token?" + urllib.parse.urlencode(
            {
                "grant_type": "fb_exchange_token",
                "client_id": self.app_id,
                "client_secret": self.app_secret,
                "fb_exchange_token": short_token,
            }
        )
        with urllib.request.urlopen(long_url, timeout=20) as resp:
            long_data = json.loads(resp.read().decode("utf-8"))
        long_token = long_data["access_token"]
        expires_in = int(long_data.get("expires_in", 60 * 24 * 3600))
        expires_at = (datetime.now(timezone.utc) + timedelta(seconds=expires_in)).isoformat()

        accounts_url = "https://graph.facebook.com/v21.0/me/adaccounts?" + urllib.parse.urlencode(
            {"fields": "id,name", "access_token": long_token}
        )
        with urllib.request.urlopen(accounts_url, timeout=20) as resp:
            accounts = json.loads(resp.read().decode("utf-8")).get("data", [])

        stored_ids: list[str] = []
        for acc in accounts:
            acc_id = acc["id"]
            self.vault.store_token(
                account_id=acc_id,
                access_token=long_token,
                provider_type="user_token",
                scopes=self.scopes,
                expires_at=expires_at,
            )
            stored_ids.append(acc_id)
        return stored_ids

    @staticmethod
    def discover_pages(access_token: str, app_secret: str | None = None) -> list[dict[str, object]]:
        """List accessible Facebook Pages and linked Instagram Business Accounts."""
        params: dict[str, str] = {
            "fields": "id,name,instagram_business_account{id,username}",
            "access_token": access_token,
        }
        proof = compute_appsecret_proof(access_token, app_secret)
        if proof:
            params["appsecret_proof"] = proof
        url = "https://graph.facebook.com/v21.0/me/accounts?" + urllib.parse.urlencode(params)
        with urllib.request.urlopen(url, timeout=20) as resp:
            return list(json.loads(resp.read().decode("utf-8")).get("data", []))
