# CRM Export (`tools/export_crm.py`)

<span class="status-badge status-implemented">IMPLEMENTED</span>
<span class="status-badge status-planned">PLANNED (Direct Webhook API Sync)</span>

`tools/export_crm.py` converts verified prospect CSVs into ready-to-import formats for:
- **HubSpot** (`hubspot_companies.csv`, `hubspot_contacts.csv`)
- **Zoho CRM** (`zoho_leads.csv`)
- **Salesforce** (`salesforce_leads.csv`)
- **Google Contacts / Sheets** (`google_contacts.csv`)

```bash
python tools/export_crm.py --input data/examples/sample_prospects.csv --industry "B2B SaaS" --format all
```
