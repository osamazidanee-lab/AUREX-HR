# ZK Attendance Pro + ZK License Manager
Osama Zidan - IT & Communication Technology

- `manager/`  : برنامج التفعيل (للمالك فقط)
- `program/`  : برنامج الحضور والبصمة (للعملاء)
- بعد كل push أو تشغيل يدوي (Actions ← Build Windows installers) تُبنى ملفات `.exe` على خوادم GitHub وتجدها في Artifacts.

## أول مرة
1. شغّل الـ Workflow؛ نزّل `ZKLicenseManager_Setup` وثبّته، واختر كلمة السر (يُنشأ مفتاحك الخاص على جهازك فقط).
2. من المدير: الإعدادات ← المفتاح العام ← انسخه، وأنشئ ملف `public_key.txt` في جذر المستودع وألصقه فيه (المفتاح العام ليس سراً).
3. شغّل الـ Workflow مرة أخرى؛ نزّل `ZKAttendance_Setup` للعملاء.
لا ترفع المفتاح الخاص ولا كلمة السر إلى GitHub أبداً.
