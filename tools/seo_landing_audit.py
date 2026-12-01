#!/usr/bin/env python3
"""
Deterministic Landing-Page Technical SEO, Schema JSON-LD & Paid-Ads Preflight Auditor.

Inspects local HTML files or public URLs for metadata budgets, canonicals,
multilingual hreflang alternates, OpenGraph/Twitter tags, JSON-LD syntax, and TTFB.
"""
from __future__ import annotations

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import time
from typing import Any
from urllib.request import Request, urlopen


class _HeadAndHeadingParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_title = False
        self.in_h1 = False
        self.in_jsonld = False
        self.title_parts: list[str] = []
        self.h1_list: list[str] = []
        self._current_h1: list[str] = []
        self.jsonld_raw: list[str] = []
        self._current_jsonld: list[str] = []
        self.meta: dict[str, str] = {}
        self.canonical: str | None = None
        self.hreflang: dict[str, str] = {}
        self.html_lang: str | None = None
        self.html_dir: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr = {k.lower(): (v or "") for k, v in attrs}
        if t == "html":
            self.html_lang = attr.get("lang") or None
            self.html_dir = attr.get("dir") or None
        elif t == "title":
            self.in_title = True
        elif t == "h1":
            self.in_h1 = True
            self._current_h1 = []
        elif t == "meta":
            key = (attr.get("name") or attr.get("property") or "").strip().lower()
            content = attr.get("content", "").strip()
            if key and content:
                self.meta[key] = content
        elif t == "link":
            rel = attr.get("rel", "").lower().split()
            href = attr.get("href", "").strip()
            if "canonical" in rel and href:
                self.canonical = href
            if "alternate" in rel and attr.get("hreflang") and href:
                self.hreflang[attr["hreflang"].strip().lower()] = href
        elif t == "script" and attr.get("type", "").lower().strip() == "application/ld+json":
            self.in_jsonld = True
            self._current_jsonld = []

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "title":
            self.in_title = False
        elif t == "h1" and self.in_h1:
            self.in_h1 = False
            text = " ".join("".join(self._current_h1).split())
            if text:
                self.h1_list.append(text)
        elif t == "script" and self.in_jsonld:
            self.in_jsonld = False
            raw = "".join(self._current_jsonld).strip()
            if raw:
                self.jsonld_raw.append(raw)

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)
        if self.in_h1:
            self._current_h1.append(data)
        if self.in_jsonld:
            self._current_jsonld.append(data)


def audit_html(html: str, *, status_code: int | None = None, ttfb_ms: float | None = None) -> dict[str, Any]:
    """Audits HTML string for SEO, OpenGraph, JSON-LD, and paid-ads landing readiness."""
    parser = _HeadAndHeadingParser()
    parser.feed(html)

    title = " ".join("".join(parser.title_parts).split())
    desc = parser.meta.get("description", "")
    robots = parser.meta.get("robots", "").lower()

    jsonld_types: list[str] = []
    jsonld_errors: list[str] = []
    for idx, block in enumerate(parser.jsonld_raw, start=1):
        try:
            obj = json.loads(block)
            if isinstance(obj, dict) and obj.get("@type"):
                jsonld_types.append(str(obj["@type"]))
            elif isinstance(obj, list):
                for item in obj:
                    if isinstance(item, dict) and item.get("@type"):
                        jsonld_types.append(str(item["@type"]))
        except json.JSONDecodeError as exc:
            jsonld_errors.append(f"JSON-LD block {idx}: {exc.msg}")

    issues: list[dict[str, str]] = []
    score = 100

    if status_code is not None and status_code >= 400:
        issues.append({"severity": "CRITICAL", "message": f"HTTP status {status_code}"})
        score -= 40
    if "noindex" in robots:
        issues.append({"severity": "CRITICAL", "message": "Page has noindex meta directive"})
        score -= 30
    if not title:
        issues.append({"severity": "HIGH", "message": "Missing <title> tag"})
        score -= 15
    elif not (30 <= len(title) <= 65):
        issues.append({"severity": "MEDIUM", "message": f"<title> length {len(title)} outside ideal 50-60 range"})
        score -= 5
    if not desc:
        issues.append({"severity": "HIGH", "message": "Missing <meta name='description'>"})
        score -= 12
    elif not (100 <= len(desc) <= 165):
        issues.append({"severity": "LOW", "message": f"Meta description length {len(desc)} outside 120-160 target"})
        score -= 3
    if len(parser.h1_list) != 1:
        issues.append({"severity": "MEDIUM", "message": f"Expected 1 <h1>, found {len(parser.h1_list)}"})
        score -= 8
    if not parser.canonical:
        issues.append({"severity": "MEDIUM", "message": "Missing <link rel='canonical'>"})
        score -= 7
    if not parser.meta.get("og:image") or not parser.meta.get("og:title"):
        issues.append({"severity": "MEDIUM", "message": "Incomplete OpenGraph tags (og:title / og:image)"})
        score -= 6
    if jsonld_errors:
        for err in jsonld_errors:
            issues.append({"severity": "HIGH", "message": err})
        score -= 12
    elif not jsonld_types:
        issues.append({"severity": "LOW", "message": "No Schema.org JSON-LD blocks detected"})
        score -= 4
    if ttfb_ms is not None and ttfb_ms > 800:
        issues.append({"severity": "MEDIUM", "message": f"Slow TTFB ({ttfb_ms:.0f} ms > 800 ms target)"})
        score -= 6

    return {
        "read_only": True,
        "score": max(0, score),
        "http_status": status_code,
        "ttfb_ms": round(ttfb_ms, 1) if ttfb_ms is not None else None,
        "html_lang": parser.html_lang,
        "html_dir": parser.html_dir,
        "title": title,
        "title_length": len(title),
        "meta_description_length": len(desc),
        "h1_count": len(parser.h1_list),
        "h1_texts": parser.h1_list,
        "canonical": parser.canonical,
        "hreflang": parser.hreflang,
        "opengraph": {k: v for k, v in parser.meta.items() if k.startswith(("og:", "twitter:"))},
        "jsonld_types": jsonld_types,
        "issues": issues,
    }


def fetch_and_audit_url(url: str, timeout: int = 15) -> dict[str, Any]:
    """Fetches a public URL with read-only GET and returns its SEO preflight report."""
    req = Request(url, headers={"User-Agent": "Agent-Marketer-SEO-Audit/1.0"})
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
