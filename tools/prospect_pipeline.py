#!/usr/bin/env python3
"""Durable discovery pipeline for mosque associations and charities.

It keeps a SQLite staging database and run log so candidates are not fetched
again unnecessarily. Discovery is intentionally source-agnostic: feed public
search/export results as JSON or CSV, then verify and export the review queue.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, re, sqlite3, ssl, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'data' / 'prospects' / 'prospect_pipeline.sqlite3'
EXPORT = ROOT / 'data' / 'prospects' / 'General'
COUNTRIES = {'oman': 'Oman', 'سلطنة عمان': 'Oman', 'libya': 'Libya', 'ليبيا': 'Libya', 'saudi arabia': 'Saudi Arabia', 'السعودية': 'Saudi Arabia', 'uae': 'UAE', 'الإمارات': 'UAE', 'kuwait': 'Kuwait', 'الكويت': 'Kuwait', 'qatar': 'Qatar', 'قطر': 'Qatar', 'egypt': 'Egypt', 'مصر': 'Egypt'}
QUERIES = [
    ('Oman', 'جمعية رعاية المساجد عمان'), ('Oman', 'جمعية عمارة المساجد سلطنة عمان'),
    ('Oman', 'mosque charity association Oman'), ('Oman', 'mosque endowment Oman'),
    ('Oman', 'جمعية خيرية بناء المساجد عمان'), ('Oman', 'awqaf mosque Oman'),
    ('Libya', 'جمعية رعاية المساجد ليبيا'), ('Libya', 'جمعية عمارة المساجد ليبيا'),
    ('Libya', 'mosque charity association Libya'), ('Libya', 'mosque endowment Libya'),
    ('Libya', 'جمعية خيرية بناء المساجد ليبيا'), ('Libya', 'awqaf mosque Libya'),
]
FIELDS = ['name','country','city','category','segment','website','email','phone','social','description','evidence_url','source','status','confidence','first_seen','last_seen']

def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')
def norm(v): return re.sub(r'[^a-z0-9\u0600-\u06ff]+', ' ', (v or '').lower()).strip()
def key(row):
    domain = urlparse(row.get('website','')).netloc.lower().removeprefix('www.')
    return hashlib.sha256((domain or norm(row.get('name')) + '|' + norm(row.get('country'))).encode()).hexdigest()

def connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB)
    db.execute('''CREATE TABLE IF NOT EXISTS prospects (
      entity_key TEXT PRIMARY KEY, name TEXT NOT NULL, country TEXT, city TEXT,
      category TEXT, segment TEXT, website TEXT, email TEXT, phone TEXT, social TEXT,
      description TEXT, evidence_url TEXT, source TEXT, status TEXT,
      confidence TEXT, first_seen TEXT, last_seen TEXT, http_status INTEGER,
      final_url TEXT, attempts INTEGER DEFAULT 0)''')
    db.execute('''CREATE TABLE IF NOT EXISTS runs (
      run_id INTEGER PRIMARY KEY AUTOINCREMENT, started_at TEXT, finished_at TEXT,
      countries TEXT, requested_results INTEGER, discovered INTEGER DEFAULT 0,
      new_records INTEGER DEFAULT 0, duplicates INTEGER DEFAULT 0,
      verified_live INTEGER DEFAULT 0, rejected INTEGER DEFAULT 0, notes TEXT)''')
    db.execute('''CREATE TABLE IF NOT EXISTS search_log (
      run_id INTEGER, country TEXT, query TEXT, source TEXT, fetched_at TEXT,
      result_count INTEGER, status TEXT)''')
    cols = {r[1] for r in db.execute('PRAGMA table_info(prospects)').fetchall()}
    if 'category' not in cols:
        db.execute("ALTER TABLE prospects ADD COLUMN category TEXT DEFAULT ''")
    run_cols = {r[1] for r in db.execute('PRAGMA table_info(runs)').fetchall()}
    if 'categories' not in run_cols: db.execute("ALTER TABLE runs ADD COLUMN categories TEXT DEFAULT ''")
    if 'source' not in run_cols: db.execute("ALTER TABLE runs ADD COLUMN source TEXT DEFAULT 'pipeline'")
    db.execute('''CREATE TABLE IF NOT EXISTS jobs (
      job_id TEXT PRIMARY KEY, run_id INTEGER, status TEXT, progress INTEGER DEFAULT 0,
      message TEXT, request_json TEXT, stdout TEXT, stderr TEXT,
      created_at TEXT, updated_at TEXT)''')
    db.commit(); return db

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
    for raw in rows:
        r = canonical(raw)
        if not r['name'] or r['country'] not in ('Oman','Libya','Saudi Arabia','UAE','Kuwait','Qatar','Egypt'): continue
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
