"""Shared helper to load untracked repository .env without printing secrets."""

from __future__ import annotations

import os
from pathlib import Path


def load_repo_env(env_file: Path | None = None) -> Path | None:
    """Populate os.environ from repository .env if present (using setdefault)."""
    candidate = env_file or (Path(__file__).resolve().parents[3] / ".env")
    if not candidate.is_file():
        return None
    for raw_line in candidate.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
    return candidate
