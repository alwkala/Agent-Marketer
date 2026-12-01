from __future__ import annotations

import csv
import io
import json
import sqlite3
import subprocess
import sys
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "prospects" / "prospect_pipeline.sqlite3"
WEB = Path(__file__).resolve().parent
COUNTRIES = [
    {"code": "SA", "name_ar": "السعودية", "name_en": "Saudi Arabia"},
    {"code": "AE", "name_ar": "الإمارات", "name_en": "UAE"},
    {"code": "KW", "name_ar": "الكويت", "name_en": "Kuwait"},
    {"code": "OM", "name_ar": "سلطنة عُمان", "name_en": "Oman"},
    {"code": "LY", "name_ar": "ليبيا", "name_en": "Libya"},
    {"code": "QA", "name_ar": "قطر", "name_en": "Qatar"},
    {"code": "EG", "name_ar": "مصر", "name_en": "Egypt"},
]
CATEGORIES = [
    ("mosque_care", "رعاية وتشغيل المساجد", "رعاية، تنظيف، تكييف وصيانة"),
    ("mosque_construction", "عمارة وبناء المساجد", "بناء وتطوير المساجد والجوامع"),
    ("mosque_maintenance", "صيانة وترميم المساجد", "ترميم وتجديد وتشغيل"),
    ("endowments", "الأوقاف والمبرات", "أوقاف ومؤسسات مانحة"),
    ("charities", "الجمعيات الخيرية", "جمعيات أهلية وخيرية"),
    ("mosque_admin", "إدارات ولجان المساجد", "إدارات ولجان ومجالس المساجد"),
    ("government", "الجهات الحكومية", "وزارات وهيئات الشؤون الإسلامية"),
    ("contractors", "المقاولون", "مقاولو البناء والتشطيبات وMEP"),
    ("consultants", "الاستشاريون", "المكاتب المعمارية والهندسية"),
    ("suppliers", "الموردون", "الإنارة والتجهيزات والأثاث"),
]
POOL = ThreadPoolExecutor(max_workers=3)
JOBS: dict[str, dict[str, Any]] = {}
LOCK = threading.Lock()

app = FastAPI(title="Marketing Intelligence Console", version="0.1.0")
app.mount("/static", StaticFiles(directory=WEB / "static"), name="static")


def db() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    return conn


def ensure_db() -> None:
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS ui_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT, entity_key TEXT NOT NULL,
            note TEXT NOT NULL, created_at TEXT NOT NULL)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS jobs (
            job_id TEXT PRIMARY KEY, run_id INTEGER, status TEXT, progress INTEGER DEFAULT 0,
            message TEXT, request_json TEXT, stdout TEXT, stderr TEXT,
            created_at TEXT, updated_at TEXT)""")
        if conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='runs'").fetchone():
            run_cols = {row[1] for row in conn.execute("PRAGMA table_info(runs)").fetchall()}
            if "categories" not in run_cols: conn.execute("ALTER TABLE runs ADD COLUMN categories TEXT DEFAULT ''")
            if "source" not in run_cols: conn.execute("ALTER TABLE runs ADD COLUMN source TEXT DEFAULT 'pipeline'")
        conn.commit()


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


@app.on_event("startup")
def startup() -> None:
    ensure_db()


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return (WEB / "templates" / "index.html").read_text(encoding="utf-8")


@app.get("/api/meta")
def meta() -> dict[str, Any]:
    return {"countries": COUNTRIES, "categories": [{"code": c, "name": n, "description": d} for c, n, d in CATEGORIES]}


@app.get("/api/dashboard")
def dashboard() -> dict[str, Any]:
    with db() as conn:
        stats = conn.execute("SELECT status, COUNT(*) count FROM prospects GROUP BY status").fetchall()
        runs = conn.execute("SELECT * FROM runs WHERE countries IS NOT NULL AND countries<>'' AND (notes IS NULL OR notes NOT LIKE 'Database initialized%') ORDER BY run_id DESC LIMIT 8").fetchall()
        countries = conn.execute("SELECT country, COUNT(*) count FROM prospects GROUP BY country ORDER BY count DESC").fetchall()
    return {"stats": {row["status"]: row["count"] for row in stats}, "runs": rows_to_json(runs), "countries": rows_to_json(countries)}


@app.get("/api/prospects")
def prospects(country: list[str] | None = Query(default=None), category: list[str] | None = Query(default=None), status: list[str] | None = Query(default=None), search: str = "", limit: int = Query(default=100, ge=1, le=5000), offset: int = Query(default=0, ge=0)) -> dict[str, Any]:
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
        selected = [country_names[c] for c in request.countries if c in country_names]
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
            js = ROOT / "tools" / "playwright" / "discover_prospects.js"
            if py_disc.exists():
                cmd = [sys.executable, str(py_disc), f"--limit={request.batch_size}", f"--countries={','.join(selected)}", f"--categories={','.join(request.categories)}", f"--out={out}"]
            else:
                cmd = ["node", str(js), f"--limit={request.batch_size}", f"--countries={','.join(selected)}", f"--categories={','.join(request.categories)}", f"--out={out}"]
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
