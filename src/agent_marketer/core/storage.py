"""Unified SQLite WAL storage manager shared across Runtime, Web UI, and Pipelines."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


class DatabaseManager:
    """Manages SQLite connections, WAL concurrency settings, and schema migrations."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)

    def connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path, timeout=30)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA busy_timeout=30000;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        return conn

    def ensure_schema(self) -> None:
        with self.connect() as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS prospects (
                    entity_key TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    country TEXT,
                    city TEXT,
                    category TEXT,
                    segment TEXT,
                    website TEXT,
                    email TEXT,
                    phone TEXT,
                    social TEXT,
                    description TEXT,
                    evidence_url TEXT,
                    source TEXT,
                    status TEXT,
                    confidence TEXT,
                    first_seen TEXT,
                    last_seen TEXT,
                    http_status INTEGER,
                    final_url TEXT,
                    attempts INTEGER DEFAULT 0
                )"""
            )
            conn.execute(
                """CREATE TABLE IF NOT EXISTS runs (
                    run_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    started_at TEXT,
                    finished_at TEXT,
                    countries TEXT,
                    requested_results INTEGER,
                    discovered INTEGER DEFAULT 0,
                    new_records INTEGER DEFAULT 0,
                    duplicates INTEGER DEFAULT 0,
                    verified_live INTEGER DEFAULT 0,
                    rejected INTEGER DEFAULT 0,
                    notes TEXT,
                    categories TEXT DEFAULT '',
                    source TEXT DEFAULT 'pipeline'
                )"""
            )
            conn.execute(
                """CREATE TABLE IF NOT EXISTS search_log (
                    run_id INTEGER,
                    country TEXT,
                    query TEXT,
                    source TEXT,
                    fetched_at TEXT,
                    result_count INTEGER,
                    status TEXT
                )"""
            )
            conn.execute(
                """CREATE TABLE IF NOT EXISTS ui_notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    entity_key TEXT NOT NULL,
                    note TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )"""
            )
            conn.execute(
                """CREATE TABLE IF NOT EXISTS jobs (
                    job_id TEXT PRIMARY KEY,
                    run_id INTEGER,
                    status TEXT,
                    progress INTEGER DEFAULT 0,
                    message TEXT,
                    request_json TEXT,
                    stdout TEXT,
                    stderr TEXT,
                    created_at TEXT,
                    updated_at TEXT
                )"""
            )
            prospect_cols = {row[1] for row in conn.execute("PRAGMA table_info(prospects)").fetchall()}
            if "category" not in prospect_cols:
                conn.execute("ALTER TABLE prospects ADD COLUMN category TEXT DEFAULT ''")
            run_cols = {row[1] for row in conn.execute("PRAGMA table_info(runs)").fetchall()}
            if "categories" not in run_cols:
                conn.execute("ALTER TABLE runs ADD COLUMN categories TEXT DEFAULT ''")
            if "source" not in run_cols:
                conn.execute("ALTER TABLE runs ADD COLUMN source TEXT DEFAULT 'pipeline'")
            conn.commit()

    def query_prospects(
        self,
        *,
        status: str | None = None,
        country: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        self.ensure_schema()
        clauses: list[str] = []
        params: list[Any] = []
        if status:
            clauses.append("status = ?")
            params.append(status)
        if country:
            clauses.append("country = ?")
            params.append(country)
        where = ("WHERE " + " AND ".join(clauses)) if clauses else ""
        sql = f"SELECT * FROM prospects {where} ORDER BY last_seen DESC, name ASC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        with self.connect() as conn:
            rows = conn.execute(sql, params).fetchall()
            return [dict(r) for r in rows]
