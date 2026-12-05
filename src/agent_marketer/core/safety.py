"""Safety gate, SSRF guard, path containment, and non-blocking approval hooks."""
from __future__ import annotations

import ipaddress
import re
import socket
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from agent_marketer.core.context import WorkspaceContext

BLOCKED_COMMAND_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("destructive_root_rm", re.compile(r"\brm\s+-rf\s+(/|~|\*)(?:\s|$)", re.IGNORECASE)),
    ("destructive_pwsh_remove", re.compile(r"\bRemove-Item\b[^\n]*(-Recurse|-r)\b[^\n]*\b(C:\\|/|\*|~)(?:\s|$|\"|')", re.IGNORECASE)),
    ("force_push_main", re.compile(r"\bgit\s+push\b[^\n]*(--force|-f)\b[^\n]*\b(main|master)\b", re.IGNORECASE)),
    ("stage_secret_file", re.compile(r"\bgit\s+add\b[^\n]*(\.env\b|client_secret|mcp_config\.json)", re.IGNORECASE)),
    ("inline_secret_token", re.compile(r"(EAA[0-9A-Za-z]{20,}|pipeboard_[A-Za-z0-9]{10,}|AIza[0-9A-Za-z\-_]{20,}|gh[ps]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,})")),
    ("hard_reset_workspace", re.compile(r"\bgit\s+reset\s+--hard\b", re.IGNORECASE)),
)


class SafetyViolationError(PermissionError):
    """Raised when an operation violates SSRF, containment, or approval gates."""


class SafetyManager:
    """Enforces command hygiene, SSRF blocking, path containment, and approval gates."""

    def __init__(self, context: WorkspaceContext) -> None:
        self.context = context

    def validate_command(self, command: str) -> dict[str, Any]:
        if not command or not isinstance(command, str):
            return {"safe": True}
        for name, pattern in BLOCKED_COMMAND_PATTERNS:
            if pattern.search(command):
                self.context.emit("safety.blocked", {"rule": name})
                return {
                    "safe": False,
                    "rule": name,
                    "error": f"Command blocked by Agent-Marketer safety gate ({name}).",
                }
        return {"safe": True}

    def require_approval(self, action: dict[str, Any]) -> bool:
        """Evaluates non-blocking approval for state-changing operations."""
        if self.context.mode == "read_only":
            self.context.emit("mutation.blocked", {"reason": "read_only", "action": action})
            raise SafetyViolationError("Runtime is in read_only mode; state-changing actions are disabled.")
        if self.context.approval_hook is None:
            self.context.emit("mutation.blocked", {"reason": "missing_approval_hook", "action": action})
            raise SafetyViolationError("approval_gated mode requires a host-supplied approval_hook.")
        approved = self.context.approval_hook(action)
        if not approved:
            self.context.emit("mutation.denied", {"action": action})
            raise SafetyViolationError("Host approval_hook denied the state-changing action.")
        self.context.emit("mutation.approved", {"action": action})
        return True

    def validate_url(self, url: str) -> str:
        parsed = urlparse(url.strip())
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise SafetyViolationError(f"Unsupported or invalid URL scheme: {url!r}")
        if self.context.allow_local_urls:
            return url.strip()

        host = (parsed.hostname or "").strip().lower()
        if not host or host in {"localhost", "127.0.0.1", "::1"} or host.endswith(".local"):
            raise SafetyViolationError(f"Local/loopback URL blocked by SSRF guard: {host!r}")

        try:
            infos = socket.getaddrinfo(host, None)
        except socket.gaierror:
            # Allow synthetic/test domains when DNS lookup is mocked/offline unless literal private IP.
            infos = []

        candidates: list[str] = [str(info[4][0]) for info in infos] if infos else [host]
        for raw_ip in candidates:
            try:
                ip_obj = ipaddress.ip_address(raw_ip.split("%")[0])
                if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local or ip_obj.is_reserved or ip_obj.is_multicast:
                    raise SafetyViolationError(f"Private or non-routable IP blocked by SSRF guard: {raw_ip}")
            except ValueError:
                continue
        return url.strip()

    def validate_workspace_path(self, target_path: Path | str) -> Path:
        root = self.context.workspace_dir.resolve()
        candidate = Path(target_path)
        if not candidate.is_absolute():
            candidate = (root / candidate).resolve()
        else:
            candidate = candidate.resolve()
        if not candidate.is_relative_to(root):
            raise SafetyViolationError(f"Path outside workspace boundary: {candidate}")
        return candidate
