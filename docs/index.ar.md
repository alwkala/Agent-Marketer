# وكيل التسويق الذكي — <bdi dir="ltr">Agent-Marketer</bdi>

<div class="qhr-hero-frame">
  <img src="assets/agent-marketer-hero.jpg" alt="Agent-Marketer — منصة استخبارات التسويق وعمليات النمو">
</div>

**منصة ذكاء تسويقي وعمليات نمو مدعومة بالذكاء الاصطناعي تربط أبحاث السوق، والاستحواذ الإعلاني المدفوع، والتنقيب التجاري B2B، وصناعة القرار التنفيذي في مسار عمل واحد قابل للتدقيق.**

<span class="status-badge status-implemented">IMPLEMENTED v0.15.0</span>
<span class="status-badge status-external">EXTERNAL INTEGRATION</span>

- **من بيانات التسويق إلى القرارات التجارية.**
- **من الأدوات المتفرقة إلى مسارات عمل مترابطة.**
- **من مخرجات الذكاء الاصطناعي العامة إلى التنفيذ المدعوم بالأدلة.**

<div class="qhr-pillar-grid">
  <a class="qhr-pillar-card" href="marketing-intelligence/market-research/">
    <span class="qhr-pillar-title">استخبارات السوق</span>
    <span class="qhr-pillar-desc">أبحاث السوق، تحليل المنافسين، تحديد ICP، وفحص الـ SEO.</span>
  </a>
  <a class="qhr-pillar-card" href="paid-acquisition/google-ads/">
    <span class="qhr-pillar-title">الاستحواذ المدفوع</span>
    <span class="qhr-pillar-desc">تدقيق وتحسين Google Ads وMeta Ads وتصدير Editor CSV.</span>
  </a>
  <a class="qhr-pillar-card" href="prospecting/prospecting-overview/">
    <span class="qhr-pillar-title">التنقيب التجاري B2B</span>
    <span class="qhr-pillar-desc">اكتشاف ثلاثي الطبقات، توثيق SQLite، إثراء Scout، وتصدير CRM.</span>
  </a>
  <a class="qhr-pillar-card" href="operations/daily-workflows/">
    <span class="qhr-pillar-title">عمليات التسويق</span>
    <span class="qhr-pillar-desc">وكلاء بالأدوار، بوابات الأمان، ومسارات الموافقة البشرية.</span>
  </a>
  <a class="qhr-pillar-card" href="executive-intelligence/reporting/">
    <span class="qhr-pillar-title">الذكاء التنفيذي</span>
    <span class="qhr-pillar-desc">تقارير QAHERA-PRINT-001 A4 ومحرك مستندات doc-craft.</span>
  </a>
</div>

تم تطوير المنظومة وإدارتها بواسطة **[شركة الوكالة للحلول الرقمية — Alwkala](https://alwkala.com)** بالتعاون مع شركاء المنظومة التعليمية والتقنية **[digital360.work](https://digital360.work)** و**[ePlusWeb.com](https://eplusweb.com)**.

## الفصل بين المنتج والخدمات ومنظومة الشركاء

تحافظ المنظومة على فصل واضح بين **المنتج التقني** و**الخدمات والتراخيص والمسار التعليمي**:

| الكيان / المسار | الدور المحدد | النطاق |
| :--- | :--- | :--- |
| **Agent-Marketer** | **المنتج التقني** | المنصة البرمجية، أدوات بايثون، موصلات MCP، المهارات، ومحرك `QAHERA-PRINT-001` |
| **Alwkala (شركة الوكالة)** | **المطور والمشغل ومقدم الخدمات** | مطوّر المنتج، المشغّل الداخلي، ومقدم خدمات التسويق والتنفيذ للعملاء |
| **Commercial Licensing** | **الترخيص التجاري** | يمنح الشركات والوكالات ترخيصاً تجارياً لاستخدام المنظومة وتشغيلها (`COMMERCIAL_LICENSE.md`) |
| **Community & Education** | **الاستخدام المجتمعي والتعليمي** | نطاق استخدام مجتمعي (`AGPL-3.0`) للتدريب والتعلم مع **[digital360.work](https://digital360.work)** (*المسار التعليمي*) و**[ePlusWeb.com](https://eplusweb.com)** (*الشريك التقني*) |
| **Business Mentoring** | **خدمة الإرشاد والاستشارات** | خدمة استشارية وتوجيهية تستفيد من قدرات `Agent-Marketer` كأداة دعم قرار |

## المعمارية العامة في لمحة

```mermaid
flowchart LR
    U["المشغّل / المستشار / الوكالة"] --> AG["بيئة Agent-Marketer (agent.md + plugins/marketer)"]
    AG --> MI["استخبارات التسويق (tidyfactor-marketing + tidyfactor-seo)"]
    AG --> PA["الإعلانات المدفوعة (Google Ads + Meta Ads MCP)"]
    AG --> BP["التنقيب التجاري (discover_prospects.py + Scout + SQLite)"]
    AG --> EX["التقارير التنفيذية (QAHERA-PRINT-001 + doc-craft)"]
    PA --> G["Google Ads / Pipeboard / Adspirer"]
    BP --> CRM["HubSpot / Zoho / Salesforce / Google Contacts"]
```

## ابدأ حسب دورك

| الفئة المستفيدة | نقطة البداية | المخرجات الرئيسية |
| :--- | :--- | :--- |
| **المؤسسون وأصحاب الأعمال** | [رؤية المنتج](product/vision.md) · [نماذج الأعمال](product/business-models.md) | وضوح اقتصاديات الوحدة، مؤشرات النمو، خطط مدعومة بالأدلة |
| **مديرو تسويق الأداء** | [إعلانات جوجل](paid-acquisition/google-ads.md) · [إعلانات ميتا](paid-acquisition/meta-ads.md) | تقليص الهدر، تدقيق التتبع، ملفات Editor CSV، ومجلس الميزانيات |
| **فرق مبيعات B2B** | [نظرة عامة على التنقيب](prospecting/prospecting-overview.md) · [التصدير للـ CRM](prospecting/crm-export.md) | قوائم جهات موثقة، إزالة التكرار في SQLite، وتصدير CRM |
| **الوكالات والمستشارون** | [مسارات عمل الوكالة](operations/agency-workflows.md) · [الترخيص التجاري](commercial/commercial-license.md) | إجراءات متعددة العملاء وتقارير `QAHERA-PRINT-001` |
| **المدربون والمتعلمون** | [الاستخدام المجتمعي](education/community-usage.md) · [مسار التعلم](education/learning-path.md) | ورش تطبيقية للتسويق بالذكاء الاصطناعي مع `digital360.work` و`ePlusWeb.com` |
| **المهندسون والمطورون** | [نظرة عامة معمارية](architecture/system-overview.md) · [إعداد التطوير](development/development-setup.md) | مهارات معيارية، أدوات بايثون، لوحة FastAPI، واختبارات `pytest` |
