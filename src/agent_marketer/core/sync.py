from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

PRESERVED_DIRS = frozenset({
    ".git",
    "data",
    "site",
    "__pycache__",
    ".pytest_cache",
    ".venv",
    "venv",
    "playwright-backup",
})

PRESERVED_FILES = frozenset({".env"})
PRESERVED_SUFFIXES = (".sqlite3", ".db")


def _is_preserved(rel_path: Path) -> bool:
    """Return True if a relative path belongs to operational or environment data."""
    if any(part in PRESERVED_DIRS for part in rel_path.parts):
        return True
    if rel_path.name in PRESERVED_FILES:
        return True
    return rel_path.suffix.lower() in PRESERVED_SUFFIXES


def _is_git_url(source: str) -> bool:
    return source.startswith(("https://", "http://", "git@", "ssh://", "file://"))


def safe_sync_workspace(
    source: Path | str,
    target_dir: Path,
    dry_run: bool = False,
    branch: str = "main",
) -> dict[str, Any]:
    """Sync code, skills, and docs from a local path or GitHub URL to target_dir while preserving operational data."""
    source_str = str(source)
    if _is_git_url(source_str):
        with tempfile.TemporaryDirectory(prefix="agent_marketer_sync_") as tmp_dir:
            clone_dir = Path(tmp_dir) / "repo"
            subprocess.run(
                ["git", "clone", "--depth", "1", "--branch", branch, source_str, str(clone_dir)],
                check=True,
                capture_output=True,
                text=True,
            )
            result = _sync_from_local(clone_dir, target_dir, dry_run=dry_run)
            result["source"] = source_str
            result["branch"] = branch
            return result

    return _sync_from_local(Path(source), target_dir, dry_run=dry_run)


def _sync_from_local(source_dir: Path, target_dir: Path, dry_run: bool = False) -> dict[str, Any]:
    src = source_dir.resolve()
    dst = target_dir.resolve()
    if not src.is_dir():
        raise ValueError(f"Source directory does not exist: {src}")
    if src == dst:
        raise ValueError("Source and target directories must be different")

    copied: list[str] = []
    skipped_preserved: list[str] = []

    for item in src.rglob("*"):
        rel = item.relative_to(src)
        if _is_preserved(rel):
            if item.is_file():
                skipped_preserved.append(rel.as_posix())
            continue
        if item.is_dir():
            continue

        dest_file = dst / rel
        if not dry_run:
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, dest_file)
        copied.append(rel.as_posix())

    return {
        "source": str(src),
        "target": str(dst),
        "dry_run": dry_run,
        "files_synced": len(copied),
        "files_preserved_skipped": len(skipped_preserved),
        "preserved_rules": {
            "dirs": sorted(PRESERVED_DIRS),
            "files": sorted(PRESERVED_FILES),
            "suffixes": list(PRESERVED_SUFFIXES),
        },
    }
