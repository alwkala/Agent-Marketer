# الاختبارات وفحوصات الجودة وCI/CD

<span class="status-badge status-implemented">IMPLEMENTED</span>

## حزم الاختبارات الآلية (`pytest -q tests/`)

1. **`tests/test_core.py`:** تتحقق من تهيئة قاعدة بيانات `web/app.py` ونقاط FastAPI، ودمج البيانات وتصدير CRM، وقوالب `tools/google_ads/`، ومدقق `seo_landing_audit.py`.
2. **`tests/test_safety_gate.py`:** تتحقق من حجب الأوامر التدميرية والرموز السرية المضمّنة وحماية SSRF.
3. **`tests/test_runtime.py`:** تتحقق من عزل مساحة العمل في `MarketingRuntime`، والتحميل التدريجي للمهارات (`list_references` و`get_context_pack`)، وتنقيح `AuditLogger`، والمزامنة الآمنة `safe_sync_workspace`، ونقاط `HTTP Sidecar`، ومدققات `MCP`، وفحص `doctor`/`onboard`، وأغلفة أخطاء CLI.

## فحوصات Linting وCI/CD (`.github/workflows/ci-security.yml` و`docs.yml`)

- **فحص الشفرة:** `ruff check src tests` و`python -m compileall -q src tests web tools`.
- **الحوكمة والأمان:** فحص الأسرار، والروابط النسبية المعطلة، وروابط `file:///`، وعناوين IP غير المتوقعة، وصحة JSON/YAML، وتطابق `VERSION` عبر ملفات الحوكمة الرئيسية.
- **البناء الصارم للتوثيق:** تشغيل `python -m mkdocs build --strict` داخل كل من `ci-security.yml` و`docs.yml`.
