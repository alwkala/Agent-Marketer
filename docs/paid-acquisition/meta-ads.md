# Meta Ads Performance

<span class="status-badge status-implemented">IMPLEMENTED (Playbook & Reporting)</span>
<span class="status-badge status-external">EXTERNAL INTEGRATION (Pipeboard / Adspirer)</span>

## End-to-End Scenario 4: Meta Ads Audit -> Creative Analysis -> Audience Analysis -> Optimization

```mermaid
flowchart LR
    M["meta_ads_get_account_info (Currency & TZ)"] --> I["meta_ads_get_insights (level=ad)"]
    I --> V["Video Funnel (25%->50%->75%->100%) & Fatigue"]
    V --> S["Empirical Demographic & Placement Pruning"]
    S --> G{"Human Approval Gate"}
    G -->|"Approved"| D["PAUSED Campaign / +20% 48h Scale"]
```

- **Strict KPI Disambiguation:** Never sum overlapping Meta action types (`messaging_conversation_started_7d + replied_7d + lead`). Report `ROAS: N/A` and surface **Cost per Messaging Conversation** when `purchase_roas` is empty.
- **Early-Month Fallback (`Days 1-3`):** When `this_month` has sparse data, pull `last_30d` in a separate comparison table without merging date ranges.
- **Quota Conservation:** Inspect `tools/list` (`0` quota) before `tools/call` on Pipeboard (`30`/week Free).
- **Failure & Fallback Paths:** If Pipeboard weekly quota or Adspirer monthly quota (`15`/mo) is reached, export insights for offline analysis and apply changes manually in Meta Ads Manager (`MANUAL WORKFLOW`).
