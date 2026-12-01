#!/usr/bin/env python3
"""
Deterministic Landing-Page Technical SEO, Schema JSON-LD & Paid-Ads Preflight Auditor.

CLI entrypoint delegating to agent_marketer.modules.seo_audit.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if SRC_DIR.is_dir() and str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from agent_marketer.modules.seo_audit import audit_html


def fetch_and_audit_url(url: str, timeout: int = 15) -> dict[str, Any]:
    """Fetches a public URL with read-only GET and returns its SEO preflight report."""
    req = Request(url, headers={"User-Agent": "Agent-Marketer-SEO-Audit/0.16.0"})
    start = time.perf_counter()
    with urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        charset = resp.headers.get_content_charset() or "utf-8"
        return audit_html(raw.decode(charset, errors="replace"), status_code=resp.status, ttfb_ms=elapsed_ms)


def main() -> int:
    parser = argparse.ArgumentParser(description="Technical SEO & Landing-Page Preflight Auditor")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--url", help="Public landing page URL to audit")
    group.add_argument("--file", type=Path, help="Local HTML file to audit offline")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if CRITICAL/HIGH issues found")
    args = parser.parse_args()

    report = fetch_and_audit_url(args.url) if args.url else audit_html(args.file.read_text(encoding="utf-8", errors="replace"))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.strict and any(i["severity"] in {"CRITICAL", "HIGH"} for i in report["issues"]):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
