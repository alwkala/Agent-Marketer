"""Structured, redacted local audit logging and lifecycle summaries for MarketingRuntime."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agent_marketer.core.context import WorkspaceContext

_SECRET_VALUE_RE = re.compile(
    r"(Bearer\s+[A-Za-z0-9\-._~+/]+=*|EAA[0-9A-Za-z]{20,}|pipeboard_[A-Za-z0-9]{8,}|AIza[0-9A-Za-z\-_]{16,}|gh[ps]_[A-Za-z0-9]{16,}|sk-[A-Za-z0-9]{16,})",
    re.IGNORECASE,
)
_SENSITIVE_KEYS = frozenset({"token", "api_key", "apikey", "secret", "password", "authorization", "client_secret"})


def redact_value(value: Any, *, key_hint: str = "") -> Any:
    """Recursively redact secrets, tokens, and sensitive fields from audit payloads."""
    if key_hint.lower() in _SENSITIVE_KEYS:
        return "[REDACTED]"
    if isinstance(value, dict):
        return {str(k): redact_value(v, key_hint=str(k)) for k, v in value.items()}
    if isinstance(value, list):
        return [redact_value(item) for item in value]
    if isinstance(value, str):
        return _SECRET_VALUE_RE.sub("[REDACTED]", value)
    return value


class AuditLogger:
    """Appends redacted JSONL lifecycle records inside the isolated workspace directory."""

    def __init__(self, context: WorkspaceContext) -> None:
        self.context = context
        self.log_path = context.workspace_dir / "audit" / "runtime_audit.jsonl"

    def record(
        self,
        event: str,
        payload: dict[str, Any] | None = None,
        *,
        status: str = "ok",
    ) -> dict[str, Any]:
        entry = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "event": event,
            "mode": self.context.mode,
            "status": status,
            "payload": redact_value(payload or {}),
        }
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.log_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return entry

    def tail(self, limit: int = 50) -> list[dict[str, Any]]:
        if limit < 1 or not self.log_path.is_file():
            return []
        lines = self.log_path.read_text(encoding="utf-8", errors="replace").splitlines()
        items: list[dict[str, Any]] = []
        for raw in lines[-limit:]:
            try:
                items.append(json.loads(raw))
            except json.JSONDecodeError:
                continue
        return items

    def summary(self) -> dict[str, Any]:
        entries = self.tail(limit=500)
        by_event: dict[str, int] = {}
        for item in entries:
            ev = str(item.get("event", "unknown"))
            by_event[ev] = by_event.get(ev, 0) + 1
        return {
            "log_path": str(self.log_path),
            "total_recent": len(entries),
            "events": by_event,
            "last_event": entries[-1] if entries else None,
        }
