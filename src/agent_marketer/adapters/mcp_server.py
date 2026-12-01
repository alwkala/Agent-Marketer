"""Generic MCP Server & tool/resource dispatcher for Agent-Marketer."""
from __future__ import annotations

import json
from typing import Any, Callable

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.runtime import MarketingRuntime


def build_mcp_dispatcher(context: WorkspaceContext) -> dict[str, Callable[..., Any]]:
    """Builds typed tool callables backed by MarketingRuntime for MCP or JSON-RPC."""
    runtime = MarketingRuntime(context)

    def skills_list() -> dict[str, Any]:
        return runtime.envelope(runtime.skills.list_skills())

    def skills_resolve(query: str, slug: str | None = None, ref: str | None = None) -> dict[str, Any]:
        if slug and ref:
            return runtime.envelope({"slug": slug, "ref": ref, "content": runtime.skills.load_reference(slug, ref)})
        if slug:
            return runtime.envelope(runtime.skills.get_skill(slug))
        return runtime.envelope(runtime.skills.resolve_intent(query))

    def seo_audit_landing_page(url: str | None = None, html: str | None = None, file: str | None = None) -> dict[str, Any]:
        if html:
            return runtime.envelope(runtime.seo.audit_html_text(html))
        if file:
            return runtime.envelope(runtime.seo.audit_file(file))
        if url:
            return runtime.envelope(runtime.seo.audit_url(url))
        raise ValueError("Supply one of url, html, or file")

    def prospects_query(status: str | None = None, country: str | None = None, limit: int = 100) -> dict[str, Any]:
        rows = runtime.prospects.query(status=status, country=country, limit=limit)
        return runtime.envelope({"items": rows, "count": len(rows)})

    def safety_validate_command(command: str) -> dict[str, Any]:
        return runtime.envelope(runtime.safety.validate_command(command))

    def reports_render_qahera(
        title: str,
        subtitle: str = "",
        lang: str = "en",
        summary: str = "",
        output_filename: str | None = None,
    ) -> dict[str, Any]:
        return runtime.envelope(
            runtime.reports.render_qahera_html(
                title=title,
                subtitle=subtitle,
                lang=lang,
                summary=summary,
                output_filename=output_filename,
            )
        )

    return {
        "skills_list": skills_list,
        "skills_resolve": skills_resolve,
        "seo_audit_landing_page": seo_audit_landing_page,
        "prospects_query": prospects_query,
        "safety_validate_command": safety_validate_command,
        "reports_render_qahera": reports_render_qahera,
    }


def serve_mcp_stdio(context: WorkspaceContext) -> None:
    """Runs an MCP stdio server if the optional `mcp` extra is installed."""
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError as exc:  # pragma: no cover - depends on optional extra
        raise RuntimeError(
            "MCP server mode requires the optional `mcp` package. Install with: pip install 'agent-marketer[mcp]'"
        ) from exc

    runtime = MarketingRuntime(context)
    tools = build_mcp_dispatcher(context)
    mcp = FastMCP("agent-marketer")

    for name, fn in tools.items():
        mcp.tool(name=name)(fn)

    @mcp.resource("skill://{slug}/SKILL.md")
    def read_skill_resource(slug: str) -> str:
        return json.dumps(runtime.skills.get_skill(slug), ensure_ascii=False, indent=2)

    mcp.run(transport="stdio")
