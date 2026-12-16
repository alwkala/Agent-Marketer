"""FastAPI OAuth 2.0 routes for Google Ads (/auth/google/login, /callback, /status)."""

from __future__ import annotations

import base64
import json
import secrets
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from agent_marketer.integrations.google_ads_client import GoogleAdsClient
from agent_marketer.integrations.meta_token_vault import TokenVault

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_ADS_SCOPE = "https://www.googleapis.com/auth/adwords"


class GoogleOAuthManager:
    """Handles Google Ads OAuth 2.0 Web Server flow backed by TokenVault with optional domain bridge."""

    def __init__(self, vault: TokenVault) -> None:
        self.vault = vault
        self._pending_states: set[str] = set()

    def _client_config(self, fallback_redirect: str = "") -> tuple[str, str, str]:
        client_id = self.vault.get_setting("GOOGLE_ADS_CLIENT_ID")
        client_secret = self.vault.get_setting("GOOGLE_ADS_CLIENT_SECRET")
        explicit_redir = self.vault.get_setting("GOOGLE_ADS_REDIRECT_URI")
        if explicit_redir:
            redirect_uri = explicit_redir
        else:
            bridge = self.vault.get_setting("OAUTH_BRIDGE_BASE_URL").rstrip("/")
            redirect_uri = f"{bridge}/auth/google/callback" if bridge else fallback_redirect
        return client_id, client_secret, redirect_uri

    def create_login_url(self, fallback_redirect: str = "") -> tuple[str, str]:
        client_id, client_secret, redirect_uri = self._client_config(fallback_redirect)
        if not client_id or not client_secret:
            raise ValueError("يجب ضبط GOOGLE_ADS_CLIENT_ID و GOOGLE_ADS_CLIENT_SECRET في إعدادات النظام أولاً.")
        if not redirect_uri:
            raise ValueError("تعذر تحديد Redirect URI.")

        nonce = secrets.token_urlsafe(20)
        self._pending_states.add(nonce)
        # Encode local callback target when using an external agency bridge domain.
        if fallback_redirect and redirect_uri != fallback_redirect:
            payload = json.dumps({"n": nonce, "cb": fallback_redirect}, separators=(",", ":")).encode("utf-8")
            state = base64.urlsafe_b64encode(payload).decode("ascii").rstrip("=")
        else:
            state = nonce

        query = urllib.parse.urlencode(
            {
                "client_id": client_id,
                "redirect_uri": redirect_uri,
                "response_type": "code",
                "scope": GOOGLE_ADS_SCOPE,
                "access_type": "offline",
                "prompt": "consent",
                "include_granted_scopes": "true",
                "state": state,
            }
        )
        return f"{GOOGLE_AUTH_URL}?{query}", state

    def verify_state(self, state: str) -> bool:
        if state in self._pending_states:
            self._pending_states.remove(state)
            return True
        try:
            padded = state + "=" * (-len(state) % 4)
            data = json.loads(base64.urlsafe_b64decode(padded).decode("utf-8"))
            nonce = str(data.get("n") or "")
            if nonce and nonce in self._pending_states:
                self._pending_states.remove(nonce)
                return True
        except Exception:
            pass
        return False

    def exchange_code(self, code: str, state: str, fallback_redirect: str = "") -> dict[str, Any]:
        if not self.verify_state(state):
            raise ValueError("رمز التحقق (state) غير صالح أو منتهي الصلاحية.")
        client_id, client_secret, redirect_uri = self._client_config(fallback_redirect)
        if not client_id or not client_secret:
            raise ValueError("GOOGLE_ADS_CLIENT_ID و GOOGLE_ADS_CLIENT_SECRET مطلوبان.")

        body = urllib.parse.urlencode(
            {
                "code": code,
                "client_id": client_id,
                "client_secret": client_secret,
                "redirect_uri": redirect_uri,
                "grant_type": "authorization_code",
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            GOOGLE_TOKEN_URL,
            data=body,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"فشل تبادل رمز Google OAuth: {err_body or exc.code}") from exc

        access_tok = str(data.get("access_token") or "").strip()
        refresh_tok = str(data.get("refresh_token") or "").strip()
        if not access_tok:
            raise RuntimeError("استجابة Google OAuth لم تتضمن access_token.")

        expires_in = max(120, int(data.get("expires_in", 3600) or 3600) - 120)
        exp_iso = (datetime.now(timezone.utc) + timedelta(seconds=expires_in)).isoformat()
        self.vault.set_setting("GOOGLE_ADS_OAUTH_ACCESS_TOKEN", access_tok, category="google_ads", is_secret=True)
        self.vault.set_setting("GOOGLE_ADS_OAUTH_EXPIRES_AT", exp_iso, category="google_ads", is_secret=False)
        if refresh_tok:
            self.vault.set_setting("GOOGLE_ADS_REFRESH_TOKEN", refresh_tok, category="google_ads", is_secret=True)

        synced_accounts = 0
        sync_note = ""
        try:
            if self.vault.get_setting("GOOGLE_ADS_DEVELOPER_TOKEN"):
                synced = GoogleAdsClient(vault=self.vault).sync_accessible_accounts(access_token=access_tok)
                synced_accounts = len(synced)
        except Exception as exc:
            sync_note = GoogleAdsClient.friendly_error_message(exc)

        return {
            "ok": True,
            "has_refresh_token": bool(refresh_tok or self.vault.get_setting("GOOGLE_ADS_REFRESH_TOKEN")),
            "synced_accounts": synced_accounts,
            "sync_note": sync_note,
        }


def create_google_oauth_router(vault: TokenVault) -> APIRouter:
    """Create FastAPI APIRouter for Google Ads OAuth 2.0."""
    router = APIRouter(prefix="/auth/google", tags=["google-oauth"])
    manager = GoogleOAuthManager(vault=vault)

    @router.get("/login", response_model=None)
    def google_login(request: Request) -> RedirectResponse | HTMLResponse:
        fallback_redirect = str(request.url_for("google_callback"))
        try:
            url, _ = manager.create_login_url(fallback_redirect=fallback_redirect)
        except ValueError as exc:
            return HTMLResponse(
                "<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta charset='utf-8'>"
                "<title>إعداد Google OAuth مطلوب</title></head>"
                "<body style='font-family:Cairo,sans-serif;background:#f8fafc;display:grid;place-items:center;min-height:100vh;margin:0;'>"
                "<div style='background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:28px;max-width:480px;text-align:center;'>"
                "<h2 style='margin-top:0;color:#b91c1c;'>إعداد <bdi dir='ltr'>Google OAuth</bdi> غير مكتمل</h2>"
                f"<p style='color:#475569;line-height:1.7;'>{exc}</p>"
                "<p style='color:#64748b;font-size:13px;'>أدخل <bdi dir='ltr'>OAuth Client ID</bdi> و<bdi dir='ltr'>OAuth Client Secret</bdi> في تبويب <bdi dir='ltr'>Google Ads</bdi> واضغط <strong>حفظ</strong> أولاً.</p>"
                "<a href='/ui' style='display:inline-block;margin-top:12px;background:#dc2626;color:#fff;padding:10px 18px;border-radius:9px;text-decoration:none;font-weight:700;'>العودة إلى الإعدادات</a>"
                "</div></body></html>",
                status_code=400,
            )
        return RedirectResponse(url=url)

    @router.get("/callback", name="google_callback", response_class=HTMLResponse)
    def google_callback(
        request: Request,
        code: str = Query(default=""),
        state: str = Query(default=""),
        error: str = Query(default=""),
    ) -> HTMLResponse:
        if error:
            raise HTTPException(status_code=400, detail=f"Google OAuth error: {error}")
        if not code or not state:
            raise HTTPException(status_code=400, detail="Missing code or state")
        fallback_redirect = str(request.url_for("google_callback"))
        try:
            res = manager.exchange_code(code, state, fallback_redirect=fallback_redirect)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except RuntimeError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

        synced = int(res.get("synced_accounts") or 0)
        sync_note = str(res.get("sync_note") or "")
        ref_note = "تم حفظ Refresh Token للتجديد التلقائي." if res.get("has_refresh_token") else "تم حفظ Access Token."
        extra = f"<p style='color:#166534;font-weight:700;'>تم اكتشاف ومزامنة {synced} حساباً تلقائياً.</p>" if synced else (f"<p style='color:#92400e;font-size:13px;'>{sync_note}</p>" if sync_note else "")
        return HTMLResponse(
            "<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta charset='utf-8'>"
            "<meta http-equiv='refresh' content='2;url=/ui'>"
            "<title>Google OAuth</title></head>"
            "<body style='font-family:Cairo,sans-serif;background:#f8fafc;display:grid;place-items:center;min-height:100vh;margin:0;'>"
            "<div style='background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:28px;max-width:460px;text-align:center;'>"
            "<h2 style='margin-top:0;color:#166534;'>تم ربط Google Ads بنجاح</h2>"
            f"<p style='color:#475569;'>{ref_note}</p>{extra}"
            "<a href='/ui' style='display:inline-block;margin-top:12px;background:#dc2626;color:#fff;padding:10px 18px;border-radius:9px;text-decoration:none;font-weight:700;'>العودة إلى لوحة التحكم</a>"
            "</div></body></html>"
        )

    @router.get("/status")
    def google_oauth_status() -> dict[str, Any]:
        return {
            "has_client_id": bool(vault.get_setting("GOOGLE_ADS_CLIENT_ID")),
            "has_developer_token": bool(vault.get_setting("GOOGLE_ADS_DEVELOPER_TOKEN")),
            "has_refresh_token": bool(vault.get_setting("GOOGLE_ADS_REFRESH_TOKEN")),
        }

    return router
