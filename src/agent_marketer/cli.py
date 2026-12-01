"""Unified CLI entrypoint (`agent-marketer`) bridging skills, runtime, HTTP, and MCP."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.core.doctor import INSTALL_PROFILES, init_env_file, install_profile
from agent_marketer.runtime import MarketingRuntime


def _ctx_from_args(args: argparse.Namespace) -> WorkspaceContext:
    return WorkspaceContext(
        workspace_dir=Path(args.workspace),
        mode=getattr(args, "mode_safety", "read_only"),
        allow_local_urls=bool(getattr(args, "allow_local_urls", False)),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="agent-marketer", description="Agent-Marketer Runtime & Skills CLI")
    parser.add_argument("--workspace", default="./data", help="Isolated workspace directory (default: ./data)")
    sub = parser.add_subparsers(dest="group", required=True)

    # skills
    skills_p = sub.add_parser("skills", help="Discover, inspect, or resolve .agents/skills")
    skills_sub = skills_p.add_subparsers(dest="action", required=True)
    skills_sub.add_parser("list", help="List available workspace skills")
    inspect_p = skills_sub.add_parser("inspect", help="Inspect a skill or load a reference file")
    inspect_p.add_argument("slug", help="Skill directory name")
    inspect_p.add_argument("--ref", help="Optional relative markdown path inside skill")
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

    args = parser.parse_args(argv)
    runtime = MarketingRuntime(_ctx_from_args(args))

    if args.group == "doctor":
        print(json.dumps(runtime.envelope(runtime.doctor()), ensure_ascii=False, indent=2))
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
            print(json.dumps(runtime.envelope(summary, ok=res["returncode"] == 0), ensure_ascii=False, indent=2))
            return int(res["returncode"])
        summary["next_steps"] = [
            f"Run: agent-marketer onboard --init-env --install --profile {args.profile}",
            "Or inspect skills: agent-marketer skills list",
        ]
        print(json.dumps(runtime.envelope(summary), ensure_ascii=False, indent=2))
        return 0

    if args.group == "skills":
        if args.action == "list":
            print(json.dumps(runtime.envelope(runtime.skills.list_skills()), ensure_ascii=False, indent=2))
        elif args.action == "inspect":
            if args.ref:
                out = {"slug": args.slug, "ref": args.ref, "content": runtime.skills.load_reference(args.slug, args.ref)}
            else:
                out = runtime.skills.get_skill(args.slug)
            print(json.dumps(runtime.envelope(out), ensure_ascii=False, indent=2))
        elif args.action == "resolve":
            print(json.dumps(runtime.envelope(runtime.skills.resolve_intent(args.query)), ensure_ascii=False, indent=2))
        return 0

    if args.group == "seo" and args.action == "audit":
        res = runtime.seo.audit_url(args.url) if args.url else runtime.seo.audit_file(args.file)
        print(json.dumps(runtime.envelope(res), ensure_ascii=False, indent=2))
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
        print(f"Exported OpenAPI schema to {args.out}")
        return 0

    if args.group == "sync":
        from agent_marketer.core.sync import safe_sync_workspace

        result = safe_sync_workspace(args.source, Path(args.target), dry_run=args.dry_run, branch=args.branch)
        print(json.dumps(runtime.envelope(result), ensure_ascii=False, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
