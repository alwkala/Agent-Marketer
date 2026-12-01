"""Run Scout against public social targets exported by discovery."""
import argparse, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCOUT = ROOT / 'tools' / 'scout' / 'run_scout.py'

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--input', required=True); ap.add_argument('--platform', default='linkedin', choices=['linkedin','instagram','youtube','tiktok','github','pinterest','linktree']); ap.add_argument('--out-dir', default='data/discovery/scout'); ap.add_argument('--limit', type=int, default=500); ap.add_argument('--no-enrich', action='store_true'); args = ap.parse_args()
    data = json.loads(Path(args.input).read_text(encoding='utf-8')); out = ROOT / args.out_dir; out.mkdir(parents=True, exist_ok=True)
    targets = []
    for r in data[:args.limit]:
        target = r.get('social','') or r.get('website','')
        if target and args.platform in target.lower(): targets.append(target)
    results = []
    for i, target in enumerate(dict.fromkeys(targets), 1):
        dest = out / f'{i:04d}.json'; cmd = [sys.executable, str(SCOUT), '--platform', args.platform, '--target', target, '--output', str(dest)]
        if args.no_enrich: cmd.append('--no-enrich')
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        results.append({'target': target, 'returncode': proc.returncode, 'output': str(dest), 'stderr': proc.stderr[-500:]})
    (out / 'manifest.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'platform': args.platform, 'targets': len(targets), 'manifest': str(out / 'manifest.json')}, ensure_ascii=False))
if __name__ == '__main__': main()
