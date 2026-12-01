# أبحاث السوق

<span class="status-badge status-implemented">IMPLEMENTED</span>
<span class="status-badge status-external">EXTERNAL INTEGRATION</span>

## المشكلة والحل
بدلاً من تشتت البحث اليدوي، تجمع مهارة `market-research` بين `crawl4ai` و`scrapegraphai` (على `llama-cpp` المحلي منفذ `8080`) و`tools/seo_landing_audit.py` لإنتاج أبحاث سوقية موثقة بروابط المصدر.

## المسار المتكامل 1: بحث السوق ← ملف العميل المثالي (ICP) ← تحليل المنافسين ← استراتيجية الاستحواذ

```mermaid
flowchart LR
    B["موجز النشاط"] --> C["زحف Crawl4AI"]
    C --> E["استخراج ScrapeGraphAI"]
    E --> S["فحص صفحات الهبوط SEO"]
    S --> ICP["تحديد ICP وقنوات الدخول"]
    ICP --> STR["استراتيجية الاستحواذ وزوايا الإعلان"]
```

- **التكاملات المطلوبة:** `crawl4ai`، `scrapegraphai`، خادم `llama-cpp` المحلي أو مفاتيح السحابة.
- **نقاط موافقة المشغّل:** اعتماد الأسواق المستهدفة والميزانية قبل بناء الحملات.
- **مسار البديل عند التعذر:** الاعتماد على الفحص الحتمي المباشر في `seo_landing_audit.py` وتوثيق الروابط المحجوبة دون تجاوز CAPTCHA.
