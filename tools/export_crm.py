#!/usr/bin/env python3
"""
Universal CRM Exporter for Marketing Intelligence Leads.

Converts verified B2B prospect CSV datasets into import-ready CSV formats for:
1. HubSpot CRM (Companies & Contacts CSV)
2. Zoho CRM (Leads CSV)
3. Salesforce (Leads CSV)
4. Google Contacts / Google Sheets (CSV)
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Dict, List, Tuple

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_EXPORT_DIR = ROOT_DIR / "data" / "crm_exports"
DEFAULT_MASTER_CSV = ROOT_DIR / "data" / "prospects" / "merged_prospects.csv"
DEFAULT_SAMPLE_CSV = ROOT_DIR / "data" / "examples" / "sample_prospects.csv"


def _pick_field(row: Dict[str, str], *candidates: str, default: str = "") -> str:
    for key in candidates:
        if row.get(key):
            return row[key]
    return default


def load_verified_prospects(input_csv: Path | None = None) -> List[Dict[str, str]]:
    """Loads prospect rows from the supplied CSV (falling back to sample fixture)."""
    source = input_csv
    if source is None:
        source = DEFAULT_MASTER_CSV if DEFAULT_MASTER_CSV.exists() else DEFAULT_SAMPLE_CSV
    if not source.exists():
        return []

    prospects: List[Dict[str, str]] = []
    with source.open(mode="r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cleaned = {k.replace("\ufeff", "").strip(): v.strip() if v else "" for k, v in row.items() if k}
            if _pick_field(cleaned, "Account Name", "company_name", "name"):
                status_text = cleaned.get("Validation Status", "")
                cleaned.setdefault(
                    "Lead Source",
                    "Scout Social Discovery" if "Scout" in status_text else "Prospect Pipeline",
                )
                prospects.append(cleaned)
    return prospects


def parse_name(full_name: str) -> Tuple[str, str]:
    """Splits full name into First Name and Last Name, stripping common prefixes."""
    prefixes = ("Eng.", "Arch.", "Dr.", "Mr.", "Ms.", "Sheikh", "م.", "مهندس", "د.", "@")
    cleaned = full_name.strip()
    for p in prefixes:
        if cleaned.startswith(p):
            cleaned = cleaned[len(p):].strip()
            break
    parts = cleaned.split(" ", 1)
    return (parts[0] if parts else ""), (parts[1] if len(parts) > 1 else "")


def parse_country_city(loc: str) -> Tuple[str, str]:
    """Extracts country and city cleanly from a location string."""
    loc_lower = loc.lower()
    if "saudi" in loc_lower or loc.strip().upper() == "SA" or "ksa" in loc_lower:
        country = "Saudi Arabia"
    elif "uae" in loc_lower or loc.strip().upper() == "AE" or "dubai" in loc_lower or "abu dhabi" in loc_lower:
        country = "United Arab Emirates"
    elif "kuwait" in loc_lower or loc.strip().upper() == "KW":
        country = "Kuwait"
    else:
        country = loc.strip() or "International"
    city = loc.split("-")[-1].strip() if "-" in loc else loc.strip()
    return country, city


def export_hubspot(accounts: List[Dict[str, str]], export_dir: Path = DEFAULT_EXPORT_DIR, industry: str = "B2B Services") -> Tuple[Path, Path]:
    """Exports to HubSpot Companies and HubSpot Contacts CSV formats."""
    export_dir.mkdir(parents=True, exist_ok=True)
    companies_path = export_dir / "hubspot_companies.csv"
    contacts_path = export_dir / "hubspot_contacts.csv"

    with companies_path.open(mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["Company Name", "Company Domain Name", "Phone Number", "City", "Country/Region", "Industry", "Lead Status", "Description", "Priority Tier"])
        for acc in accounts:
            org_name = _pick_field(acc, "Account Name", "company_name", "name")
            country, city = parse_country_city(_pick_field(acc, "Country & City", "country"))
            web = _pick_field(acc, "Website", "website")
            domain = web.replace("https://", "").replace("http://", "").split("/")[0] if web and web != "N/A" else ""
            cat = _pick_field(acc, "Prospect Category", "category")
            desc = f"Category: {cat} | Source: {acc.get('Lead Source', '')}"
            writer.writerow([
                org_name, domain, _pick_field(acc, "Official Phone / Switchboard", "contact_phone", "phone"),
                city, country, industry, "Verified Active", desc,
                _pick_field(acc, "Priority Tier", "fit_score", default="Tier 2"),
            ])

    with contacts_path.open(mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["First Name", "Last Name", "Email", "Phone Number", "Job Title", "Associated Company", "Lead Priority", "Outreach Notes"])
        for acc in accounts:
            first_name, last_name = parse_name(acc.get("Key Contact Name", ""))
            if not first_name:
                first_name, last_name = "Department", "Representative"
            writer.writerow([
                first_name, last_name, _pick_field(acc, "Corporate Email", "contact_email", "email"),
                _pick_field(acc, "Official Phone / Switchboard", "contact_phone", "phone"),
                acc.get("Key Contact Title / Dept", ""),
                _pick_field(acc, "Account Name", "company_name", "name"),
                _pick_field(acc, "Priority Tier", "fit_score", default="Tier 2"),
                acc.get("Value Proposition Pitch Hook", ""),
            ])

    return companies_path, contacts_path


def export_zoho(accounts: List[Dict[str, str]], export_dir: Path = DEFAULT_EXPORT_DIR) -> Path:
    """Exports to Zoho CRM Leads format."""
    export_dir.mkdir(parents=True, exist_ok=True)
    zoho_path = export_dir / "zoho_leads.csv"
    with zoho_path.open(mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["Company", "First Name", "Last Name", "Designation", "Email", "Phone", "Website", "Lead Status", "Country", "City", "Lead Source", "Description", "Rating"])
        for acc in accounts:
            first_name, last_name = parse_name(acc.get("Key Contact Name", ""))
            if not first_name:
                first_name, last_name = "Representative", acc.get("Key Contact Title / Dept", "Procurement")
            country, city = parse_country_city(_pick_field(acc, "Country & City", "country"))
            writer.writerow([
                _pick_field(acc, "Account Name", "company_name", "name"),
                first_name, last_name, acc.get("Key Contact Title / Dept", ""),
                _pick_field(acc, "Corporate Email", "contact_email", "email"),
                _pick_field(acc, "Official Phone / Switchboard", "contact_phone", "phone"),
                _pick_field(acc, "Website", "website"),
                "Qualified Prospect", country, city, acc.get("Lead Source", "Prospect Pipeline"),
                f"Category: {_pick_field(acc, 'Prospect Category', 'category')}",
                _pick_field(acc, "Priority Tier", "fit_score", default="Tier 2"),
            ])
    return zoho_path


def export_salesforce(accounts: List[Dict[str, str]], export_dir: Path = DEFAULT_EXPORT_DIR, industry: str = "B2B Services") -> Path:
    """Exports to Salesforce Leads import format."""
    export_dir.mkdir(parents=True, exist_ok=True)
    sf_path = export_dir / "salesforce_leads.csv"
    with sf_path.open(mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["Company", "FirstName", "LastName", "Title", "Email", "Phone", "Website", "Status", "Country", "City", "Industry", "LeadSource", "Description"])
        for acc in accounts:
            first_name, last_name = parse_name(acc.get("Key Contact Name", ""))
            if not first_name:
                first_name, last_name = "Department", acc.get("Key Contact Title / Dept", "Procurement")
            country, city = parse_country_city(_pick_field(acc, "Country & City", "country"))
            writer.writerow([
                _pick_field(acc, "Account Name", "company_name", "name"),
                first_name, last_name, acc.get("Key Contact Title / Dept", ""),
                _pick_field(acc, "Corporate Email", "contact_email", "email"),
                _pick_field(acc, "Official Phone / Switchboard", "contact_phone", "phone"),
                _pick_field(acc, "Website", "website"),
                "Verified Live", country, city, industry,
                acc.get("Lead Source", "Prospect Pipeline"),
                acc.get("Value Proposition Pitch Hook", ""),
            ])
    return sf_path


def export_google_contacts(accounts: List[Dict[str, str]], export_dir: Path = DEFAULT_EXPORT_DIR) -> Path:
    """Exports to Google Contacts / Google Sheets standard CSV format."""
    export_dir.mkdir(parents=True, exist_ok=True)
    gc_path = export_dir / "google_contacts.csv"
    with gc_path.open(mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Name", "Given Name", "Family Name", "Group Membership",
            "E-mail 1 - Type", "E-mail 1 - Value", "Phone 1 - Type", "Phone 1 - Value",
            "Organization 1 - Name", "Organization 1 - Title", "Organization 1 - Department",
            "Address 1 - City", "Address 1 - Country", "Notes",
        ])
        for acc in accounts:
            first_name, last_name = parse_name(acc.get("Key Contact Name", ""))
            country, city = parse_country_city(_pick_field(acc, "Country & City", "country"))
            org_name = _pick_field(acc, "Account Name", "company_name", "name")
            cat = _pick_field(acc, "Prospect Category", "category")
            web = _pick_field(acc, "Website", "website")
            writer.writerow([
                acc.get("Key Contact Name", "") or org_name, first_name, last_name, f"B2B Prospects - {country}",
                "Work", _pick_field(acc, "Corporate Email", "contact_email", "email"),
                "Work", _pick_field(acc, "Official Phone / Switchboard", "contact_phone", "phone"),
                org_name, acc.get("Key Contact Title / Dept", ""), cat,
                city, country, f"Category: {cat} | Website: {web}",
            ])
    return gc_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Universal CRM Exporter for B2B Prospects")
    parser.add_argument("--input", type=Path, default=None, help="Input prospect CSV path")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_EXPORT_DIR, help="Output directory")
    parser.add_argument("--industry", default="B2B Services", help="Industry label for HubSpot/Salesforce")
    parser.add_argument("--format", choices=["all", "hubspot", "zoho", "salesforce", "google"], default="all")
    args = parser.parse_args()

    accounts = load_verified_prospects(args.input)
    print(f"Loaded {len(accounts)} prospects for CRM export.")
    if args.format in ("all", "hubspot"):
        c_path, ct_path = export_hubspot(accounts, args.out_dir, args.industry)
        print(f"[SUCCESS] HubSpot exported: {c_path}, {ct_path}")
    if args.format in ("all", "zoho"):
        print(f"[SUCCESS] Zoho exported: {export_zoho(accounts, args.out_dir)}")
    if args.format in ("all", "salesforce"):
        print(f"[SUCCESS] Salesforce exported: {export_salesforce(accounts, args.out_dir, args.industry)}")
    if args.format in ("all", "google"):
        print(f"[SUCCESS] Google Contacts exported: {export_google_contacts(accounts, args.out_dir)}")


if __name__ == "__main__":
    main()
