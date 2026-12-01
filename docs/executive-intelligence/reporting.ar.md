# التقارير التنفيذية

<span class="status-badge status-implemented">IMPLEMENTED</span>

## المسار المتكامل 5: بيانات الحملات ← مؤشرات الأعمال ← التقرير التنفيذي ← خطة العمل

```mermaid
flowchart LR
    D["بيانات الإعلانات أو SQLite"] --> N["توحيد العملة وفترة الإسناد"]
    N --> K["تكييف المؤشرات حسب نموذج الأعمال"]
    K --> H["QAHERA-PRINT-001 A4 HTML + Markdown"]
    K --> DC["doc-craft (.pdf, .docx, .pptx)"]
```

- يلتزم كل تقرير بمعيار `GEMINI.md` (ذكر العملة، النطاق الزمني الدقيق، نافذة الإسناد، والفصل بين القراءة والتعديل).
