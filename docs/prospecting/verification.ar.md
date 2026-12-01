# التحقق الحي من الكيانات

<span class="status-badge status-implemented">IMPLEMENTED</span>

يقوم `tools/prospect_pipeline.py --verify` بفحص استجابة HTTP الحية وتسجيل `http_status` و`final_url` وعدد المحاولات في قاعدة `SQLite` مع فصل أعطال الشبكة عن الرفض الفعلي.
