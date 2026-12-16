# جسر OAuth الموحّد للوكالات (`OAuth Bridge`)

يتيح هذا الجسر لأي وكالة تشغيل `Agent-Marketer` محلياً مع استخدام نطاق `HTTPS` ثابت ومعتمد في Google Cloud Console وMeta Developers.

## كيف يعمل بأمان؟
1. يُرفع ملف [`callback.php`](callback.php) على نطاق الوكالة تحت المسارين:
   - `https://<your-agency-domain>/auth/google/callback`
   - `https://<your-agency-domain>/auth/meta/callback`
2. في لوحة `Agent-Marketer` المحلية (**النظام ← الوكالة والجسر**)، يُضبط:
   - `AGENCY_NAME`: اسم الوكالة الظاهر في الواجهة.
   - `OAUTH_BRIDGE_BASE_URL`: مثل `https://your-agency.com`.
3. عند ضغط **`ربط عبر OAuth`**، يُوجَّه المستخدم لشاشة موافقة Google/Meta، ثم يعيد الجسر تمرير `code` و`state` مباشرة إلى `http://127.0.0.1:<port>` دون حفظ أي أسرار أو توكنات على خادم الويب.
