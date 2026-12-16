"""Encrypted multi-tenant Meta token storage and audit log."""

from __future__ import annotations

import base64
import hashlib
import json
import os
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from cryptography.fernet import Fernet

from agent_marketer.integrations.env_loader import load_repo_env


@dataclass(frozen=True)
class StoredMetaToken:
    """Metadata and decrypted token for a Meta ad account."""

    account_id: str
    page_id: str | None
    provider_type: str
    access_token: str
    scopes: str
    expires_at: str | None
    updated_at: str
    client_slug: str | None = None
    platform: str = "meta"


def _derive_fernet(key: str | None = None) -> Fernet:
    load_repo_env()
    raw = (key or os.getenv("TOKEN_ENCRYPTION_KEY") or os.getenv("META_VAULT_KEY") or "").strip()
    if not raw:
        raise ValueError("TOKEN_ENCRYPTION_KEY must be set outside the repository.")
    try:
        return Fernet(raw.encode("utf-8"))
    except Exception:
        digest = hashlib.sha256(raw.encode("utf-8")).digest()
        return Fernet(base64.urlsafe_b64encode(digest))


class TokenVault:
    """SQLite-backed encrypted token vault with audit logging."""

    def __init__(self, db_path: str | Path = "data/meta_tokens.db", encryption_key: str | None = None) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._fernet = _derive_fernet(encryption_key)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS meta_tokens (
                    account_id TEXT PRIMARY KEY,
                    platform TEXT NOT NULL DEFAULT 'meta',
                    client_slug TEXT,
                    page_id TEXT,
                    provider_type TEXT NOT NULL,
                    encrypted_token BLOB NOT NULL,
                    scopes TEXT NOT NULL DEFAULT '',
                    expires_at TEXT,
                    updated_at TEXT NOT NULL
                )
                """
            )
            cols = {row[1] for row in conn.execute("PRAGMA table_info(meta_tokens)").fetchall()}
            if "client_slug" not in cols:
                conn.execute("ALTER TABLE meta_tokens ADD COLUMN client_slug TEXT")
            if "platform" not in cols:
                conn.execute("ALTER TABLE meta_tokens ADD COLUMN platform TEXT NOT NULL DEFAULT 'meta'")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS meta_token_audit (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    account_id TEXT NOT NULL,
                    platform TEXT NOT NULL DEFAULT 'meta',
                    action TEXT NOT NULL,
                    provider_type TEXT NOT NULL,
                    detail TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                )
                """
            )
            audit_cols = {row[1] for row in conn.execute("PRAGMA table_info(meta_token_audit)").fetchall()}
            if "platform" not in audit_cols:
                conn.execute("ALTER TABLE meta_token_audit ADD COLUMN platform TEXT NOT NULL DEFAULT 'meta'")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS meta_sweep_cache (
                    account_id TEXT NOT NULL,
                    date_preset TEXT NOT NULL,
                    platform TEXT NOT NULL DEFAULT 'meta',
                    payload_json TEXT NOT NULL,
                    cached_at TEXT NOT NULL,
                    PRIMARY KEY (account_id, date_preset)
                )
                """
            )
            cache_cols = {row[1] for row in conn.execute("PRAGMA table_info(meta_sweep_cache)").fetchall()}
            if "platform" not in cache_cols:
                conn.execute("ALTER TABLE meta_sweep_cache ADD COLUMN platform TEXT NOT NULL DEFAULT 'meta'")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS provider_settings (
                    setting_key TEXT PRIMARY KEY,
                    category TEXT NOT NULL DEFAULT 'general',
                    encrypted_value BLOB NOT NULL,
                    is_secret INTEGER NOT NULL DEFAULT 1,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS google_campaign_drafts (
                    draft_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    plan_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS ai_request_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    provider TEXT NOT NULL,
                    model TEXT NOT NULL,
                    task TEXT NOT NULL DEFAULT 'general',
                    status TEXT NOT NULL,
                    prompt_tokens INTEGER NOT NULL DEFAULT 0,
                    completion_tokens INTEGER NOT NULL DEFAULT 0,
                    latency_ms INTEGER NOT NULL DEFAULT 0,
                    detail TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_meta_tokens_platform ON meta_tokens(platform, updated_at DESC)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_meta_token_audit_platform ON meta_token_audit(platform, id DESC)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_sweep_cache_preset_platform ON meta_sweep_cache(date_preset, platform)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_provider_settings_category ON provider_settings(category)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_google_drafts_updated ON google_campaign_drafts(updated_at DESC)")

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    def store_token(
        self,
        account_id: str,
        access_token: str,
        provider_type: str,
        scopes: str = "ads_read",
        page_id: str | None = None,
        expires_at: str | None = None,
        client_slug: str | None = None,
        platform: str = "meta",
    ) -> None:
        """Encrypt and persist a token for an ad account."""
        now = self._now_iso()
        if expires_at is None and provider_type == "user_token":
            expires_at = (datetime.now(timezone.utc) + timedelta(days=60)).isoformat()
        encrypted = self._fernet.encrypt(access_token.encode("utf-8"))
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO meta_tokens (account_id, platform, client_slug, page_id, provider_type, encrypted_token, scopes, expires_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(account_id) DO UPDATE SET
                    platform=excluded.platform,
                    client_slug=COALESCE(excluded.client_slug, meta_tokens.client_slug),
                    page_id=COALESCE(excluded.page_id, meta_tokens.page_id),
                    provider_type=excluded.provider_type,
                    encrypted_token=excluded.encrypted_token,
                    scopes=excluded.scopes,
                    expires_at=excluded.expires_at,
                    updated_at=excluded.updated_at
                """,
                (account_id, platform, client_slug, page_id, provider_type, encrypted, scopes, expires_at, now),
            )
            conn.execute(
                "INSERT INTO meta_token_audit (account_id, platform, action, provider_type, detail, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (account_id, platform, "store", provider_type, f"scopes={scopes}", now),
            )

    def get_token(self, account_id: str) -> StoredMetaToken | None:
        """Retrieve and decrypt a token for an ad account."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT account_id, page_id, provider_type, encrypted_token, scopes, expires_at, updated_at, client_slug, platform FROM meta_tokens WHERE account_id = ?",
                (account_id,),
            ).fetchone()
            if not row:
                return None
            decrypted = self._fernet.decrypt(row[3]).decode("utf-8")
            conn.execute(
                "INSERT INTO meta_token_audit (account_id, platform, action, provider_type, detail, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (account_id, row[8], "resolve", row[2], "ok", self._now_iso()),
            )
        return StoredMetaToken(
            account_id=row[0],
            page_id=row[1],
            provider_type=row[2],
            access_token=decrypted,
            scopes=row[4],
            expires_at=row[5],
            updated_at=row[6],
            client_slug=row[7],
            platform=row[8],
        )

    @staticmethod
    def _is_expiring_soon(expires_at: str | None, days: int = 7) -> bool:
        if not expires_at:
            return False
        try:
            exp = datetime.fromisoformat(expires_at)
            if exp.tzinfo is None:
                exp = exp.replace(tzinfo=timezone.utc)
            return exp <= datetime.now(timezone.utc) + timedelta(days=days)
        except ValueError:
            return False

    def list_status(self, platform: str | None = None) -> list[dict[str, str | bool | None]]:
        """Return non-secret status metadata for stored accounts, optionally filtered by platform."""
        with self._connect() as conn:
            if platform:
                rows = conn.execute(
                    "SELECT account_id, client_slug, page_id, provider_type, scopes, expires_at, updated_at, platform FROM meta_tokens WHERE platform = ? ORDER BY updated_at DESC",
                    (platform,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT account_id, client_slug, page_id, provider_type, scopes, expires_at, updated_at, platform FROM meta_tokens ORDER BY updated_at DESC"
                ).fetchall()
        return [
            {
                "account_id": r[0],
                "client_slug": r[1],
                "page_id": r[2],
                "provider_type": r[3],
                "scopes": r[4],
                "expires_at": r[5],
                "expires_soon": self._is_expiring_soon(r[5]),
                "updated_at": r[6],
                "platform": r[7],
            }
            for r in rows
        ]

    def record_probe(self, account_id: str, provider_type: str, detail: str, platform: str = "meta") -> None:
        """Record a capability probe result without storing any secrets."""
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO meta_token_audit (account_id, platform, action, provider_type, detail, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (account_id, platform, "probe", provider_type, detail, self._now_iso()),
            )

    def recent_audit(self, limit: int = 6, platform: str | None = None) -> list[dict[str, str]]:
        """Return recent non-secret audit events for the dashboard activity feed."""
        with self._connect() as conn:
            if platform:
                rows = conn.execute(
                    "SELECT account_id, action, provider_type, detail, created_at, platform FROM meta_token_audit WHERE action != 'resolve' AND platform = ? ORDER BY id DESC LIMIT ?",
                    (platform, max(1, min(limit, 50))),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT account_id, action, provider_type, detail, created_at, platform FROM meta_token_audit WHERE action != 'resolve' ORDER BY id DESC LIMIT ?",
                    (max(1, min(limit, 50)),),
                ).fetchall()
                if not rows:
                    rows = conn.execute(
                        "SELECT account_id, action, provider_type, detail, created_at, platform FROM meta_token_audit ORDER BY id DESC LIMIT ?",
                        (max(1, min(limit, 50)),),
                    ).fetchall()
        return [
            {
                "account_id": str(r[0]),
                "action": str(r[1]),
                "provider_type": str(r[2]),
                "detail": str(r[3]),
                "created_at": str(r[4]),
                "platform": str(r[5]),
            }
            for r in rows
        ]

    def save_sweep_cache(self, date_preset: str, rows: list[dict[str, object]], platform: str = "meta") -> None:
        """Persist latest portfolio sweep snapshot in SQLite for fast UI reads."""
        now = self._now_iso()
        with self._connect() as conn:
            for row in rows:
                acc_id = str(row.get("account_id") or "")
                if not acc_id:
                    continue
                conn.execute(
                    """
                    INSERT INTO meta_sweep_cache (account_id, date_preset, platform, payload_json, cached_at)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(account_id, date_preset) DO UPDATE SET
                        platform=excluded.platform,
                        payload_json=excluded.payload_json,
                        cached_at=excluded.cached_at
                    """,
                    (acc_id, date_preset, platform, json.dumps(row, ensure_ascii=False), now),
                )

    def get_sweep_cache(self, date_preset: str = "last_7d", platform: str | None = None) -> dict[str, dict[str, object]]:
        """Load cached portfolio sweep rows keyed by account_id."""
        with self._connect() as conn:
            if platform:
                rows = conn.execute(
                    "SELECT account_id, payload_json, cached_at FROM meta_sweep_cache WHERE date_preset = ? AND platform = ?",
                    (date_preset, platform),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT account_id, payload_json, cached_at FROM meta_sweep_cache WHERE date_preset = ?",
                    (date_preset,),
                ).fetchall()
        out: dict[str, dict[str, object]] = {}
        for acc_id, raw_json, cached_at in rows:
            try:
                parsed = json.loads(raw_json)
                parsed["cached_at"] = cached_at
                out[str(acc_id)] = parsed
            except json.JSONDecodeError:
                continue
        return out

    def set_setting(
        self,
        key: str,
        value: str,
        *,
        category: str = "general",
        is_secret: bool = True,
    ) -> None:
        """Encrypt and persist a provider/channel configuration key with redacted audit logging."""
        clean_key = key.strip()
        if not clean_key:
            raise ValueError("Setting key must not be empty.")
        now = self._now_iso()
        encrypted = self._fernet.encrypt(value.strip().encode("utf-8"))
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO provider_settings (setting_key, category, encrypted_value, is_secret, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(setting_key) DO UPDATE SET
                    category=excluded.category,
                    encrypted_value=excluded.encrypted_value,
                    is_secret=excluded.is_secret,
                    updated_at=excluded.updated_at
                """,
                (clean_key, category, encrypted, 1 if is_secret else 0, now),
            )
            conn.execute(
                "INSERT INTO meta_token_audit (account_id, platform, action, provider_type, detail, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                ("__settings__", category, "setting_update", "vault_setting", f"key={clean_key}", now),
            )

    def get_setting(self, key: str, default: str = "") -> str:
        """Read decrypted setting from vault, falling back to environment variables."""
        clean_key = key.strip()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT encrypted_value FROM provider_settings WHERE setting_key = ?",
                (clean_key,),
            ).fetchone()
        if row:
            return self._fernet.decrypt(row[0]).decode("utf-8").strip()
        load_repo_env()
        return os.getenv(clean_key, default).strip()

    def delete_setting(self, key: str) -> None:
        """Remove a stored provider setting from the encrypted vault."""
        clean_key = key.strip()
        now = self._now_iso()
        with self._connect() as conn:
            conn.execute("DELETE FROM provider_settings WHERE setting_key = ?", (clean_key,))
            conn.execute(
                "INSERT INTO meta_token_audit (account_id, platform, action, provider_type, detail, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                ("__settings__", "general", "setting_delete", "vault_setting", f"key={clean_key}", now),
            )

    @staticmethod
    def _mask_value(val: str, is_secret: bool) -> str:
        if not val:
            return ""
        if not is_secret:
            return val
        return "••••" if len(val) <= 4 else f"••••{val[-4:]}"

    def list_settings_masked(self, specs: list[tuple[str, bool]]) -> dict[str, dict[str, Any]]:
        """Return status and masked previews for requested keys without exposing secrets."""
        load_repo_env()
        keys = [k for k, _ in specs]
        with self._connect() as conn:
            rows = (
                conn.execute(
                    f"SELECT setting_key, encrypted_value, is_secret, updated_at FROM provider_settings WHERE setting_key IN ({','.join('?' for _ in keys)})",
                    keys,
                ).fetchall()
                if keys
                else []
            )
        db_map = {str(r[0]): r for r in rows}
        out: dict[str, dict[str, Any]] = {}
        for key, is_secret in specs:
            if key in db_map:
                raw_val = self._fernet.decrypt(db_map[key][1]).decode("utf-8").strip()
                secret_flag = bool(db_map[key][2])
                out[key] = {
                    "configured": bool(raw_val),
                    "source": "vault" if raw_val else "unset",
                    "masked": self._mask_value(raw_val, secret_flag),
                    "updated_at": str(db_map[key][3]),
                }
            else:
                env_val = os.getenv(key, "").strip()
                out[key] = {
                    "configured": bool(env_val),
                    "source": "env" if env_val else "unset",
                    "masked": self._mask_value(env_val, is_secret),
                    "updated_at": None,
                }
        return out

    def sync_settings_to_env(self, keys: tuple[str, ...] | list[str]) -> None:
        """Apply vault-stored settings into current process os.environ for downstream modules."""
        with self._connect() as conn:
            rows = conn.execute(
                f"SELECT setting_key, encrypted_value FROM provider_settings WHERE setting_key IN ({','.join('?' for _ in keys)})",
                list(keys),
            ).fetchall() if keys else []
        for k, enc in rows:
            val = self._fernet.decrypt(enc).decode("utf-8").strip()
            if val:
                os.environ[str(k)] = val

    def save_draft(self, draft_id: str, title: str, plan_json: str) -> None:
        """Persist or update a Google Ads campaign draft."""
        now = self._now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO google_campaign_drafts (draft_id, title, plan_json, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(draft_id) DO UPDATE SET
                    title=excluded.title,
                    plan_json=excluded.plan_json,
                    updated_at=excluded.updated_at
                """,
                (draft_id.strip(), title.strip() or draft_id, plan_json, now),
            )

    def get_draft(self, draft_id: str) -> dict[str, Any] | None:
        """Load a single Google Ads campaign draft by ID."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT draft_id, title, plan_json, updated_at FROM google_campaign_drafts WHERE draft_id = ?",
                (draft_id.strip(),),
            ).fetchone()
        if not row:
            return None
        return {"draft_id": str(row[0]), "title": str(row[1]), "plan_json": str(row[2]), "updated_at": str(row[3])}

    def list_drafts(self, limit: int = 20) -> list[dict[str, str]]:
        """List saved Google Ads campaign drafts ordered by most recently updated."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT draft_id, title, updated_at FROM google_campaign_drafts ORDER BY updated_at DESC LIMIT ?",
                (max(1, min(limit, 100)),),
            ).fetchall()
        return [{"draft_id": str(r[0]), "title": str(r[1]), "updated_at": str(r[2])} for r in rows]

    def delete_draft(self, draft_id: str) -> None:
        """Delete a saved campaign draft."""
        with self._connect() as conn:
            conn.execute("DELETE FROM google_campaign_drafts WHERE draft_id = ?", (draft_id.strip(),))

    def log_ai_request(
        self,
        *,
        provider: str,
        model: str,
        task: str = "general",
        status: str = "ok",
        prompt_tokens: int = 0,
        completion_tokens: int = 0,
        latency_ms: int = 0,
        detail: str = "",
    ) -> None:
        """Record non-secret AI Engine execution telemetry in SQLite."""
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO ai_request_log (provider, model, task, status, prompt_tokens, completion_tokens, latency_ms, detail, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (provider, model, task, status, int(prompt_tokens), int(completion_tokens), int(latency_ms), detail[:300], self._now_iso()),
            )

    def recent_ai_requests(self, limit: int = 15) -> list[dict[str, Any]]:
        """Fetch recent AI Engine telemetry rows."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT provider, model, task, status, prompt_tokens, completion_tokens, latency_ms, detail, created_at FROM ai_request_log ORDER BY id DESC LIMIT ?",
                (max(1, min(limit, 100)),),
            ).fetchall()
        return [
            {
                "provider": str(r[0]),
                "model": str(r[1]),
                "task": str(r[2]),
                "status": str(r[3]),
                "prompt_tokens": int(r[4]),
                "completion_tokens": int(r[5]),
                "latency_ms": int(r[6]),
                "detail": str(r[7]),
                "created_at": str(r[8]),
            }
            for r in rows
        ]
