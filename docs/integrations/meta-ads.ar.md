# تكامل Meta Ads

<span class="status-badge status-external">EXTERNAL INTEGRATION</span>

تُدار حملات Meta Ads (`Facebook & Instagram`) عبر:

1. **خادم Meta Ads MCP الرسمي (`meta-ads` → `https://mcp.facebook.com/ads`):** خادم Streamable HTTP مستضاف لدى Meta يدعم مصادقة `Facebook Login for Business` OAuth 2.0 أو تمرير `Bearer` محلياً داخل `~/.gemini/config/mcp_config.json` (رمز مستخدم أو رمز System User بدور **Employee**؛ رموز System User بدور Admin غير مدعومة). الخادم المرافق: **`whatsapp-business-tools`** (`https://mcp.facebook.com/whatsapp_business_tools`) لإعداد WABA وأرقام Cloud API والقوالب وWebhooks.
2. **التحليل للقراءة فقط (`adspirer-analytics`):** عبر `meta_ads_analytics` وتدقيق التتبع.
3. **البديل للقراءة والكتابة (`pipeboard-ads`):** عبر أدوات `meta_ads_*` عند عدم مصادقة `meta-ads`.

التزم دائماً بالفحص القرائي أولاً، ومراجعة عملة الحساب والمنطقة الزمنية، وفصل محادثات الرسائل عن مبيعات البكسل، واحترام **Ads MCP Server Rules**، والإبقاء على حالة `PAUSED` افتراضياً عند إنشاء أي حملة. يُحظر حفظ رموز Meta (`EAA...`) أو `Bearer` داخل الملفات المتتبعة؛ حيث يتولى `ci-security.yml` و`safety.py` و`audit.py` الكشف والحجب التلقائي.
