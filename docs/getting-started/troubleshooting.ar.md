# استكشاف الأخطاء وإصلاحها

<span class="status-badge status-implemented">IMPLEMENTED</span>

| المشكلة | السبب | الحل |
| :--- | :--- | :--- |
| خطأ `403: access_denied` في Google OAuth | تطبيق GCP في وضع *Testing* دون إضافة بريدك | أضف بريد حساب Google Ads ضمن **Test users** في Google Cloud Console. |
| تقييد `google-ads-mcp` بحسابات الاختبار فقط | غياب ملف فواتير مفعل لـ Explorer Access | استخدم `pipeboard-ads` أو `adspirer-analytics` للوصول إلى الحسابات الحية. |
| تعارض المنفذ `8080` | محجوز لـ `llama-cpp` في `.env.example` | استخدم `PORT=8090` لوضع HTTP Proxy الخاص بـ `google-ads-mcp`. |
| نفاد حصة Adspirer (`15/15` شهرياً) | استهلاك الحد الشهري المجاني | وجّه الاستعلامات إلى `pipeboard-ads` (`30` استدعاءً أسبوعياً مجاناً). |
