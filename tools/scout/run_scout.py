#!/usr/bin/env python3
"""
Scout CLI & Programmatic Bridge for Marketing Intelligence Agent.
Enables non-interactive profile scraping, enrichment, and batch prospect discovery.
"""

import sys
import json
import argparse
from pathlib import Path
from typing import Dict, Any, Callable, Optional

# Ensure local scout directory is in sys.path
scout_dir = Path(__file__).resolve().parent
if str(scout_dir) not in sys.path:
    sys.path.insert(0, str(scout_dir))

try:
    from app.scrapers.enrichment import LeadEnricher  # type: ignore
except ImportError:
    LeadEnricher = None  # type: ignore


def get_scraper(platform: str) -> Optional[Callable[..., Any]]:
    """Retrieve scraper function for platform."""
    platform = platform.lower().strip()
    try:
        if platform == 'instagram':
            from app.scrapers.instagram import scrape_profile_no_login  # type: ignore
            return scrape_profile_no_login
        elif platform == 'tiktok':
            from app.scrapers.tiktok import scrape_tiktok_profile  # type: ignore
            return scrape_tiktok_profile
        elif platform == 'linkedin':
            from app.scrapers.linkedin import scrape_linkedin_profile  # type: ignore
            return scrape_linkedin_profile
        elif platform == 'github':
            from app.scrapers.github import scrape_profile  # type: ignore
            return scrape_profile
        elif platform == 'youtube':
            from app.scrapers.youtube import scrape_channel  # type: ignore
            return scrape_channel
        elif platform == 'linktree':
            from app.scrapers.linktree import scrape_linktree  # type: ignore
            return scrape_linktree
        elif platform == 'pinterest':
            from app.scrapers.pinterest import scrape_profile  # type: ignore
            return scrape_profile
    except ImportError as e:
        sys.stderr.write(f"Scraper import warning for {platform}: {e}\n")
    return None


def scrape_and_enrich(platform: str, username_or_url: str, enrich: bool = True) -> Dict[str, Any]:
    """Scrape social profile and enrich with email/domain intelligence."""
    scraper = get_scraper(platform)
    if not scraper:
        return {"status": "error", "message": f"Unsupported or unconfigured platform: {platform}"}

    try:
        profile = scraper(username_or_url)
    except Exception as e:
        return {"status": "error", "message": f"Scrape failed for {username_or_url}: {e}"}

    if not profile:
        return {"status": "error", "message": f"Could not find profile for {username_or_url} on {platform}"}

    data: Dict[str, Any] = profile.to_dict() if hasattr(profile, "to_dict") else dict(profile)

    if enrich and LeadEnricher is not None:
        try:
            enricher = LeadEnricher()
            bio_text = str(data.get("bio", "") or data.get("description", ""))
            website = str(data.get("website", "") or data.get("external_url", ""))
            name = str(data.get("full_name", "") or data.get("name", "") or data.get("username", ""))

            lead_dict = {
                "name": name,
                "bio": bio_text,
                "website": website,
                "platform": platform
            }
            enrichment_result = enricher.enrich_lead(lead_dict)
            data["enrichment"] = enrichment_result
        except Exception as e:
            data["enrichment_error"] = str(e)

    return {"status": "success", "platform": platform, "target": username_or_url, "data": data}


def main() -> None:
    parser = argparse.ArgumentParser(description="Scout Marketing Lead & Contact Extractor")
    parser.add_argument("--platform", choices=["instagram", "tiktok", "linkedin", "github", "youtube", "linktree", "pinterest"], required=True)
    parser.add_argument("--target", required=True, help="Username, handle or profile URL")
    parser.add_argument("--no-enrich", action="store_true", help="Skip email and domain enrichment")
    parser.add_argument("--output", help="Path to save JSON output")

    args = parser.parse_args()

    result = scrape_and_enrich(args.platform, args.target, enrich=not args.no_enrich)
    output_json = json.dumps(result, ensure_ascii=False, indent=2)

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output_json, encoding="utf-8")
        print(f"Saved to {args.output}")
    else:
        print(output_json)


if __name__ == "__main__":
    main()
