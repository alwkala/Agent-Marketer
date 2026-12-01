# تسويق الأداء عبر Google Ads

<span class="status-badge status-implemented">IMPLEMENTED</span>
<span class="status-badge status-external">EXTERNAL INTEGRATION</span>

## المسار المتكامل 3: تدقيق Google Ads ← تحليل الهدر ← التوصيات ← الموافقة ← التنفيذ

```mermaid
flowchart LR
    A["اكتشاف الحساب وقوالب GAQL"] --> W["تحليل هدر كلمات البحث والجودة"]
    W --> LP["فحص صفحة الهبوط seo_landing_audit.py"]
    LP --> C["مجلس الميزانية 3 سيناريوهات"]
    C --> G{"بوابة موافقة المستخدم"}
    G -->|"اعتماد"| E["مسودة PAUSED أو ملف Editor CSV"]
```

- **ضوابط الأمان:** آلية `validate_only=True -> Checksum -> Confirm` في `google-ads-mcp`، وإنشاء الحملات بوضع `PAUSED` افتراضياً في `Pipeboard` و`Google Ads Editor v2.14.2` مع استهداف `Presence`.
- **المسار البديل:** في حال تقييد `google-ads-mcp` بحسابات الاختبار، يُستخدم `pipeboard-ads` أو التصدير اليدوي لملفات `Google Ads Editor CSV`.
