import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from run_scout import scrape_and_enrich

handles = [
    'alrawdacoop', 'masajid_ksa', 'shamiehcoop', 'kaifan_coop_q8',
    'mishref_co_op', 'daiya_society', 'salmiyacoop', 'msajidona', 'taatheem'
]

results = []
for h in handles:
    res = scrape_and_enrich('instagram', h, enrich=False)
    st = res.get('status')
    if st == 'success':
        d = res.get('data', {})
        name = d.get('full_name') or h
        followers = d.get('follower_count')
        bio = (d.get('bio') or '').replace('\n', ' ')[:50]
        print(f"[SUCCESS] {h} -> {name} | Followers: {followers} | Bio: {bio}")
        results.append(d)
    else:
        print(f"[FAIL] {h} -> {res.get('message')}")

print(f"\nTotal successful: {len(results)}/{len(handles)}")

