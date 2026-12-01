"""Normalize Google/Playwright candidates and Scout JSON into pipeline input."""
import argparse, json
from pathlib import Path

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--google', required=True); ap.add_argument('--scout-dir', required=True); ap.add_argument('--out', required=True); args = ap.parse_args()
    rows = json.loads(Path(args.google).read_text(encoding='utf-8')); by = {}
    for r in rows:
        key = (r.get('country',''), r.get('website') or r.get('social') or r.get('name','')); by[key] = dict(r)
    for p in Path(args.scout_dir).glob('*.json'):
        if p.name == 'manifest.json': continue
        try: s = json.loads(p.read_text(encoding='utf-8'))
        except Exception: continue
        d = s.get('data', {}); target = s.get('target', '')
        for r in by.values():
            if not target or target not in (r.get('social','') or r.get('website','')): continue
            enr = d.get('enrichment') or {}
            r['email'] = r.get('email') or d.get('email') or enr.get('email','')
            r['phone'] = r.get('phone') or d.get('phone',''); r['social'] = r.get('social') or target
            r['confidence'] = 'medium' if s.get('status') == 'success' else r.get('confidence','low')
            r['source'] = f"{r.get('source','Google via Playwright')}; Scout {s.get('platform','social')}"
    out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps(list(by.values()), ensure_ascii=False, indent=2), encoding='utf-8'); print(f'{len(by)} rows -> {out}')
if __name__ == '__main__': main()
