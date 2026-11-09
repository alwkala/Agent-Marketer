# سجل التغييرات

جميع التعديلات والتحسينات المعتمدة موثقة وفقاً لمعايير SemVer.

---

## [0.2.0] - 2026-11-09

### قاعدة بيانات الخليج العربي (GCC)

- توسيع نطاق استخبارات السوق ليشمل أسواق السعودية (60 جهة)، الإمارات (35 جهة)، والكويت (25 جهة) بإجمالي 120 جهة مؤهلة.
- اعتماد هيكل بيانات موحد يتضمن 20 حقلاً شاملاً لجهات الاتصال، حسابات المنصات (LinkedIn, Instagram, Facebook, Snapchat)، سابقة أعمال المساجد، وسلطة اتخاذ القرار.
- توليد مصنف الإكسل الشامل المكون من 6 أوراق عمل [data/prospects/b2b-mosque-chandeliers-gcc-2026.xlsx](data/prospects/b2b-mosque-chandeliers-gcc-2026.xlsx) وملف [data/prospects/b2b-mosque-chandeliers-gcc-2026.csv](data/prospects/b2b-mosque-chandeliers-gcc-2026.csv).
- إضافة سكربت التوليد البرمجي [tools/generate_gcc_prospects.py](tools/generate_gcc_prospects.py).

---

## [0.1.1] - 2026-11-09

### البيانات والتوليد

- توليد قاعدة بيانات استهداف مقاولي المساجد والأوقاف في السعودية (50 جهة مؤهلة) في `data/prospects/` بصيغتي Excel و CSV.
- إنشاء سكربت التوليد المخصص [tools/generate_prospect_workbook.py](tools/generate_prospect_workbook.py) المعتمد على الأوراق الست التحليلية.

---

## [0.1.0] - 2026-11-09

### التأسيس

- تأسيس البنية المعمارية لمساحة عمل **استخبارات التسويق (Marketing Intelligence)**.
- إنشاء الموجه المركزي للوكيل في [agent.md](agent.md).
- حوكمة الإصدارات وتحديد ملفات [VERSION](VERSION) و [ROADMAP.md](ROADMAP.md).

### الأدوات

- إضافة وتجهيز أداة [tools/crawl4ai](tools/crawl4ai) للزحف السريع واستخراج المحتوى التسويقي النظيف مع دعم llama-cpp (منفذ 8080).
- إضافة وتجهيز أداة [tools/scrapegraphai](tools/scrapegraphai) للاستخراج الموجه بنماذج الذكاء الاصطناعي مع دعم llama-cpp (منفذ 8080).
- دمج أداة [tools/scout](tools/scout) لاستكشاف قنوات التواصل الرسمية وروابط المنصات وبيانات Schema.org.
- توحيد التكامل مع محرك التقارير [tools/doc-craft](tools/doc-craft).

### المهارات

- تحديث مسارات التخزين والربط التنفيذي في مهارة [prospect-list-builder](.agents/skills/prospect-list-builder/SKILL.md).
- إضافة مهارة [market-research](.agents/skills/market-research/SKILL.md) لتحليل المنافسين ودراسات السوق.
