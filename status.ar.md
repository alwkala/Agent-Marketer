# حالة التشغيل للمنظومة — Agent-Marketer

> **النسخة الإنجليزية الرسمية:** [status.md](status.md)  
> **تاريخ آخر تحديث:** 2026-12-13  
> **الإصدار الحالي:** `v0.17.0`  
> **الترخيص:** `AGPL-3.0` (مفتوح المصدر) + [COMMERCIAL_LICENSE.md](COMMERCIAL_LICENSE.md)

يلخص هذا الملف الحالة التشغيلية العامة لمكونات **Agent-Marketer** وبوابات التحقق المعتمدة. يتم استبعاد كافة بيانات العملاء، التقارير الخاصة، ومفاتيح المصادقة نهائياً من المستودع عبر `.gitignore`.

---

## مصفوفة جاهزية المكونات

| المكون | المسار / نقطة الدخول | الحالة | التحقق |
| :--- | :--- | :--- | :--- |
| **استخبارات السوق والأبحاث** | `.agents/skills/market-research/SKILL.md`، `crawl4ai`، `scrapegraphai` | `IMPLEMENTED` | `pytest -q tests/` |
| **تدقيق SEO وGEO التقني** | `tools/seo_landing_audit.py`، `.agents/skills/tidyfactor-seo/SKILL.md` | `IMPLEMENTED` | `tests/test_core.py` |
| **مهندس صفحات الهبوط والتحويل** | `.agents/skills/landing-page-architect/SKILL.md` | `IMPLEMENTED` | ينسّق `qahera-ui` / `tidyfactor-*` + `tidyfactor-seo` |
| **تسويق الأداء Google Ads** | `tools/google_ads/`، `.agents/skills/google-ads-performance/SKILL.md` | `IMPLEMENTED` + `EXTERNAL INTEGRATION` | `google-ads-mcp`، `pipeboard-ads`، `adspirer-analytics` |
| **تسويق الأداء Meta Ads** | `.agents/skills/meta-ads-performance/SKILL.md` | `IMPLEMENTED` + `EXTERNAL INTEGRATION` | `pipeboard-ads`، `adspirer-analytics` |
| **إعلانات OpenAI / ChatGPT** | `.agents/skills/openai-ads-performance/SKILL.md` | `MANUAL / EXPORT WORKFLOW` | لا يوجد API/MCP عام متحقق؛ بيانات يقدّمها المستخدم أو يصدّرها فقط |
| **مسار التنقيب عن عملاء B2B** | `tools/discover_prospects.py`، `tools/prospect_pipeline.py`، `tools/scout/` | `IMPLEMENTED` | SQLite + أمثلة تجريبية في `data/examples/` |
| **التصدير للـ CRM والدمج** | `tools/export_crm.py`، `tools/merge_prospects_master.py` | `IMPLEMENTED` | `tests/test_core.py` |
| **واجهة الويب الموحّدة (`FastAPI + HTMX`)** | `web/app.py`، `web/htmx/`، `web/templates/dashboard.html` | `IMPLEMENTED` | `tests/test_web_htmx.py`، `tests/test_core.py` |
| **محرك الذكاء الاصطناعي الموحّد** | `src/agent_marketer/ai/`، `MarketingRuntime.ai` | `IMPLEMENTED` | `tests/test_ai_engine.py`، `agent-marketer ai health` |
| **محفظة `TokenVault` المشفرة وجسر OAuth** | `src/agent_marketer/integrations/`، `tools/oauth_bridge/` | `IMPLEMENTED` | `tests/test_meta_token_vault.py`، `tests/test_meta_client.py`، `tests/test_google_ads_client.py` |
| **استوديو Google Ads CSV وخدمة الإعدادات** | `src/agent_marketer/modules/google_ads_builder.py`، `src/agent_marketer/core/settings_service.py` | `IMPLEMENTED` | `tests/test_google_ads_builder.py`، `tests/test_settings_service.py` |
| **التقارير التنفيذية (`QAHERA-PRINT-001`)** | `tools/google_ads/qahera_report_template.html`، `tools/doc-craft/` | `IMPLEMENTED` | HTML A4 ثنائي اللغة / DOCX / PPTX |
| **حزمة مضيف Antigravity وبوابة الأمان** | `.agents/plugins/marketer/`، `tools/safety_gate.py` | `IMPLEMENTED` + `HOST-SPECIFIC` | `tests/test_safety_gate.py`، `tests/test_core.py` |
| **مكتبة وقت التشغيل وSidecar** | `src/agent_marketer/`، `pyproject.toml`، أمر `agent-marketer` | `IMPLEMENTED` | `tests/test_runtime.py` |
| **التدقيق المنقّح وهندسة السياق** | `src/agent_marketer/core/audit.py`، `src/agent_marketer/core/skills.py` | `IMPLEMENTED` | `runtime_audit.jsonl`، التحميل التدريجي، `tests/test_runtime.py` |
| **المزامنة الآمنة (`agent-marketer sync`)** | `src/agent_marketer/core/sync.py`، `agent-marketer sync` | `IMPLEMENTED` | تحديث الكود مع حماية `data/` و`.env` و`*.sqlite3` |
| **حوكمة CI والاختبارات والتوثيق الصارم** | `.github/workflows/ci-security.yml`، `.github/workflows/docs.yml` | `IMPLEMENTED` | `ruff`، `pytest`، `mkdocs build --strict`، وتطابق `VERSION` |
| **إطار تشغيل وكلاء التسويق** | Runtime + مهارات + واجهات MCP/CLI/HTTP | `FOUNDATION / IN PROGRESS` | `docs/product/capabilities.ar.md`، `ROADMAP.ar.md` |
| **بوابة التوثيق ثنائية اللغة** | `mkdocs.yml`، `docs/` (`en` + `ar`) | `IMPLEMENTED` | `mkdocs build --strict` |

---

## حدود الأمان والخصوصية

- **خلو تام من بيانات العملاء:** تبقى كافة ملفات العملاء، تصديرات الحسابات الإعلانية، `.env`، ومخرجات `data/reports/` محلية ومستبعدة من Git.
- **حماية الأسرار:** تتحقق بوابة `tools/safety_gate.py` وسير عمل `.github/workflows/ci-security.yml` من منع الأسرار وعناوين IPv4 والروابط المكسورة.
- **حماية الميزانيات الإعلانية:** تبدأ كافة الحملات المنشأة عبر MCP في وضع `PAUSED` افتراضياً وتخضع لموافقة صريحة قبل التعديل.
