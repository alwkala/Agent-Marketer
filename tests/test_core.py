from __future__ import annotations

import csv
import importlib.util
from pathlib import Path

from fastapi.testclient import TestClient
import yaml

ROOT = Path(__file__).resolve().parents[1]


def _load_module(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_web_app_fresh_db_startup(tmp_path, monkeypatch) -> None:
    """Verify web/app.py initializes all SQLite tables cleanly on a fresh clone."""
    web_app = _load_module("agent_marketer_web_app", "web/app.py")
    monkeypatch.setattr(web_app, "DB_PATH", tmp_path / "fresh_pipeline.sqlite3")

    with TestClient(web_app.app) as client:
        assert client.get("/").status_code == 200
        meta = client.get("/api/meta")
        assert meta.status_code == 200
        assert len(meta.json()["categories"]) >= 1

        dash = client.get("/api/dashboard")
        assert dash.status_code == 200
        assert dash.json()["stats"] == {}

        prospects = client.get("/api/prospects")
        assert prospects.status_code == 200
        assert prospects.json()["total"] == 0


def test_merge_prospects_master_dedup(tmp_path) -> None:
    """Verify merge_prospects_master loads, deduplicates, and exports sample CSVs."""
    merger = _load_module("merge_prospects_master", "tools/merge_prospects_master.py")
    sample = ROOT / "data" / "examples" / "sample_prospects.csv"
    records = merger.merge_prospect_files([sample, sample])
    assert len(records) == 3

    out_csv = tmp_path / "merged.csv"
    out_xlsx = tmp_path / "merged.xlsx"
    merger.save_csv_and_xlsx(records, out_csv, out_xlsx)
    assert out_csv.exists() and out_xlsx.exists()


def test_export_crm_formats(tmp_path) -> None:
    """Verify CRM exporter generates all 4 importable CSV formats from synthetic fixture."""
    crm = _load_module("export_crm", "tools/export_crm.py")
    sample = ROOT / "data" / "examples" / "sample_prospects.csv"
    accounts = crm.load_verified_prospects(sample)
    assert len(accounts) == 3

    c_path, ct_path = crm.export_hubspot(accounts, tmp_path)
    z_path = crm.export_zoho(accounts, tmp_path)
    sf_path = crm.export_salesforce(accounts, tmp_path)
    gc_path = crm.export_google_contacts(accounts, tmp_path)

    for csv_file in (c_path, ct_path, z_path, sf_path, gc_path):
        assert csv_file.exists()
        with csv_file.open(encoding="utf-8-sig") as f:
            rows = list(csv.reader(f))
        assert len(rows) == 4  # header + 3 sample records


def test_google_ads_assets_valid() -> None:
    """Verify GAQL library YAML and QAHERA-PRINT-001 base HTML template are valid."""
    gaql = yaml.safe_load((ROOT / "tools" / "google_ads" / "gaql_library.yaml").read_text(encoding="utf-8"))
    assert "presets" in gaql and len(gaql["presets"]) >= 8
    html_tpl = (ROOT / "tools" / "google_ads" / "qahera_report_template.html").read_text(encoding="utf-8")
    assert ".qhr-print-sheet" in html_tpl


def test_seo_landing_audit_parses_metadata_and_jsonld() -> None:
    """Verify seo_landing_audit scores valid landing HTML cleanly and catches malformed JSON-LD."""
    seo = _load_module("seo_landing_audit", "tools/seo_landing_audit.py")
    valid_html = """<!doctype html><html lang="en" dir="ltr"><head>
    <title>Enterprise Growth Marketing Platform For B2B Teams Here</title>
    <meta name="description" content="Audit paid campaigns, validate bilingual landing pages, and launch B2B acquisition workflows with verifiable telemetry and zero guesswork for modern teams.">
    <link rel="canonical" href="https://example.com/en/">
    <link rel="alternate" hreflang="ar" href="https://example.com/ar/">
    <meta property="og:title" content="Enterprise Growth Platform">
    <meta property="og:image" content="https://example.com/og.png">
    <script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization","name":"Acme"}</script>
    </head><body><h1>Enterprise Growth Marketing</h1></body></html>"""
    res = seo.audit_html(valid_html, status_code=200, ttfb_ms=180.0)
    assert res["score"] == 100
    assert res["h1_count"] == 1
    assert res["jsonld_types"] == ["Organization"]
    assert res["hreflang"]["ar"] == "https://example.com/ar/"

    bad_html = "<html><head><script type='application/ld+json'>{bad json</script></head><body></body></html>"
    bad_res = seo.audit_html(bad_html)
    assert bad_res["score"] < 70
    assert any(i["severity"] == "HIGH" for i in bad_res["issues"])


def test_safety_gate_blocks_destructive_commands_and_tokens() -> None:
    """Verify tools/safety_gate.py blocks force pushes, secret staging, and inline tokens."""
    gate = _load_module("safety_gate", "tools/safety_gate.py")
    assert gate.validate_command("pytest -q tests/")["safe"] is True
    assert gate.validate_command("git push --force origin main")["safe"] is False
    assert gate.validate_command("git add .env")["safe"] is False
    assert gate.validate_command("echo pipeboard_" + "1234567890abcdef")["safe"] is False
