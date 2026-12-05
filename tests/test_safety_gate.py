"""Unit tests for tools/safety_gate.py."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from safety_gate import validate_command  # noqa: E402


def test_safe_commands_allowed() -> None:
    assert validate_command("pytest -q tests/")["safe"] is True
    assert validate_command("mkdocs build --strict")["safe"] is True
    assert validate_command("git status")["safe"] is True


def test_destructive_commands_blocked() -> None:
    res_rm = validate_command("rm -rf /")
    assert res_rm["safe"] is False
    assert res_rm["rule"] == "destructive_root_rm"

    res_pwsh = validate_command("Remove-Item -Recurse -Force C:\\")
    assert res_pwsh["safe"] is False
    assert res_pwsh["rule"] == "destructive_pwsh_remove"

    res_push = validate_command("git push --force origin main")
    assert res_push["safe"] is False
    assert res_push["rule"] == "force_push_main"


def test_secret_staging_and_tokens_blocked() -> None:
    assert validate_command("git add .env")["safe"] is False
    assert validate_command("git add mcp_config.json")["safe"] is False
    dummy_google_key = "AIza" + "SyDummyTokenValue1234567890"
    assert validate_command(f"echo {dummy_google_key}")["safe"] is False
