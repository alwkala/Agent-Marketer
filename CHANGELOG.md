# سجل التغييرات

جميع التعديلات والتحسينات المعتمدة موثقة وفقاً لمعايير SemVer.

---

## [0.3.2] - 2026-11-09

### إصلاحات العروض ومسارات الاستيراد (Deck Generator & Import Resolution)

- حل تنبيهات فاحص الأنماط لتبعيات `doc_craft` عبر تكوين `.vscode/settings.json` بإضافة `extraPaths` لحزم الأدوات المحلية.
- إضافة وسوم الحماية `# type: ignore` على استيرادات `doc_craft` في [`tools/generate_executive_deck.py`](tools/generate_executive_deck.py).
- إصلاح خطأ `TypeError` في استدعاء `draw_card` عبر بناء دالة حاوية `draw_content_card` لإنشاء البطاقات التنفيذية وتنسيق النصوص والقوائم داخل شرائح PowerPoint.
- نجاح إعادة توليد ملف العرض التقديمي التجاري الشامل [`data/reports/GCC_Mosque_Lighting_Commercial_Deck.pptx`](data/reports/GCC_Mosque_Lighting_Commercial_Deck.pptx).

---

## [0.3.1] - 2026-11-09

### تحسينات الأنماط والحوكمة (Type Annotations & File Organization)

- إضافة توثيق صريح لأنماط الإرجاع (`-> None`) لدوال المدخل `main()` في حزم الأدوات:
  - `tools/scrapegraphai/scraper.py`
  - `tools/crawl4ai/crawler.py`
  - `tools/scout/run_scout.py`
  - `tools/generate_category_prospects.py`
  - `tools/generate_country_prospects.py`
  - `tools/generate_executive_deck.py`
- تنظيم وأرشفة الملفات المجمعة السابقة داخل مجلد `data/prospects/General/`.

---

## [0.3.0] - 2026-11-09

### التخصيص الفئوي لقواعد البيانات (Category-Specific Datasets)

- مراجعة وتنقيح شامل لكافة سجلات الاستهداف في السعودية، الإمارات، والكويت.
- إنشاء مجلدات مستقلة لكل دولة تتضمن مصنفات موسعة ومخصصة لكل فئة استهداف على حدة:
  - **السعودية (`data/prospects/ksa/`):**
    - المقاولون: `ksa-mosque-contractors-2026.xlsx` & `csv` (37 جهة).
    - الاستشاريون والمعماريون: `ksa-mosque-consultants-2026.xlsx` & `csv` (10 جهات).
    - الأوقاف والمؤسسات المانحة: `ksa-mosque-endowments-2026.xlsx` & `csv` (11 جهة).
    - الهيئات والجهات الحكومية: `ksa-mosque-government-2026.xlsx` & `csv` (جهتان).
  - **الإمارات (`data/prospects/uae/`):**
    - المقاولون: `uae-mosque-contractors-2026.xlsx` & `csv` (16 جهة).
    - الاستشاريون والمعماريون: `uae-mosque-consultants-2026.xlsx` & `csv` (10 جهات).
    - الأوقاف والجمعيات: `uae-mosque-endowments-2026.xlsx` & `csv` (6 جهات).
    - الهيئات والجهات الحكومية: `uae-mosque-government-2026.xlsx` & `csv` (3 جهات).
  - **الكويت (`data/prospects/kuwait/`):**
    - المقاولون: `kwt-mosque-contractors-2026.xlsx` & `csv` (12 جهة).
    - الاستشاريون والمعماريون: `kwt-mosque-consultants-2026.xlsx` & `csv` (6 جهات).
    - الأوقاف والجمعيات: `kwt-mosque-endowments-2026.xlsx` & `csv` (5 جهات).
    - الهيئات والجهات الحكومية: `kwt-mosque-government-2026.xlsx` & `csv` (جهتان).
- تزويد كل مصنف بـ 6 أوراق عمل تحليلية تخصصية (README مع استراتيجية الفئة، جدول البيانات بالحقول العشرين، مسارات الدخول، القنوات، التقويم الموسمي، وسجل البحث).
- إضافة سكربت التوليد الفئوي [tools/generate_category_prospects.py](tools/generate_category_prospects.py).

---

## [0.2.0] - 2026-11-09

### قاعدة بيانات الخليج العربي (GCC)

- توسيع نطاق استخبارات السوق ليشمل أسواق السعودية (60 جهة)، الإمارات (35 جهة)، والكويت (25 جهة) بإجمالي 120 جهة مؤهلة.
- فصل وتوليد مصنفات مستقلة مخصصة لكل دولة على حدة (Excel و CSV).
- اعتماد هيكل بيانات موحد يتضمن 20 حقلاً شاملاً لجهات الاتصال، حسابات المنصات، سابقة أعمال المساجد، وسلطة اتخاذ القرار.
- إضافة سكربت التوليد المنفصل للدول [tools/generate_country_prospects.py](tools/generate_country_prospects.py).

---

## [0.1.1] - 2026-11-09

### البيانات والتوليد

- توليد قاعدة بيانات استهداف مقاولي المساجد والأوقاف في السعودية (50 جهة مؤهلة) في `data/prospects/` بصيغتي Excel و CSV.
- إنشاء سكربت التوليد المخصص [tools/generate_prospect_workbook.py](tools/generate_prospect_workbook.py).

---

## [0.1.0] - 2026-11-09

### التأسيس

- تأسيس البنية المعمارية لمساحة عمل **استخبارات التسويق (Marketing Intelligence)**.
- إنشاء الموجه المركزي للوكيل في [agent.md](agent.md).
- حوكمة الإصدارات وتحديد ملفات [VERSION](VERSION) و [ROADMAP.md](ROADMAP.md).
- تجهيز حزم أدوات الزحف والاستخراج (`crawl4ai`, `scrapegraphai`, `scout`, `doc-craft`).
- تحديث مهارات [prospect-list-builder](.agents/skills/prospect-list-builder/SKILL.md) و [market-research](.agents/skills/market-research/SKILL.md).
