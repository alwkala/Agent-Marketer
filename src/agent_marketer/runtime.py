"""Unified MarketingRuntime facade for host applications, CLI, HTTP Sidecar, and MCP."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from agent_marketer.core.context import ApprovalHook, EventHook, RuntimeMode, WorkspaceContext
from agent_marketer.core.doctor import run_doctor
from agent_marketer.core.safety import SafetyManager
from agent_marketer.core.skills import SkillsRegistry
from agent_marketer.core.storage import DatabaseManager
from agent_marketer.modules.prospecting import ProspectingService
from agent_marketer.modules.reports import ReportService
from agent_marketer.modules.seo_audit import SeoAuditService


class MarketingRuntime:
    """Host-agnostic facade unifying skills, SEO audits, prospecting, reports, and safety."""

    VERSION = "0.16.0"

    def __init__(self, context: WorkspaceContext) -> None:
        self.context = context
        self.db = DatabaseManager(context.effective_db_path)
        self.db.ensure_schema()
        self.safety = SafetyManager(context)
        self.skills = SkillsRegistry(context)
        self.seo = SeoAuditService(context, self.safety)
        self.prospects = ProspectingService(context, self.db, self.safety)
        self.reports = ReportService(context, self.safety)

    @classmethod
    def from_path(
        cls,
        workspace_dir: Path | str,
        *,
        mode: RuntimeMode = "read_only",
        allow_local_urls: bool = False,
        skills_dir: Path | str | None = None,
        approval_hook: ApprovalHook | None = None,
        event_hook: EventHook | None = None,
    ) -> MarketingRuntime:
        ctx = WorkspaceContext(
            workspace_dir=Path(workspace_dir),
            skills_dir=Path(skills_dir) if skills_dir else None,
            mode=mode,
            allow_local_urls=allow_local_urls,
            approval_hook=approval_hook,
            event_hook=event_hook,
        )
        return cls(ctx)

    def doctor(self, *, project_root: Path | None = None) -> dict[str, Any]:
        """Runs read-only environment, dependency, skills, and config readiness checks."""
        report = run_doctor(self.context, project_root=project_root)
        self.context.emit("runtime.doctor", {"ready_for_core": report["ready_for_core"]})
        return report

    def envelope(self, data: Any, *, ok: bool = True, error: dict[str, Any] | None = None) -> dict[str, Any]:
        return {
            "ok": ok,
            "data": data if ok else None,
            "error": error,
            "meta": {
                "version": self.VERSION,
                "mode": self.context.mode,
            },
        }
