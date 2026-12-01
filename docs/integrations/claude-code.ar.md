# تكامل Claude Code

يستطيع Claude Code استخدام خادم MCP المحلي في Agent-Marketer عبر `stdio`. هذا هو المسار المدعوم حالياً؛ ولا تتوفر بعد حزمة إضافة أو Marketplace خاصة بـClaude Code.

## المتطلبات

- Python 3.11+ وبيئة مثبت فيها Agent-Marketer مع دعم MCP: `python -m pip install -e ".[mcp]"`.
- تثبيت Claude Code وقدرته على تشغيل مفسر Python المحدد.
- الوصول إلى المستودع إذا أردت من Claude Code قراءة `.agents/skills/` وتعليمات المشروع.

نفّذ فحص المشروع من جذر المستودع:

```powershell
python -m agent_marketer.cli doctor
```

## إضافة خادم MCP

من جذر المستودع، أضف خادماً خاصاً بالمشروع:

```bash
claude mcp add --transport stdio --scope project agent-marketer -- python -m agent_marketer.cli --workspace ./data serve --mode mcp
```

إذا لم يجد Claude Code الأمر في بيئته، استخدم المسار الكامل لمفسر Python بعد `--`. راجع إعداد MCP المحلي قبل مشاركته، ولا تحفظ معاملات أو رموزاً تحتوي بيانات دخول. أعد تحميل اتصالات MCP في Claude Code وتحقق من ظهور الخادم والأدوات.

## استخدام الأدوات والمهارات

يعرض خادم MCP الأدوات `skills_list` و`skills_resolve` و`seo_audit_landing_page` و`prospects_query` و`safety_validate_command` و`reports_render_qahera`. تتبع هذه الأدوات سلوك وقت التشغيل وضوابط الأمان نفسها المستخدمة في Codex. اطلب من Claude Code مطابقة المهمة بمهارة وقراءة ملفها من المستودع، ثم استخدام الأدوات للعمليات المدعومة فقط.

تقع المهارات حالياً في `.agents/skills/`. يتيح MCP اكتشاف المهارات عبر الأدوات والموارد، لكنه لا يثبتها تلقائياً كمهارات أصلية أو أوامر slash في Claude Code. ينبغي أن تكون أي حزمة أصلية مستقبلية محول توزيع خفيفاً يتضمن نسخاً أو روابط ذات إصدارات وملفات بيان مولدة وفحوص توافق؛ وتبقى تعليمات المجال الأساسية في هذا المستودع.

## الأمان والحدود

- عمليات MCP المحلية للقراءة فقط افتراضياً؛ إنشاء التقرير يكتب ملفاً محلياً.
- مدقق الأوامر استرشادي ولا يحل محل نظام صلاحيات Claude Code أو عزل shell.
- لا يمنح هذا الخادم وصولاً مباشراً إلى حسابات Google Ads أو Meta Ads أو OpenAI Ads. اربط مزوداً خارجياً مصرحاً به على حدة واتبع بوابات الموافقة الخاصة به.
- احفظ الرموز في إعداد المستخدم المحلي أو `.env` مستثنى من Git، وليس في ملفات MCP الخاصة بالمشروع أو المحادثات.

راجع [استراتيجية تكامل وكلاء البرمجة](agent-hosts.ar.md) و[دليل Codex](codex.ar.md) و[Runtime SDK](../architecture/runtime-sdk.ar.md).
