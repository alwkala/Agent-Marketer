"""Unified CLI entrypoint (`agent-marketer`) bridging skills, runtime, HTTP, and MCP."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from agent_marketer.core.context import WorkspaceContext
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

    # export-openapi
    openapi_p = sub.add_parser("export-openapi", help="Export OpenAPI JSON schema for any host client")
    openapi_p.add_argument("--out", default="openapi.json")

    args = parser.parse_args(argv)
    runtime = MarketingRuntime(_ctx_from_args(args))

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

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
