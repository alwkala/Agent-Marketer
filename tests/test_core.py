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
