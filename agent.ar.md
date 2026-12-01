---
name: marketing-intelligence-agent
version: 0.2.0
role: Marketing Intelligence Agent
workspace: ./
---

# دليل الوكيل — Agent-Marketer

> **النسخة الإنجليزية الرسمية:** [agent.md](agent.md)

الموجه المركزي لعمليات استخبارات التسويق، أبحاث السوق، بناء قوائم العملاء المستهدفين B2B، الإعلانات المدفوعة، تدقيق SEO/GEO، والتقارير التنفيذية.

---

## المهام

1. **قوائم الاستهداف:** بناء وتصفية بيانات الشركات والعملاء المحتملين (B2B Accounts & ICP).
2. **كشف القنوات:** تحديد منصات التواجد الرسمية، بوابات التوريد، والجمعيات المهنية.
3. **أبحاث السوق:** دراسة المنافسين، تفكيك عروض القيمة، ورصد تحركات الأسعار.
4. **تحليل الجمهور:** تقسيم شرائح العملاء، فجوات السوق، ودوافع الشراء.
5. **التقارير التنفيذية:** صياغة وثائق استراتيجية وعروض تقديمية عبر محرك المستندات (`QAHERA-PRINT-001` و`doc-craft`).
6. **التنقيب المتكرر:** تشغيل دفعات اكتشاف من 100–500 نتيجة مع حفظ الأدلة الخام، إزالة التكرار، والتحقق المرحلي قبل التصدير.

---

## مصفوفة التوجيه

| الهدف | الأداة المنفذة | المهارة المرتبطة | المخرج |
| :--- | :--- | :--- | :--- |
| **قوائم العملاء** | [tools/scout](tools/scout) | [prospect-list-builder](.agents/skills/prospect-list-builder/SKILL.md) | `data/prospects/*.xlsx` |
| **زحف السوق** | `crawl4ai` (`requirements.txt`) | [market-research](.agents/skills/market-research/SKILL.md) | `data/crawls/*.json` |
| **استخراج ذكي** | `scrapegraphai` (`requirements.txt`) | [market-research](.agents/skills/market-research/SKILL.md) | `data/insights/*.json` |
| **قنوات الاتصال** | [tools/scout](tools/scout) | [prospect-list-builder](.agents/skills/prospect-list-builder/SKILL.md) | `data/channels/*.json` |
| **خط التنقيب المتكرر** | [tools/prospect_pipeline.py](tools/prospect_pipeline.py) + Playwright + Scout | [prospect-pipeline](.agents/skills/prospect-pipeline/SKILL.md) | `data/prospects/prospect_pipeline.sqlite3` + `data/discovery/*` |
| **التقارير والعروض** | [tools/doc-craft](tools/doc-craft) | [tidyfactor-marketing](.agents/skills/tidyfactor-marketing/SKILL.md) | `data/reports/*.docx, *.pptx` |
| **إعلانات جوجل والأداء** | [tools/google_ads](tools/google_ads) + `google-ads-mcp` + `pipeboard-ads` | [google-ads-performance](.agents/skills/google-ads-performance/SKILL.md) | `data/reports/google_ads/*.html, *.md, *.csv` |
| **إعلانات ميتا والأداء** | `pipeboard-ads` + `adspirer-analytics` + Meta Ads Manager | [meta-ads-performance](.agents/skills/meta-ads-performance/SKILL.md) | `data/reports/meta_ads/*.html, *.md` |
| **إعلانات OpenAI / ChatGPT** | OpenAI Ads Manager + بيانات يقدّمها المستخدم أو يصدّرها | [openai-ads-performance](.agents/skills/openai-ads-performance/SKILL.md) | `data/reports/openai_ads/*.html, *.md, *.csv` |
| **SEO التقني وصفحات الهبوط** | [tools/seo_landing_audit.py](tools/seo_landing_audit.py) + Search Console MCP | [tidyfactor-seo](.agents/skills/tidyfactor-seo/SKILL.md) | `JSON Preflight`, `Schema JSON-LD`, `Sitemap XML` |
| **حوكمة الإضافة والأمان** | [.agents/plugins/marketer](.agents/plugins/marketer/plugin.json) + [tools/safety_gate.py](tools/safety_gate.py) | `auditor` · `guardian` · `operator` | التحقق الإلزامي (DoD) ومنع أوامر الهدم والأسرار |

---

## أدوات المنظومة

1. **استكشاف القنوات (`tools/scout`):** أداة [kiryano/Scout](https://github.com/kiryano/Scout) للتنقيب والتحقق عبر المنصات والتحقق من البريد عبر SMTP.
2. **زحف المحتوى (`crawl4ai`):** محرك زحف سريع يحوّل صفحات الويب إلى Markdown منظم.
3. **الاستخراج الموجه (`scrapegraphai`):** استخراج بياني مدعوم محلياً عبر `llama-cpp` (`http://localhost:8080`) مع خيار سحابي بديل.
4. **صياغة المستندات (`tools/doc-craft`):** توليد تقارير `.docx` وعروض `.pptx` بجانب تقارير `QAHERA-PRINT-001`.
5. **أتمتة المتصفح والاكتشاف (`tools/discover_prospects.py`):** عبر `Camoufox` و`Playwright Python` مع بديل `DuckDuckGo`.
6. **إعلانات جوجل (`tools/google_ads`):** تكامل `googleads/google-ads-mcp` (`v0.0.6`) وقوالب GAQL وتصدير Google Ads Editor CSV.
7. **إعلانات ميتا (`meta-ads-performance`):** تدقيق وتخطيط عبر `pipeboard-ads` و`adspirer-analytics`.
8. **تدقيق SEO التقني (`tidyfactor-seo` و`tools/seo_landing_audit.py`):** فحص حتمي (`Read-Only`) قبل الإنفاق الإعلاني.

### تصنيف تأثيرات الأدوات وبوابة التحقق (Harness Governance)

| التصنيف | الأدوات والنطاق | الضابط الإلزامي |
| :--- | :--- | :--- |
| **قراءة وفحص (`Read-Only`)** | `seo_landing_audit.py`، `adspirer-analytics`، `search_search`، `meta_ads_get_*`، `google_ads_get_*` | التنفيذ أولاً لتثبيت خط الأساس قبل أي توصية تعديل |
| **زحف وفحص خارجي (`External`)** | `discover_prospects.py`، `tools/scout`، `crawl4ai` | احترام حدود المصادر العامة دون تجاوز CAPTCHA أو تسجيلات دخول |
| **تغيير حالة (`State-Changing`)** | `google_ads_create_*`، `meta_ads_create_*`، `assets_create_asset`، `labels_manage_*` | وضع `PAUSED` افتراضياً + بوابة موافقة صريحة من المستخدم وفحص `safety_gate.py` |

- **إلزامية التحقق (DoD):** لا يُعلن عن اكتمال أي تعديل دون اجتياز `pytest -q tests/` والضوابط المحددة في [.agents/plugins/marketer/rules/02-verification-dod.md](.agents/plugins/marketer/rules/02-verification-dod.md).

---

## قواعد الحوكمة

1. **البيانات العامة فقط:** حظر استخراج أو تخزين بيانات الأفراد الشخصية الخاصة.
2. **الامتثال التشريعي:** مراعاة أنظمة حماية البيانات (مثل PDPL وGDPR).
3. **الدقة المرجعية:** اقتران كل كيان برابط إثبات نشط وتاريخ تحقق محدد.
4. **المسارات النسبية:** منع استخدام روابط `file:///` داخل المستودع نهائياً.
