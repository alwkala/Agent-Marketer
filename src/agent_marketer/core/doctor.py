"""First-run environment diagnostics (doctor) and guided onboarding helpers."""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.core.skills import SkillsRegistry

EXTRAS_PACKAGES: dict[str, list[tuple[str, str]]] = {
    "core": [
        ("pydantic", "pydantic"),
        ("yaml", "pyyaml"),
        ("httpx", "httpx"),
        ("requests", "requests"),
    ],
    "web": [
        ("fastapi", "fastapi"),
        ("uvicorn", "uvicorn"),
    ],
    "reports": [
        ("docx", "python-docx"),
        ("pptx", "python-pptx"),
        ("fitz", "pymupdf"),
        ("openpyxl", "openpyxl"),
    ],
    "crawl": [
        ("crawl4ai", "crawl4ai"),
        ("scrapegraphai", "scrapegraphai"),
    ],
    "browser": [
        ("playwright", "playwright"),
        ("camoufox", "camoufox"),
    ],
    "mcp": [
        ("mcp", "mcp"),
    ],
}

INSTALL_PROFILES: dict[str, str] = {
    "core": ".",
    "web": ".[web,reports]",
    "research": ".[crawl,browser,reports]",
    "mcp": ".[mcp,reports]",
    "full": ".[all]",
}

ENV_KEYS_TO_CHECK: tuple[str, ...] = (
    "GOOGLE_CLOUD_PROJECT",
    "GOOGLE_ADS_DEVELOPER_TOKEN",
    "PIPEBOARD_API_TOKEN",
    "OPENAI_API_KEY",
    "GEMINI_API_KEY",
)


def _is_importable(module_name: str) -> bool:
    return importlib.util.find_spec(module_name) is not None


def _read_configured_mcp_servers(mcp_config_path: Path | None = None) -> dict[str, Any]:
    """Read configured MCP server names without exposing URLs, headers, or credentials."""
    path = mcp_config_path or (Path.home() / ".gemini" / "config" / "mcp_config.json")
    if not path.is_file():
        return {"config_present": False, "configured": []}
    try:
        parsed = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"config_present": True, "configured": []}
    servers = parsed.get("mcpServers") if isinstance(parsed, dict) else None
    if not isinstance(servers, dict):
        return {"config_present": True, "configured": []}
    return {"config_present": True, "configured": sorted(str(name) for name in servers.keys())}


def run_doctor(context: WorkspaceContext, *, project_root: Path | None = None) -> dict[str, Any]:
    """Runs read-only environment, dependency, skills, and config checks."""
    root = (project_root or Path(__file__).resolve().parents[3]).resolve()
    py_ok = sys.version_info >= (3, 11)

    extras_status: dict[str, dict[str, Any]] = {}
    missing_profiles: list[str] = []
    for group, pairs in EXTRAS_PACKAGES.items():
        installed = [pkg for mod, pkg in pairs if _is_importable(mod)]
        missing = [pkg for mod, pkg in pairs if not _is_importable(mod)]
        ready = len(missing) == 0
        if not ready:
            missing_profiles.append(group)
        extras_status[group] = {"ready": ready, "installed": installed, "missing": missing}

    env_file = root / ".env"
    env_example = root / ".env.example"
    configured_env_keys = [k for k in ENV_KEYS_TO_CHECK if bool(os.environ.get(k, "").strip())]
    mcp_servers = _read_configured_mcp_servers()

    skills = SkillsRegistry(context).list_skills()
    db_exists = context.effective_db_path.is_file()

    recommendations: list[str] = []
    if not py_ok:
        recommendations.append("Upgrade Python to 3.11+.")
    if not extras_status["web"]["ready"] or not extras_status["reports"]["ready"]:
        recommendations.append('Install web & reporting extras: pip install -e ".[web,reports]"')
    if not extras_status["mcp"]["ready"]:
        recommendations.append('Install MCP server support: pip install -e ".[mcp]"')
    if not env_file.is_file() and env_example.is_file():
        recommendations.append("Initialize .env from .env.example: agent-marketer onboard --init-env")
    if not configured_env_keys:
        recommendations.append("Optional: configure API keys in .env or ~/.gemini/config/mcp_config.json for live ad accounts.")

    return {
        "python": {
            "version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
            "supported": py_ok,
        },
        "workspace": {
            "workspace_dir": str(context.workspace_dir),
            "db_path": str(context.effective_db_path),
            "db_initialized": db_exists,
            "mode": context.mode,
        },
        "skills": {
            "count": len(skills),
            "slugs": [s["slug"] for s in skills],
        },
        "extras": extras_status,
        "missing_groups": missing_profiles,
        "env": {
            "env_file_present": env_file.is_file(),
            "env_example_present": env_example.is_file(),
            "configured_keys": configured_env_keys,
        },
        "mcp_servers": mcp_servers,
        "ready_for_core": py_ok and extras_status["core"]["ready"],
        "recommendations": recommendations,
    }


def init_env_file(project_root: Path) -> dict[str, Any]:
    """Creates .env from .env.example if .env does not already exist."""
    env_file = project_root / ".env"
    env_example = project_root / ".env.example"
    if env_file.is_file():
        return {"created": False, "reason": ".env already exists", "path": str(env_file)}
    if not env_example.is_file():
        return {"created": False, "reason": ".env.example not found", "path": str(env_file)}
    shutil.copyfile(env_example, env_file)
    return {"created": True, "path": str(env_file)}


def install_profile(profile: str, project_root: Path) -> dict[str, Any]:
    """Installs the requested pyproject.toml profile via pip."""
    spec = INSTALL_PROFILES.get(profile)
    if spec is None:
        raise ValueError(f"Unknown onboarding profile: {profile!r}")
    cmd = [sys.executable, "-m", "pip", "install", "-e", spec]
    proc = subprocess.run(cmd, cwd=str(project_root), capture_output=True, text=True)
    return {
        "profile": profile,
        "command": " ".join(cmd),
        "returncode": proc.returncode,
        "stdout": proc.stdout[-1200:],
        "stderr": proc.stderr[-1200:],
    }
