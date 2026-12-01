# سجل التغييرات — Agent-Marketer

> **النسخة الإنجليزية الرسمية:** [CHANGELOG.md](CHANGELOG.md)

تُوثّق جميع التعديلات والإصدارات المعتمدة لمشروع **Agent-Marketer** وفقاً لمعايير الترقيم الدلالي (`SemVer`).

---

## [قيد الإصدار / Unreleased]

### توحيد لغة الحوكمة وتعزيز بوابات الأمان

- **توحيد اللغة والخصوصية:** اعتماد اللغة الإنجليزية في مستندات الحوكمة والتقنية الرئيسية ([ROADMAP.md](ROADMAP.md)، [status.md](status.md)، [GEMINI.md](GEMINI.md)، [agent.md](agent.md)، [CHANGELOG.md](CHANGELOG.md)) مع توفير ترجمات عربية مرافقة (`.ar.md`)، وتنقية `status.md` وسجل التغييرات التاريخي من أي مراجع خاصة بعملاء سابقين.
- **بوابة الأمان وتجربة المطور:** توسيع [tools/safety_gate.py](tools/safety_gate.py) لحظر أوامر PowerShell التدميرية، إضافة [tests/test_safety_gate.py](tests/test_safety_gate.py)، وتحديث [01-safety-gates.md](.agents/plugins/marketer/rules/01-safety-gates.md) و[02-verification-dod.md](.agents/plugins/marketer/rules/02-verification-dod.md) وإعدادات `.vscode/`.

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
