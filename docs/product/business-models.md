# Supported Business Models

<span class="status-badge status-implemented">IMPLEMENTED</span>

The reporting and paid-acquisition playbooks support several business models. They guide the host agent to select suitable KPIs and campaign patterns; recommendations still depend on platform support and supplied account evidence:

| Business Model | Primary Conversion Goal | Core KPIs | Recommended Ad Strategy |
| :--- | :--- | :--- | :--- |
| **E-Commerce / Retail** | Verified `Purchase` + revenue value | `ROAS`, `AOV`, `CPP`, `MER` | Shopping / PMax / Advantage+ Shopping with `Maximize Conversion Value` |
| **B2B & High-Ticket Services** | Qualified `Lead`, `Form Submit`, `WhatsApp/Call` | `CPL`, `SQL Rate`, `Reply Rate`, `Cost/Conversation` | Exact/Phrase Search (`Presence` geo) + Instant Forms / Click-to-WhatsApp |
| **SaaS / Self-Serve** | `Signup`, `StartTrial`, `Subscribe` | `CAC`, `Trial-to-Paid %`, `Payback` | High-intent Search + retargeting with `tCPA` tied to trial economics |
| **Mobile Apps** | `App Install`, `In-App Activation` | `CPI`, `Cost/Activation`, `ROAS` | `OUTCOME_APP_PROMOTION` / App Campaigns with SDK attribution checks |

Configure market presets in `config/vertical_preset.yaml` to adapt B2B discovery categories to any sector.
