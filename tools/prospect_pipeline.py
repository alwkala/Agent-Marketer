#!/usr/bin/env python3
"""Durable B2B discovery pipeline using SQLite WAL staging and configurable presets.

Keeps a SQLite staging database and run log so candidates are not fetched
again unnecessarily. Discovery is source-agnostic: feed public search/export
results as JSON or CSV, then verify and export the review queue.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, os, re, sqlite3, ssl, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / 'src'
if SRC_DIR.is_dir() and str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.core.storage import DatabaseManager

DATA_DIR = Path(os.environ.get('AGENT_MARKETER_WORKSPACE', str(ROOT / 'data')))
DB = DATA_DIR / 'prospects' / 'prospect_pipeline.sqlite3'
EXPORT = DATA_DIR / 'prospects' / 'General'
COUNTRIES = {'oman': 'Oman', 'سلطنة عمان': 'Oman', 'libya': 'Libya', 'ليبيا': 'Libya', 'saudi arabia': 'Saudi Arabia', 'السعودية': 'Saudi Arabia', 'uae': 'UAE', 'الإمارات': 'UAE', 'kuwait': 'Kuwait', 'الكويت': 'Kuwait', 'qatar': 'Qatar', 'قطر': 'Qatar', 'egypt': 'Egypt', 'مصر': 'Egypt'}
FIELDS = ['name','country','city','category','segment','website','email','phone','social','description','evidence_url','source','status','confidence','first_seen','last_seen']

def load_configured_countries() -> tuple[str, ...]:
    ctx = WorkspaceContext(workspace_dir=DATA_DIR, preset_path=ROOT / 'config' / 'vertical_preset.yaml')
    preset = ctx.load_preset()
    names = [c.get('name_en') for c in (preset.get('countries') or []) if isinstance(c, dict) and c.get('name_en')]
    return tuple(names) if names else ('Saudi Arabia', 'UAE', 'Kuwait', 'Oman', 'Libya', 'Qatar', 'Egypt')

def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')
def norm(v): return re.sub(r'[^a-z0-9\u0600-\u06ff]+', ' ', (v or '').lower()).strip()
def key(row):
    domain = urlparse(row.get('website','')).netloc.lower().removeprefix('www.')
    return hashlib.sha256((domain or norm(row.get('name')) + '|' + norm(row.get('country'))).encode()).hexdigest()

def connect():
    mgr = DatabaseManager(DB)
    mgr.ensure_schema()
    return mgr.connect()

def start_run(db, countries, requested, categories='', source='pipeline'):
    cur = db.execute('INSERT INTO runs(started_at,countries,categories,source,requested_results) VALUES(?,?,?,?,?)', (now(), ','.join(countries), categories, source, requested)); db.commit(); return cur.lastrowid

def load_rows(path):
    if not path: return []
    p = Path(path)
    if p.suffix.lower() == '.json':
        data = json.loads(p.read_text(encoding='utf-8'))
        return data if isinstance(data, list) else data.get('results', data.get('prospects', []))
    with p.open(encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f))

def canonical(raw):
    r = {k: (raw.get(k) or '').strip() for k in FIELDS}
    if not r['name']:
        r['name'] = (raw.get('Organization') or raw.get('Account Name') or '').strip()
    if not r['country']:
        r['country'] = (raw.get('Country & City') or '').strip()
    if ' - ' in r['country']:
        country, city = r['country'].split(' - ', 1)
        r['country'], r['city'] = country.strip(), (r['city'] or city.strip())
    r['website'] = r['website'] or r.get('url','')
    r['category'] = r.get('category') or r.get('category_code') or ''
    r['evidence_url'] = r['evidence_url'] or r['website']
    r['country'] = next((v for k,v in COUNTRIES.items() if k in (r['country'] or '').lower()), r['country'])
    r['status'] = r['status'] or 'candidate'; r['confidence'] = r['confidence'] or 'low'
    return r

def ingest(db, run_id, rows):
    new = dup = 0
    allowed_countries = load_configured_countries()
    for raw in rows:
        r = canonical(raw)
        if not r['name'] or (r['country'] and r['country'] not in allowed_countries): continue
        k = key(r); stamp = now()
        existing = db.execute('SELECT entity_key FROM prospects WHERE entity_key=?', (k,)).fetchone()
        if existing:
            db.execute('''UPDATE prospects SET last_seen=?, attempts=attempts+1,
                category=CASE WHEN COALESCE(category,'')='' THEN ? ELSE category END,
                source=CASE WHEN COALESCE(source,'')='' OR source='local project archive' THEN ? ELSE source END,
                email=CASE WHEN COALESCE(email,'')='' THEN ? ELSE email END,
                phone=CASE WHEN COALESCE(phone,'')='' THEN ? ELSE phone END
                WHERE entity_key=?''', (stamp,r['category'],r['source'],r['email'],r['phone'],k)); dup += 1; continue
        db.execute('INSERT INTO prospects(entity_key,name,country,city,category,segment,website,email,phone,social,description,evidence_url,source,status,confidence,first_seen,last_seen,attempts) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,1)', (k,r['name'],r['country'],r['city'],r['category'],r['segment'],r['website'],r['email'],r['phone'],r['social'],r['description'],r['evidence_url'],r['source'],r['status'],r['confidence'],stamp,stamp)); new += 1
    db.execute('UPDATE runs SET discovered=?,new_records=?,duplicates=? WHERE run_id=?', (len(rows),new,dup,run_id)); db.commit(); return new,dup

def verify_one(item):
    k,url = item; ctx=ssl._create_unverified_context();
    if not url.startswith('http'): return k,0,url,'no-url'
    try:
        req=Request(url, headers={'User-Agent':'Mozilla/5.0 (compatible; ProspectResearchBot/1.0)'})
        with urlopen(req, timeout=10, context=ctx) as resp: return k,resp.status,resp.geturl(),'live'
    except Exception as e: return k,0,url,type(e).__name__

def verify(db, run_id, workers=12):
    rows=db.execute("SELECT entity_key,website FROM prospects WHERE status='candidate' AND website<>''").fetchall(); live=bad=0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for k,status,final,reason in (f.result() for f in as_completed([pool.submit(verify_one,r) for r in rows])):
            if 200 <= status < 500 and status not in (404,410):
                db.execute("UPDATE prospects SET status='review',confidence='medium',http_status=?,final_url=? WHERE entity_key=?",(status,final,k)); live += 1
            else:
                db.execute("UPDATE prospects SET status='rejected',http_status=?,final_url=? WHERE entity_key=?",(status,final,k)); bad += 1
    db.execute('UPDATE runs SET verified_live=?,rejected=?,finished_at=? WHERE run_id=?',(live,bad,now(),run_id)); db.commit(); return live,bad

def export(db, run_id):
    EXPORT.mkdir(parents=True, exist_ok=True); stamp=datetime.now().date().isoformat()
    run = db.execute('SELECT countries FROM runs WHERE run_id=?', (run_id,)).fetchone()
    slug = '-'.join((run[0] if run else 'multi-country').lower().replace(' ', '-') .split(',')) or 'multi-country'
    out=EXPORT/f'prospect-review-{slug}-{stamp}.csv'
    rows=db.execute("SELECT name,country,city,category,segment,website,email,phone,social,description,evidence_url,source,status,confidence,first_seen,last_seen FROM prospects WHERE status IN ('candidate','review') ORDER BY country,name").fetchall()
    with out.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(FIELDS); w.writerows(rows)
    return out, len(rows)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--seed-file'); ap.add_argument('--batch-size',type=int,default=100); ap.add_argument('--countries',default='Oman,Libya'); ap.add_argument('--categories',default=''); ap.add_argument('--source',default='pipeline'); ap.add_argument('--verify',action='store_true'); ap.add_argument('--init-only',action='store_true'); args=ap.parse_args()
    db=connect(); countries=[x.strip() for x in args.countries.split(',')]; run=start_run(db,countries,args.batch_size,args.categories,args.source)
    if args.init_only: db.execute('UPDATE runs SET finished_at=?,notes=? WHERE run_id=?',(now(),'Database initialized; no discovery input supplied',run)); db.commit(); print(f'Initialized {DB} (run {run})'); return
    rows=load_rows(args.seed_file); new,dup=ingest(db,run,rows[:args.batch_size]); live=bad=0
    if args.verify: live,bad=verify(db,run)
    out,count=export(db,run); print(json.dumps({'run_id':run,'discovered':len(rows[:args.batch_size]),'new':new,'duplicates':dup,'verified_live':live,'rejected':bad,'export':str(out),'review_rows':count},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
