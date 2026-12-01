# الإعدادات والتكوين

<span class="status-badge status-implemented">IMPLEMENTED</span>

## متغيرات البيئة (`.env`)

انسخ `.env.example` إلى `.env` ولا ترفع `.env` إلى Git أبداً:
- `LLAMA_CPP_BASE_URL`: خادم الذكاء الاصطناعي المحلي (افتراضياً `http://localhost:8080`).
- `GOOGLE_CLOUD_PROJECT` و`GOOGLE_ADS_MCP_TOOLS_CONFIG`: إعدادات خادم `google-ads-mcp`.
- `PIPEBOARD_API_TOKEN`: اختياري لتجاوز OAuth عند الحاجة.

## تخصيص القطاعات والأسواق (`config/vertical_preset.yaml`)

يمكنك تعديل الدول والفئات المستهدفة داخل `config/vertical_preset.yaml` لتناسب أي نموذج أعمال دون تعديل كود بايثون.
