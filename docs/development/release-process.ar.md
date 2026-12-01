# عملية الإصدار ومزامنة GitHub Wiki الاختيارية

<span class="status-badge status-implemented">IMPLEMENTED</span>
<span class="status-badge status-manual">MANUAL WORKFLOW</span>

تتزامن إصدارات الكود عبر `VERSION` و`CHANGELOG.md` و`ROADMAP.md` و`status.md`، بينما تُنشر صفحات التوثيق تلقائياً عبر GitHub Pages (`.github/workflows/docs.yml`). وإذا رغبت في مزامنة اختيارية مع **GitHub Wiki**، يتم ذلك يدوياً عبر استنساخ `Agent-Marketer.wiki.git` ومراجعة الفروقات قبل الدفع دون استبدال تلقائي.
