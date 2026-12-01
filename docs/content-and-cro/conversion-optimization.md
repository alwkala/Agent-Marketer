# Conversion Rate Optimization & Landing Preflight

<span class="status-badge status-implemented">IMPLEMENTED</span>

Combines `tidyfactor-marketing` offer math (`calc_promo_math.py`) with `tidyfactor-seo` technical preflight (`tools/seo_landing_audit.py`):
- Verifies HTTP `200`, `TTFB < 800ms`, single `<h1>` matching ad-copy headline, valid canonicals, and OpenGraph social cards before directing paid traffic.
