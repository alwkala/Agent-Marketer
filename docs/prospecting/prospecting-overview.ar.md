# نظرة عامة على التنقيب عن عملاء B2B

<span class="status-badge status-implemented">IMPLEMENTED</span>

## المسار المتكامل 2: الاكتشاف ← التحقق ← الإثراء ← التقييم ← التصدير للـ CRM

```mermaid
flowchart LR
    D["discover_prospects.py"] --> M["merge_discovery.py"]
    M --> S["batch_scout.py (القنوات الرسمية)"]
    S --> P["prospect_pipeline.py (SQLite وفحص HTTP)"]
    P --> UI["web/app.py (مراجعة بشرية)"]
    UI --> CRM["export_crm.py (HubSpot / Zoho / Salesforce)"]
```

- **مسار البديل:** التدرج من `Camoufox` إلى `Playwright` ثم `DuckDuckGo` مع تسجيل المصادر المحجوبة كـ `blocked` دون تزوير بيانات.
