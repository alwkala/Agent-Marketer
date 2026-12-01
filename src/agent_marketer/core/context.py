"""Workspace and execution context isolation for Agent-Marketer runtime."""
from __future__ import annotations

from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path
from typing import Any, Callable, Literal

import yaml

RuntimeMode = Literal["read_only", "approval_gated"]
ApprovalHook = Callable[[dict[str, Any]], bool]
EventHook = Callable[[str, dict[str, Any]], None]


@dataclass(slots=True)
class WorkspaceContext:
    """Encapsulates isolated workspace paths, safety mode, and host callbacks."""

    workspace_dir: Path
    skills_dir: Path | None = None
    db_path: Path | None = None
    preset_path: Path | None = None
    mode: RuntimeMode = "read_only"
    allow_local_urls: bool = False
    approval_hook: ApprovalHook | None = None
    event_hook: EventHook | None = None
    _resolved_db: Path = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.workspace_dir = Path(self.workspace_dir).resolve()
        if self.db_path is not None:
            self._resolved_db = Path(self.db_path).resolve()
        else:
            self._resolved_db = self.workspace_dir / "prospects" / "prospect_pipeline.sqlite3"
        if self.skills_dir is not None:
            self.skills_dir = Path(self.skills_dir).resolve()
        if self.preset_path is not None:
            self.preset_path = Path(self.preset_path).resolve()

    @property
    def effective_db_path(self) -> Path:
        return self._resolved_db

    @property
    def reports_dir(self) -> Path:
        return self.workspace_dir / "reports"

    @property
    def exports_dir(self) -> Path:
        return self.workspace_dir / "prospects" / "exports"

    def resolve_skills_dir(self) -> Path | None:
        if self.skills_dir and self.skills_dir.is_dir():
            return self.skills_dir
        ws_skills = self.workspace_dir / ".agents" / "skills"
        if ws_skills.is_dir():
            return ws_skills
        parent_skills = self.workspace_dir.parent / ".agents" / "skills"
        if parent_skills.is_dir():
            return parent_skills
        repo_skills = Path(__file__).resolve().parents[3] / ".agents" / "skills"
        if repo_skills.is_dir():
            return repo_skills
        return None

    def load_preset(self) -> dict[str, Any]:
        """Loads vertical preset from WorkspaceContext or packaged defaults."""
        if self.preset_path and self.preset_path.is_file():
            return yaml.safe_load(self.preset_path.read_text(encoding="utf-8")) or {}
        ws_preset = self.workspace_dir / "vertical_preset.yaml"
        if ws_preset.is_file():
            return yaml.safe_load(ws_preset.read_text(encoding="utf-8")) or {}
        pkg_text = resources.files("agent_marketer.assets").joinpath("vertical_preset.yaml").read_text(encoding="utf-8")
        return yaml.safe_load(pkg_text) or {}

    def emit(self, event_name: str, payload: dict[str, Any] | None = None) -> None:
        """Emits lifecycle events to any subscribed host application hook."""
        if self.event_hook is not None:
            self.event_hook(event_name, payload or {})
