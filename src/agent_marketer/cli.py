"""Unified CLI entrypoint (`agent-marketer`) bridging skills, runtime, HTTP, and MCP."""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.core.doctor import INSTALL_PROFILES, init_env_file, install_profile
from agent_marketer.runtime import MarketingRuntime


def _ctx_from_args(args: argparse.Namespace) -> WorkspaceContext:
    return WorkspaceContext(
        workspace_dir=Path(args.workspace),
        mode=getattr(args, "mode_safety", "read_only"),
        allow_local_urls=bool(getattr(args, "allow_local_urls", False)),
    )


def _emit_output(runtime: MarketingRuntime, data: Any, *, fmt: str = "json", ok: bool = True, error: dict[str, Any] | None = None) -> None:
    envelope = runtime.envelope(data, ok=ok, error=error)
    if fmt == "table" and ok:
        try:
            from rich.console import Console
            from rich.table import Table

            console = Console()
            if isinstance(data, list) and data and isinstance(data[0], dict):
                table = Table(show_header=True)
                keys = list(data[0].keys())[:6]
                for key in keys:
                    table.add_column(str(key))
                for row in data:
                    table.add_row(*[str(row.get(k, "")) for k in keys])
                console.print(table)
                return
            if isinstance(data, dict):
                table = Table(show_header=True)
                table.add_column("Field")
                table.add_column("Value")
                for key, val in data.items():
                    rendered = json.dumps(val, ensure_ascii=False) if isinstance(val, (dict, list)) else str(val)
                    table.add_row(str(key), rendered[:120])
                console.print(table)
                return
        except ImportError:
            pass
    print(json.dumps(envelope, ensure_ascii=False, indent=2))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="agent-marketer", description="Agent-Marketer Runtime & Skills CLI")
    parser.add_argument("--version", action="version", version=f"%(prog)s {MarketingRuntime.VERSION}")
    parser.add_argument("--workspace", default="./data", help="Isolated workspace directory (default: ./data)")
    parser.add_argument("--format", dest="output_format", choices=("json", "table"), default="json", help="Output format")
    sub = parser.add_subparsers(dest="group", required=True)

    # skills
    skills_p = sub.add_parser("skills", help="Discover, inspect, or resolve .agents/skills")
    skills_sub = skills_p.add_subparsers(dest="action", required=True)
    skills_sub.add_parser("list", help="List available workspace skills")
    inspect_p = skills_sub.add_parser("inspect", help="Inspect a skill or load a reference file")
    inspect_p.add_argument("slug", help="Skill directory name")
    inspect_p.add_argument("--ref", help="Optional relative markdown path inside skill")
    inspect_p.add_argument("--compact", action="store_true", help="Return progressive-disclosure metadata pack without full body")
    refs_p = skills_sub.add_parser("refs", help="List available reference files for a skill")
    refs_p.add_argument("slug", help="Skill directory name")
    resolve_p = skills_sub.add_parser("resolve", help="Match intent text to skills and runtime actions")
    resolve_p.add_argument("query", help="Free-text intent query")

    # seo
    seo_p = sub.add_parser("seo", help="Run technical SEO preflight checks")
    seo_sub = seo_p.add_subparsers(dest="action", required=True)
    audit_p = seo_sub.add_parser("audit", help="Audit a URL or workspace HTML file")
    target_grp = audit_p.add_mutually_exclusive_group(required=True)
    target_grp.add_argument("--url", help="Public URL to audit")
    target_grp.add_argument("--file", help="HTML file inside workspace")
    audit_p.add_argument("--allow-local-urls", action="store_true")

    # serve
    serve_p = sub.add_parser("serve", help="Start Headless HTTP Sidecar or MCP Server")
    serve_p.add_argument("--mode", choices=["http", "mcp"], default="http")
    serve_p.add_argument("--host", default="127.0.0.1")
    serve_p.add_argument("--port", type=int, default=8765)
    serve_p.add_argument("--api-token", default=None)
    serve_p.add_argument("--allow-local-urls", action="store_true")

    # doctor & onboard
    sub.add_parser("doctor", help="Check Python, optional extras, .env, DB, and skills readiness")
    onboard_p = sub.add_parser("onboard", help="Interactive/guided first-run setup and capability tour")
    onboard_p.add_argument("--profile", choices=sorted(INSTALL_PROFILES.keys()), default="web")
    onboard_p.add_argument("--install", action="store_true", help="Install the selected pyproject.toml extras profile")
    onboard_p.add_argument("--init-env", action="store_true", help="Create .env from .env.example if missing")
    onboard_p.add_argument("--project-root", default=".", help="Repository root containing pyproject.toml / .env.example")

    # export-openapi
    openapi_p = sub.add_parser("export-openapi", help="Export OpenAPI JSON schema for any host client")
    openapi_p.add_argument("--out", default="openapi.json")

    # sync
    sync_p = sub.add_parser("sync", help="Safely sync code and skills from a local repo or GitHub URL without overwriting data/ or .env")
    sync_p.add_argument("--source", default="https://github.com/alwkala/Agent-Marketer", help="Local path or GitHub URL of upstream Agent-Marketer")
    sync_p.add_argument("--target", default=".", help="Path to target workspace/archive repository (default: current directory)")
    sync_p.add_argument("--branch", default="main", help="Git branch to clone when --source is a URL (default: main)")
    sync_p.add_argument("--dry-run", action="store_true", help="Preview files to sync without writing changes")

    # prospects
    prospects_p = sub.add_parser("prospects", help="Query workspace B2B prospects from SQLite WAL")
    prospects_sub = prospects_p.add_subparsers(dest="action", required=True)
    pq_p = prospects_sub.add_parser("query", help="Query prospect records")
    pq_p.add_argument("--status", help="Filter by status")
    pq_p.add_argument("--country", help="Filter by country")
    pq_p.add_argument("--limit", type=int, default=100, help="Max records (1-500)")

    # reports
    reports_p = sub.add_parser("reports", help="Render QAHERA-PRINT-001 executive HTML reports")
    reports_sub = reports_p.add_subparsers(dest="action", required=True)
    rr_p = reports_sub.add_parser("render", help="Render a QAHERA A4 HTML report")
    rr_p.add_argument("--title", required=True, help="Report title")
    rr_p.add_argument("--subtitle", default="", help="Report subtitle")
    rr_p.add_argument("--lang", choices=("en", "ar"), default="en", help="Document language")
    rr_p.add_argument("--summary", default="", help="Executive summary")
    rr_p.add_argument("--out", help="Output filename inside workspace reports/")

    # audit
    audit_p = sub.add_parser("audit", help="Inspect redacted local runtime audit logs")
    audit_sub = audit_p.add_subparsers(dest="action", required=True)
    at_p = audit_sub.add_parser("tail", help="Show recent redacted audit events")
    at_p.add_argument("--limit", type=int, default=50, help="Number of recent events")
    audit_sub.add_parser("summary", help="Show aggregated runtime lifecycle summary")

    args = parser.parse_args(argv)
    runtime = MarketingRuntime(_ctx_from_args(args))
    fmt = args.output_format

    try:
        if args.group == "doctor":
            _emit_output(runtime, runtime.doctor(), fmt=fmt)
            return 0

        if args.group == "onboard":
            root = Path(args.project_root).resolve()
            summary: dict[str, object] = {
                "capabilities": [
                    "Market Research & Competitor Teardowns (market-research)",
                    "Google Ads, Meta Ads & OpenAI Ads Planning (google-ads-performance, meta-ads-performance, openai-ads-performance)",
                    "Technical SEO & Schema JSON-LD Preflight (tidyfactor-seo)",
                    "Conversion Landing Page Architecture (landing-page-architect)",
                    "B2B Prospecting Pipeline & CRM Export (prospect-pipeline, prospect-list-builder)",
                    "QAHERA-PRINT-001 Bilingual A4 Executive Reports (tidyfactor-marketing)",
                    "Embeddable Runtime SDK, HTTP/OpenAPI Sidecar & MCP Server",
                ],
                "doctor": runtime.doctor(project_root=root),
            }
            if args.init_env:
                summary["env_init"] = init_env_file(root)
            if args.install:
                res = install_profile(args.profile, root)
                summary["install"] = res
                _emit_output(runtime, summary, fmt=fmt, ok=res["returncode"] == 0)
                return int(res["returncode"])
            summary["next_steps"] = [
                f"Run: agent-marketer onboard --init-env --install --profile {args.profile}",
                "Or inspect skills: agent-marketer skills list",
            ]
            _emit_output(runtime, summary, fmt=fmt)
            return 0

        if args.group == "skills":
            if args.action == "list":
                _emit_output(runtime, runtime.skills.list_skills(), fmt=fmt)
            elif args.action == "refs":
                _emit_output(runtime, {"slug": args.slug, "references": runtime.skills.list_references(args.slug)}, fmt=fmt)
            elif args.action == "inspect":
                if args.ref:
                    out: Any = {"slug": args.slug, "ref": args.ref, "content": runtime.skills.load_reference(args.slug, args.ref)}
                elif args.compact:
                    out = runtime.skills.get_context_pack(args.slug, include_content=False)
                else:
                    out = runtime.skills.get_skill(args.slug)
                _emit_output(runtime, out, fmt=fmt)
            elif args.action == "resolve":
                _emit_output(runtime, runtime.skills.resolve_intent(args.query), fmt=fmt)
            return 0

        if args.group == "seo" and args.action == "audit":
            if bool(args.url) == bool(args.file):
                raise ValueError("Supply exactly one of --url or --file")
            res = runtime.seo.audit_url(args.url) if args.url else runtime.seo.audit_file(args.file)
            _emit_output(runtime, res, fmt=fmt)
            return 0

        if args.group == "prospects" and args.action == "query":
            if not 1 <= args.limit <= 500:
                raise ValueError("--limit must be between 1 and 500")
            rows = runtime.prospects.query(status=args.status, country=args.country, limit=args.limit)
            _emit_output(runtime, {"items": rows, "count": len(rows)}, fmt=fmt)
            return 0

        if args.group == "reports" and args.action == "render":
            res = runtime.reports.render_qahera_html(
                title=args.title,
                subtitle=args.subtitle,
                lang=args.lang,
                summary=args.summary,
                output_filename=args.out,
            )
            _emit_output(runtime, {"output_path": res["output_path"], "lang": res["lang"], "dir": res["dir"]}, fmt=fmt)
            return 0

        if args.group == "audit":
            if args.action == "tail":
                items = runtime.audit_tail(limit=args.limit)
                _emit_output(runtime, {"items": items, "count": len(items)}, fmt=fmt)
            elif args.action == "summary":
                _emit_output(runtime, runtime.audit_summary(), fmt=fmt)
            return 0

        if args.group == "serve":
            if args.mode == "http":
                from agent_marketer.adapters.http_sidecar import serve_http

                serve_http(runtime.context, host=args.host, port=args.port, api_token=args.api_token)
            else:
                from agent_marketer.adapters.mcp_server import serve_mcp_stdio

                serve_mcp_stdio(runtime.context)
            return 0

        if args.group == "export-openapi":
            from agent_marketer.adapters.http_sidecar import create_sidecar_app

            app = create_sidecar_app(runtime.context)
            Path(args.out).write_text(json.dumps(app.openapi(), indent=2), encoding="utf-8")
            _emit_output(runtime, {"written": str(Path(args.out).resolve())}, fmt=fmt)
            return 0

        if args.group == "sync":
            result = runtime.sync(args.source, Path(args.target), dry_run=args.dry_run, branch=args.branch)
            _emit_output(runtime, result, fmt=fmt)
            return 0

        return 1
    except (ValueError, FileNotFoundError, PermissionError, subprocess.CalledProcessError) as exc:
        _emit_output(
            runtime,
            None,
            fmt="json",
            ok=False,
            error={"type": type(exc).__name__, "message": str(exc)},
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
