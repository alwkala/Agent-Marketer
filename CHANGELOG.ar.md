# سجل التغييرات — Agent-Marketer

> **النسخة الإنجليزية الرسمية:** [CHANGELOG.md](CHANGELOG.md)

تُوثّق جميع التعديلات والإصدارات المعتمدة لمشروع **Agent-Marketer** وفقاً لمعايير الترقيم الدلالي (`SemVer`).

---

## [Unreleased]

---

## [0.17.0] - 2026-12-13

### إعادة هيكلة إعدادات النظام (`إعدادات عامة` · `النماذج والمزودون` · `التكاملات`)

- **فصل طبقة النطاق والمنطق عن التوجيه ([settings_registry.py](src/agent_marketer/core/settings_registry.py)، [settings_service.py](src/agent_marketer/core/settings_service.py)):**
  - فصل مواصفات الإعدادات (`SettingSpec`) والقوائم المسموحة وروابط الأدوات إلى طبقة النطاق (`settings_registry.py`)، وعزل الحفظ والتحقق وإبطال كاش OAuth وفحص جاهزية التكاملات داخل `SettingsService`.
- **6 تبويبات متخصصة وروابط مكملة ([web/htmx/settings.py](web/htmx/settings.py)، [web/htmx_routes.py](web/htmx_routes.py)، [dashboard.html](web/templates/dashboard.html)، [google_builder.py](web/htmx/google_builder.py)، [google_ads.py](web/htmx/google_ads.py)):**
  - تقسيم تبويب `Runtime` السابق إلى **إعدادات عامة** و**النماذج والمزودون** و**التكاملات** بجانب تبويبات `Google Ads` و`Meta Ads` و`تشخيص البيئة`.

### إثراء مؤشرات الأداء والفرز وتخصيص الأعمدة (`Meta Ads` و`Google Ads`)

- **إثراء مؤشرات الأداء ([meta_client.py](src/agent_marketer/integrations/meta_client.py)، [google_ads_client.py](src/agent_marketer/integrations/google_ads_client.py)):**
  - إضافة `PRIMARY_ACTION_TYPES` ودالة `_extract_metrics()` داخل `MetaGraphClient` لاستخراج `results` و`result_type` و`cost_per_result` و`cpc` و`cpm`، وإثراء `GoogleAdsClient.get_campaigns()` و`get_ad_groups()` بمؤشرات `cpm` و`results` و`cost_per_result`.
- **الفرز والبحث وتخصيص الأعمدة ([web/htmx/common.py](web/htmx/common.py)، [web/htmx/accounts.py](web/htmx/accounts.py)، [web/htmx/campaigns.py](web/htmx/campaigns.py)، [web/htmx/google_ads.py](web/htmx/google_ads.py)، [web/htmx/overview.py](web/htmx/overview.py)):**
  - إضافة `sort_rows()` و`col_preset_options()` (`all` | `perf` | `cost`) وتفعيل البحث `q` والفرز وتخصيص الأعمدة عبر شاشات Meta وGoogle ولوحة التحكم.

### محرك الذكاء الاصطناعي الموحّد (`src/agent_marketer/ai/`) واستوديو Google Ads CSV ثنائي النمط

- **محرك الذكاء الاصطناعي ([src/agent_marketer/ai/](src/agent_marketer/ai/__init__.py)، [runtime.py](src/agent_marketer/runtime.py)، [cli.py](src/agent_marketer/cli.py)):**
  - إضافة `AIEngine` على `MarketingRuntime.ai` مع محولات `GeminiProvider` و`OpenAIProvider` و`LlamaCppProvider`، وتوجيه `ProviderRouter` بالتبديل التلقائي، وسجل `ai_request_log`، وحلقة `AgentLoop`، وأمر `agent-marketer ai health`.
- **استوديو Google Ads Editor CSV ([google_ads_builder.py](src/agent_marketer/modules/google_ads_builder.py)، [web/htmx/google_builder.py](web/htmx/google_builder.py)):**
  - إضافة استوديو ثنائي النمط (`Easy Mode` و`Advanced Mode`) يدعم `Search` و`Performance Max` و`Display` و`Demand Gen` و`Shopping` و`Video` مع تصحيح السياسات وتصدير ملفات CSV بحالة `Paused` افتراضياً (`agent-marketer google build`).

### محفظة `TokenVault` المشفرة وعميل Google Ads وجسر OAuth ولوحة `FastAPI + HTMX`

- **محفظة `TokenVault` المشفرة ومسارات OAuth ([meta_token_vault.py](src/agent_marketer/integrations/meta_token_vault.py)، [meta_credentials.py](src/agent_marketer/integrations/meta_credentials.py)، [meta_oauth_routes.py](src/agent_marketer/integrations/meta_oauth_routes.py)، [google_oauth_routes.py](src/agent_marketer/integrations/google_oauth_routes.py)، [tools/oauth_bridge/callback.php](tools/oauth_bridge/callback.php)):**
  - إضافة محفظة SQLite مشفرة بـ Fernet تدعم `meta` و`google_ads`، ومسارات `/auth/{meta,google}/*`، وجسر PHP بدون تخزين، وأوامر `agent-marketer meta` و`agent-marketer google`.
- **لوحة التحكم الموحّدة `FastAPI + HTMX` ([web/app.py](web/app.py)، [web/htmx_routes.py](web/htmx_routes.py)، [web/templates/dashboard.html](web/templates/dashboard.html)):**
  - استبدال الواجهة القديمة بلوحة `FastAPI + HTMX` عربية/إنجليزية مع الوضع الداكن وحماية `AGENT_MARKETER_UI_TOKEN`.

---

## [0.16.1] - 2026-12-09

### مهارة النشر العضوي على ميتا وضوابط Meta Graph API الإنتاجية

- **مهارة النشر العضوي على ميتا ([.agents/skills/meta-organic-publishing/SKILL.md](.agents/skills/meta-organic-publishing/SKILL.md)، [AGENTS.md](AGENTS.md)):**
  - إضافة مهارة `meta-organic-publishing` لتغطية إنشاء وجدولة منشورات فيسبوك وإنستغرام، الكاروسيل متعدد الصور (`attached_media`)، الستوري (`photo_stories` / `video_stories`)، والريلز عبر Official Meta Graph API `v21.0` وعبر Meta Business Suite Planner في Chrome.
- **مسار Meta Graph API المباشر وضوابط التنفيذ ([.agents/skills/meta-ads-performance/SKILL.md](.agents/skills/meta-ads-performance/SKILL.md)):**
  - توثيق المسار المباشر لـ `graph.facebook.com/v21.0` عند استنفاد حصص مزودي MCP، فحص `spend_cap`، حلول أخطاء ميتا الموثقة (`1870189`، `1885183`، `2446493`، `pages_manage_posts`)، توحيد حملات الأسواق المحلية في `CBO` مع تقسيم الكاروسيل (`<= 10` كروت)، التحقق من تسلسل التفعيل، ومعايير التصميم بالذكاء الاصطناعي مع الشعار الرسمي وريندر `Pillow` العربي.

### توجيه خوادم Meta Ads و WhatsApp Business Tools MCP الرسمية

- **توجيه Meta Ads و WhatsApp MCP ([AGENTS.md](AGENTS.md)، [.agents/skills/meta-ads-performance/SKILL.md](.agents/skills/meta-ads-performance/SKILL.md)):**
  - إضافة خادم Meta Ads MCP الرسمي (`meta-ads` -> `https://mcp.facebook.com/ads`) وخادم WhatsApp Business Tools MCP (`whatsapp-business-tools` -> `https://mcp.facebook.com/whatsapp_business_tools`) إلى مصفوفة قدرات Meta Ads وترتيب أولوية المزودين بجانب `pipeboard-ads` و `adspirer-analytics`.
  - تعزيز كشف وحجب رموز Meta (`EAA...`) و`Bearer` في [ci-security.yml](.github/workflows/ci-security.yml) و [safety.py](src/agent_marketer/core/safety.py) و [audit.py](src/agent_marketer/core/audit.py)، وإضافة فحص آمن لأسماء خوادم MCP في `doctor` ([doctor.py](src/agent_marketer/core/doctor.py)).

### إطار عمل الوكيل التسويقي ومهارة OpenAI Ads والتحقق من MCP

- **مهارة OpenAI / ChatGPT Ads ([.agents/skills/openai-ads-performance/](.agents/skills/openai-ads-performance/)):**
  - إضافة مهارة `openai-ads-performance` لتدفقات Ads Manager والبيانات المصدّرة (بدون API/MCP عام موثق)، وتحديث [cli.py](src/agent_marketer/cli.py) و [tests/test_runtime.py](tests/test_runtime.py).
- **مهارة مهندس صفحات الهبوط ([.agents/skills/landing-page-architect/](.agents/skills/landing-page-architect/)):**
  - إضافة مهارة `landing-page-architect` المنسّقة لربط `market-research` ومهارات الإعلانات بمحركات التصميم (`qahera-ui`، `tidyfactor-design`، `tidyfactor-styler`، `tidyfactor-cinematic`) مع مرجع مستقل وبوابة فحص `tidyfactor-seo`.
- **التحقق من مدخلات MCP ([mcp_server.py](src/agent_marketer/adapters/mcp_server.py)):**
  - إضافة توثيق للأدوات والتحقق الصارم من المدخلات في `seo_audit_landing_page` و `prospects_query` و `reports_render_qahera`.
- **المزامنة الآمنة لمساحة العمل (`agent-marketer sync` — [sync.py](src/agent_marketer/core/sync.py)):**
  - إضافة أمر `agent-marketer sync` لدعم التحديث عبر روابط GitHub (`--branch`، `--dry-run`) أو المسارات المحلية مع حماية `data/` و`.env` و`*.sqlite3`.
- **المسار 1 — النواة وهندسة السياق والتدقيق المنقّح (`v0.16.x` — [audit.py](src/agent_marketer/core/audit.py)):**
  - إضافة `AuditLogger` مع تنقيح تلقائي للأسرار داخل `<workspace_dir>/audit/runtime_audit.jsonl`، ودعم التحميل التدريجي في `SkillsRegistry`، وتوسيع CLI بأوامر `prospects query` و`reports render` و`audit tail|summary` و`--version` و`--format` وأغلفة الأخطاء الموحّدة ([adr-0001-core-and-context.ar.md](docs/architecture/adr-0001-core-and-context.ar.md)).
- **التوثيق ثنائي اللغة ومحولات المضيفين (`docs/`، [mkdocs.yml](mkdocs.yml)):**
  - إضافة أدلة ثنائية اللغة لـ `agent-hosts` و `codex` و `claude-code` و `openai-ads` و `host-adapters` و `adoption-and-community`، وتحديث [pyproject.toml](pyproject.toml) و [ROADMAP.ar.md](ROADMAP.ar.md) و [status.ar.md](status.ar.md).

---

## [0.16.0] - 2026-12-01

### مكتبة وقت التشغيل (`Runtime SDK`) وخدمة `Sidecar` وخادم `MCP` وجسر المهارات

- **حزمة بايثون قابلة للتثبيت (`pyproject.toml` + `src/agent_marketer/`):**
  - تغليف النواة مع تبعيات اختيارية (`[web]`، `[crawl]`، `[browser]`، `[reports]`، `[mcp]`، `[all]`)، وتضمين القوالب الافتراضية عبر `importlib.resources`، وإضافة نقطة الدخول الموحدة `agent-marketer`.
- **عزل مساحة العمل وSQLite WAL وحماية SSRF:**
  - إضافة [WorkspaceContext](src/agent_marketer/core/context.py) ومدير القاعدة الموحد [DatabaseManager](src/agent_marketer/core/storage.py) (`WAL`) المشترك مع [web/app.py](web/app.py) و[tools/prospect_pipeline.py](tools/prospect_pipeline.py)، وبوابات `ApprovalHook` و`SSRF` في [SafetyManager](src/agent_marketer/core/safety.py).
  - تعميم [tools/prospect_pipeline.py](tools/prospect_pipeline.py) وتنقية [.agents/skills/agency-ops/SKILL.md](.agents/skills/agency-ops/SKILL.md) و[.agents/skills/prospect-pipeline/SKILL.md](.agents/skills/prospect-pipeline/SKILL.md).
- **جسر المهارات وسير عمل الوكلاء ([src/agent_marketer/core/skills.py](src/agent_marketer/core/skills.py)):**
  - إضافة `SkillsRegistry` للاستكشاف البرمجي للمهارات، التحميل التدريجي للمراجع، وتوجيه النوايا إلى قدرات التنفيذ الحتمية.
- **واجهات التكامل العامة (`http_sidecar.py`، `mcp_server.py`، `cli.py`):**
  - إضافة خدمة `FastAPI Sidecar` موحدة العقد مع طابور مهام غير متزامن (`/v1/jobs`) وخادم `MCP` وموارد `skill://`.
- **توحيد لغة الحوكمة والاختبارات والتوثيق:**
  - اعتماد الإنجليزية في ملفات الحوكمة مع ترجمات `.ar.md`، وإضافة [docs/architecture/runtime-sdk.md](docs/architecture/runtime-sdk.md) و[tests/test_runtime.py](tests/test_runtime.py).

---

## [0.15.0] - 2026-12-01

### حزمة الإضافة، مهارة `tidyfactor-seo`، مجلس الميزانيات، وبوابة التوثيق

- **المجتمع والدعم وفحوصات CI:** تفعيل **GitHub Discussions**، إضافة [SUPPORT.md](SUPPORT.md)، إغلاق طلب Dependabot المتعارض `#15`، وإضافة فحص `pip install --dry-run -r requirements.txt` في [.github/workflows/ci-security.yml](.github/workflows/ci-security.yml).
- **بوابة التوثيق ثنائية اللغة (`MkDocs Material` + GitHub Pages):** إعداد [mkdocs.yml](mkdocs.yml) و15 قسماً توثيقياً في `docs/` مع الأصول البصرية في `docs/assets/` وتنسيقات `Qahera UI Kit` و`TidyFactor Styler` وسير عمل النشر [.github/workflows/docs.yml](.github/workflows/docs.yml).
- **تدقيق SEO التقني (`tidyfactor-seo`):** إضافة المهارة ومدقق [tools/seo_landing_audit.py](tools/seo_landing_audit.py) لفحص `<title>` و`meta description` و`canonical` و`hreflang` و`OpenGraph` و`Schema JSON-LD` وزمن `TTFB`.
- **حوكمة الإضافة والأمان (`.agents/plugins/marketer/`):** تسجيل ملفات الإضافة، خطافات `hooks.json`، بوابة [tools/safety_gate.py](tools/safety_gate.py)، وأدوار `auditor` / `guardian` / `operator`.
- **ترقية مهارات الإعلانات:** إضافة مجلس السيناريوهات الثلاثة (`±20%`) والفصل بين المسار التقني الفوري ومسار التغيير التجاري والتشغيلي.

---

## [0.14.0] - 2026-12-01

### تعميم القطاعات، إصلاح تهيئة القاعدة، والاختبارات الآلية

- إزالة مخلفات `tools/playwright/` وعناوين IP من سجل Git وإصلاح `39` رابطاً نسبياً معطوباً.
- تحديث `ensure_db()` في [web/app.py](web/app.py)، ودعم [config/vertical_preset.yaml](config/vertical_preset.yaml)، وإعادة بناء [tools/merge_prospects_master.py](tools/merge_prospects_master.py) وتعميم [tools/export_crm.py](tools/export_crm.py).
- إضافة حزمة اختبارات [tests/test_core.py](tests/test_core.py) وتوسيع فحوصات CI.

---

## [0.13.0] – [0.13.1] - 2026-12-01

### الإطلاق العام المفتوح المصدر (`AGPL-3.0`) وإسناد المشروعات

- اعتماد رخصة [LICENSE](LICENSE) (`AGPL-3.0`)، [COMMERCIAL_LICENSE.md](COMMERCIAL_LICENSE.md)، [NOTICE](NOTICE)، [SECURITY.md](SECURITY.md)، [CONTRIBUTING.md](CONTRIBUTING.md)، وملفات `.github/`.
- تنقية تاريخ Git وإضافة أمثلة تجريبية آمنة في [data/examples/sample_prospects.csv](data/examples/sample_prospects.csv)، وتوثيق إسناد `Qahera UI Kit` و`TidyFactor` ومكونات المنظومة.

---

## [0.10.0] – [0.12.1] - 2026-12-01

### تكاملات Google Ads وMeta Ads وPipeboard ومعيار `QAHERA-PRINT-001`

- ربط `googleads/google-ads-mcp` و`pipeboard-ads` و`adspirer-analytics` مع قواعد القراءة فقط، وضع `PAUSED`، وحماية مفاتيح `?token=`.
- اعتماد قالب التقارير التنفيذية [tools/google_ads/qahera_report_template.html](tools/google_ads/qahera_report_template.html) ثنائي اللغة، وإنشاء [README.md](README.md) و[README.ar.md](README.ar.md).

---

## [0.1.0] – [0.9.3] - 2026-11-30

### التأسيس الأولي ومحرك التنقيب وأتمتة الاستمارات

- بناء محرك الاكتشاف الموحد [tools/discover_prospects.py](tools/discover_prospects.py) وخط التنقيب [tools/prospect_pipeline.py](tools/prospect_pipeline.py) ومحرك المستندات [tools/doc-craft](tools/doc-craft) والمهارات الأساسية.
