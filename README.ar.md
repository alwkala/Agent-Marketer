<div align="center" dir="rtl">

<img src="docs/assets/agent-marketer-hero.jpg" alt="Agent-Marketer — منصة استخبارات التسويق وعمليات النمو" width="100%"/>

# وكيل التسويق الذكي — `Agent-Marketer v0.16.0`
### منظومة استخبارات التسويق، وهندسة الحملات الإعلانية المدفوعة، وأتمتة الاستحواذ التجاري (B2B)

**من تطوير شركة الوكالة للحلول الرقمية (`Alwkala Digital Agency`) — مصمّم لتعظيم العائد الإعلاني، وخفض تكلفة الاستحواذ، وإصدار التقارير التنفيذية الجاهزة للطباعة.**

[![Version](https://img.shields.io/badge/Version-v0.16.0-6D28D9?style=for-the-badge)](VERSION)
[![License](https://img.shields.io/badge/License-AGPL--3.0%20%7C%20Commercial-DC2626?style=for-the-badge)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![MCP Ready](https://img.shields.io/badge/MCP-Google%20Ads%20%7C%20Pipeboard%20%7C%20Adspirer-0284C7?style=for-the-badge)](tools/google_ads/tools_config.yaml)
[![RTL Ready](https://img.shields.io/badge/RTL-العربية%20%26%20English-4F46E5?style=for-the-badge)](README.md)

[ English ](README.md) • [ العربية ](README.ar.md) • [ بوابة التوثيق الكاملة ](https://alwkala.github.io/Agent-Marketer/ar/) • [ مجتمع النقاشات ](https://github.com/alwkala/Agent-Marketer/discussions) • [ الدعم ](SUPPORT.md)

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
| **إخراج تنفيذي بمعيار `QAHERA-PRINT-001` وفحص SEO المسبق**: تقارير `HTML A4` مع فحص آلي لجاهزية صفحة الهبوط (`tools/seo_landing_audit.py`) للوسوم والـ `JSON-LD` و`hreflang` و`TTFB` قبل إطلاق الإعلانات. | **مجلس توزيع الميزانيات (`3` سيناريوهات واختبار `±20%`)**: يقارن سيناريوهات الميزانية، ويفصل الإصلاحات التقنية الفورية عن مسار تشغيل المبيعات وتعديلات المتجر. | **بنية إضافة محصّنة (`plugins/marketer`)**: وكلاء فرعيون بالأدوار (`auditor` و`guardian` و`operator`)، وبوابة أوامر `safety_gate.py`، والتحقق الإلزامي (`DoD`). |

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
- **الزحف والاستخراج الذكي (`crawl4ai` و`scrapegraphai` عبر `requirements.txt`)**: تحويل صفحات الويب إلى Markdown نظيف واستخراج الأسعار والكيانات محلياً عبر `llama-cpp`.

### 3. لوحة التحكم المحلية والتكامل مع الـ CRM
- **لوحة التنقيب المحلية (`web/app.py`)**: واجهة FastAPI عربية RTL (`http://127.0.0.1:8000`) لتصفية النتائج حسب الدولة والفئة والحالة وتصدير CSV.
- **حزم التكامل مع أنظمة CRM (`tools/export_crm.py`)**: تصدير مباشر لـ **HubSpot** و**Zoho** و**Salesforce** و**Google Contacts** (تظل مخرجات `data/` الفعلية متجاهَلة تماماً في Git).

### 4. هندسة التقارير والمستندات التنفيذية (`QAHERA-PRINT-001` و`doc-craft`)
- **قالب التقارير التنفيذية [`tools/google_ads/qahera_report_template.html`](tools/google_ads/qahera_report_template.html)**: صفحات `A4` قياسية (`210mm × 297mm`)، غلاف داكن بفهرس `2×2`، خطوط `Alexandria / Cairo / Inter`، عزل ثنائي الاتجاه بـ `<bdi>`، أيقونات `SVG` خالية من الإيموجي، وشريط طباعة عائم.
- **محرك المستندات المتعدد (`tools/doc-craft/`)**: توليد متزامن لتقارير `PDF` و`HTML` و`DOCX` وعروض `PPTX` (16:9).

### 5. مكتبة وقت التشغيل القابلة للتضمين وخدمة `Sidecar` وخادم `MCP` (`v0.16.0`)
- **حزمة Python SDK وأمر `agent-marketer` ([`pyproject.toml`](pyproject.toml))**: تثبيت معياري بتبعيات اختيارية (`[web]`، `[crawl]`، `[browser]`، `[reports]`، `[mcp]`) وتضمين `MarketingRuntime` مع عزل `WorkspaceContext` و`SQLite WAL`.
- **جسر المهارات والتكامل العام ([`docs/architecture/runtime-sdk.ar.md`](docs/architecture/runtime-sdk.ar.md))**: تشغيل `agent-marketer serve --mode http` (مخطط `OpenAPI` وطابور `/v1/jobs`) أو `agent-marketer serve --mode mcp` مع استكشاف مهارات `.agents/skills/` عبر `SkillsRegistry`.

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

    SKILLS --> INTEL["طبقة استخبارات B2B وخطوط الأنابيب"]
    INTEL --> DISC["discover_prospects.py (Camoufox / Playwright / DDG)"]
    INTEL --> SCOUT["tools/scout + crawl4ai + scrapegraphai"]
    INTEL --> CRM["tools/export_crm.py (HubSpot / Zoho / Salesforce)"]
    INTEL --> SQLITE[("data/prospects/prospect_pipeline.sqlite3 (متجاهَل في Git)")]

    AG --> OUT["المخرجات التنفيذية"]
    OUT --> QAHERA["data/reports/**/*.html (معيار QAHERA-PRINT-001 A4)"]
    OUT --> DOCCRAFT["tools/doc-craft (.pdf, .docx, .pptx)"]
    OUT --> WEB["web/app.py (لوحة FastAPI محلية)"]
```

---

## هيكلية المستودع

```text
Agent-Marketer/
├── LICENSE                            # ترخيص المصادر المفتوحة AGPL-3.0
├── COMMERCIAL_LICENSE.md              # شروط الترخيص التجاري المزدوج للشركات
├── SECURITY.md                        # سياسة الإبلاغ الأمني وأمان المفاتيح
├── CONTRIBUTING.md                    # دليل المساهمة ومعايير الكود
├── GEMINI.md                          # قواعد مساحة العمل: معيار QAHERA-PRINT-001 وأمان المفاتيح
├── agent.md                           # الموجه المركزي ومصفوفة التوجيه والحوكمة
├── VERSION                            # رقم الإصدار المعتمد (0.15.0)
├── CHANGELOG.md                       # سجل التغييرات الدلالي (SemVer)
├── ROADMAP.md                         # خارطة الطريق والإصدارات
├── status.md                          # تقرير الحالة التشغيلية الحالية
├── requirements.txt                   # تبعيات بايثون الجذرية (WebUI, crawl4ai, doc-craft, scout)
├── .env.example                       # نموذج متغيرات البيئة (بدون بيانات سرية)
├── config/
│   └── vertical_preset.yaml           # إعدادات القطاعات والأسواق القابلة للتخصيص
├── .github/                           # فحص الأسرار والروابط CI، Dependabot، CODEOWNERS والقوالب
├── .agents/
│   ├── plugins/marketer/              # محول الإضافة، خطاف الأمان ووكلاء auditor/guardian/operator
│   └── skills/                        # مهارات المجال (جوجل، ميتا، tidyfactor-seo، tidyfactor-marketing)
├── tests/
│   └── test_core.py                   # حزمة اختبارات pytest الآلية
├── tools/
│   ├── google_ads/                    # tools_config.yaml وgaql_library.yaml وقالب A4 HTML
│   ├── doc-craft/                     # محرك المستندات المتعدد (PDF, HTML, DOCX, PPTX)
│   ├── scout/                         # اكتشاف القنوات وفحص البريد عبر SMTP
│   ├── seo_landing_audit.py           # فحص حتمي لـ SEO وJSON-LD وOpenGraph وTTFB
│   ├── safety_gate.py                 # بوابة حماية ما قبل تنفيذ الأوامر والأسرار
│   ├── discover_prospects.py          # محرك الاكتشاف الموحد بلغة بايثون
│   ├── prospect_pipeline.py           # إدارة حالة ومنع تكرار العملاء
│   ├── merge_prospects_master.py      # دمج وإزالة تكرار ملفات العملاء بشكل عام
│   └── export_crm.py                  # تصدير متزامن لأنظمة CRM
├── web/
│   └── app.py                         # لوحة التحكم المحلية (FastAPI + Uvicorn)
└── data/
    └── examples/                      # أمثلة هيكلية وهمية (بيانات العملاء متجاهَلة في Git)
```

---

## التشغيل السريع والإعداد التقني

### 1. تجهيز البيئة
```powershell
git clone https://github.com/alwkala/Agent-Marketer.git
cd Agent-Marketer
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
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
| **أبحاث السوق** | [market-research](.agents/skills/market-research/SKILL.md) | `crawl4ai` + `scrapegraphai` (`requirements.txt`) | `data/crawls/*.json`, `data/insights/*.json` |
| **تنقيب B2B** | [prospect-pipeline](.agents/skills/prospect-pipeline/SKILL.md) | `tools/prospect_pipeline.py` + `tools/scout/` | `data/prospects/*.xlsx, *.sqlite3` |
| **SEO التقني وصفحات الهبوط** | [tidyfactor-seo](.agents/skills/tidyfactor-seo/SKILL.md) | `tools/seo_landing_audit.py` + Search Console MCP | تقارير الجاهزية، `JSON-LD`، خرائط `Sitemap XML` |
| **بنية الإضافة والأمان** | [`plugins/marketer`](.agents/plugins/marketer/plugin.json) | `auditor` · `guardian` · `operator` + `safety_gate.py` | فحوصات DoD الإلزامية ومنع أوامر الخطر |
| **التقارير التنفيذية** | [GEMINI.md](GEMINI.md) | `tools/google_ads/qahera_report_template.html` + `tools/doc-craft/` | `A4 HTML`, `PDF`, `DOCX`, `PPTX` |

---

## الحوكمة ومعايير الجودة

- **انضباط المسارات النسبية**: تعتمد كافة ملفات التوثيق والمهارات والتقارير على المسارات النسبية للمشروع فقط (يُحظر استخدام روابط `file:///` داخل المستودع).
- **سلامة وشفافية البيانات**: يُذكر في كل تقرير العملة والنطاق الزمني الدقيق ونافذة الإسناد، مع فصل صريح بين القراءة فقط (`Read-Only`) والتعديلات الفعلية.
- **تزامن الإصدارات**: كل تحديث وظيفي أو توثيقي يعكس نفسه مباشرة عبر `VERSION` و`CHANGELOG.md` و`ROADMAP.md` و`status.md` وفق معايير `SemVer`.

---

## المشاريع والمصادر المعتمدة

يعتمد مشروع `Agent-Marketer` ويبني فوق المشروعات والأطر مفتوحة المصدر وموصلات MCP التالية:

| المشروع / المنظومة | الرابط | الدور داخل `Agent-Marketer` |
|---|---|---|
| **مكتبة تصميم قاهرة (`Qahera UI Kit`)** | [alwkala/Qahera-UI-Kit](https://github.com/alwkala/Qahera-UI-Kit) | الأساس التصميمي وهوية طباعة `A4` ثنائية الاتجاه لمعيار `QAHERA-PRINT-001` في [`qahera_report_template.html`](tools/google_ads/qahera_report_template.html). |
| **مشروع ومهارات `TidyFactor`** | [TidyFactor](https://github.com/TidyFactor) · [TidyFactor/Marketing](https://github.com/TidyFactor/Marketing) | طبقة القرارات (`CDL`) وفحص الجودة `7-Axis` ومهارات الاستجابة المباشرة بالأسواق العربية في [`.agents/skills/tidyfactor-marketing/`](.agents/skills/tidyfactor-marketing/SKILL.md) وحوكمة GitHub وCI. |
| **خادم Google Ads MCP الرسمي** | [googleads/google-ads-mcp](https://github.com/googleads/google-ads-mcp) | موصل Google Ads API (`v0.0.6`) لاستعلامات `GAQL` وفحص الموارد والتعديلات المحمية. |
| **Pipeboard وAdspirer** | [Pipeboard](https://pipeboard.co/) · [Adspirer](https://www.adspirer.com/) | الموصل الموحد لإعلانات المنصات (`ads.mcp.pipeboard.co`) وطبقات التدقيق التحليلية القرائية. |
| **Scout وCrawl4AI وScrapeGraphAI** | [kiryano/Scout](https://github.com/kiryano/Scout) · [Crawl4AI](https://github.com/unclecode/crawl4ai) · [ScrapeGraphAI](https://github.com/ScrapeGraphAI/Scrapegraph-ai) | استكشاف القنوات الرسمية والتحقق عبر `DNS / SMTP` والزحف والاستخراج الذكي محلياً. |
| **محرك `doc-craft`** | [`tools/doc-craft/`](tools/doc-craft/pyproject.toml) | محرك توليد مستندات `PDF` و`HTML` و`DOCX` و`PPTX` (مرخص بـ MIT). |

</div>

---

## الترخيص (`Open-Core Dual License`)

يُطرح مشروع `Agent-Marketer` بنموذج **الترخيص المزدوج**:
- **الترخيص المفتوح (`AGPL-3.0`):** متاح بموجب [`LICENSE`](LICENSE) للاستخدام البحثي والتطويري والمشاريع الملتزمة بشروط `AGPL-3.0`.
- **الترخيص التجاري (`Commercial License`):** مخصص للشركات والوكالات الراغبة في التضمين التجاري المغلق أو إعادة البيع كخدمة SaaS أو White-Label (انظر [`COMMERCIAL_LICENSE.md`](COMMERCIAL_LICENSE.md)).

---

<div align="center" dir="rtl">

**تطوير وإدارة [شركة الوكالة للحلول الرقمية — Alwkala Digital Agency](https://alwkala.com)**
<br/>
<sub>Agent-Marketer `v0.15.0` • استخبارات التسويق، تسويق الأداء، والتقارير التنفيذية</sub>

</div>
