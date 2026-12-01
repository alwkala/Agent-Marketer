<div align="center" dir="rtl">

# وكيل التسويق الذكي — `Agent-Marketer v0.12.0`
### منظومة استخبارات التسويق، وهندسة الحملات الإعلانية المدفوعة، وأتمتة الاستحواذ التجاري (B2B)

**من تطوير شركة الوكالة للحلول الرقمية (`Alwkala Digital Agency`) — مصمّم لتعظيم العائد الإعلاني، وخفض تكلفة الاستحواذ، وإصدار التقارير التنفيذية الجاهزة للطباعة.**

[![Version](https://img.shields.io/badge/Version-v0.12.0-6D28D9?style=for-the-badge)](VERSION)
[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](.env.example)
[![MCP Ready](https://img.shields.io/badge/MCP-Google%20Ads%20%7C%20Pipeboard%20%7C%20Adspirer-0284C7?style=for-the-badge)](tools/google_ads/tools_config.yaml)
[![Reports](https://img.shields.io/badge/Reports-QAHERA--PRINT--001%20A4-059669?style=for-the-badge)](tools/google_ads/qahera_report_template.html)
[![RTL Ready](https://img.shields.io/badge/RTL-العربية%20%26%20English-4F46E5?style=for-the-badge)](README.md)

[ English ](README.md) • [ العربية ](README.ar.md)

</div>

---

> [!NOTE]
> **ودّع الجداول المبعثرة، وهدر الميزانيات الإعلانية، ومحتوى الذكاء الاصطناعي الإنشائي.**
> يحوّل **Agent-Marketer** وكلاء الذكاء الاصطناعي إلى فريق نمو وتسويق رقمي متكامل؛ يجمع بين **هندسة حملات Google Ads وMeta Ads**، و**استكشاف والتحقق من عملاء B2B**، و**زحف واستخراج بيانات المنافسين محلياً**، و**أتمتة بوابات الموردين**، وإنتاج **دوسيهات A4 التنفيذية** في بيئة عمل موحدة وقابلة للتدقيق.

---

<div dir="rtl">

## لماذا Agent-Marketer؟

| لمؤسسي الشركات ومديري النمو | لمديري الإعلانات وتسويق الأداء | لوكلاء الذكاء الاصطناعي والمهندسين |
|---|---|---|
| **مرن لأي نموذج أعمال**: يتكيف تلقائياً مع **التجارة الإلكترونية (`ROAS / AOV`)**، **الخدمات وB2B (`CPL / SQL`)**، **البرمجيات (`SaaS CAC`)**، و**التطبيقات (`CPI`)** دون قوالب جامدة. | **إعلانات مدفوعة بأقل هدر**: يفصل الأسواق مرتفعة النقرة عن منخفضة التكلفة، يبني قوائم كلمات سلبية استباقية، ويفكك أحداث القمع دون تكرار العدّ. | **توجيه معياري بالمهارات**: تحميل انتقائي للمهارات (`google-ads-performance`، `meta-ads-performance`، `tidyfactor-marketing`، `market-research`، `prospect-pipeline`). |
| **قوائم عملاء موثقة بالأدلة**: كل كيان يخضع لفحص HTTP حي، إزالة التكرار في قاعدة `SQLite`، وإثراء القنوات الرسمية مع تصدير جاهز لأنظمة HubSpot وZoho وSalesforce. | **أمان تشغيلي صارم**: بوابة تأكيد ثنائية الخطوات (`Propose & Confirm`) لتعديلات `google-ads-mcp`، وتصدير حملات `Google Ads Editor` في وضع `Paused` افتراضياً. | **معالجة محلية أولاً**: تشغيل الزحف واستخراج الكيانات عبر `llama-cpp` المحلي (منفذ `8080`) لحماية سرية بيانات العملاء وتقليل تكلفة التوكنز. |
| **إخراج تنفيذي بمعيار `QAHERA-PRINT-001`**: تقارير `HTML A4` (`210mm × 297mm`) جاهزة للطباعة والتصدير إلى `PDF` مع عزل `<bdi>` وأيقونات `SVG` خالية من الإيموجي. | **تدقيق التتبع قبل الصرف**: يكشف أخطاء التحويلات (مثل الاعتماد على `PAGE_VIEW`)، غياب `Enhanced Conversions / CAPI`، وسقوط الاحتفاظ بالفيديو قبل زيادة الميزانية. | **حوكمة إصدارات متزامنة**: ربط إلزامي بين الكود وملفات `VERSION` و`CHANGELOG.md` و`ROADMAP.md` و`status.md` بالمسارات النسبية فقط. |

---

## المميزات والقدرات الرئيسية للوكيل

### 1. تسويق الأداء وإدارة الحملات (`Google Ads` و`Meta Ads`)
- **التكامل الرسمي مع Google Ads MCP (`googleads/google-ads-mcp` `v0.0.6`)**: استعلامات GAQL مهيكلة عبر [`tools/google_ads/gaql_library.yaml`](tools/google_ads/gaql_library.yaml)، فحص حقول الموارد (`metadata_get_resource_metadata`)، اكتشاف الحسابات والـ MCC، وإدارة الأصول والتصنيفات عبر آلية **Propose & Confirm** المحكومة بملف [`tools/google_ads/tools_config.yaml`](tools/google_ads/tools_config.yaml).
- **الرابط الموحد Pipeboard All Ads MCP (`https://ads.mcp.pipeboard.co/`)**: اتصال واحد عبر `OAuth 2.0` يوفر قراءة وكتابة كاملة عبر Google Ads (`google_ads_*`) وMeta Ads (`meta_ads_*`) وGA4 وSearch Console (تُنشأ الحملات بوضع `PAUSED` افتراضياً مع بوابة موافقة مسبقة و`30` استدعاءً أسبوعياً على الباقة المجانية).
- **طبقة التحليل القرائي (`Adspirer`)**: فحص أسعار النقرات وحجم البحث من `Keyword Planner`، ترجمة المعرفات الجغرافية (`geoTargetConstants`)، تقييم صحة تتبع التحويلات (`A–F`)، كشف الهدر الإعلاني، وتحليل حملات وإعلانات ومواضع ميتا مع الحفاظ على حصة الاستدعاءات.
- **جسر `Google Ads Editor v2.14.2`**: توليد ملفات CSV متكاملة ومحققة الأحرف برمجياً (15 عنوان RSA، 4 أوصاف، روابط أقسام، مزايا، كلمات `Exact/Phrase`، وقوائم سلبية) مع إغلاق `AI Max` وتأكيد `EU political ads = No` ووضع الجمهور `Observation`.
- **تحسين قائم على البيانات الفعلية**: تفكيك تكلفة بدء المحادثة والرد والعميل المؤهل في ميتا دون جمع الأحداث المتداخلة، قياس قمع الفيديو (`25% -> 50% -> 75% -> 100%`)، كشف الإجهاد الإعلاني، وقواعد الإيقاف والتوسيع (`+20% / 48h`).

### 2. التنقيب عن العملاء واستخبارات الأسواق (`B2B Intelligence`)
- **خط التنقيب المتكرر (`tools/prospect_pipeline.py`)**: دورة حياة موثقة في قاعدة `SQLite` (`اكتشاف ← حفظ الأدلة ← توحيد ← منع التكرار ← تحقق ← إثراء ← تقييم ← تصدير`) وفق [`tools/PROSPECT_PIPELINE.md`](tools/PROSPECT_PIPELINE.md).
- **محرك استكشاف ثلاثي الطبقات (`tools/discover_prospects.py`)**: يدعم متصفح التخفي **Camoufox**، و**Playwright Python**، وبديل الاسترداد المرن عبر **DuckDuckGo**.
- **التحقق من القنوات والبريد (`tools/scout/`)**: استخراج الحسابات الرسمية للشركات عبر المنصات الاجتماعية وفحص صلاحية البريد الإلكتروني عبر `DNS / SMTP`.
- **الزحف والاستخراج الذكي (`tools/crawl4ai/` و`tools/scrapegraphai/`)**: تحويل صفحات الويب إلى Markdown نظيف واستخراج الأسعار والكيانات محلياً عبر `llama-cpp`.

### 3. أتمتة بوابات الموردين ولوحة التحكم المحلية
- **محرك تأهيل الموردين وتعبئة النماذج (`tools/vendor_portal_automator.py` و`tools/portal_form_filler.py`)**: مطابقة استمارات الموردين باللغتين العربية والإنجليزية عبر تطابق الرموز (`Token-based Matching`)، فحص إطارات `iframes`، التمييز البصري للحقول، ووضع المساعد الآمن قبل الإرسال.
- **لوحة التنقيب المحلية (`web/app.py`)**: واجهة FastAPI عربية RTL (`http://127.0.0.1:8000`) لتصفية النتائج حسب الدولة والفئة والحالة وتصدير CSV.
- **حزم التكامل مع أنظمة CRM (`tools/export_crm.py`)**: تصدير مباشر لـ **HubSpot** و**Zoho** و**Salesforce** و**Google Contacts**.

### 4. هندسة التقارير والمستندات التنفيذية (`QAHERA-PRINT-001` و`doc-craft`)
- **قالب التقارير التنفيذية [`tools/google_ads/qahera_report_template.html`](tools/google_ads/qahera_report_template.html)**: صفحات `A4` قياسية (`210mm × 297mm`)، غلاف داكن بفهرس `2×2`، خطوط `Alexandria / Cairo / Inter`، عزل ثنائي الاتجاه بـ `<bdi>`، أيقونات `SVG` خالية من الإيموجي، وشريط طباعة عائم.
- **محرك المستندات المتعدد (`tools/doc-craft/`)**: توليد متزامن لتقارير `PDF` و`HTML` و`DOCX` وعروض `PPTX` (16:9).

---

## المعمارية العامة للمنظومة

```mermaid
flowchart TB
    U["المستخدم / مدير النمو"] --> AG["وكيل Antigravity + Agent-Marketer"]
    AG --> RULES["القواعد: GEMINI.md + agent.md"]
    AG --> SKILLS["المهارات: google-ads-performance · meta-ads-performance · tidyfactor-marketing · market-research · prospect-pipeline"]

    SKILLS --> ADS["طبقة الإعلانات المدفوعة"]
    ADS --> GMCP["google-ads-mcp v0.0.6 (استعلام GAQL، أصول، تصنيفات)"]
    ADS --> PB["Pipeboard All Ads (ads.mcp.pipeboard.co)"]
    ADS --> ADSP["Adspirer Analytics (قراءة جوجل وميتا)"]
    ADS --> GEDIT["ملفات Google Ads Editor CSV ومخططات ميتا"]

    SKILLS --> INTEL["طبقة استخبارات B2B والأتمتة"]
    INTEL --> DISC["discover_prospects.py (Camoufox / Playwright / DDG)"]
    INTEL --> SCOUT["tools/scout + crawl4ai + scrapegraphai"]
    INTEL --> PORTAL["vendor_portal_automator.py + portal_form_filler.py"]
    INTEL --> SQLITE[("data/prospects/prospect_pipeline.sqlite3")]

    AG --> OUT["المخرجات التنفيذية"]
    OUT --> QAHERA["data/reports/**/*.html (معيار QAHERA-PRINT-001 A4)"]
    OUT --> DOCCRAFT["tools/doc-craft (.pdf, .docx, .pptx)"]
    OUT --> WEB["web/app.py (لوحة FastAPI محلية)"]
```

---

## هيكلية المستودع

```text
Agent-Marketer/
├── GEMINI.md                          # قواعد مساحة العمل: معيار QAHERA-PRINT-001 وسلامة البيانات
├── agent.md                           # الموجه المركزي ومصفوفة التوجيه والحوكمة
├── VERSION                            # رقم الإصدار المعتمد (0.11.1)
├── CHANGELOG.md                       # سجل التغييرات الدلالي (SemVer)
├── ROADMAP.md                         # خارطة الطريق والإصدارات
├── status.md                          # تقرير الحالة التشغيلية الحالية
├── .env.example                       # نموذج متغيرات البيئة (بدون بيانات سرية)
├── .agents/
│   └── skills/
│       ├── google-ads-performance/    # مهارة Google Ads MCP وGAQL وEditor CSV
│       ├── meta-ads-performance/      # مهارة تدقيق وتخطيط إعلانات Meta
│       ├── tidyfactor-marketing/      # نصوص الاستجابة المباشرة ونقد 7-Axis CRO
│       ├── market-research/           # تحليل المنافسين واستخبارات الأسعار
│       ├── prospect-list-builder/     # بناء وتأهيل قوائم العملاء
│       ├── prospect-pipeline/         # خط التنقيب المتكرر بقاعدة SQLite
│       └── agency-ops/                # إجراءات تشغيل الوكالة والتدقيق الأسبوعي
├── tools/
│   ├── google_ads/
│   │   ├── tools_config.yaml          # ضبط صلاحيات ونطاقات google-ads-mcp
│   │   ├── gaql_library.yaml          # 8 قوالب GAQL مهيكلة لأداة search_search
│   │   └── qahera_report_template.html# القالب الأساسي لتقارير QAHERA-PRINT-001 A4
│   ├── doc-craft/                     # محرك المستندات المتعدد (PDF, HTML, DOCX, PPTX)
│   ├── crawl4ai/                      # محرك زحف صفحات الويب
│   ├── scrapegraphai/                 # استخراج البيانات المنظمة بالذكاء الاصطناعي
│   ├── scout/                         # اكتشاف القنوات وفحص البريد عبر SMTP
│   ├── discover_prospects.py          # محرك الاكتشاف الموحد بلغة بايثون
│   ├── prospect_pipeline.py           # إدارة حالة ومنع تكرار العملاء
│   ├── vendor_portal_automator.py     # أتمتة بوابات الموردين وحزم التعبئة
│   └── portal_form_filler.py          # تعبئة النماذج الذكية بالمتصفح
├── web/
│   └── app.py                         # لوحة التحكم المحلية (FastAPI + Uvicorn)
└── data/
    ├── prospects/                     # قواعد البيانات المعتمدة وبوابات التأهيل
    ├── vendor_profile/                # ملف التعريف التأهيلي للمنشأة
    └── reports/
        ├── google_ads/                # تقارير وتخطيط حملات Google Ads وملفات CSV
        └── meta_ads/                  # تقارير وتخطيط حملات Meta Ads
```

---

## التشغيل السريع والإعداد التقني

### 1. تجهيز البيئة
```powershell
cp .env.example .env
# أضف إعدادات llama-cpp المحلي (منفذ 8080) أو مفاتيح البحث الاختيارية داخل .env
```

### 2. تثبيت وتشغيل خادم Google Ads MCP (`v0.0.6`)
يتطلب **Python 3.11+** وأداة **`uv`**:

```powershell
# تثبيت الحزمة محلياً كأداة دائمة
uv tool install "google-ads-mcp==0.0.6"

# تسجيل دخول Application Default Credentials (ملف OAuth Desktop JSON — لا يتطلب فواتير GCP)
gcloud auth application-default login --scopes="https://www.googleapis.com/auth/adwords,https://www.googleapis.com/auth/cloud-platform" --client-id-file="PATH_TO_DESKTOP_CLIENT.json"
```

> [!TIP]
> **إرشادات صلاحيات Google Cloud والمنافذ:**
> - إنشاء `OAuth Desktop Client` في Google Cloud مجاني ولا يتطلب تفعيل `Free Trial` أو بطاقة فواتير؛ احرص على إضافة بريدك في قائمة **Test users** إذا كان التطبيق في وضع *Testing*.
> - ترقية المشروع إلى **Explorer Access** للوصول إلى حسابات الإنتاج تتطلب حساب فواتير مدفوعاً ونشطاً؛ وفي حال بقاء المشروع على **Test Access**، استخدم موصل **Adspirer Marketing Analytics** القرائي للتحليل الفوري لحسابات Google Ads وMeta Ads.
> - المنفذ `8080` مخصص لـ `llama-cpp` في `.env.example`؛ عند تشغيل وضع HTTP OAuth Proxy استخدم `PORT=8090` و`GOOGLE_ADS_MCP_BASE_URL=http://localhost:8090`.

### 3. تشغيل لوحة التنقيب المحلية
```powershell
uvicorn web.app:app --host 127.0.0.1 --port 8000 --reload
```
ثم افتح المتصفح على العنوان: `http://127.0.0.1:8000`.

---

## مصفوفة المهارات والتوجيه

| المجال | المهارة المرتبطة | طبقة التنفيذ | المخرجات |
|---|---|---|---|
| **إعلانات جوجل** | [google-ads-performance](.agents/skills/google-ads-performance/SKILL.md) | `google-ads-mcp` + `pipeboard-ads` + Editor CSV | `data/reports/google_ads/*.html, *.md, *.csv` |
| **إعلانات ميتا** | [meta-ads-performance](.agents/skills/meta-ads-performance/SKILL.md) | `pipeboard-ads` + `adspirer-analytics` + Meta Ads Manager | `data/reports/meta_ads/*.html, *.md` |
| **النصوص والـ CRO** | [tidyfactor-marketing](.agents/skills/tidyfactor-marketing/SKILL.md) | طبقة القرارات CDL + فحص `P/H/E/S/R/V/D` | إعلانات، صفحات هبوط، سلاسل بريد |
| **أبحاث السوق** | [market-research](.agents/skills/market-research/SKILL.md) | `tools/crawl4ai/` + `tools/scrapegraphai/` | `data/crawls/*.json`, `data/insights/*.json` |
| **تنقيب B2B** | [prospect-pipeline](.agents/skills/prospect-pipeline/SKILL.md) | `tools/prospect_pipeline.py` + `tools/scout/` | `data/prospects/*.xlsx, *.sqlite3` |
| **التقارير التنفيذية** | [GEMINI.md](GEMINI.md) | `tools/google_ads/qahera_report_template.html` + `tools/doc-craft/` | `A4 HTML`, `PDF`, `DOCX`, `PPTX` |

---

## الحوكمة ومعايير الجودة

- **انضباط المسارات النسبية**: تعتمد كافة ملفات التوثيق والمهارات والتقارير على المسارات النسبية للمشروع فقط (يُحظر استخدام روابط `file:///` داخل المستودع).
- **سلامة وشفافية البيانات**: يُذكر في كل تقرير العملة والنطاق الزمني الدقيق ونافذة الإسناد، مع فصل صريح بين القراءة فقط (`Read-Only`) والتعديلات الفعلية.
- **تزامن الإصدارات**: كل تحديث وظيفي أو توثيقي يعكس نفسه مباشرة عبر `VERSION` و`CHANGELOG.md` و`ROADMAP.md` و`status.md` وفق معايير `SemVer`.

</div>

---

<div align="center" dir="rtl">

**تطوير وإدارة [شركة الوكالة للحلول الرقمية — Alwkala Digital Agency](https://alwkala.com)**
<br/>
<sub>Agent-Marketer `v0.12.0` • استخبارات التسويق، تسويق الأداء، والتقارير التنفيذية</sub>

</div>
