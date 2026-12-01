#!/usr/bin/env python3
"""
Pre-flight Command & Secret Safety Gate for Agent-Marketer.

Blocks destructive shell commands, forced pushes to main, deletion of local data
directories, and staging of secret/credential files before execution.
"""
from __future__ import annotations

import os
import re
import sys
from typing import Any

BLOCKED_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("destructive_root_rm", re.compile(r"\brm\s+-rf\s+(/|~|\*)(?:\s|$)", re.IGNORECASE)),
    ("destructive_pwsh_remove", re.compile(r"\bRemove-Item\b[^\n]*(-Recurse|-r)\b[^\n]*\b(C:\\|/|\*|~)(?:\s|$|\"|')", re.IGNORECASE)),
    ("force_push_main", re.compile(r"\bgit\s+push\b[^\n]*(--force|-f)\b[^\n]*\b(main|master)\b", re.IGNORECASE)),
    ("stage_secret_file", re.compile(r"\bgit\s+add\b[^\n]*(\.env\b|client_secret|mcp_config\.json)", re.IGNORECASE)),
    ("inline_secret_token", re.compile(r"(pipeboard_[A-Za-z0-9]{10,}|AIza[0-9A-Za-z\-_]{20,}|gh[ps]_[A-Za-z0-9]{20,})")),
    ("hard_reset_workspace", re.compile(r"\bgit\s+reset\s+--hard\b", re.IGNORECASE)),
)


def validate_command(command: str) -> dict[str, Any]:
    """Validates a shell command string against destructive or secret-leaking patterns."""
    if not command or not isinstance(command, str):
        return {"safe": True}
    for name, pattern in BLOCKED_PATTERNS:
        if pattern.search(command):
            return {
                "safe": False,
                "rule": name,
                "error": f"Command blocked by Agent-Marketer safety gate ({name}).",
            }
    return {"safe": True}


def main() -> int:
    cmd = os.environ.get("COMMAND") or " ".join(sys.argv[1:]).strip()
    result = validate_command(cmd)
    if not result["safe"]:
        print(f"[SafetyGate BLOCKED] {result['error']}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
