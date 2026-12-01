# Conversion Tracking Diagnostics

<span class="status-badge status-implemented">IMPLEMENTED (Audit Rules)</span>
<span class="status-badge status-external">EXTERNAL INTEGRATION (GA4 / Adspirer / Pipeboard)</span>

- **Primary vs. Secondary Separation:** Flag accounts optimizing Smart Bidding on `PAGE_VIEW` or micro-events before real lead/purchase tracking is verified.
- **Meta Pixel + CAPI Deduplication:** Audit `Purchase` monetary values, `Lead` Instant Form qualifiers, and `ViewContent -> AddToCart -> Purchase` funnel drop-offs.
- **Fallback When Value Is Missing:** Switch scorecard KPIs to `CPL`, `Cost/Conversation`, and `Reply Rate` rather than reporting misleading `0.00x ROAS`.
