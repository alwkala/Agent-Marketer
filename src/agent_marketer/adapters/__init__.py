"""Host-agnostic adapters: Headless HTTP Sidecar and MCP Server."""
from agent_marketer.adapters.http_sidecar import create_sidecar_app, serve_http
from agent_marketer.adapters.mcp_server import build_mcp_dispatcher

__all__ = ["build_mcp_dispatcher", "create_sidecar_app", "serve_http"]
