# Business KPIs & Attribution Hygiene

<span class="status-badge status-implemented">IMPLEMENTED</span>

Enforces strict KPI alignment in `GEMINI.md`:
- **Never** merge incompatible currencies (`EGP` vs. `SAR` vs. `USD`) into blended totals.
- **Never** judge a lead/messaging campaign with `0` tracked purchases by `0.00x ROAS` (report `ROAS: N/A` and surface `CPL` / `Cost per Messaging Conversation`).
- Always attach the exact `Attribution Window` (e.g., `7-day click`, `30-day click / 1-day view`).
