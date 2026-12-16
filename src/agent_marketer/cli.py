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

    # meta
    meta_p = sub.add_parser("meta", help="Read-only Meta Marketing API diagnostics backed by TokenVault")
    meta_sub = meta_p.add_subparsers(dest="action", required=True)
    meta_sub.add_parser("status", help="List stored Meta ad accounts and expiry status")
    mp_p = meta_sub.add_parser("probe", help="Probe a Meta ad account status, currency, and spend_cap")
    mp_p.add_argument("--account", required=True, help="Meta ad account ID (act_... or numeric)")
    mi_p = meta_sub.add_parser("insights", help="Fetch read-only campaign/ad insights for an account")
    mi_p.add_argument("--account", required=True, help="Meta ad account ID (act_... or numeric)")
    mi_p.add_argument("--range", dest="date_preset", default="last_7d", help="Meta date_preset (default: last_7d)")
    mi_p.add_argument("--level", default="campaign", choices=("account", "campaign", "adset", "ad"), help="Insights level")
    ms_p = meta_sub.add_parser("sweep", help="Run a portfolio-wide health and fatigue sweep across TokenVault")
    ms_p.add_argument("--range", dest="date_preset", default="last_7d", help="Meta date_preset (default: last_7d)")
    mperm_p = meta_sub.add_parser("permissions", help="Inspect granted Graph API permissions for an account token")
    mperm_p.add_argument("--account", required=True, help="Meta ad account ID (act_... or numeric)")
    mpc_p = meta_sub.add_parser("publish-campaign", help="Create a PAUSED Meta Ads campaign from a JSON plan")
    mpc_p.add_argument("--plan", required=True, help="Path to campaign plan JSON file")
    mpc_p.add_argument("--dry-run", action="store_true", help="Validate and preview payloads without Graph API writes")
    mpc_p.add_argument("--yes", action="store_true", help="Confirm execution of state-changing Graph API writes")
    mpp_p = meta_sub.add_parser("publish-post", help="Publish or schedule an organic FB/IG post")
    mpp_p.add_argument("--account", required=True, help="Meta ad account ID (act_... or numeric)")
    mpp_p.add_argument("--kind", required=True, choices=("fb_photo", "fb_video", "fb_story", "ig_image", "ig_reel", "ig_story"))
    mpp_p.add_argument("--media", required=True, help="Local file path (FB) or public HTTPS URL (IG)")
    mpp_p.add_argument("--page-id", help="Facebook Page ID (for fb_* kinds)")
    mpp_p.add_argument("--ig-user-id", help="Instagram Business Account ID (for ig_* kinds)")
    mpp_p.add_argument("--caption", default="", help="Post caption or description")
    mpp_p.add_argument("--schedule", dest="scheduled_at", help="Optional ISO-8601 UTC/offset schedule time (10m..30d)")
    mpp_p.add_argument("--dry-run", action="store_true", help="Validate and preview without publishing")
    mpp_p.add_argument("--yes", action="store_true", help="Confirm execution of organic publish/schedule")
    mbp_p = meta_sub.add_parser("batch-publish", help="Publish or schedule a batch of organic posts from JSON")
    mbp_p.add_argument("--file", required=True, help="Path to batch JSON file")
    mbp_p.add_argument("--public-media-base-url", help="Optional public HTTPS base URL for IG local media")
    mbp_p.add_argument("--dry-run", action="store_true", help="Validate and preview without publishing")
    mbp_p.add_argument("--yes", action="store_true", help="Confirm execution of batch publish/schedule")
    mw_p = meta_sub.add_parser("watchdog", help="Evaluate spend-cap runway, CTR, and creative fatigue")
    mw_p.add_argument("--account", required=True, help="Meta ad account ID (act_... or numeric)")
    mw_p.add_argument("--range", dest="date_preset", default="last_3d", help="Meta date_preset (default: last_3d)")
    mw_p.add_argument("--max-cpa", type=float, help="Optional max cost-per-result threshold")
    mw_p.add_argument("--min-ctr", type=float, default=1.0, help="Minimum CTR%% threshold (default: 1.0)")
    mw_p.add_argument("--max-frequency", type=float, default=4.0, help="Maximum Frequency threshold (default: 4.0)")
    mr_p = meta_sub.add_parser("rules", help="Manage Meta Automated Rules (adrules_library)")
    mr_sub = mr_p.add_subparsers(dest="rules_action", required=True)
    mrl_p = mr_sub.add_parser("list", help="List Meta Automated Rules for an account")
    mrl_p.add_argument("--account", required=True, help="Meta ad account ID")
    mrs_p = mr_sub.add_parser("create-schedule", help="Create paired UNPAUSE/PAUSE schedule rules")
    mrs_p.add_argument("--account", required=True, help="Meta ad account ID")
    mrs_p.add_argument("--entities", required=True, help="Comma-separated campaign/adset/ad IDs")
    mrs_p.add_argument("--entity-type", default="CAMPAIGN", choices=("CAMPAIGN", "ADSET", "AD"))
    mrs_p.add_argument("--start", required=True, help="Daily resume time HH:MM")
    mrs_p.add_argument("--pause", required=True, help="Daily pause time HH:MM")
    mrs_p.add_argument("--days", default="0,1,2,3,4,5,6", help="Comma-separated days 0(Sun)..6(Sat)")
    mrs_p.add_argument("--prefix", default="AutoSchedule", help="Rule name prefix")
    mrs_p.add_argument("--dry-run", action="store_true", help="Preview rules without API writes")
    mrs_p.add_argument("--yes", action="store_true", help="Confirm creation of Meta Automated Rules")

    # google
    google_p = sub.add_parser("google", help="Read-only Google Ads GAQL diagnostics & Editor CSV backed by TokenVault")
    google_sub = google_p.add_subparsers(dest="action", required=True)
    google_sub.add_parser("status", help="List stored Google Ads accounts and expiry status")
    gp_p = google_sub.add_parser("probe", help="Probe a Google Ads customer currency and timezone")
    gp_p.add_argument("--account", required=True, help="Google Ads customer ID (e.g. 123-456-7890)")
    gc_p = google_sub.add_parser("campaigns", help="Fetch read-only Google Ads campaign metrics")
    gc_p.add_argument("--account", required=True, help="Google Ads customer ID")
    gc_p.add_argument("--range", dest="date_preset", default="last_7d", help="Date preset (default: last_7d)")
    gb_p = google_sub.add_parser("build", help="Generate a Google Ads Editor CSV campaign from a free-form brief via AI Engine")
    gb_p.add_argument("--brief", required=True, help="Free-form campaign description")
    gb_p.add_argument("--url", default="https://alwkala.com", help="Landing page Final URL")
    gb_p.add_argument("--out", default="", help="Optional output CSV path")

    # ai
    ai_p = sub.add_parser("ai", help="Core AI Engine diagnostics and provider health")
    ai_sub = ai_p.add_subparsers(dest="action", required=True)
    ai_sub.add_parser("health", help="Show configured AI providers and circuit-breaker state")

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

        if args.group == "meta":
            from agent_marketer.integrations.meta_client import MetaGraphClient
            from agent_marketer.integrations.meta_token_vault import TokenVault

            vault = TokenVault(db_path=Path(args.workspace) / "meta_tokens.db")
            client = MetaGraphClient(vault=vault)
            if args.action == "status":
                _emit_output(runtime, {"accounts": vault.list_status(platform="meta")}, fmt=fmt)
            elif args.action == "probe":
                _emit_output(runtime, client.probe(args.account), fmt=fmt)
            elif args.action == "insights":
                rows = client.insights(args.account, date_preset=args.date_preset, level=args.level)
                _emit_output(runtime, {"account_id": args.account, "date_preset": args.date_preset, "items": rows, "count": len(rows)}, fmt=fmt)
            elif args.action == "sweep":
                rows = client.sweep_portfolio(date_preset=args.date_preset)
                _emit_output(runtime, {"date_preset": args.date_preset, "accounts": rows, "count": len(rows)}, fmt=fmt)
            elif args.action == "permissions":
                perms = client.get_permissions(args.account)
                _emit_output(runtime, {"account_id": args.account, "permissions": perms}, fmt=fmt)
            elif args.action == "watchdog":
                health = client.evaluate_account_health(
                    args.account,
                    date_preset=args.date_preset,
                    max_cpa=args.max_cpa,
                    min_ctr=args.min_ctr,
                    max_frequency=args.max_frequency,
                )
                _emit_output(runtime, health, fmt=fmt)
            elif args.action == "rules" and args.rules_action == "list":
                rules = client.list_ad_rules(args.account)
                _emit_output(runtime, {"account_id": args.account, "rules": rules, "count": len(rules)}, fmt=fmt)
            elif args.action in ("publish-campaign", "publish-post", "batch-publish", "rules"):
                from agent_marketer.modules.meta_publisher import MetaPublisherService

                exec_runtime = runtime
                if not args.dry_run:
                    exec_runtime = MarketingRuntime(
                        WorkspaceContext(
                            workspace_dir=Path(args.workspace).resolve(),
                            mode="approval_gated",
                            approval_hook=lambda _act: bool(args.yes),
                        )
                    )
                publisher = MetaPublisherService(client=client, safety=exec_runtime.safety)
                if args.action == "publish-campaign":
                    plan_data = json.loads(Path(args.plan).read_text(encoding="utf-8"))
                    out = publisher.publish_campaign_plan(plan_data, dry_run=bool(args.dry_run))
                    _emit_output(exec_runtime, out, fmt=fmt)
                elif args.action == "batch-publish":
                    batch_data = json.loads(Path(args.file).read_text(encoding="utf-8"))
                    out = publisher.publish_content_batch(
                        batch_data,
                        public_media_base_url=args.public_media_base_url or vault.get_setting("PUBLIC_MEDIA_BASE_URL") or None,
                        dry_run=bool(args.dry_run),
                    )
                    _emit_output(exec_runtime, out, fmt=fmt)
                elif args.action == "rules":
                    days_list = [int(d.strip()) for d in args.days.split(",") if d.strip()]
                    ent_ids = [e.strip() for e in args.entities.split(",") if e.strip()]
                    out = publisher.apply_schedule_rules(
                        args.account,
                        entity_ids=ent_ids,
                        start_time=args.start,
                        pause_time=args.pause,
                        entity_type=args.entity_type,
                        days=days_list,
                        rule_prefix=args.prefix,
                        dry_run=bool(args.dry_run),
                    )
                    _emit_output(exec_runtime, out, fmt=fmt)
                else:
                    spec = {
                        "account_id": args.account,
                        "kind": args.kind,
                        "media": args.media,
                        "page_id": args.page_id,
                        "ig_user_id": args.ig_user_id,
                        "caption": args.caption,
                        "scheduled_at": args.scheduled_at,
                    }
                    out = publisher.publish_organic_post(spec, dry_run=bool(args.dry_run))
                    _emit_output(exec_runtime, out, fmt=fmt)
            return 0

        if args.group == "google":
            from agent_marketer.integrations.google_ads_client import GoogleAdsClient
            from agent_marketer.integrations.meta_token_vault import TokenVault

            vault = TokenVault(db_path=Path(args.workspace) / "meta_tokens.db")
            client = GoogleAdsClient(vault=vault)
            if args.action == "status":
                _emit_output(runtime, {"accounts": vault.list_status(platform="google_ads")}, fmt=fmt)
            elif args.action == "probe":
                _emit_output(runtime, client.probe_account(args.account), fmt=fmt)
            elif args.action == "campaigns":
                rows = client.get_campaigns(args.account, date_preset=args.date_preset)
                _emit_output(runtime, {"account_id": args.account, "date_preset": args.date_preset, "items": rows, "count": len(rows)}, fmt=fmt)
            elif args.action == "build":
                from agent_marketer.modules.google_ads_builder import compile_editor_csv, generate_campaign_plan_with_ai

                resp, plan, issues = generate_campaign_plan_with_ai(runtime.ai, brief=args.brief, final_url=args.url)
                csv_text = compile_editor_csv(plan)
                if args.out:
                    Path(args.out).write_text(csv_text, encoding="utf-8-sig")
                _emit_output(
                    runtime,
                    {"provider": resp.provider, "model": resp.model, "title": plan.title, "issues": [i.model_dump() for i in issues], "out": args.out or None},
                    fmt=fmt,
                )
            return 0

        if args.group == "ai":
            if args.action == "health":
                from dataclasses import asdict

                _emit_output(runtime, {"providers": [asdict(h) for h in runtime.ai.router.health()]}, fmt=fmt)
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
