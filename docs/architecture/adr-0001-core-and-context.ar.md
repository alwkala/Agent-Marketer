# القرار المعماري ADR-0001: النواة وهندسة السياق والتدقيق المنقّح

<span class="status-badge status-implemented">IMPLEMENTED</span>

## السياق
مع توسع Agent-Marketer عبر واجهات متعددة (`CLI`، `HTTP Sidecar`، `MCP`، وواجهات `TUI`/سطح المكتب مستقبلاً)، يؤدي تحميل ملفات المهارات والمراجع كاملةً دفعة واحدة إلى تضخم نافذة السياق، كما يشكّل تسجيل الأحداث دون تنقيح خطراً لتسريب مفاتيح الاعتماد.

## القرار المعماري
1. **التحميل التدريجي في `SkillsRegistry`:** توفير `list_references(slug)` و`get_context_pack(slug, include_content=False)` لقراءة البيانات الوصفية وقائمة المراجع أولاً دون تحميل النصوص الكاملة إلا عند الطلب.
2. **سجل تدقيق محلي منقّح (`AuditLogger`):** اعتراض `WorkspaceContext.emit(...)` داخل `MarketingRuntime` لحفظ أحداث دورة الحياة بصيغة `JSONL` داخل `<workspace_dir>/audit/runtime_audit.jsonl` مع تنقيح تلقائي لأي رموز سرية أو حقول حساسة.
3. **أغلفة CLI موحّدة:** دعم `--format json|table` و`--version` وأوامر `prospects query` و`reports render` و`audit tail|summary`، وتحويل استثناءات التشغيل إلى أغلفة JSON مهيكلة.
