# Workflow: Lead-Leak Audit & Teardown

Diagnostic procedure to identify ad spend waste, tracking errors, and lead drop-offs for prospective or struggling clients.

---

## Assigned Agents
- Lead: `smplus-director`
- Performance: `smplus-mediabuyer`
- Tracking: `smplus-revops`

---

## Execution Steps

### Step 1: Ad Account Architecture & Efficiency Analysis
1. Inspect campaign structure across the last 30–60 days:
   - Check for budget fragmentation (>5 ad sets competing for limited spend).
   - Evaluate audience overlap and frequency fatigue (>3.5 frequency on cold audiences).
   - Verify Broad Targeting usage vs hyper-narrow interest stacks.
2. Calculate True Cost Per Acquisition (CPA) and Lead-to-Opportunity conversion rate.

### Step 2: Technical Tracking & Attribution Audit
1. Run Meta Pixel Helper and Google Tag Assistant on client landing pages.
2. Check for missing Server-Side Conversions API (CAPI). Note estimated data loss (typically 20–35% under iOS 14.5+ without CAPI).
3. Verify UTM parameter taxonomy: check if campaign, source, medium, and creative names flow into CRM.

### Step 3: Funnel & Speed-to-Lead Assessment
1. Submit an anonymous test inquiry or mystery shop inquiry on the prospect's current lead form.
2. Measure response latency:
   - Record exact minutes until first WhatsApp or phone response from client sales.
   - If response > 15 minutes, document the conversion decay penalty.
3. Check mobile page speed (target: < 2.5 seconds on 4G connections).

### Step 4: Video Teardown Delivery (The 4-Minute Loom)
1. Structure the Loom video walkthrough:
   - **Minute 0-1:** The Big Leak (highlight the single largest source of wasted ad budget or lost leads).
   - **Minute 1-2:** Tracking & Attribution Blindspots (show missing CAPI or broken event triggers).
   - **Minute 2-3:** Funnel Friction & Speed-to-Lead decay (show the mystery shop results).
   - **Minute 3-4:** The 3-Step SM Plus Recovery Plan & Call-to-Action to book a strategy session.

---

## Validation Checklist

- [ ] Account spend audited for last 30-60 days with quantifiable waste calculated.
- [ ] CAPI and tracking data loss verified with technical screenshots.
- [ ] Mystery shop response latency timed and documented.
- [ ] Loom teardown video recorded (< 5 minutes total duration).
- [ ] Actionable 3-point recovery roadmap clearly articulated.
