# نظرة عامة على معمارية النظام

<span class="status-badge status-implemented">التنفيذ الحالي</span>

يستخدم Agent-Marketer نواة `MarketingRuntime` مشتركة تتصل بها واجهات MCP وCLI وHTTP/SDK. يوجّه كل وكيل إلى المهارات والأدوات ذاتها، بينما تتولى طبقة Runtime ضوابط الأمان والموافقة. حزم الوكلاء الخاصة بالمضيف محولات اختيارية ولا تنسخ منطق المجال.

```mermaid
flowchart LR
    Hosts["Codex / Claude Code / MCP / CI"] --> Adapter["MCP / CLI / HTTP"]
    Adapter --> Runtime["MarketingRuntime"]
    Runtime --> Skills["SkillsRegistry + .agents/skills"]
    Runtime --> Services["SEO / Prospecting / Reports / Safety"]
    Services --> Workspace["SQLite and local artifacts"]
    Services --> Providers["Separately configured external providers"]
```

راجع [استراتيجية تكامل وكلاء البرمجة](../integrations/agent-hosts.ar.md) لاختيار الواجهة المناسبة.

يوضح المخطط حدود المكونات المنشورة، ولا يعني اكتمال نظام تشغيل للوكلاء. يظل تنسيق التشغيلات الدائم وسجل الموصلات الشامل وخدمة السياسات/التدقيق الدائمة ضمن الخارطة.
