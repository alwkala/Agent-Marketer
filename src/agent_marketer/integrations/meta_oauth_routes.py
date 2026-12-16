"""FastAPI routes for Meta OAuth MVP and token status."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse

from agent_marketer.integrations.meta_credentials import MetaOAuthManager
from agent_marketer.integrations.meta_token_vault import TokenVault


def create_meta_oauth_router(vault: TokenVault | None = None, oauth: MetaOAuthManager | None = None) -> APIRouter:
    """Create FastAPI router for /auth/meta/* endpoints."""
    router = APIRouter(prefix="/auth/meta", tags=["meta-oauth"])
    _vault = vault or TokenVault()
    _oauth = oauth or MetaOAuthManager(_vault)

    @router.get("/login")
    def meta_login() -> RedirectResponse:
        url, _ = _oauth.create_login_url()
        return RedirectResponse(url=url)

    @router.get("/callback")
    def meta_callback(code: str, state: str) -> dict[str, object]:
        try:
            accounts = _oauth.exchange_code(code=code, state=state)
            return {"status": "connected", "accounts": accounts}
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @router.get("/status")
    def meta_status() -> dict[str, object]:
        return {"accounts": _vault.list_status()}

    return router
