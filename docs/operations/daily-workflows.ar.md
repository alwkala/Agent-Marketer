# مسارات التشغيل اليومية

<span class="status-badge status-implemented">IMPLEMENTED</span>

## المسار المتكامل 6: تشخيص النشاط ← استراتيجية النمو ← التنفيذ التسويقي ← القياس

```mermaid
flowchart LR
    D["تشخيص نموذج الأعمال والتتبع"] --> LP["فحص صفحة الهبوط seo_landing_audit.py"]
    LP --> ST["استراتيجية ومجلس الميزانية 3 سيناريوهات"]
    ST --> EX["مسودات PAUSED أو دفعة تنقيب B2B"]
    EX --> AP{"موافقة المشغّل"}
    AP -->|"اعتماد"| LIVE["إطلاق منضبط ومراجعة 48h/72h"]
    LIVE --> MEAS["قياس الأداء وتقرير QAHERA-PRINT-001"]
```
