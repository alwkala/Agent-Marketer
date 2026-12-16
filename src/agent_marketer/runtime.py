"""Unified MarketingRuntime facade for host applications, CLI, HTTP Sidecar, and MCP."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from agent_marketer.ai import AIEngine, ToolSpec
from agent_marketer.core.audit import AuditLogger
from agent_marketer.core.context import ApprovalHook, EventHook, RuntimeMode, WorkspaceContext
from agent_marketer.core.doctor import run_doctor
from agent_marketer.core.safety import SafetyManager
from agent_marketer.core.skills import SkillsRegistry
from agent_marketer.core.storage import DatabaseManager
from agent_marketer.core.sync import safe_sync_workspace
from agent_marketer.modules.prospecting import ProspectingService
from agent_marketer.modules.reports import ReportService
from agent_marketer.modules.seo_audit import SeoAuditService


class MarketingRuntime:
    """Host-agnostic facade unifying skills, SEO audits, prospecting, reports, and safety."""

    VERSION = "0.17.0"

    def __init__(self, context: WorkspaceContext) -> None:
        self.context = context
        self.audit = AuditLogger(context)
        host_hook = context.event_hook
        if not getattr(host_hook, "_agent_marketer_audit_wrapped", False):
            def _auditing_hook(event_name: str, payload: dict[str, Any]) -> None:
                self.audit.record(event_name, payload)
                if host_hook is not None:
                    host_hook(event_name, payload)

            setattr(_auditing_hook, "_agent_marketer_audit_wrapped", True)
            self.context.event_hook = _auditing_hook

        self.db = DatabaseManager(context.effective_db_path)
        self.db.ensure_schema()
        self.safety = SafetyManager(context)
        self.skills = SkillsRegistry(context)
        self.seo = SeoAuditService(context, self.safety)
        self.prospects = ProspectingService(context, self.db, self.safety)
        self.reports = ReportService(context, self.safety)
        vault = None
        try:
            from agent_marketer.integrations.meta_token_vault import TokenVault

            vault = TokenVault(db_path=context.workspace_dir / "meta_tokens.db")
        except Exception:
            vault = None
        self.ai = AIEngine(vault=vault)
        self._register_core_ai_tools()

    def _register_core_ai_tools(self) -> None:
        self.ai.tools.register(
            ToolSpec(
                name="seo_audit_url",
                description="Audit a landing page URL for Title, Meta Description, OpenGraph, Canonical, and JSON-LD.",
                parameters_schema={"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]},
                handler=lambda args: self.seo.audit_url(str(args.get("url") or "")),
            )
        )
        self.ai.tools.register(
            ToolSpec(
                name="prospects_summary",
                description="Query stored B2B prospects from the local pipeline database.",
                parameters_schema={"type": "object", "properties": {"limit": {"type": "integer"}}},
                handler=lambda args: self.prospects.query(limit=int(args.get("limit") or 10)),
            )
        )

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

    def sync(
        self,
        source: Path | str,
        target_dir: Path | str,
        *,
        dry_run: bool = False,
        branch: str = "main",
    ) -> dict[str, Any]:
        """Safely sync code/skills to target_dir while preserving operational data."""
        result = safe_sync_workspace(source, Path(target_dir), dry_run=dry_run, branch=branch)
        self.context.emit("runtime.sync", {"dry_run": dry_run, "files_synced": result["files_synced"]})
        return result

    def audit_tail(self, limit: int = 50) -> list[dict[str, Any]]:
        """Return recent redacted runtime audit entries."""
        return self.audit.tail(limit=limit)

    def audit_summary(self) -> dict[str, Any]:
        """Return aggregated lifecycle summary from the local audit log."""
        return self.audit.summary()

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
