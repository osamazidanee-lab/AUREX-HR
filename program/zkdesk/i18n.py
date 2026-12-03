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
}
