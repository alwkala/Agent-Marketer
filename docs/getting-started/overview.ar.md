# نظرة عامة على المنصة

<span class="status-badge status-implemented">IMPLEMENTED</span>

تجمع منصة **Agent-Marketer** بين بيئة وكيل ذكاء اصطناعي منظمة وأدوات بايثون وموصلات MCP لإدارة أبحاث السوق، وتدقيق الحملات الإعلانية، والتنقيب عن عملاء B2B، وفحص جاهزية صفحات الهبوط، وإنتاج التقارير التنفيذية.

## المكونات الرئيسية

| الطبقة | الدور | الملفات الأساسية | الحالة |
| :--- | :--- | :--- | :--- |
| **توجيه الوكيل والحوكمة** | توجيه المهارات، قواعد الأمان، خطافات التحقق | `agent.md`، `.agents/plugins/marketer/` | `IMPLEMENTED` |
| **مهارات الإعلانات المدفوعة** | تدقيق وتخطيط جوجل وميتا وملفات CSV | `google-ads-performance`، `meta-ads-performance` | `IMPLEMENTED` + `EXTERNAL INTEGRATION` |
| **الـ SEO والنصوص التحويلية** | فحص صفحات الهبوط، JSON-LD، ونصوص 7-Axis | `tidyfactor-seo`، `tidyfactor-marketing` | `IMPLEMENTED` |
| **خط تنقيب B2B** | الاكتشاف، قاعدة SQLite، التحقق، وتصدير CRM | `prospect_pipeline.py`، `discover_prospects.py`، `tools/scout/` | `IMPLEMENTED` |
| **التقارير التنفيذية** | تقارير `QAHERA-PRINT-001` A4 وPDF وDOCX وPPTX | `qahera_report_template.html`، `tools/doc-craft/` | `IMPLEMENTED` |
| **لوحة التحكم المحلية** | واجهة FastAPI عربية لتشغيل الدفعات والتصفية | `web/app.py` | `IMPLEMENTED` |
