from __future__ import annotations

import csv
import io
import json
import logging
import os
import sqlite3
import subprocess
import sys
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if SRC_DIR.is_dir() and str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from agent_marketer.core.storage import DatabaseManager
from agent_marketer.integrations.env_loader import load_repo_env

LOGGER = logging.getLogger(__name__)
load_repo_env()

DATA_ROOT = Path(os.environ.get("AGENT_MARKETER_WORKSPACE", str(ROOT / "data"))).resolve()
DB_PATH = DATA_ROOT / "prospects" / "prospect_pipeline.sqlite3"
PRESET_PATH = ROOT / "config" / "vertical_preset.yaml"
WEB = Path(__file__).resolve().parent
DB_MANAGER = DatabaseManager(DB_PATH)

DEFAULT_COUNTRIES = [
    {"code": "SA", "name_ar": "السعودية", "name_en": "Saudi Arabia"},
    {"code": "AE", "name_ar": "الإمارات", "name_en": "UAE"},
    {"code": "KW", "name_ar": "الكويت", "name_en": "Kuwait"},
    {"code": "OM", "name_ar": "سلطنة عُمان", "name_en": "Oman"},
    {"code": "LY", "name_ar": "ليبيا", "name_en": "Libya"},
    {"code": "QA", "name_ar": "قطر", "name_en": "Qatar"},
    {"code": "EG", "name_ar": "مصر", "name_en": "Egypt"},
]
DEFAULT_CATEGORIES = [
    ("enterprise_buyers", "المشترون المؤسسيون", "شركات ومؤسسات الشراء المباشر والمناقصات"),
    ("contractors", "المقاولون والتنفيذ", "شركات المقاولات والإنشاءات والتجهيز"),
    ("consultants", "الاستشاريون والمكاتب الهندسية", "مكاتب التصميم والهندسة والاستشارات"),
    ("distributors", "الموزعون والوكلاء", "شركاء التوزيع الإقليميون وتجار الجملة"),
    ("ecommerce_retail", "التجارة الإلكترونية والتجزئة", "متاجر إلكترونية وعلامات تجزئة"),
    ("saas_b2b", "البرمجيات والخدمات السحابية", "شركات التقنية وخدمات B2B"),
    ("government", "الجهات الحكومية والعامة", "الهيئات الرسمية وبوابات المشتريات"),
    ("charities_endowments", "الجمعيات والأوقاف", "المؤسسات الأهلية والخيرية والمانحة"),
]


def load_preset() -> tuple[list[dict[str, str]], list[tuple[str, str, str]]]:
    if not PRESET_PATH.exists():
        return DEFAULT_COUNTRIES, DEFAULT_CATEGORIES
    data = yaml.safe_load(PRESET_PATH.read_text(encoding="utf-8")) or {}
    countries = data.get("countries") or DEFAULT_COUNTRIES
    raw_cats = data.get("categories") or []
    categories = [
        (c["code"], c["name_ar"], c.get("description", ""))
        for c in raw_cats if isinstance(c, dict) and c.get("code") and c.get("name_ar")
    ] or DEFAULT_CATEGORIES
    return countries, categories


COUNTRIES, CATEGORIES = load_preset()
POOL = ThreadPoolExecutor(max_workers=3)
JOBS: dict[str, dict[str, Any]] = {}
LOCK = threading.Lock()


@asynccontextmanager
async def lifespan(_: FastAPI):
    ensure_db()
    yield


app = FastAPI(title="Marketing Intelligence Console", version="0.16.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=WEB / "static"), name="static")


@app.middleware("http")
async def _ui_token_guard(request: Request, call_next: Any):
    expected = os.getenv("AGENT_MARKETER_UI_TOKEN", "").strip()
    if expected and request.url.path.startswith("/ui"):
        auth = request.headers.get("Authorization", "")
        bearer = auth[7:].strip() if auth.startswith("Bearer ") else ""
        query_tok = request.query_params.get("token", "").strip()
        if bearer != expected and query_tok != expected:
            return JSONResponse({"detail": "Unauthorized"}, status_code=401)
    return await call_next(request)


def _get_db_manager() -> DatabaseManager:
    global DB_MANAGER
    if DB_MANAGER.db_path != DB_PATH:
        DB_MANAGER = DatabaseManager(DB_PATH)
    return DB_MANAGER


def db() -> sqlite3.Connection:
    return _get_db_manager().connect()


def ensure_db() -> None:
    _get_db_manager().ensure_schema()


def stamp() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def persist_job(job_id: str, **values: Any) -> None:
    with db() as conn:
        columns = ", ".join(f"{key}=?" for key in values)
        conn.execute(f"UPDATE jobs SET {columns}, updated_at=? WHERE job_id=?", [*values.values(), stamp(), job_id])
        conn.commit()


def country_sql(code: str) -> tuple[str, str]:
    names = {"SA": "Saudi Arabia", "AE": "UAE", "KW": "Kuwait", "OM": "Oman", "LY": "Libya", "QA": "Qatar", "EG": "Egypt"}
    return names.get(code, code), code


def rows_to_json(rows: list[sqlite3.Row]) -> list[dict[str, Any]]:
    return [dict(row) for row in rows]


class JobRequest(BaseModel):
    countries: list[str] = Field(default_factory=lambda: ["OM", "LY"])
    categories: list[str] = Field(default_factory=list)
    sources: list[str] = Field(default_factory=lambda: ["google_playwright", "linkedin"])
    batch_size: int = Field(default=100, ge=100, le=500)
    custom_query: str = ""
    custom_country: str = ""


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    from web.htmx_routes import render_dashboard_page

    return HTMLResponse(render_dashboard_page(DATA_ROOT))


@app.get("/api/meta")
def meta() -> dict[str, Any]:
    return {"countries": COUNTRIES, "categories": [{"code": c, "name": n, "description": d} for c, n, d in CATEGORIES]}


@app.get("/api/dashboard")
def dashboard() -> dict[str, Any]:
    ensure_db()
    with db() as conn:
        stats = conn.execute("SELECT status, COUNT(*) count FROM prospects GROUP BY status").fetchall()
        runs = conn.execute("SELECT * FROM runs WHERE countries IS NOT NULL AND countries<>'' AND (notes IS NULL OR notes NOT LIKE 'Database initialized%') ORDER BY run_id DESC LIMIT 8").fetchall()
        countries = conn.execute("SELECT country, COUNT(*) count FROM prospects GROUP BY country ORDER BY count DESC").fetchall()
    return {"stats": {row["status"]: row["count"] for row in stats}, "runs": rows_to_json(runs), "countries": rows_to_json(countries)}


@app.get("/api/prospects")
def prospects(country: list[str] | None = Query(default=None), category: list[str] | None = Query(default=None), status: list[str] | None = Query(default=None), search: str = "", limit: int = Query(default=100, ge=1, le=5000), offset: int = Query(default=0, ge=0)) -> dict[str, Any]:
    ensure_db()
    clauses, params = [], []
    if country:
        translated = [country_sql(c)[0] for c in country]
        clauses.append("country IN (" + ",".join("?" for _ in translated) + ")"); params.extend(translated)
    if status:
        clauses.append("status IN (" + ",".join("?" for _ in status) + ")"); params.extend(status)
    if category:
        clauses.append("category IN (" + ",".join("?" for _ in category) + ")"); params.extend(category)
    if search:
        clauses.append("(name LIKE ? OR website LIKE ? OR description LIKE ?)"); params.extend([f"%{search}%"] * 3)
    where = " WHERE " + " AND ".join(clauses) if clauses else ""
    with db() as conn:
        total = conn.execute("SELECT COUNT(*) FROM prospects" + where, params).fetchone()[0]
        rows = conn.execute("SELECT * FROM prospects" + where + " ORDER BY last_seen DESC, name LIMIT ? OFFSET ?", params + [limit, offset]).fetchall()
    return {"items": rows_to_json(rows), "total": total, "limit": limit, "offset": offset}


@app.patch("/api/prospects/{entity_key}")
def update_prospect(entity_key: str, payload: dict[str, str]) -> dict[str, str]:
    allowed = {"candidate", "review", "verified", "rejected", "blocked"}
    if payload.get("status") not in allowed: raise HTTPException(400, "Invalid status")
    with db() as conn:
        cur = conn.execute("UPDATE prospects SET status=? WHERE entity_key=?", (payload["status"], entity_key)); conn.commit()
    if cur.rowcount == 0: raise HTTPException(404, "Prospect not found")
    return {"status": "updated"}


def run_job(job_id: str, request: JobRequest) -> None:
    with LOCK: JOBS[job_id].update(status="running", progress=10, message="تهيئة المهمة")
    persist_job(job_id, status="running", progress=10, message="تهيئة المهمة")
    try:
        # Adapters are invoked as subprocesses so a long run cannot block FastAPI.
        out = ROOT / "data" / "discovery" / f"ui-{job_id}-google.json"
        country_names = {"SA":"Saudi Arabia","AE":"UAE","KW":"Kuwait","OM":"Oman","LY":"Libya","QA":"Qatar","EG":"Egypt"}
        selected = [country_names.get(c, c) for c in request.countries if c]
        if request.custom_country.strip():
            selected.append(request.custom_country.strip())
        cats = list(request.categories)
        if request.custom_query.strip():
            cats.append(request.custom_query.strip())
        message = ""
        local_message = ""
        local_status = "completed"
        if "local_archive" in request.sources:
            local = [sys.executable, str(ROOT / "tools" / "import_existing_prospects.py"), "--countries", ",".join(selected), "--categories", ",".join(request.categories), "--batch-size", str(request.batch_size), "--source", "local_archive"]
            result = subprocess.run(local, cwd=ROOT, check=True, capture_output=True, text=True, timeout=120)
            message = result.stdout[-500:] or "تم استيراد الأرشيف المحلي"
            status = "completed"
            try:
                summary = json.loads(result.stdout)
                if summary.get("new", 0) == 0: status = "partial"; message = "لم يضف الأرشيف أي سجل جديد؛ تم منع التكرار تلقائيًا.\n" + result.stdout[-400:]
            except json.JSONDecodeError: pass
            local_message, local_status = message, status
        if "google_playwright" in request.sources:
            py_disc = ROOT / "tools" / "discover_prospects.py"
            cmd = [sys.executable, str(py_disc), f"--limit={request.batch_size}", f"--countries={','.join(selected)}", f"--categories={','.join(cats)}", f"--out={out}"]
            discovery = subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True, timeout=300)
            raw_rows = json.loads(out.read_text(encoding="utf-8")) if out.exists() else []
            valid_rows = [row for row in raw_rows if row.get("status") != "error" and row.get("name")]
            if not valid_rows:
                message = "لم تصل نتائج قابلة للإدخال من المصدر. " + (raw_rows[0].get("description", "تحقق من الشبكة أو قيود المصدر") if raw_rows else "الملف فارغ")
                with LOCK: JOBS[job_id].update(progress=100, status="partial", message=message, output=str(out))
                persist_job(job_id, progress=100, status="partial", message=message, stdout=discovery.stdout, stderr=discovery.stderr)
                return
            source_file = out
            if "linkedin" in request.sources:
                scout_dir = ROOT / "data" / "discovery" / f"ui-{job_id}-scout"
                scout = [sys.executable, str(ROOT / "tools" / "scout" / "batch_scout.py"), "--input", str(out), "--platform", "linkedin", "--limit", str(request.batch_size), "--no-enrich", "--out-dir", str(scout_dir)]
                subprocess.run(scout, cwd=ROOT, check=True, capture_output=True, text=True, timeout=300)
                merged = ROOT / "data" / "discovery" / f"ui-{job_id}-merged.json"
                merge = [sys.executable, str(ROOT / "tools" / "merge_discovery.py"), "--google", str(out), "--scout-dir", str(scout_dir), "--out", str(merged)]
                subprocess.run(merge, cwd=ROOT, check=True, capture_output=True, text=True, timeout=60)
                source_file = merged
            with LOCK: JOBS[job_id].update(progress=70, message="تم الاكتشاف والإثراء؛ جارٍ الإدخال والتحقق")
            persist_job(job_id, progress=70, message="تم الاكتشاف والإثراء؛ جارٍ الإدخال والتحقق")
            ingest = [sys.executable, str(ROOT / "tools" / "prospect_pipeline.py"), "--seed-file", str(source_file), "--countries", ",".join(selected), "--batch-size", str(request.batch_size), "--verify"]
            result = subprocess.run(ingest, cwd=ROOT, check=True, capture_output=True, text=True, timeout=360)
            message = result.stdout[-500:] or "اكتمل التنقيب والتحقق"
        elif "local_archive" not in request.sources:
            init = [sys.executable, str(ROOT / "tools" / "prospect_pipeline.py"), "--init-only"]
            subprocess.run(init, cwd=ROOT, check=True, capture_output=True, text=True)
            local_message = "لم يتم اختيار مصدر اكتشاف"
            local_status = "partial"
        elif "google_playwright" not in request.sources:
            message = local_message or "اكتمل مصدر الأرشيف المحلي"
            with LOCK: JOBS[job_id].update(progress=100, status=local_status, message=message)
            persist_job(job_id, progress=100, status=local_status, message=message, stdout=message)
            return
        final_message = message if "google_playwright" in request.sources else local_message
        final_status = "completed" if "google_playwright" in request.sources else local_status
        with LOCK: JOBS[job_id].update(progress=100, status=final_status, message=final_message, output=str(out))
        persist_job(job_id, progress=100, status=final_status, message=final_message, stdout=final_message)
    except Exception as exc:
        error = str(exc)
        with LOCK: JOBS[job_id].update(progress=100, status="failed", message=error)
        persist_job(job_id, progress=100, status="failed", message=error, stderr=error)


@app.post("/api/jobs/discover", status_code=202)
def discover(request: JobRequest) -> dict[str, str]:
    ensure_db()
    job_id = uuid.uuid4().hex[:12]
    with LOCK: JOBS[job_id] = {"job_id": job_id, "status": "queued", "progress": 0, "message": "في الانتظار", "request": request.model_dump()}
    with db() as conn:
        conn.execute("INSERT INTO jobs(job_id,status,progress,message,request_json,created_at,updated_at) VALUES (?,?,?,?,?,?,?)", (job_id, "queued", 0, "في الانتظار", json.dumps(request.model_dump(), ensure_ascii=False), stamp(), stamp()))
        conn.commit()
    POOL.submit(run_job, job_id, request)
    return {"job_id": job_id}


@app.get("/api/jobs/{job_id}")
def job(job_id: str) -> dict[str, Any]:
    with LOCK:
        if job_id in JOBS: return dict(JOBS[job_id])
    with db() as conn:
        row = conn.execute("SELECT * FROM jobs WHERE job_id=?", (job_id,)).fetchone()
    if not row: raise HTTPException(404, "Job not found")
    result = dict(row)
    result["request"] = json.loads(result.pop("request_json") or "{}")
    return result


@app.get("/api/export")
def export_csv(country: list[str] | None = Query(default=None)) -> StreamingResponse:
    data = prospects(country=country, limit=5000)
    if not data["items"]: raise HTTPException(404, "No prospects")
    stream = io.StringIO(); writer = csv.DictWriter(stream, fieldnames=list(data["items"][0].keys())); writer.writeheader(); writer.writerows(data["items"]); stream.seek(0)
    return StreamingResponse(iter([stream.getvalue().encode("utf-8-sig")]), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=prospects-review.csv"})


try:
    from agent_marketer.integrations.google_oauth_routes import create_google_oauth_router
    from agent_marketer.integrations.meta_oauth_routes import create_meta_oauth_router
    from agent_marketer.integrations.meta_token_vault import TokenVault

    if os.getenv("TOKEN_ENCRYPTION_KEY"):
        _shared_vault = TokenVault(db_path=DATA_ROOT / "meta_tokens.db")
        app.include_router(create_meta_oauth_router(vault=_shared_vault))
        app.include_router(create_google_oauth_router(vault=_shared_vault))
    else:
        LOGGER.warning("TOKEN_ENCRYPTION_KEY is not set; /auth/{meta,google}/* routes disabled.")
except Exception as exc:
    LOGGER.warning("Failed to mount /auth/* OAuth routes: %s", exc)

from web.htmx_routes import create_htmx_router

app.include_router(create_htmx_router(DATA_ROOT))
