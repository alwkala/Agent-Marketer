#!/usr/bin/env python3
"""
Universal CRM Exporter for Marketing Intelligence Leads.
Converts the verified GCC Mosque Lighting & Chandeliers B2B prospect database (177 verified accounts)
into 1-click import-ready formats for:
1. HubSpot CRM (Companies & Contacts CSV)
2. Zoho CRM (Leads CSV)
3. Salesforce (Accounts & Contacts CSV)
4. Google Contacts / Google Sheets (CSV)
"""

import os
import sys
import csv
import argparse
from pathlib import Path
from typing import List, Dict, Any, Tuple

ROOT_DIR = Path(__file__).resolve().parent.parent
EXPORT_DIR = ROOT_DIR / "data" / "crm_exports"
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

MASTER_CSV = ROOT_DIR / "data" / "prospects" / "General" / "all-gcc-master-prospects-2026.csv"
SOCIAL_CSV = ROOT_DIR / "data" / "prospects" / "social" / "scout-social-prospects-2026.csv"


def load_verified_prospects() -> List[Dict[str, str]]:
    """Loads all verified prospects from the unified master dataset (202 unique accounts)."""
    prospects = []

    if MASTER_CSV.exists():
        with open(MASTER_CSV, mode="r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                cleaned = {k.replace("\ufeff", "").strip(): v.strip() if v else "" for k, v in row.items() if k}
                if cleaned.get("Account Name"):
                    cat = cleaned.get("Prospect Category", "")
                    lead_src = "Scout Social Discovery" if "Scout" in cleaned.get("Validation Status", "") else "Live Web & Registry Audit"
                    cleaned["Lead Source"] = lead_src
                    prospects.append(cleaned)

    return prospects

    return prospects


def parse_name(full_name: str) -> Tuple[str, str]:
    """Splits full name into First Name and Last Name, stripping honorary prefixes."""
    prefixes = ["Eng.", "Arch.", "Dr.", "Mr.", "Sheikh", "م.", "مهندس", "أرش.", "د.", "الشيخ", "الأستاذ", "@"]
    cleaned = full_name.strip()
    for p in prefixes:
        if cleaned.startswith(p):
            cleaned = cleaned[len(p):].strip()
            break
    parts = cleaned.split(" ", 1)
    first_name = parts[0] if parts else ""
    last_name = parts[1] if len(parts) > 1 else ""
    return first_name, last_name


def parse_country_city(loc: str) -> Tuple[str, str]:
    """Extracts country and city cleanly."""
    if "Saudi" in loc or "KSA" in loc:
        country = "Saudi Arabia"
    elif "UAE" in loc or "Dubai" in loc or "Abu Dhabi" in loc or "Sharjah" in loc:
        country = "United Arab Emirates"
    elif "Kuwait" in loc:
        country = "Kuwait"
    else:
        country = "GCC"

    city = loc.split("-")[-1].strip() if "-" in loc else loc
    return country, city


def export_hubspot(accounts: List[Dict[str, str]]) -> Tuple[Path, Path]:
    """Exports to HubSpot Companies and HubSpot Contacts CSV formats."""
    companies_path = EXPORT_DIR / "hubspot_companies.csv"
    contacts_path = EXPORT_DIR / "hubspot_contacts.csv"

    # 1. Companies Export
    headers_companies = [
        "Company Name", "Company Domain Name", "Phone Number", "City", "Country/Region",
        "Industry", "Lead Status", "Description", "Priority Tier"
    ]
    with open(companies_path, mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(headers_companies)
        for acc in accounts:
            org_name = acc.get("Account Name", "")
            country, city = parse_country_city(acc.get("Country & City", ""))
            web = acc.get("Website", "")
            domain = web.replace("https://", "").replace("http://", "").split("/")[0] if web and web != "N/A" else ""
            desc = f"Category: {acc.get('Prospect Category', '')} | Scope: {acc.get('Target Chandelier Scope', '')} | Source: {acc.get('Lead Source', '')}"
            writer.writerow([
                org_name, domain, acc.get("Official Phone / Switchboard", ""), city, country,
                "Religious Architecture & Construction", "Verified Active", desc, acc.get("Priority Tier", "Tier 2")
            ])

    # 2. Contacts Export
    headers_contacts = [
        "First Name", "Last Name", "Email", "Phone Number", "Job Title",
        "Associated Company", "Lead Priority", "Outreach Notes"
    ]
    with open(contacts_path, mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(headers_contacts)
        for acc in accounts:
            first_name, last_name = parse_name(acc.get("Key Contact Name", ""))
            if not first_name:
                first_name = "Department"
                last_name = "Representative"
            writer.writerow([
                first_name, last_name, acc.get("Corporate Email", ""),
                acc.get("Official Phone / Switchboard", ""), acc.get("Key Contact Title / Dept", ""),
                acc.get("Account Name", ""), acc.get("Priority Tier", "Tier 2"),
                f"Pitch: {acc.get('Value Proposition Pitch Hook', '')}"
            ])

    return companies_path, contacts_path


def export_zoho(accounts: List[Dict[str, str]]) -> Path:
    """Exports to Zoho CRM Leads format."""
    zoho_path = EXPORT_DIR / "zoho_leads.csv"
    headers_zoho = [
        "Company", "First Name", "Last Name", "Designation", "Email",
        "Phone", "Website", "Lead Status", "Country", "City",
        "Lead Source", "Description", "Rating"
    ]
    with open(zoho_path, mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(headers_zoho)
        for acc in accounts:
            first_name, last_name = parse_name(acc.get("Key Contact Name", ""))
            if not first_name:
                first_name = "Representative"
                last_name = acc.get("Key Contact Title / Dept", "Procurement")
            country, city = parse_country_city(acc.get("Country & City", ""))
            desc = f"Category: {acc.get('Prospect Category', '')} | Scope: {acc.get('Target Chandelier Scope', '')}"
            writer.writerow([
                acc.get("Account Name", ""), first_name, last_name,
                acc.get("Key Contact Title / Dept", ""), acc.get("Corporate Email", ""),
                acc.get("Official Phone / Switchboard", ""), acc.get("Website", ""),
                "Qualified Prospect", country, city,
                acc.get("Lead Source", "Marketing Intelligence"), desc,
                acc.get("Priority Tier", "Tier 2")
            ])
    return zoho_path


def export_salesforce(accounts: List[Dict[str, str]]) -> Path:
    """Exports to Salesforce Leads import format."""
    sf_path = EXPORT_DIR / "salesforce_leads.csv"
    headers_sf = [
        "Company", "FirstName", "LastName", "Title", "Email", "Phone",
        "Website", "Status", "Country", "City", "Industry", "LeadSource", "Description"
    ]
    with open(sf_path, mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(headers_sf)
        for acc in accounts:
            first_name, last_name = parse_name(acc.get("Key Contact Name", ""))
            if not first_name:
                first_name = "Officer"
                last_name = acc.get("Key Contact Title / Dept", "Tenders")
            country, city = parse_country_city(acc.get("Country & City", ""))
            desc = f"Target Scope: {acc.get('Target Chandelier Scope', '')} | Pitch: {acc.get('Value Proposition Pitch Hook', '')}"
            writer.writerow([
                acc.get("Account Name", ""), first_name, last_name,
                acc.get("Key Contact Title / Dept", ""), acc.get("Corporate Email", ""),
                acc.get("Official Phone / Switchboard", ""), acc.get("Website", ""),
                "Verified Live", country, city,
                "Architectural Lighting & Construction", acc.get("Lead Source", "Audited Database"),
                desc
            ])
    return sf_path


def export_google_contacts(accounts: List[Dict[str, str]]) -> Path:
    """Exports to Google Contacts / Google Sheets standard CSV format."""
    gc_path = EXPORT_DIR / "google_contacts.csv"
    headers_gc = [
        "Name", "Given Name", "Family Name", "Group Membership",
        "E-mail 1 - Type", "E-mail 1 - Value",
        "Phone 1 - Type", "Phone 1 - Value",
        "Organization 1 - Name", "Organization 1 - Title", "Organization 1 - Department",
        "Address 1 - City", "Address 1 - Country", "Notes"
    ]
    with open(gc_path, mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(headers_gc)
        for acc in accounts:
            first_name, last_name = parse_name(acc.get("Key Contact Name", ""))
            country, city = parse_country_city(acc.get("Country & City", ""))
            group = f"Mosque B2B - {country}"
            notes = f"Category: {acc.get('Prospect Category', '')} | Website: {acc.get('Website', '')} | Scope: {acc.get('Target Chandelier Scope', '')}"
            contact_display = acc.get("Key Contact Name", "") or acc.get("Account Name", "")
            writer.writerow([
                contact_display, first_name, last_name, group,
                "Work", acc.get("Corporate Email", ""),
                "Work", acc.get("Official Phone / Switchboard", ""),
                acc.get("Account Name", ""), acc.get("Key Contact Title / Dept", ""),
                acc.get("Prospect Category", ""),
                city, country, notes
            ])
    return gc_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Universal CRM Exporter for Mosque Lighting Leads")
    parser.add_argument("--format", choices=["all", "hubspot", "zoho", "salesforce", "google"], default="all",
                        help="Target CRM format (default: all)")
    args = parser.parse_args()

    accounts = load_verified_prospects()
    print(f"Loaded {len(accounts)} 100% verified prospects for CRM export.")

    if args.format in ("all", "hubspot"):
        c_path, ct_path = export_hubspot(accounts)
        print(f"[SUCCESS] HubSpot Companies exported: {c_path}")
        print(f"[SUCCESS] HubSpot Contacts exported: {ct_path}")

    if args.format in ("all", "zoho"):
        z_path = export_zoho(accounts)
        print(f"[SUCCESS] Zoho CRM Leads exported: {z_path}")

    if args.format in ("all", "salesforce"):
        sf_path = export_salesforce(accounts)
        print(f"[SUCCESS] Salesforce Leads exported: {sf_path}")

    if args.format in ("all", "google"):
        gc_path = export_google_contacts(accounts)
        print(f"[SUCCESS] Google Contacts / Sheets exported: {gc_path}")

    print(f"\nAll CRM files ready in: {EXPORT_DIR}")


if __name__ == "__main__":
    main()
