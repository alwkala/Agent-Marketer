#!/usr/bin/env python3
"""Unified Discovery Adapter for Prospect Intelligence.

Replaces Node.js discovery with native Python architecture:
- Primary Engine: Camoufox (Stealth Firefox Anti-detect) when installed.
- Secondary Engine: Playwright Python (Chromium with anti-automation flags).
- Resilient Fallback: DuckDuckGo direct HTML scraping (zero browser dependency).

Usage:
    python tools/discover_prospects.py --out=data/discovery/batch.json --limit=100
    python tools/discover_prospects.py --countries=Oman,Libya --categories=mosque_care
"""
from __future__ import annotations

import argparse
import html
import json
import logging
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

# Base Paths
ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "data" / "discovery" / "oman-libya-google.json"

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("Discovery")

QUERY_MAP: Dict[str, List[str]] = {
    "Oman": [
        "جمعية رعاية المساجد عمان",
        "جمعية عمارة المساجد سلطنة عمان",
        "mosque charity association Oman",
        "mosque endowment Oman",
        "site:linkedin.com/company mosque Oman",
    ],
    "Libya": [
        "جمعية رعاية المساجد ليبيا",
        "جمعية عمارة المساجد ليبيا",
        "mosque charity association Libya",
        "mosque endowment Libya",
        "site:linkedin.com/company mosque Libya",
    ],
    "Saudi Arabia": [
        "جمعية رعاية المساجد السعودية",
        "جمعية عمارة المساجد السعودية",
        "mosque charity association Saudi Arabia",
        "mosque endowment Saudi Arabia",
        "site:linkedin.com/company mosque Saudi Arabia",
    ],
    "UAE": [
        "جمعية رعاية المساجد الإمارات",
        "جمعية عمارة المساجد الإمارات",
        "mosque charity association UAE",
        "mosque endowment UAE",
        "site:linkedin.com/company mosque UAE",
    ],
    "Kuwait": [
        "جمعية رعاية المساجد الكويت",
        "جمعية عمارة المساجد الكويت",
        "mosque charity association Kuwait",
        "mosque endowment Kuwait",
        "site:linkedin.com/company mosque Kuwait",
    ],
    "Qatar": [
        "جمعية رعاية المساجد قطر",
        "جمعية عمارة المساجد قطر",
        "mosque charity association Qatar",
        "mosque endowment Qatar",
        "site:linkedin.com/company mosque Qatar",
    ],
    "Egypt": [
        "جمعية رعاية المساجد مصر",
        "جمعية عمارة المساجد مصر",
        "mosque charity association Egypt",
        "mosque endowment Egypt",
        "site:linkedin.com/company mosque Egypt",
    ],
}

CATEGORY_MAP: Dict[str, List[str]] = {
    "mosque_care": ["رعاية المساجد", "mosque care"],
    "mosque_construction": ["عمارة المساجد", "mosque construction"],
    "mosque_maintenance": ["صيانة المساجد", "mosque maintenance"],
    "endowments": ["وقف مسجد", "mosque endowment"],
    "charities": ["جمعية خيرية مساجد", "mosque charity"],
    "mosque_admin": ["إدارة المساجد", "mosque administration"],
    "government": ["وزارة الأوقاف", "islamic affairs ministry"],
    "contractors": ["مقاول بناء مساجد", "mosque contractor"],
    "consultants": ["استشاري مساجد", "mosque engineering consultant"],
    "suppliers": ["مورد إنارة مساجد", "mosque lighting supplier"],
}


def clean_url(raw_url: str) -> str:
    """Normalize and strip tracking noise from discovered URL."""
    try:
        parsed = urllib.parse.urlparse(raw_url)
        if not parsed.scheme or not parsed.netloc:
            return ""
        path = parsed.path.rstrip("/")
        return f"{parsed.scheme}://{parsed.netloc}{path}"
    except Exception:
        return ""


def build_queries(
    countries: List[str], categories: List[str]
) -> List[Tuple[str, str]]:
    """Assemble structured query list for targeted markets."""
    category_terms = [term for c in categories for term in CATEGORY_MAP.get(c, [])]
    queries: List[Tuple[str, str]] = []

    for country in countries:
        base_queries = QUERY_MAP.get(country, [])
        if category_terms:
            targeted = []
            for term in category_terms:
                targeted.append(f"{term} {country}")
                targeted.append(f"site:linkedin.com/company {term} {country}")
            for q in targeted:
                queries.append((country, q))
        else:
            for q in base_queries:
                queries.append((country, q))

    return queries


def parse_google_html(
    html_text: str, country: str, query: str, category: str
) -> List[Dict[str, Any]]:
    """Extract organic search results from Google Search DOM."""
    records: List[Dict[str, Any]] = []
    blocks = re.findall(
        r'<a[^>]+href="(https?://[^"&]+)"[^>]*>([\s\S]*?)</a>',
        html_text,
        re.IGNORECASE,
    )
    for raw_link, raw_title in blocks:
        link = clean_url(raw_link)
        if not link or re.search(
            r"google\.|youtube\.com/redirect|accounts\.google", link
        ):
            continue
        title = re.sub(r"<[^>]+>", " ", raw_title)
        title = re.sub(r"\s+", " ", title).strip()
        if not title or len(title) < 3:
            continue

        social = bool(
            re.search(
                r"linkedin\.com/company|instagram\.com|facebook\.com|x\.com|youtube\.com",
                link,
                re.IGNORECASE,
            )
        )
        name = re.split(r" - | \| ", title)[0][:180].strip()

        records.append(
            {
                "name": name,
                "country": country,
                "city": "",
                "category": category,
                "segment": "mosque association / charity",
                "website": "" if social else link,
                "social": link if social else "",
                "description": title,
                "evidence_url": f"https://www.google.com/search?q={urllib.parse.quote(query)}",
                "source": "Google Discovery Engine",
                "status": "candidate",
                "confidence": "medium",
            }
        )
    return records


def fetch_duckduckgo_html(query: str, timeout: int = 12) -> str:
    """Fetch HTML fallback from DuckDuckGo without browser overhead."""
    target_url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query)
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "ar,en-US;q=0.9,en;q=0.8",
    }
    req = urllib.request.Request(target_url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except Exception as exc:
        logger.debug(f"DuckDuckGo fetch failed for query [{query}]: {exc}")
        return ""


def parse_duckduckgo_html(
    html_text: str, country: str, query: str, category: str
) -> List[Dict[str, Any]]:
    """Extract results from DuckDuckGo HTML fallback."""
    records: List[Dict[str, Any]] = []
    if not html_text:
        return records

    link_blocks = re.findall(
        r'<a[^>]+href="([^"]*uddg=[^"]*)"[^>]*>([\s\S]*?)</a>',
        html_text,
        re.IGNORECASE,
    )
    seen: Set[str] = set()

    for raw_href, raw_title in link_blocks:
        actual_url = ""
        m = re.search(r"uddg=([^&]+)", raw_href)
        if m:
            try:
                actual_url = urllib.parse.unquote(m.group(1))
            except Exception:
                pass

        if not actual_url or re.search(
            r"duckduckgo\.com|google\.com|youtube\.com/redirect", actual_url
        ):
            continue
        if actual_url in seen:
            continue
        seen.add(actual_url)

        title = re.sub(r"<[^>]+>", " ", raw_title)
        title = re.sub(r"\s+", " ", title).strip()
        if not title or len(title) < 3:
            continue

        social = bool(
            re.search(
                r"linkedin\.com/company|instagram\.com|facebook\.com|x\.com|youtube\.com",
                actual_url,
                re.IGNORECASE,
            )
        )
        name = re.split(r" - | \| ", title)[0][:180].strip()

        records.append(
            {
                "name": name,
                "country": country,
                "city": "",
                "category": category,
                "segment": "mosque association / endowment",
                "website": "" if social else actual_url,
                "social": actual_url if social else "",
                "description": title,
                "evidence_url": actual_url,
                "source": "DuckDuckGo Fallback",
                "status": "candidate",
                "confidence": "medium",
            }
        )
    return records


class DiscoveryEngine:
    """Manages browser lifecycle and fallback query execution."""

    def __init__(self, engine_mode: str = "auto", headless: bool = True):
        self.engine_mode = engine_mode
        self.headless = headless
        self.browser: Any = None
        self.page: Any = None
        self.driver_name: str = "none"
        self._pw_instance: Any = None

    def start(self) -> None:
        """Initialize browser driver based on availability."""
        # 1. Try Camoufox (Stealth Anti-Detect)
        if self.engine_mode in ("auto", "camoufox"):
            try:
                from camoufox.sync_api import Camoufox

                logger.info("Initializing Camoufox Stealth Browser Engine...")
                self.browser = Camoufox(headless=self.headless)
                self.page = self.browser.new_page()
                self.driver_name = "camoufox"
                logger.info("Camoufox Stealth Engine active.")
                return
            except ImportError:
                if self.engine_mode == "camoufox":
                    logger.warning("Camoufox requested but not installed.")
            except Exception as e:
                logger.warning(f"Camoufox launch notice: {e}")

        # 2. Try Standard Playwright
        if self.engine_mode in ("auto", "playwright"):
            try:
                from playwright.sync_api import sync_playwright

                logger.info("Initializing Playwright Engine...")
                self._pw_instance = sync_playwright().start()

                # Prefer Edge if installed on Windows, else Chromium
                launch_kwargs: Dict[str, Any] = {
                    "headless": self.headless,
                    "args": [
                        "--disable-blink-features=AutomationControlled",
                        "--no-sandbox",
                    ],
                }
                try:
                    self.browser = self._pw_instance.chromium.launch(
                        channel="msedge", **launch_kwargs
                    )
                except Exception:
                    self.browser = self._pw_instance.chromium.launch(**launch_kwargs)

                context = self.browser.new_context(
                    locale="ar-EG",
                    user_agent=(
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
                    ),
                )
                self.page = context.new_page()
                self.driver_name = "playwright"
                logger.info("Playwright Engine active.")
                return
            except Exception as e:
                logger.warning(f"Playwright launch notice: {e}")

        logger.info("Operating in Resilient HTTP Fallback mode (No browser driver).")

    def search_query(
        self, country: str, query: str, category: str
    ) -> List[Dict[str, Any]]:
        """Execute a search query via active browser or HTTP fallback."""
        results: List[Dict[str, Any]] = []

        # 1. Try Browser navigation if available
        if self.page:
            url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
            try:
                self.page.goto(url, wait_until="domcontentloaded", timeout=12000)
                current_url = self.page.url
                if "/sorry/index" not in current_url:
                    time.sleep(0.8)
                    content = self.page.content()
                    results = parse_google_html(content, country, query, category)
                    if results:
                        return results
                else:
                    logger.info("Google anti-bot detected. Switching to fallback.")
            except Exception as exc:
                logger.debug(f"Browser navigation skipped: {exc}")

        # 2. Resilient Fallback to DuckDuckGo
        ddg_html = fetch_duckduckgo_html(query)
        if ddg_html:
            results = parse_duckduckgo_html(ddg_html, country, query, category)
            if results:
                return results

        # 3. Informative record if zero results
        return [
            {
                "country": country,
                "description": f"Search query attempted: {query}",
                "query": query,
                "source": "Discovery Engine",
                "status": "candidate",
            }
        ]

    def close(self) -> None:
        """Clean up open browser processes."""
        if self.browser:
            try:
                self.browser.close()
            except Exception:
                pass
        if self._pw_instance:
            try:
                self._pw_instance.stop()
            except Exception:
                pass


def run_discovery(
    limit: int = 100,
    out_path: Path = DEFAULT_OUT,
    countries: Optional[List[str]] = None,
    categories: Optional[List[str]] = None,
    engine_mode: str = "auto",
    headless: bool = True,
) -> Dict[str, Any]:
    """Execute complete discovery loop across targets."""
    countries = countries or ["Oman", "Libya"]
    categories = categories or []
    primary_category = categories[0] if categories else "mosque_care"

    queries = build_queries(countries, categories)
    engine = DiscoveryEngine(engine_mode=engine_mode, headless=headless)
    engine.start()

    all_records: List[Dict[str, Any]] = []

    try:
        for country, query in queries:
            query_results = engine.search_query(country, query, primary_category)
            all_records.extend(query_results)

            valid_count = sum(1 for r in all_records if r.get("name"))
            if valid_count >= limit:
                break
    finally:
        engine.close()

    # Deduplicate by Country + (Website or Social or Name)
    valid_records = [r for r in all_records if r.get("name")]
    unique_map: Dict[str, Dict[str, Any]] = {}
    for r in valid_records:
        entity_key = f"{r.get('country')}|{r.get('website') or r.get('social') or r.get('name')}"
        if entity_key not in unique_map:
            unique_map[entity_key] = r

    unique_list = list(unique_map.values())[:limit]
    final_output = unique_list if unique_list else all_records[:10]

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(final_output, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    stats = {
        "output": str(out_path),
        "driver": engine.driver_name,
        "queries": len(queries),
        "collected": len(final_output),
    }
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Unified Public Discovery Engine for Prospect Pipeline."
    )
    parser.add_argument("--limit", type=int, default=100, help="Target result limit (10-500)")
    parser.add_argument(
        "--out",
        type=str,
        default=str(DEFAULT_OUT),
        help="Output JSON file path",
    )
    parser.add_argument(
        "--countries",
        type=str,
        default="Oman,Libya",
        help="Comma-separated countries",
    )
    parser.add_argument(
        "--categories",
        type=str,
        default="",
        help="Comma-separated category codes",
    )
    parser.add_argument(
        "--engine",
        type=str,
        choices=["auto", "camoufox", "playwright", "ddg"],
        default="auto",
        help="Browser execution engine",
    )
    parser.add_argument(
        "--headed",
        action="store_true",
        help="Run browser in visible mode",
    )

    args = parser.parse_args()

    # Support absolute or relative paths
    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = (ROOT / out_path).resolve()

    countries = [c.strip() for c in args.countries.split(",") if c.strip()]
    categories = [c.strip() for c in args.categories.split(",") if c.strip()]
    clamped_limit = max(10, min(500, args.limit))

    stats = run_discovery(
        limit=clamped_limit,
        out_path=out_path,
        countries=countries,
        categories=categories,
        engine_mode=args.engine,
        headless=not args.headed,
    )

    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
