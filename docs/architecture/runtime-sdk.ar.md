# معمارية وقت التشغيل القابل للتضمين (Runtime / SDK & Sidecar)

يوفر **Agent-Marketer** (`v0.16.0+`) طبقة إطار وRuntime لتزويد مضيفات وكلاء البرمجة المتوافقة بمهارات وعمليات تسويقية. كما يمكن تضمينه في خدمات Python وتطبيقات الويب وبرامج سطح المكتب ومنسقات MCP. يظل تنسيق الوكيل العام ودورة حياته مسؤولية المضيف.

---

## واجهات التكامل القياسية

| الواجهة | البروتوكول / المسار | الاستخدام الأمثل |
| :--- | :--- | :--- |
| **مكتبة Python SDK** | `agent_marketer.MarketingRuntime` | التضمين المباشر داخل خدمات بايثون ومنصات الوكلاء |
| **خدمة HTTP Sidecar** | `agent-marketer serve --mode http` | التكامل مع أي تطبيق ويب (PHP / Node.js) أو سطح مكتب (Electron / Go) |
| **خادم MCP موحد** | `agent-marketer serve --mode mcp` | الاتصال المباشر مع Claude وAntigravity مع كشف الأدوات وموارد `skill://` |
| **واجهة CLI موحدة** | `agent-marketer <group> <action>` | الأتمتة، اختبارات CI، وتنفيذ خطوات `SKILL.md` الحتمية |

لإعداد Codex وسلوك الأدوات وتشخيص المشكلات، راجع [تكامل Codex](../integrations/codex.ar.md).

---

## التهيئة والتشخيص لأول مرة (`doctor` و`onboard`)

افحص جاهزية البيئة (إصدار بايثون، الحزم الاختيارية، ملف `.env`، المهارات، وقاعدة SQLite) قبل بدء التشغيل:

```powershell
agent-marketer doctor
agent-marketer onboard --init-env --install --profile web
```

---

## مثال سريع: Python SDK

```python
from agent_marketer import MarketingRuntime

runtime = MarketingRuntime.from_path("./workspace_data", mode="read_only")

# استكشاف المهارات وتوجيه النية البرمجية (التحميل التدريجي)
matches = runtime.skills.resolve_intent("audit landing page schema and meta tags")
pack = runtime.skills.get_context_pack("landing-page-architect", include_content=False)

# فحص SEO مع حراسة SSRF وتقييد المسارات
audit = runtime.seo.audit_html_text("<html><head><title>Example</title></head><body><h1>Hi</h1></body></html>")

# قراءة ملخص التدقيق المحلي المنقّح
summary = runtime.audit_summary()

# توليد تقرير QAHERA-PRINT-001
report = runtime.reports.render_qahera_html(
    title="تدقيق النمو الأسبوعي",
    lang="ar",
    output_filename="weekly_audit.html",
)
```

---

## تشغيل Sidecar وتصدير OpenAPI

لتشغيل خدمة Sidecar محلية معزولة على `127.0.0.1` مع دعم مصادقة `Bearer Token` واكتشاف المنفذ التلقائي (`--port 0`):

```powershell
agent-marketer serve --mode http --host 127.0.0.1 --port 8765 --workspace ./workspace_data
```

ولتصدير مخطط OpenAPI 3.1 لتوليد عملاء لأي لغة برمجة:

```powershell
agent-marketer export-openapi --out openapi.json
```
