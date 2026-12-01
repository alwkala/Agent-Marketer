# إدارة المفاتيح وبيانات الاعتماد

<span class="status-badge status-implemented">IMPLEMENTED</span>

يُمنع حفظ `.env` أو ملفات `client_secret*.json` أو روابط `?token=` داخل الملفات المتتبَّعة؛ وتُحفظ محلياً فقط في `~/.gemini/config/mcp_config.json` أو `.env` غير المتتبَّع.
