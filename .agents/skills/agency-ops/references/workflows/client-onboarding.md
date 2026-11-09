# Workflow: Client Onboarding (5-Day Rapid Sprint)

Ordered procedure to transition a signed client into an active, fully integrated agency account within 5 business days.

---

## Assigned Agents
- Lead: `smplus-director`
- Tech: `smplus-revops`
- Media: `smplus-mediabuyer`
- Creative: `smplus-creative`

---

## Execution Steps

### Day 1: Contract Confirmation & Deep-Dive Intake
1. Verify 100% upfront invoice payment via bank transfer, Instapay, or Stripe.
2. Send the digital **SM Plus Deep-Dive Intake Form** (Target audience, unit economics, historical ad data, top 3 competitors).
3. Create dedicated, isolated Slack channel: `#client-[name]-growth`. Invite client stakeholders and agency pod members.

### Day 2: Strategic Kickoff & SQL Definition
1. Host a 45-minute Kickoff Call via Google Meet led by `smplus-director`.
2. Formulate the precise definition of a **Sales Qualified Lead (SQL)**:
   - Minimum budget requirement.
   - Geolocation boundaries.
   - Purchase readiness timeframe (<30 days vs 90+ days).
3. Establish the **Speed-to-Lead SLA**: Client sales team commits to calling inbound leads within 15 minutes.

### Day 3: Assets, Permissions & Technical Handshake
1. Request access through Meta Business Manager Partner ID (`Agency Partner Access` — never personal logins).
2. Connect Google Ads account via Manager Account (MCC).
3. `smplus-revops` performs technical inspection:
   - Verify Meta Pixel and CAPI Server-side connection.
   - Verify Google Tag Manager (GTM) container.
   - Set up Webhook integration via Make/Zapier between ad lead form and client CRM / Google Sheets.
   - Configure WhatsApp Cloud API instant auto-reply (<2 minutes).

### Day 4: Creative Angle Development & Funnel Review
1. `smplus-creative` authors the initial 3-Angle ad sprint:
   - Angle 1 (Pain): Frustration with current alternatives.
   - Angle 2 (ROI): Concrete outcome and time-to-value.
   - Angle 3 (Social Proof): Testimonials or verifiable case evidence.
2. Submit copy and mobile-first landing page wireframes to `#client-[name]-growth` for approval.

### Day 5: End-to-End Test & Campaign Staging
1. Fire a test lead through the live form.
2. Confirm the test lead triggers:
   - Real-time entry in CRM/Sheet.
   - Instant WhatsApp notification to client sales rep with lead details.
   - Instant automated WhatsApp greeting to the prospect.
3. `smplus-mediabuyer` stages campaign architecture (Broad targeting, CBO, UTM tracking) and schedules live launch.

---

## Validation Checklist

- [ ] Invoice paid in full and confirmed prior to ad staging.
- [ ] Explicit SQL criteria documented in client Slack channel.
- [ ] Meta Business Manager & Google Ads access granted via agency partner protocol.
- [ ] CAPI Server-Side connection active with deduplication event match quality > 7.0.
- [ ] End-to-end test lead successfully received in CRM and WhatsApp within 120 seconds.
- [ ] Initial 3-angle creative pack approved by client.
