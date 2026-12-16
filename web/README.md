# لوحة التحكم والتنقيب المحلية (`FastAPI + HTMX`)

## التشغيل

من جذر المشروع (بعد تثبيت `pip install -e ".[web]"`):

```powershell
uvicorn web.app:app --host 127.0.0.1 --port 8000 --reload
```

- **الواجهة الموحّدة (`FastAPI + HTMX` RTL + Dark Mode + AR/EN):** `http://127.0.0.1:8000/` (و`/ui`)
  - لوحة التحكم — `TokenVault` (حسابات Meta وGoogle بشارات المنصة) + رسم بياني SVG + أحدث النشاطات
  - **Meta Ads ▾:**
    - الحسابات (`/ui/partials/vault`) — فحص حيّ، مزامنة محفظة الأعمال، وتصدير CSV
    - الحملات (`/ui/partials/campaigns`) — عنوان + 4 كروت KPI + جلب عند التشغيل فقط (`run=1`) + جدول إعلانات متداخل
  - **Google Ads ▾:**
    - الحسابات (`/ui/partials/google/accounts`) — ربط Customer IDs، فحص `GAQL` حيّ، وحالة الكاش
    - الحملات (`/ui/partials/google/campaigns`) — جلب عند التشغيل فقط (`run=1`) + مجموعات إعلانية متداخلة + تقرير `QAHERA` + تصدير `Paused` CSV
    - كلمات البحث (`/ui/partials/google/keywords`) — رصد عبارات الهدر (`search_term_waste`) وتصدير كلمات سلبية (`Negative Exact`)
    - أدوات CSV (`/ui/partials/google/csv`) — استوديو بناء حملات Google Ads ثنائي النمط (`Easy Mode` بالـ AI Engine + `Advanced Mode` لتحرير الحملات والـ RSA والكلمات والإضافات وتصدير `Editor CSV` بحالة `Paused`)
  - **مشترك ▾:**
    - التقارير — معرض تقارير `QAHERA` مع المعاينة والتحميل والتوليد
    - العملاء — بحث واكتشاف مرن لجميع نماذج الأعمال (`custom_query` / `custom_country`) + سجل التشغيلات + تصدير CSV
    - السيو — بطاقة فحص تقني بصرية (`TTFB`, `OpenGraph`, `Schema.org`)
    - النظام (`/ui/partials/system`) — مركز إعدادات القنوات والمفاتيح المشفّرة (`Google Ads` + `Meta Ads` + `Runtime`) مع اختبار اتصال Google وتجديد OAuth تلقائياً وتشخيص `doctor`
- **مسارات OAuth الموحّدة وجسر الوكالات:**
  - Meta OAuth: `/auth/meta/login`، `/auth/meta/callback`، `/auth/meta/status`
  - Google Ads OAuth: `/auth/google/login`، `/auth/google/callback`، `/auth/google/status`
  - جسر النطاق المستقل لأي وكالة: [tools/oauth_bridge/callback.php](../tools/oauth_bridge/callback.php) (عبر `OAUTH_BRIDGE_BASE_URL` و`AGENCY_NAME`)

> **الأمان:** عند ضبط `AGENT_MARKETER_UI_TOKEN` في `.env`، تُحمى جميع مسارات `/ui*` برمز Bearer (`Authorization: Bearer <token>` أو `?token=<token>`).

## ما تم تنفيذه

- لوحة عربية RTL.
- اختيار الدول السبع: السعودية، الإمارات، الكويت، عُمان، ليبيا، قطر، مصر.
- اختيار فئات متعددة.
- بحث وتصفية المرشحين حسب الاسم والموقع والحالة.
- ملخص إحصائي وسجل آخر التشغيلات.
- تصدير CSV.
- تشغيل غير متزامن مع `job_id` وحالة تقدم.
- قراءة قاعدة `data/prospects/prospect_pipeline.sqlite3` دون تعديل ملفات وكيل الجمع.

## الحالة الحالية

قوائم الدول والفئات والواجهة عامة، لكن موصل الاكتشاف الحالي في `tools/` ما زال
محدودًا بعُمان وليبيا. يجب توسيع موصل Playwright وطبقة الإدخال إلى الدول الأخرى
قبل اعتبار تشغيلها مكتملًا. الواجهة تعرض فشل الموصل بوضوح بدل تسجيل بيانات غير مؤكدة.
