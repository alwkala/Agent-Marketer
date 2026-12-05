"""Host-agnostic Headless HTTP / OpenAPI Sidecar for Agent-Marketer."""
from __future__ import annotations

import asyncio
import json
import os
import secrets
import socket
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.core.safety import SafetyViolationError
from agent_marketer.runtime import MarketingRuntime


class SeoAuditRequest(BaseModel):
    url: str | None = None
    file: str | None = None
    html: str | None = None


class SkillResolveRequest(BaseModel):
    query: str = Field(min_length=1)


class SafetyValidateRequest(BaseModel):
    command: str


class ProspectExportRequest(BaseModel):
    filename: str | None = None
    status: str | None = None
    country: str | None = None
    limit: int = Field(default=500, ge=1, le=5000)


class QaheraReportRequest(BaseModel):
    title: str
    subtitle: str = ""
    lang: str = "en"
    summary: str = ""
    kpis: list[dict[str, str]] = Field(default_factory=list)
    sections: list[dict[str, str]] = Field(default_factory=list)
    output_filename: str | None = None


class AsyncJobRequest(BaseModel):
    action: str = Field(description="Action identifier, e.g. 'seo.audit_url' or 'prospects.export_csv'")
    params: dict[str, Any] = Field(default_factory=dict)


def create_sidecar_app(context: WorkspaceContext, *, api_token: str | None = None) -> FastAPI:
    """Builds a standalone, host-agnostic FastAPI sidecar bound to WorkspaceContext."""
    runtime = MarketingRuntime(context)
    token = api_token or os.environ.get("AGENT_MARKETER_SIDECAR_TOKEN")
    executor = ThreadPoolExecutor(max_workers=2)
    jobs: dict[str, dict[str, Any]] = {}
    lock = threading.Lock()

    app = FastAPI(
        title="Agent-Marketer Sidecar Runtime API",
        version=runtime.VERSION,
        description="Host-agnostic REST/OpenAPI interface for AI marketing skills, SEO preflight, B2B prospecting, and executive reporting.",
    )

    def _verify_auth(authorization: str | None = Header(default=None)) -> None:
        if not token:
            return
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Missing Bearer token")
        provided = authorization.removeprefix("Bearer ").strip()
        if not secrets.compare_digest(provided, token):
            raise HTTPException(status_code=403, detail="Invalid Bearer token")

    @app.exception_handler(SafetyViolationError)
    async def _safety_exc_handler(_, exc: SafetyViolationError) -> JSONResponse:
        return JSONResponse(
            status_code=403,
            content=runtime.envelope(None, ok=False, error={"code": "SAFETY_VIOLATION", "message": str(exc)}),
        )

    @app.exception_handler(FileNotFoundError)
    async def _not_found_handler(_, exc: FileNotFoundError) -> JSONResponse:
        return JSONResponse(
            status_code=404,
            content=runtime.envelope(None, ok=False, error={"code": "NOT_FOUND", "message": str(exc)}),
        )

    @app.get("/health")
    async def health() -> dict[str, Any]:
        return runtime.envelope({"status": "ok", "workspace": str(context.workspace_dir)})

    @app.get("/v1/skills", dependencies=[Depends(_verify_auth)])
    async def list_skills() -> dict[str, Any]:
        return runtime.envelope(await asyncio.to_thread(runtime.skills.list_skills))

    @app.get("/v1/skills/{slug}", dependencies=[Depends(_verify_auth)])
    async def get_skill(slug: str, ref: str | None = None, compact: bool = False) -> dict[str, Any]:
        if ref:
            content = await asyncio.to_thread(runtime.skills.load_reference, slug, ref)
            return runtime.envelope({"slug": slug, "reference": ref, "content": content})
        if compact:
            return runtime.envelope(await asyncio.to_thread(runtime.skills.get_context_pack, slug, include_content=False))
        return runtime.envelope(await asyncio.to_thread(runtime.skills.get_skill, slug))

    @app.get("/v1/skills/{slug}/references", dependencies=[Depends(_verify_auth)])
    async def list_skill_references(slug: str) -> dict[str, Any]:
        refs = await asyncio.to_thread(runtime.skills.list_references, slug)
        return runtime.envelope({"slug": slug, "references": refs})

    @app.post("/v1/skills/resolve", dependencies=[Depends(_verify_auth)])
    async def resolve_skill(req: SkillResolveRequest) -> dict[str, Any]:
        return runtime.envelope(await asyncio.to_thread(runtime.skills.resolve_intent, req.query))

    @app.post("/v1/seo/audit", dependencies=[Depends(_verify_auth)])
    async def seo_audit(req: SeoAuditRequest) -> dict[str, Any]:
        if req.html:
            data = await asyncio.to_thread(runtime.seo.audit_html_text, req.html)
        elif req.file:
            data = await asyncio.to_thread(runtime.seo.audit_file, req.file)
        elif req.url:
            data = await asyncio.to_thread(runtime.seo.audit_url, req.url)
        else:
            raise HTTPException(status_code=400, detail="Supply one of 'url', 'file', or 'html'")
        return runtime.envelope(data)

    @app.get("/v1/prospects", dependencies=[Depends(_verify_auth)])
    async def list_prospects(status: str | None = None, country: str | None = None, limit: int = 100, offset: int = 0) -> dict[str, Any]:
        rows = await asyncio.to_thread(runtime.prospects.query, status=status, country=country, limit=limit, offset=offset)
        return runtime.envelope({"items": rows, "count": len(rows)})

    @app.post("/v1/prospects/export", dependencies=[Depends(_verify_auth)])
    async def export_prospects(req: ProspectExportRequest) -> dict[str, Any]:
        res = await asyncio.to_thread(
            runtime.prospects.export_csv,
            filename=req.filename,
            status=req.status,
            country=req.country,
            limit=req.limit,
        )
        return runtime.envelope(res)

    @app.post("/v1/reports/qahera", dependencies=[Depends(_verify_auth)])
    async def render_report(req: QaheraReportRequest) -> dict[str, Any]:
        res = await asyncio.to_thread(
            runtime.reports.render_qahera_html,
            title=req.title,
            subtitle=req.subtitle,
            lang=req.lang,
            summary=req.summary,
            kpis=req.kpis,
            sections=req.sections,
            output_filename=req.output_filename,
        )
        return runtime.envelope(res)

    @app.post("/v1/safety/validate", dependencies=[Depends(_verify_auth)])
    async def safety_validate(req: SafetyValidateRequest) -> dict[str, Any]:
        return runtime.envelope(runtime.safety.validate_command(req.command))

    @app.get("/v1/audit/tail", dependencies=[Depends(_verify_auth)])
    async def audit_tail(limit: int = 50) -> dict[str, Any]:
        if not 1 <= limit <= 500:
            raise HTTPException(status_code=400, detail="limit must be between 1 and 500")
        items = await asyncio.to_thread(runtime.audit_tail, limit=limit)
        return runtime.envelope({"items": items, "count": len(items)})

    @app.get("/v1/audit/summary", dependencies=[Depends(_verify_auth)])
    async def audit_summary() -> dict[str, Any]:
        return runtime.envelope(await asyncio.to_thread(runtime.audit_summary))

    def _run_job(job_id: str, action: str, params: dict[str, Any]) -> None:
        with lock:
            jobs[job_id]["status"] = "running"
        try:
            if action == "seo.audit_url":
                result = runtime.seo.audit_url(str(params["url"]))
            elif action == "prospects.export_csv":
                result = runtime.prospects.export_csv(**params)
            elif action == "reports.render_qahera_html":
                result = runtime.reports.render_qahera_html(**params)
            else:
                raise ValueError(f"Unsupported async job action: {action!r}")
            with lock:
                jobs[job_id]["status"] = "completed"
                jobs[job_id]["result"] = result
                jobs[job_id]["updated_at"] = datetime.now(timezone.utc).isoformat()
        except Exception as exc:  # noqa: BLE001
            with lock:
                jobs[job_id]["status"] = "failed"
                jobs[job_id]["error"] = str(exc)
                jobs[job_id]["updated_at"] = datetime.now(timezone.utc).isoformat()

    @app.post("/v1/jobs", dependencies=[Depends(_verify_auth)])
    async def create_job(req: AsyncJobRequest) -> dict[str, Any]:
        job_id = uuid.uuid4().hex
        now = datetime.now(timezone.utc).isoformat()
        with lock:
            jobs[job_id] = {"job_id": job_id, "action": req.action, "status": "queued", "created_at": now, "updated_at": now}
        executor.submit(_run_job, job_id, req.action, req.params)
        return runtime.envelope({"job_id": job_id, "status": "queued"})

    @app.get("/v1/jobs/{job_id}", dependencies=[Depends(_verify_auth)])
    async def get_job(job_id: str) -> dict[str, Any]:
        with lock:
            item = jobs.get(job_id)
        if item is None:
            raise FileNotFoundError(f"Job not found: {job_id}")
        return runtime.envelope(item)

    return app


def serve_http(
    context: WorkspaceContext,
    *,
    host: str = "127.0.0.1",
    port: int = 8765,
    api_token: str | None = None,
) -> None:
    """Starts Uvicorn for the headless HTTP Sidecar with optional ephemeral port handshake."""
    import uvicorn

    chosen_port = port
    if port == 0:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind((host, 0))
            chosen_port = int(sock.getsockname()[1])
    handshake = {"event": "sidecar.ready", "host": host, "port": chosen_port, "pid": os.getpid()}
    print(json.dumps(handshake), flush=True)
    app = create_sidecar_app(context, api_token=api_token)
    uvicorn.run(app, host=host, port=chosen_port, log_level="info")
