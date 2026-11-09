#!/usr/bin/env python3
"""
Scout CLI & Programmatic Bridge for Marketing Intelligence Agent.
Enables non-interactive profile scraping, enrichment, and batch prospect discovery.
"""

import sys
import json
import argparse
from pathlib import Path

# Add scout directory to sys.path
sys.path.insert(0, str(Path(__file__).parent))

from app.scrapers.enrichment import LeadEnricher


def get_scraper(platform: str):
    platform = platform.lower().strip()
    if platform == 'instagram':
        from app.scrapers.instagram import scrape_profile_no_login
        return scrape_profile_no_login
    elif platform == 'tiktok':
        from app.scrapers.tiktok import scrape_tiktok_profile
        return scrape_tiktok_profile
    elif platform == 'linkedin':
        from app.scrapers.linkedin import scrape_linkedin_profile
        return scrape_linkedin_profile
    elif platform == 'github':
        from app.scrapers.github import scrape_profile
        return scrape_profile
    elif platform == 'youtube':
        from app.scrapers.youtube import scrape_channel
        return scrape_channel
    elif platform == 'linktree':
        from app.scrapers.linktree import scrape_linktree
        return scrape_linktree
    elif platform == 'pinterest':
        from app.scrapers.pinterest import scrape_profile
        return scrape_profile
    else:
        raise ValueError(f"Unsupported platform: {platform}")


def scrape_and_enrich(platform: str, username_or_url: str, enrich: bool = True):
    scraper = get_scraper(platform)
    profile = scraper(username_or_url)
    if not profile:
        return {"status": "error", "message": f"Could not find profile for {username_or_url} on {platform}"}

    data = profile.to_dict() if hasattr(profile, "to_dict") else dict(profile)
    
    if enrich:
        enricher = LeadEnricher()
        bio_text = data.get("bio", "") or data.get("description", "")
        website = data.get("website", "") or data.get("external_url", "")
        name = data.get("full_name", "") or data.get("name", "") or data.get("username", "")

        # Extract contact signals
        enrichment_result = enricher.enrich_lead(
            name=name,
            bio=bio_text,
            website=website,
            platform=platform
        )
        data["enrichment"] = enrichment_result

    return {"status": "success", "platform": platform, "target": username_or_url, "data": data}


def main():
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

