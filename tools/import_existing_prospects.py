"""Import a filtered copy of the existing project archive into the pipeline."""
import argparse, csv, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data' / 'prospects' / 'General' / 'prospect-list-mosque-associations-gcc-2026-11-09.csv'
OUT = ROOT / 'data' / 'discovery' / 'local-archive.json'
rows = []
ap = argparse.ArgumentParser()
ap.add_argument('--countries', default='Saudi Arabia,UAE,Kuwait,Oman,Libya,Qatar,Egypt')
ap.add_argument('--categories', default='')
ap.add_argument('--batch-size', type=int, default=500)
ap.add_argument('--source', default='local_archive')
args = ap.parse_args()
allowed_countries = {x.strip() for x in args.countries.split(',') if x.strip()}
category_map = {
    'Mosque Administration Body & Committee': 'mosque_admin',
    'Charitable Organization & Endowment': 'charities',
    'Mosque Construction & Development': 'mosque_construction',
    'Mosque Maintenance & Restoration': 'mosque_maintenance',
    'Government / Ministry': 'government',
}
allowed_categories = {x.strip() for x in args.categories.split(',') if x.strip()}
with SOURCE.open(encoding='utf-8-sig', newline='') as f:
    for r in csv.DictReader(f):
        country = (r.get('Country & City') or '').split(' - ', 1)[0].strip()
        category = category_map.get((r.get('Segment') or '').strip(), '')
        if country not in allowed_countries or (allowed_categories and category not in allowed_categories):
            continue
        r['country'] = country; r['category'] = category
        r['source'] = args.source; r['status'] = 'review'; r['confidence'] = 'medium'; rows.append(r)
OUT.parent.mkdir(parents=True, exist_ok=True); OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding='utf-8')
cmd = [sys.executable, str(ROOT / 'tools' / 'prospect_pipeline.py'), '--seed-file', str(OUT), '--countries', args.countries, '--categories', args.categories, '--source', args.source, '--batch-size', str(args.batch_size)]
result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True); print(result.stdout or result.stderr); sys.exit(result.returncode)
