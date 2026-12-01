# مسار التعلم المقترح

<span class="status-badge status-implemented">IMPLEMENTED</span>

لمنهج متكامل جاهز للمدرب، راجع [منهج مختبر التسويق الرقمي بالوكلاء](digital-marketing-agent-lab.ar.md) و[كراسة المتدرب](learner-workbook.ar.md). المسار أدناه طريق مختصر لبعض قدرات المشروع وليس مؤهلاً كاملاً في التسويق الرقمي.

1. **التهيئة والبيانات الاصطناعية:** شغّل `agent-marketer doctor` واستكشف `data/examples/` و`web/app.py` عند الحاجة.
2. **فحص SEO وصفحة الهبوط:** افحص صفحة عامة أو عينة عبر `tools/seo_landing_audit.py` و`tidyfactor-seo`؛ يقترح المتدرب الإصلاحات دون تعديل موقع حي.
3. **تشخيص الإعلانات:** تدرب على قوالب GAQL أو ملفات التصدير ومجلس ميزانية من ثلاثة سيناريوهات؛ أبقِ الحملات المقترحة `PAUSED`.
4. **التنقيب وCRM:** درّب `discover_prospects.py` ← `prospect_pipeline.py` ← `export_crm.py` ببيانات شركات عامة وصادرات تخضع للمراجعة.
5. **Runtime الوكيل وMCP:** استكشف `MarketingRuntime` واكتشاف المهارات و`tools/safety_gate.py` والمحولات المعدة. لا تفترض أن أدوار `.agents/plugins/marketer/` القديمة تمثل سلوك Runtime الحالي.
