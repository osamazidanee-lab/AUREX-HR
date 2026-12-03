"""لغة الواجهة: عربي (افتراضي) أو إنجليزي.
المرحلة الحالية تُترجم الإطار العام (العنوان، الشريط العلوي، عناوين الأقسام والمجموعات، شاشات الدخول
والتفعيل وأول تشغيل). الشاشات الداخلية لكل قسم (الجداول والحوارات التفصيلية) تبقى بالعربية حالياً
وستُضاف تدريجياً لنفس القاموس دون أي تغيير في الكود الذي يستعمل T().
الاستعمال: من zkdesk import i18n ثم i18n.T("النص العربي الأصلي") في أي مكان بدل كتابة النص مباشرة.
"""
import os

_PATH = os.path.join(os.environ.get("ZK_DESK_DIR") or os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~/.local/share"), "ZKAttendancePro4"), "lang.txt")


def get_lang():
    try:
        v = open(_PATH, encoding="utf-8").read().strip()
        return v if v in ("ar", "en") else "ar"
    except OSError:
        return "ar"


def set_lang(v):
    v = "en" if v == "en" else "ar"
    os.makedirs(os.path.dirname(_PATH), exist_ok=True)
    tmp = _PATH + ".tmp"
    open(tmp, "w", encoding="utf-8").write(v)
    os.replace(tmp, _PATH)
    return v


def T(ar, lang=None):
    """يرجع النص الإنجليزي إن كانت اللغة الحالية (أو lang المُمرَّرة) إنجليزية وله ترجمة، وإلا يرجع النص العربي كما هو (لا ينهار أبداً)."""
    lang = lang or get_lang()
    if lang != "en":
        return ar
    return STRINGS.get(ar, ar)


STRINGS = {
    # الشريط العلوي والعناصر العامة
    "  الرئيسية": "  Home",
    "الرئيسية": "Home",
    "العودة للشاشة الرئيسية": "Back to home",
    "نسخ احتياطي واسترجاع": "Backup & restore",
    "الوقت والتاريخ الآن": "Current time & date",
    "  نسخة": "  Backup",
    "👤 %s": "👤 %s",
    "تغيير اللغة / Switch language": "تغيير اللغة / Switch language",
    # مجموعات الشاشة الرئيسية
    "👥 الموارد البشرية": "👥 Human Resources",
    "🕒 الحضور والبصمة": "🕒 Attendance & Devices",
    "💰 الرواتب": "💰 Payroll",
    "🛡 الإدارة": "🛡 Administration",
    # عناوين الأقسام ووصفها
    "الموظفون": "Employees", "الملفات والرواتب": "Files & salaries",
    "الأقسام": "Departments", "هيكل الشركة": "Company structure",
    "الورديات والتناوب": "Shifts & rotation", "ثابت أو تناوب": "Fixed or rotating",
    "الإجازات": "Leaves", "طلبات وأرصدة": "Requests & balances",
    "السلف والقروض": "Loans & advances", "أقساط تلقائية": "Automatic installments",
    "مكافآت وإضافي": "Bonuses & overtime", "إضافي بسعر مستقل": "Overtime at its own rate",
    "أجهزة البصمة": "Fingerprint devices", "سحب وإرسال": "Pull & push",
    "الحضور والتقارير": "Attendance & reports", "تأخير وغياب": "Lateness & absence",
    "كشف الرواتب": "Payroll", "قسائم وتصدير": "Payslips & export",
    "قواعد الرواتب": "Payroll rules", "تأمين وضريبة ورصيد": "Insurance, tax & balance",
    "المستخدمون": "Users", "الصلاحيات": "Permissions",
    "سجل التدقيق": "Audit log", "من فعل ماذا": "Who did what",
    "الترخيص": "License", "معلومات الجهاز": "Device info",
    "ربط الجوال": "Mobile link", "تطبيق OZ_HR Mobile": "OZ_HR Mobile app",
    "تقارير آلية": "Automatic reports", "تيليجرام وسحب تلقائي": "Telegram & auto-pull",
    "النسخ الاحتياطي": "Backup", "حفظ واسترجاع مشفّر": "Encrypted save & restore",
    "دليل الاستخدام": "User guide", "شرح كل شيء": "Explains everything",
    "التحديث": "Update", "تحديث البرنامج تلقائياً": "Update the app automatically",
    # الدخول وأول تشغيل
    "تسجيل الدخول": "Sign in", "إنشاء حساب المدير": "Create admin account",
    "البرنامج مقفل - أدخل كلمة السر": "App locked - enter password",
    "اسم المستخدم": "Username", "كلمة السر": "Password", "دخول": "Sign in", "إلغاء": "Cancel",
    "كلمة سر قاعدة البيانات": "Database password",
    # أزرار إجراءات متكررة عبر شاشات البرنامج (عبر دالة btn المشتركة)
    "إضافة": "Add", "توليد": "Generate", "حذف": "Delete",
    "➕ بصمة يدوية": "➕ Manual punch", "💾 حفظ": "💾 Save",
    "📤 تصدير": "📤 Export", "🔄 تحديث": "🔄 Refresh", "🧾 قسيمة الراتب": "🧾 Payslip",
    # أزرار صناديق الحوار المعيارية (دالة ar()) ورسائل التأكيد (say/ask)
    "موافق": "OK", "حفظ": "Save", "إغلاق": "Close", "تأكيد": "Confirm",
    # عناوين وتلميحات شاشات البرنامج الداخلية (دالة head() عبر كل صفحة)
    "لوحة التحكم": "Dashboard",
    "نظرة سريعة على حضور اليوم والأجهزة": "A quick look at today's attendance and devices",
    "إضافة وتعديل وتعطيل الموظفين — الهاتف والهوية والأجور مشفّرة": "Add, edit and disable employees — phone, ID and wages are encrypted",
    "أجهزة ZKTeco على الشبكة: اختبار الاتصال، سحب الحضور والمستخدمين، إرسال الموظفين، ضبط الوقت":
        "ZKTeco devices on the network: test the connection, pull attendance and users, push employees, set the time",
    "اختر الشهر وموظفاً (أو الكل) — تأخير، غياب، ساعات، إضافي، وتصدير Excel / PDF":
        "Pick a month and an employee (or all) — lateness, absence, hours, overtime, and Excel / PDF export",
    "بالساعة: الساعات × الأجر | شهري: الأساسي − خصم الغياب — يضاف الإضافي (بسعره الخاص إن وُجد) والبدلات والمكافآت، ويُخصم الخصومات والسلفة والتأمين والضريبة":
        "Hourly: hours × rate | Monthly: base − absence deduction — overtime (at its own rate if set), allowances and bonuses are added, while deductions, loans, insurance and tax are subtracted",
    "طلبات الإجازة واعتمادها — المعتمدة لا تُحسب غياباً، وبدون الراتب تُخصم للشهري":
        "Leave requests and their approval — approved leave doesn't count as absence, and unpaid leave is deducted for monthly staff",
    "تُخصم الأقساط تلقائياً من كشف الرواتب كل شهر حتى السداد":
        "Installments are deducted automatically from payroll every month until paid off",
    "المكافآت والخصومات والإضافي": "Bonuses, deductions & overtime",
    "ساعات إضافية يدوية بسعر مستقل عن الراتب، ومكافآت وخصومات تدخل كشف الشهر تلقائياً":
        "Manual overtime hours at a rate independent of salary, with bonuses and deductions entering the monthly payroll automatically",
    "المستخدمون والصلاحيات": "Users & permissions",
    "حدّد لكل مستخدم ما يستطيع فعله وما لا يستطيع — الأزرار والصفحات تُقفل تلقائياً":
        "Set what each user can and can't do — buttons and pages lock automatically",
    "من فعل ماذا ومتى — آخر 300 عملية": "Who did what and when — the last 300 actions",
    "قواعد الرواتب والإجازات": "Payroll & leave rules",
    "تُطبَّق على كل كشوف الرواتب": "Applied to every payroll run",
    "النسخ الاحتياطي والإعدادات": "Backup & settings",
    "نسخ مشفّر بكلمة سر، استرجاع، نسخ تلقائي وقفل عند عدم النشاط":
        "Password-encrypted backup, restore, automatic backups and lock on inactivity",
    "شرح كل أقسام البرنامج خطوة بخطوة": "Explains every part of the app step by step",
    "التقارير الآلية والسحب التلقائي": "Automatic reports & auto-pull",
    "تقرير حضور بجدول على تيليجرام + سحب البصمات تلقائياً + تنبيه انقطاع الجهاز":
        "Scheduled attendance report on Telegram + automatic punch pulling + device-disconnect alert",
    "تطبيق OZ_HR Mobile: اتصال مشفّر مباشر بهذا الكمبيوتر بكود لمرة واحدة":
        "OZ_HR Mobile app: an encrypted direct connection to this computer with a one-time code",
    "فحص نسخة جديدة من OZ_HR وتثبيتها": "Check for a new OZ_HR version and install it",
    "مركز المساعدة": "Help center",
    "فيديوهات قصيرة لكل خطوة، ونص الشرح كاملاً": "Short videos for every step, plus the full written guide",
    # شجرة التربيط (حالة الاتصال)
    "شجرة التربيط": "Connection tree",
    "حالة اتصال كل شيء ببعضه": "How everything is connected",
    "حالة اتصال كل جزء من البرنامج ببعضه، بنظرة واحدة": "The connection status of every part of the app, at a glance",
    "🔄 فحص الاتصال الآن": "🔄 Check connections now",
    "قاعدة البيانات": "Database",
    "متصلة (البرنامج مفتوح ويعمل عليها الآن)": "Connected (the app is open and using it right now)",
    "متصلة": "Connected",
    "الترخيص": "License",
    "نشط — حتى %s": "Active — until %s",
    "دائم": "Permanent",
    "غير مفعّل": "Not activated",
    "أجهزة البصمة": "Fingerprint devices",
    "لا يوجد جهاز مضاف بعد": "No device added yet",
    "جهاز: %s": "Device: %s",
    "آخر سحب": "Last pull",
    "لم يُسحب بعد": "Not pulled yet",
    "محلي": "local",
    "ربط الجوال": "Mobile link",
    "يعمل على %s — %d جهاز مرتبط": "Running on %s — %d device(s) linked",
    "مفعّل في الإعدادات لكن الخادم متوقف": "Enabled in settings but the server isn't running",
    "تقارير تيليجرام": "Telegram reports",
    "مضبوط، لا يوجد خطأ مسجّل": "Configured, no error recorded",
    "غير مضبوط": "Not configured",
    "نسخة البرنامج": "App version",
}
