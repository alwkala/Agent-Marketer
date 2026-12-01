# Discovery Engine (`tools/discover_prospects.py`)

<span class="status-badge status-implemented">IMPLEMENTED</span>
<span class="status-badge status-partial">PARTIALLY IMPLEMENTED (Default Query Map Uses Legacy Vertical Unless Overridden)</span>

`tools/discover_prospects.py` implements a 3-layer discovery adapter:
1. **Camoufox** (stealth anti-detect Firefox).
2. **Playwright Python** (Chromium fallback).
3. **DuckDuckGo HTML** (zero-browser resilient fallback).

```bash
python tools/discover_prospects.py --countries=Oman,Libya --limit=100 --out=data/discovery/batch.json
```
