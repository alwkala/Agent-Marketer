"""B2B prospecting query, preset loading, and workspace-isolated CSV export."""
from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.core.safety import SafetyManager
from agent_marketer.core.storage import DatabaseManager

EXPORT_FIELDS = [
    "entity_key",
    "name",
    "country",
    "city",
    "category",
    "segment",
    "website",
    "email",
    "phone",
    "social",
    "evidence_url",
    "source",
    "status",
    "confidence",
    "last_seen",
]


class ProspectingService:
    """Provides preset-driven, WAL-safe access to B2B prospect records."""

    def __init__(self, context: WorkspaceContext, db: DatabaseManager, safety: SafetyManager) -> None:
        self.context = context
        self.db = db
        self.safety = safety

    def get_preset(self) -> dict[str, Any]:
        return self.context.load_preset()

    def query(
        self,
        *,
        status: str | None = None,
        country: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        rows = self.db.query_prospects(status=status, country=country, limit=limit, offset=offset)
        self.context.emit("prospects.queried", {"count": len(rows), "status": status, "country": country})
        return rows

    def export_csv(
        self,
        *,
        filename: str | None = None,
        status: str | None = None,
        country: str | None = None,
        limit: int = 1000,
    ) -> dict[str, Any]:
        rows = self.query(status=status, country=country, limit=limit, offset=0)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        target_name = filename or f"prospects-{stamp}.csv"
        exports_dir = self.context.exports_dir
        exports_dir.mkdir(parents=True, exist_ok=True)
        out_path = self.safety.validate_workspace_path(exports_dir / Path(target_name).name)
        with out_path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=EXPORT_FIELDS, extrasaction="ignore")
            writer.writeheader()
            for row in rows:
                writer.writerow(row)
        self.context.emit("prospects.exported", {"path": str(out_path), "rows": len(rows)})
        return {"path": str(out_path), "rows": len(rows)}
