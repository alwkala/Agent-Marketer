# مشروعك الأول خطوة بخطوة

<span class="status-badge status-implemented">IMPLEMENTED</span>

يعتمد هذا الدليل على البيانات الوهمية المرفقة داخل `data/examples/` لتجربة المنظومة محلياً دون الحاجة لربط حسابات إعلانية حية.

## 1. تشغيل لوحة التحكم المحلية

```bash
uvicorn web.app:app --host 127.0.0.1 --port 8000 --reload
```

افتح `http://127.0.0.1:8000`. عند التشغيل الأول تقوم الدالة `ensure_db()` بإنشاء جداول `SQLite` تلقائياً وتحميل القطاعات من `config/vertical_preset.yaml`.

## 2. فحص جاهزية صفحة هبوط (SEO Preflight)

```bash
python tools/seo_landing_audit.py --url https://example.com
```

## 3. تصدير بيانات تجريبية إلى أنظمة CRM

```bash
python tools/export_crm.py --input data/examples/sample_prospects.csv --format all
```

تُحفظ الملفات الناتجة داخل `data/crm_exports/` (المتجاهل تلقائياً في Git).
