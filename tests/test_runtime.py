"""Tests for Agent-Marketer embeddable runtime, skills bridge, security guards, and adapters."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from agent_marketer import MarketingRuntime, SafetyViolationError, WorkspaceContext  # noqa: E402
from agent_marketer.adapters.http_sidecar import create_sidecar_app  # noqa: E402
from agent_marketer.adapters.mcp_server import build_mcp_dispatcher  # noqa: E402


def test_runtime_isolation_and_skills_discovery(tmp_path: Path) -> None:
    events: list[str] = []
    ctx = WorkspaceContext(
        workspace_dir=tmp_path,
        skills_dir=ROOT / ".agents" / "skills",
        event_hook=lambda name, _: events.append(name),
    )
    runtime = MarketingRuntime(ctx)

    assert runtime.db.db_path.is_file()
    skills = runtime.skills.list_skills()
    slugs = {s["slug"] for s in skills}
    assert {"tidyfactor-seo", "google-ads-performance", "meta-ads-performance", "prospect-pipeline", "openai-ads-performance", "landing-page-architect"}.issubset(slugs)
    openai_skill = next(item for item in skills if item["slug"] == "openai-ads-performance")
    assert openai_skill["safety_tier"] == "external"
    assert openai_skill["runtime_actions"] == ["reports.render_qahera_html"]
    landing_skill = next(item for item in skills if item["slug"] == "landing-page-architect")
    assert landing_skill["safety_tier"] == "local"
    assert "seo.audit_file" in landing_skill["runtime_actions"]

    resolved = runtime.skills.resolve_intent("technical seo audit json-ld")
    assert any(m["slug"] == "tidyfactor-seo" for m in resolved["matches"])
    assert "seo.audit_url" in resolved["recommended_actions"]

    ref_text = runtime.skills.load_reference("tidyfactor-seo", "SKILL.md")
    assert "Technical SEO" in ref_text

    with pytest.raises(SafetyViolationError):
        runtime.skills.load_reference("tidyfactor-seo", "../../README.md")


def test_ssrf_and_path_containment(tmp_path: Path) -> None:
    runtime = MarketingRuntime.from_path(tmp_path)

    for bad_url in ("http://127.0.0.1:8080/", "http://169.254.169.254/latest/meta-data", "file:///etc/passwd"):
        with pytest.raises(SafetyViolationError):
            runtime.safety.validate_url(bad_url)

    with pytest.raises(SafetyViolationError):
        runtime.seo.audit_file(tmp_path.parent / "secret.html")

    sample = tmp_path / "landing.html"
    sample.write_text(
        "<html lang='en'><body><h1>Landing Page Title</h1></body></html>",
        encoding="utf-8",
    )
    audit = runtime.seo.audit_file("landing.html")
    assert audit["read_only"] is True
    assert audit["h1_count"] == 1


def test_approval_hook_and_qahera_report(tmp_path: Path) -> None:
    ro = MarketingRuntime.from_path(tmp_path, mode="read_only")
    with pytest.raises(SafetyViolationError):
        ro.safety.require_approval({"op": "create_campaign"})

    denied = MarketingRuntime.from_path(tmp_path, mode="approval_gated", approval_hook=lambda _: False)
    with pytest.raises(SafetyViolationError):
        denied.safety.require_approval({"op": "create_campaign"})

    allowed = MarketingRuntime.from_path(tmp_path, mode="approval_gated", approval_hook=lambda _: True)
    assert allowed.safety.require_approval({"op": "create_campaign"}) is True

    rep = allowed.reports.render_qahera_html(
        title="Executive Audit",
        lang="en",
        kpis=[{"label": "ROAS", "value": "4.2x"}],
        output_filename="audit.html",
    )
    assert Path(rep["output_path"]).is_file()
    assert "Executive Audit" in rep["html"]


def test_http_sidecar_and_mcp_dispatcher(tmp_path: Path) -> None:
    ctx = WorkspaceContext(workspace_dir=tmp_path, skills_dir=ROOT / ".agents" / "skills")
    app = create_sidecar_app(ctx, api_token="test-token")
    client = TestClient(app)

    assert client.get("/health").json()["data"]["status"] == "ok"
    assert client.get("/v1/skills").status_code == 401

    headers = {"Authorization": "Bearer test-token"}
    skills_resp = client.get("/v1/skills", headers=headers)
    assert skills_resp.status_code == 200
    assert skills_resp.json()["ok"] is True

    seo_resp = client.post(
        "/v1/seo/audit",
        headers=headers,
        json={"html": "<html lang='en'><head><title>Valid Test Landing Page Title For SEO Audit</title></head><body><h1>Hero</h1></body></html>"},
    )
    assert seo_resp.status_code == 200
    assert seo_resp.json()["data"]["h1_count"] == 1

    safety_resp = client.post("/v1/safety/validate", headers=headers, json={"command": "rm -rf /"})
    assert safety_resp.status_code == 200
    assert safety_resp.json()["data"]["safe"] is False

    refs_resp = client.get("/v1/skills/landing-page-architect/references", headers=headers)
    assert refs_resp.status_code == 200
    assert "references/conversion-anatomy.md" in refs_resp.json()["data"]["references"]

    compact_resp = client.get("/v1/skills/landing-page-architect?compact=true", headers=headers)
    assert compact_resp.status_code == 200
    assert "content" not in compact_resp.json()["data"]

    audit_resp = client.get("/v1/audit/summary", headers=headers)
    assert audit_resp.status_code == 200
    assert audit_resp.json()["data"]["total_recent"] >= 1

    mcp_tools = build_mcp_dispatcher(ctx)
    assert mcp_tools["skills_list"]()["ok"] is True
    assert "references/conversion-anatomy.md" in mcp_tools["skills_references"]("landing-page-architect")["data"]["references"]
    assert mcp_tools["audit_summary"]()["data"]["total_recent"] >= 1
    assert mcp_tools["safety_validate_command"]("pytest -q tests/")["data"]["safe"] is True
    seo_doc = mcp_tools["seo_audit_landing_page"].__doc__
    assert seo_doc is not None and "read-only" in seo_doc
    with pytest.raises(ValueError, match="exactly one"):
        mcp_tools["seo_audit_landing_page"]()
    with pytest.raises(ValueError, match="between 1 and 500"):
        mcp_tools["prospects_query"](limit=501)
    with pytest.raises(ValueError, match="lang must"):
        mcp_tools["reports_render_qahera"](title="Test", lang="fr")


def test_doctor_and_init_env(tmp_path: Path) -> None:
    from agent_marketer.core.doctor import init_env_file

    (tmp_path / ".env.example").write_text("GOOGLE_CLOUD_PROJECT=\n", encoding="utf-8")
    runtime = MarketingRuntime.from_path(tmp_path, skills_dir=ROOT / ".agents" / "skills")
    report = runtime.doctor(project_root=tmp_path)

    assert report["ready_for_core"] is True
    assert report["skills"]["count"] >= 8
    assert report["env"]["env_file_present"] is False

    created = init_env_file(tmp_path)
    assert created["created"] is True
    assert (tmp_path / ".env").is_file()
    second = init_env_file(tmp_path)
    assert second["created"] is False


def test_safe_sync_preserves_operational_data(tmp_path: Path) -> None:
    from agent_marketer.core.sync import safe_sync_workspace

    src = tmp_path / "upstream"
    dst = tmp_path / "private_archive"
    (src / "src").mkdir(parents=True)
    (src / "src" / "app.py").write_text("v = '0.16.0'\n", encoding="utf-8")
    (src / "data").mkdir()
    (src / "data" / "example.csv").write_text("upstream\n", encoding="utf-8")
    (src / ".env").write_text("UPSTREAM=1\n", encoding="utf-8")

    (dst / "data").mkdir(parents=True)
    (dst / "data" / "client.sqlite3").write_text("PRIVATE_DB", encoding="utf-8")
    (dst / ".env").write_text("CLIENT_SECRET=keep\n", encoding="utf-8")

    dry = safe_sync_workspace(src, dst, dry_run=True)
    assert dry["dry_run"] is True
    assert dry["files_synced"] == 1
    assert not (dst / "src" / "app.py").exists()

    res = safe_sync_workspace(src, dst, dry_run=False)
    assert res["files_synced"] == 1
    assert (dst / "src" / "app.py").read_text(encoding="utf-8") == "v = '0.16.0'\n"
    assert (dst / "data" / "client.sqlite3").read_text(encoding="utf-8") == "PRIVATE_DB"
    assert (dst / ".env").read_text(encoding="utf-8") == "CLIENT_SECRET=keep\n"


def test_audit_logger_redaction_context_pack_and_cli_envelopes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from agent_marketer import cli

    ws = tmp_path / "ws"
    rt = MarketingRuntime.from_path(ws)
    rt.context.emit("test.secret_event", {"token": "super_secret", "note": "Bearer abc1234567890"})
    summary = rt.audit_summary()
    assert summary["total_recent"] >= 1
    last = rt.audit_tail(limit=1)[0]
    assert last["payload"]["token"] == "[REDACTED]"
    assert "[REDACTED]" in last["payload"]["note"]

    pack = rt.skills.get_context_pack("landing-page-architect", include_content=False)
    assert "content" not in pack
    assert "references/conversion-anatomy.md" in pack["references"]

    rc = cli.main(["--workspace", str(ws), "prospects", "query", "--limit", "10"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["ok"] is True and out["data"]["count"] == 0

    err_rc = cli.main(["--workspace", str(ws), "sync", "--source", str(tmp_path / "missing"), "--target", str(ws)])
    assert err_rc == 1
    err_out = json.loads(capsys.readouterr().out)
    assert err_out["ok"] is False
    assert err_out["error"]["type"] == "ValueError"


def test_meta_token_redaction_command_block_and_doctor_mcp_names(tmp_path: Path) -> None:
    from agent_marketer.core.doctor import _read_configured_mcp_servers

    ws = tmp_path / "ws"
    rt = MarketingRuntime.from_path(ws)

    fake_meta_token = "EAAP" + "A1B2C3D4E5F6G7H8I9J0K1L2"
    check = rt.safety.validate_command(f"curl -H 'Authorization: Bearer {fake_meta_token}'")
    assert check["safe"] is False
    assert check["rule"] == "inline_secret_token"

    rt.context.emit("test.meta_event", {"raw": f"token={fake_meta_token}"})
    last = rt.audit_tail(limit=1)[0]
    assert fake_meta_token not in last["payload"]["raw"]
    assert "[REDACTED]" in last["payload"]["raw"]

    mcp_cfg = tmp_path / "mcp_config.json"
    mcp_cfg.write_text(
        '{"mcpServers": {"meta-ads": {"serverUrl": "https://mcp.facebook.com/ads", "headers": {"Authorization": "Bearer secret"}}}}',
        encoding="utf-8",
    )
    info = _read_configured_mcp_servers(mcp_cfg)
    assert info == {"config_present": True, "configured": ["meta-ads"]}
