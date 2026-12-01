#!/usr/bin/env python3
"""
Generic B2B Prospect Deduplication & Master Workbook Merger.

Combines one or more prospect CSV files, deduplicates by normalized domain
or account name, and writes unified CSV and Excel (.xlsx) outputs.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Dict, List
from urllib.parse import urlparse

import openpyxl

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_SAMPLE = ROOT_DIR / "data" / "examples" / "sample_prospects.csv"


def normalize_key(row: Dict[str, str]) -> str:
    """Builds a deduplication key from website domain or normalized account name."""
    website = (row.get("website") or row.get("Website") or "").strip().lower()
    if website and website not in {"n/a", "none", "-"}:
        parsed = urlparse(website if "://" in website else f"https://{website}")
        domain = parsed.netloc.removeprefix("www.")
        if domain:
            return f"domain:{domain}"
    name = (row.get("company_name") or row.get("Account Name") or row.get("name") or "").strip().lower()
    return f"name:{' '.join(name.split())}"


def merge_prospect_files(input_paths: List[Path]) -> List[Dict[str, str]]:
    """Loads and deduplicates records across multiple CSV files."""
    merged: Dict[str, Dict[str, str]] = {}
    for path in input_paths:
        if not path.exists():
            continue
        with path.open(mode="r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for raw in reader:
                row = {k.strip(): (v.strip() if v else "") for k, v in raw.items() if k}
                key = normalize_key(row)
                if key in {"domain:", "name:"}:
                    continue
                if key not in merged:
                    merged[key] = row
                else:
                    for col, val in row.items():
                        if val and not merged[key].get(col):
                            merged[key][col] = val
    return list(merged.values())


def save_csv_and_xlsx(records: List[Dict[str, str]], csv_path: Path, xlsx_path: Path | None = None) -> None:
    """Exports deduplicated records to UTF-8 CSV and optional Excel workbook."""
    if not records:
        return
    fieldnames = list(dict.fromkeys(col for rec in records for col in rec.keys()))
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open(mode="w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    if xlsx_path is not None:
        xlsx_path.parent.mkdir(parents=True, exist_ok=True)
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Merged Prospects"
        ws.append(fieldnames)
        for rec in records:
            ws.append([rec.get(col, "") for col in fieldnames])
        wb.save(xlsx_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Merge and deduplicate prospect CSV workbooks.")
    parser.add_argument("--inputs", nargs="+", type=Path, default=[DEFAULT_SAMPLE], help="Input CSV paths")
    parser.add_argument("--out-csv", type=Path, default=ROOT_DIR / "data" / "prospects" / "merged_prospects.csv")
    parser.add_argument("--out-xlsx", type=Path, default=ROOT_DIR / "data" / "prospects" / "merged_prospects.xlsx")
    args = parser.parse_args()

    records = merge_prospect_files(args.inputs)
    save_csv_and_xlsx(records, args.out_csv, args.out_xlsx)
    print(f"Merged {len(records)} unique records -> {args.out_csv}")


if __name__ == "__main__":
    main()
