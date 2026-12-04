"""نوافذ PySide6: تشغيل ← كود قاعدة البيانات ← SQL Server ← تفعيل ← دخول ← النافذة الرئيسية."""
import os, sys, json, urllib.parse
from PySide6.QtCore import QEasingCurve, QEvent, QPoint, QPropertyAnimation, QRect, QSize, Qt, QThread, QTimer, QUrl, Signal
from PySide6.QtGui import QIcon, QDesktopServices, QFont
from PySide6.QtWidgets import (QApplication, QCheckBox, QDialog, QDialogButtonBox, QFormLayout, QFrame, QHBoxLayout, QLabel, QLayout, QLineEdit, QListWidget, QListWidgetItem,
                               QGraphicsOpacityEffect, QMainWindow, QMessageBox, QPlainTextEdit, QProgressBar, QPushButton, QScrollArea, QSizePolicy, QStackedWidget, QVBoxLayout, QWidget)
from zkapp import license as lic, licformat as lf, security
from zkapp.config import DATA_DIR
from .. import backup, crypto, dbpass, schema, sqlsrv, vault
from .. import i18n
from ..i18n import T
from ..licensing import Licensing
from ..repo import Repo
from .. import perms
from . import hr_pages as hr, pages, sys_pages, theme
from .. import automation
from .bg import AnimatedBackground, GlassTile
from .pages import EmployeeDialog, fit_window, rtl_form

VERSION = "5.3.30"

CONN_FILE = os.path.join(os.environ.get("ZK_DESK_DIR") or os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~/.local/share"), "ZKAttendancePro4"), "conn.json")
DBKEY_FILE = os.path.join(os.path.dirname(CONN_FILE), "dbkey.json")
DEFAULT_SERVER = r".\SQLEXPRESS"


def ar(bb):
    """أزرار عربية بدل Cancel/OK/Save."""
    for std, text in ((QDialogButtonBox.Ok, "موافق"), (QDialogButtonBox.Cancel, "إلغاء"), (QDialogButtonBox.Save, "حفظ")):
        b = bb.button(std)
        if b:
            b.setText(text)
    return bb


def msg(parent, title, text, error=False):
    (QMessageBox.warning if error else QMessageBox.information)(parent, title, text)


# ------------------------------------------------------------------ مربعات حوار
class UnlockDialog(QDialog):
    """فتح قاعدة البيانات بكلمة السر. أول مرة: تحديد كلمة السر (وخادم SQL Server)."""
    MAX_FAILS = 5

    def __init__(self, first, db_path=None):
        super().__init__()
        self.first, self.fails = first, 0
        self.setWindowTitle("OZ_HR - " + (T("إنشاء قاعدة البيانات") if first else T("فتح قاعدة البيانات")))
        fit_window(self, 480, 300, margin=24, min_w=0, min_h=0)
        v = QVBoxLayout(self); v.addWidget(brand_label(200))
        v.addWidget(QLabel(("هذا أول تشغيل: اختر <b>كلمة سر لقاعدة البيانات</b>. ستُطلب عند كل فتح للبرنامج، ولا يمكن استرجاعها إن نُسيت." if first
                            else "أدخل كلمة سر قاعدة البيانات لفتح البرنامج.")))
        f = rtl_form(QFormLayout()); self.pw, self.pw2, self.server = QLineEdit(), QLineEdit(), QLineEdit(DEFAULT_SERVER)
        for w in (self.pw, self.pw2):
            w.setEchoMode(QLineEdit.Password)
        f.addRow("كلمة سر قاعدة البيانات", self.pw)
        if first:
            f.addRow("تأكيد كلمة السر", self.pw2); f.addRow("خادم SQL Server", self.server)
        v.addLayout(f)
        self.remember_pw = QCheckBox("تذكّر كلمة السر على هذا الجهاز (لن تُطلب عند كل فتح)")
        if vault.supported():
            # افتراضياً مفعّلة: أغلب الأجهزة التي يُنزَّل عليها البرنامج جهاز شخصي واحد لموظف واحد، فتذكّر كلمة
            # السر هو الخيار الأنسب لمعظم المستخدمين. تبقى اختيارية ويقدر أي مستخدم يلغي تفعيلها متى شاء.
            self.remember_pw.setChecked(True)
            v.addWidget(self.remember_pw)
            hint = QLabel("⚠️ أي شخص يدخل حساب ويندوز الحالي سيفتح البرنامج تلقائياً بلا كلمة سر."); hint.setWordWrap(True); hint.setObjectName("hint")
            v.addWidget(hint)
            if not first:
                saved = vault.recall("dbpass")
                if saved:
                    self.pw.setText(saved)
        self.err = QLabel(""); self.err.setStyleSheet("color:#dc2626"); v.addWidget(self.err)
        bb = ar(QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)); bb.accepted.connect(self.accept); bb.rejected.connect(self.reject); v.addWidget(bb)
        self.pw.setFocus()


class ActivateDialog(QDialog):
    """كود تفعيل واحد: يُلصق من الحافظة (أو الرسالة كاملة) ويعمل مرة واحدة."""
    def __init__(self, lc, reason=""):
        super().__init__()
        self.lc = lc
        self.setWindowTitle(T("تفعيل البرنامج"))
        fit_window(self, 560, 520, margin=24, min_w=0, min_h=0)
        v = QVBoxLayout(self); v.addWidget(brand_label(200))
        row = QHBoxLayout(); self.mid = QLabel("رقم الجهاز:  <b>%s</b>" % lic.machine_id()); self.mid.setTextInteractionFlags(Qt.TextSelectableByMouse); row.addWidget(self.mid, 1)
        cp = QPushButton("نسخ رقم الجهاز"); cp.clicked.connect(lambda: QApplication.clipboard().setText(lic.machine_id())); row.addWidget(cp); v.addLayout(row)
        if reason:
            v.addWidget(QLabel("<span style='color:#dc2626'>%s</span>" % reason))
        v.addWidget(QLabel("1) اطلب الكود من المالك عبر تيليجرام أو البريد.   2) انسخ الرسالة التي تصلك.   3) اضغط «لصق من الحافظة» ثم «تفعيل»."))
        r2 = QHBoxLayout()
        for text, fn in (("طلب الكود عبر تيليجرام", self.tg), ("طلب الكود بالبريد", self.mail), ("📋 لصق من الحافظة", self.paste)):
            b = QPushButton(text); b.clicked.connect(fn); r2.addWidget(b)
        v.addLayout(r2)
        self.code = QPlainTextEdit(); self.code.setPlaceholderText("الصق كود التفعيل أو الرسالة كاملة هنا"); v.addWidget(self.code)
        bb = ar(QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)); bb.button(QDialogButtonBox.Ok).setText("تفعيل"); bb.accepted.connect(self.go); bb.rejected.connect(self.reject); v.addWidget(bb)

    def paste(self):
        self.code.setPlainText(QApplication.clipboard().text())

    def mail(self):
        to = lic.owner_email()
        if not to:
            return msg(self, "البريد", "لم يُضبط بريد المالك في هذه النسخة.", True)
        QDesktopServices.openUrl(QUrl(lf.mailto(to, "طلب تفعيل OZ_HR", lf.build_request("", "", "", lic.machine_id()))))

    def tg(self):
        bot = lic.telegram_bot()
        if not bot:
            return msg(self, "تيليجرام", "لم يُضبط بوت تيليجرام في هذه النسخة.", True)
        QDesktopServices.openUrl(QUrl("https://t.me/%s?start=%s" % (bot, lic.machine_id().replace("-", ""))))

    def go(self):
        if not self.code.toPlainText().strip():
            self.paste()
        ok, m = self.lc.activate(self.code.toPlainText())
        if ok:
            self.accept()
        else:
            msg(self, "التفعيل", m, True)


class BackupPwDialog(QDialog):
    """أول تسجيل دخول: اختيار كلمة سر النسخ الاحتياطي (تُستعمل لكل نسخة)."""
    def __init__(self):
        super().__init__()
        self.setWindowTitle(T("كلمة سر النسخ الاحتياطي")); fit_window(self, 460, 240, margin=24, min_w=0, min_h=0)
        v = QVBoxLayout(self)
        v.addWidget(QLabel("اختر <b>كلمة سر للنسخ الاحتياطي</b>. كل نسخة احتياطية تُشفَّر بها، وتُطلب عند الاسترجاع. احفظها في مكان آمن."))
        f = rtl_form(QFormLayout()); self.a, self.b = QLineEdit(), QLineEdit()
        for w in (self.a, self.b):
            w.setEchoMode(QLineEdit.Password)
        f.addRow("كلمة السر", self.a); f.addRow("تأكيد", self.b); v.addLayout(f)
        bb = ar(QDialogButtonBox(QDialogButtonBox.Ok)); bb.accepted.connect(self.go); v.addWidget(bb)

    def go(self):
        if len(self.a.text()) < 4 or self.a.text() != self.b.text():
            return msg(self, "خطأ", "كلمتا السر غير متطابقتين أو أقل من 4 أحرف", True)
        self.accept()

    def reject(self):                       # لا يمكن تجاوزها
        pass


class LoginDialog(QDialog):
    MAX_FAILS = 5

    def __init__(self, repo_db, first, lock_user=None):
        super().__init__()
        self.db, self.first, self.user, self.fails = repo_db, first, None, 0
        self.setWindowTitle(T("إنشاء حساب المدير") if first else (T("البرنامج مقفل - أدخل كلمة السر") if lock_user else T("تسجيل الدخول")))
        f = rtl_form(QFormLayout(self)); f.addRow(brand_label(190))
        self.fn, self.u, self.p, self.p2 = QLineEdit(), QLineEdit(), QLineEdit(), QLineEdit()
        for w in (self.p, self.p2):
            w.setEchoMode(QLineEdit.Password)
        if first:
            f.addRow("الاسم الكامل", self.fn)
        f.addRow("اسم المستخدم", self.u); f.addRow("كلمة السر", self.p)
        if lock_user:
            self.u.setText(lock_user); self.u.setReadOnly(True)
        if first:
            f.addRow("تأكيد كلمة السر", self.p2)
        self.remember = QCheckBox("تذكّر اسم المستخدم وكلمة السر على هذا الجهاز")
        if vault.supported() and not first:
            # افتراضياً مفعّلة لنفس السبب: الجهاز شخصي غالباً، فتذكّر بيانات الدخول أنسب لمعظم المستخدمين،
            # ويقدر أي مستخدم يلغي تفعيلها.
            self.remember.setChecked(True)
            f.addRow(self.remember)
            hint = QLabel("⚠️ أي شخص يدخل حساب ويندوز الحالي سيدخل بهذا الحساب تلقائياً."); hint.setWordWrap(True); hint.setObjectName("hint")
            f.addRow(hint)
            su, sp = vault.recall("login_user"), vault.recall("login_pass")
            if su and (not lock_user or lock_user == su):
                if not lock_user:
                    self.u.setText(su)
                if sp:
                    self.p.setText(sp)
        bb = ar(QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)); bb.accepted.connect(self.go); bb.rejected.connect(self.reject); f.addRow(bb)

    def go(self):
        from datetime import datetime
        u, p = self.u.text().strip().lower(), self.p.text()
        if self.first:
            if p != self.p2.text():
                return msg(self, "خطأ", "كلمتا السر غير متطابقتين", True)
            bad = security.strong_enough(p, u)
            if bad or not u:
                return msg(self, "خطأ", bad or "اسم المستخدم مطلوب", True)
            self.db.insert("users", {"username": u, "full_name": self.fn.text().strip(), "pass_hash": security.hash_pw(p), "role": "admin", "perms": "*",
                                     "created": datetime.now().strftime("%Y-%m-%d %H:%M")})
        r = self.db.one("SELECT * FROM users WHERE username=? AND active=1", (u,))
        if not r or not security.check_pw(p, r["pass_hash"]):
            self.fails += 1
            try:
                self.db.insert("audit", {"ts": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "usr": u, "what": "محاولة دخول فاشلة"})
            except Exception:
                pass
            if self.fails >= self.MAX_FAILS:
                msg(self, "تم القفل", "محاولات كثيرة خاطئة. أُغلق البرنامج.", True); return self.reject()
            return msg(self, "خطأ", "بيانات الدخول غير صحيحة (المحاولة %d من %d)" % (self.fails, self.MAX_FAILS), True)
        self.user = r
        try:
            now = datetime.now().strftime("%Y-%m-%d %H:%M")
            self.db.x("UPDATE users SET last_login=? WHERE id=?", (now, r["id"])); self.db.insert("audit", {"ts": now + ":00", "usr": u, "what": "تسجيل دخول"})
        except Exception:
            pass
        if vault.supported() and not self.first:
            if self.remember.isChecked():
                vault.remember("login_user", u); vault.remember("login_pass", p)
            else:
                vault.forget("login_user"); vault.forget("login_pass")
        self.accept()


def _oz_pixmap(which="LOGO_PNG_B64"):
    import base64
    from PySide6.QtGui import QPixmap
    from . import oz_brand
    pm = QPixmap(); pm.loadFromData(base64.b64decode(getattr(oz_brand, which))); return pm


def brand_label(width=150):
    """شعار OZ_HR (PNG شفاف) بحجم الواجهة."""
    pm = _oz_pixmap()
    l = QLabel(); l.setPixmap(pm.scaledToWidth(int(width * 1.5), Qt.SmoothTransformation)); l.setAlignment(Qt.AlignCenter)
    l.setStyleSheet("background:transparent;padding:4px"); return l


class LicensePage(pages.Page):
    def __init__(self, repo, lc):
        super().__init__(repo, lc, "الترخيص", "معلومات ترخيص هذا الجهاز")
        i = lc.info or {}
        feats = "، ".join(dict(lf.FEATURES).get(k, k) for k in i.get("features", [])) or "—"
        mx = lc.limits()
        f = QFrame(); f.setObjectName("card"); v = QVBoxLayout(f)
        w = QLabel("<table cellpadding='6'><tr><td>رقم الجهاز</td><td><b>%s</b></td></tr><tr><td>المرخّص له</td><td><b>%s</b></td></tr><tr><td>الانتهاء</td><td>%s</td></tr>"
                   "<tr><td>الميزات</td><td>%s</td></tr><tr><td>حد الموظفين / الأجهزة</td><td>%s / %s</td></tr><tr><td>رقم الكود (تسلسلي)</td><td><b>%s</b></td></tr><tr><td>بصمة مفتاح البرنامج</td><td><b>%s</b></td></tr></table>" %
                   (lic.machine_id(), i.get("name", ""), i.get("exp") or "دائم", feats, mx[0] or "بلا حد", mx[1] or "بلا حد", i.get("serial", ""), lf.pub_key_id(lic._pub()) if lic._pub() else "—"))
        w.setTextFormat(Qt.RichText); w.setWordWrap(True); v.addWidget(w); self.v.addWidget(f); self.v.addStretch()


# مفتاح القسم: (العنوان، الأيقونة، لونا الشارة، الصلاحية، الوصف)
SECTIONS = {
    "employees": ("الموظفون", "emp", "#3b82f6", "#8b5cf6", "employees", "الملفات والرواتب"),
    "departments": ("الأقسام", "dept", "#6366f1", "#d946ef", "departments", "هيكل الشركة"),
    "shifts": ("الورديات والتناوب", "shift", "#0ea5e9", "#6366f1", "shifts", "ثابت أو تناوب"),
    "leaves": ("الإجازات", "leave", "#14b8a6", "#22c55e", "leaves", "طلبات وأرصدة"),
    "loans": ("السلف والقروض", "wallet", "#f59e0b", "#ef4444", "loans", "أقساط تلقائية"),
    "adjust": ("مكافآت وإضافي", "gift", "#ec4899", "#f97316", "adjust", "إضافي بسعر مستقل"),
    "devices": ("أجهزة البصمة", "device", "#06b6d4", "#3b82f6", "devices", "سحب وإرسال"),
    "doors": ("بوابات الدخول", "lock", "#64748b", "#334155", "devices", "فتح الأبواب فقط — بلا ارتباط بالدوام"),
    "reports": ("الحضور والتقارير", "chart", "#8b5cf6", "#3b82f6", "reports", "تأخير وغياب"),
    "payroll": ("كشف الرواتب", "money", "#10b981", "#22d3ee", "payroll", "قسائم وتصدير"),
    "rules": ("قواعد الرواتب", "settings", "#64748b", "#6366f1", "payroll.rules", "تأمين وضريبة ورصيد"),
    "users": ("المستخدمون", "shield", "#d946ef", "#6366f1", "users", "الصلاحيات"),
    "audit": ("سجل التدقيق", "list", "#0ea5e9", "#a78bfa", "audit", "من فعل ماذا"),
    "license": ("الترخيص", "key", "#f59e0b", "#ec4899", "license", "معلومات الجهاز"),
    "mobile": ("ربط الجوال", "device", "#8b5cf6", "#22c55e", "automation", "تطبيق OZ_HR Mobile"),
    "auto": ("تقارير آلية", "telegram", "#0ea5e9", "#22c55e", "automation", "تيليجرام وسحب تلقائي"),
    "backup": ("النسخ الاحتياطي", "db", "#10b981", "#0ea5e9", "backup", "حفظ واسترجاع مشفّر"),
    "guide": ("دليل الاستخدام", "list", "#6366f1", "#06b6d4", "guide", "شرح كل شيء"),
    "update": ("التحديث", "db", "#22c55e", "#0ea5e9", "backup", "تحديث البرنامج تلقائياً"),
    "help": ("مركز المساعدة", "list", "#f97316", "#ec4899", "guide", "فيديوهات قصيرة لكل خطوة"),
    "status": ("شجرة التربيط", "chart", "#0ea5e9", "#10b981", "license", "حالة اتصال كل شيء ببعضه"),
}
GROUPS = [("👥 الموارد البشرية", ("employees", "departments", "shifts", "leaves", "loans", "adjust")), ("🕒 الحضور والبصمة", ("devices", "doors", "reports", "auto", "mobile")),
          ("💰 الرواتب", ("payroll", "rules")), ("🛡 الإدارة", ("users", "audit", "backup", "license", "status", "guide", "update", "help"))]


class FlowLayout(QLayout):
    """تخطيط يصفّ عناصره أفقياً ويلتف تلقائياً لسطر جديد كل ما نفد العرض المتاح — بدل صفّ واحد ثابت يفيض
    عن الشاشة أو صفّين ثابتين بعدد محدّد سلفاً. بهيك شريط الأيقونات يظبط حاله لحاله مع أي مقاس شاشة أو نافذة
    (صغيرة أو كبيرة، لابتوب أو شاشة خارجية)، فما في أيقونة توقطع أو تضيع عند الحافة أبداً. يدعم اتجاه RTL."""
    def __init__(self, parent=None, margin=0, hspacing=10, vspacing=8):
        super().__init__(parent)
        self._items = []; self._h, self._v = hspacing, vspacing
        self.setContentsMargins(margin, margin, margin, margin)

    def addItem(self, item):
        self._items.append(item)

    def count(self):
        return len(self._items)

    def itemAt(self, i):
        return self._items[i] if 0 <= i < len(self._items) else None

    def takeAt(self, i):
        return self._items.pop(i) if 0 <= i < len(self._items) else None

    def expandingDirections(self):
        return Qt.Orientations(Qt.Orientation(0))

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        return self._layout(QRect(0, 0, width, 0), True)

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._layout(rect, False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        size = QSize()
        for it in self._items:
            size = size.expandedTo(it.minimumSize())
        m = self.contentsMargins()
        return size + QSize(m.left() + m.right(), m.top() + m.bottom())

    def _layout(self, rect, test_only):
        m = self.contentsMargins()
        left, right = rect.x() + m.left(), rect.right() - m.right()
        rtl = (self.parentWidget().layoutDirection() == Qt.RightToLeft) if self.parentWidget() else False
        x = right if rtl else left
        y = rect.y() + m.top(); line_h = 0
        for it in self._items:
            sh = it.sizeHint()
            if rtl:
                if x - sh.width() < left and line_h > 0:
                    x = right; y += line_h + self._v; line_h = 0
                if not test_only:
                    it.setGeometry(QRect(QPoint(x - sh.width(), y), sh))
                x -= sh.width() + self._h
            else:
                if x + sh.width() > right and line_h > 0:
                    x = left; y += line_h + self._v; line_h = 0
                if not test_only:
                    it.setGeometry(QRect(QPoint(x, y), sh))
                x += sh.width() + self._h
            line_h = max(line_h, sh.height())
        return y + line_h - rect.y() + m.bottom()


class DockButton(QPushButton):
    """زر شريط علوي زجاجي (نمط A المعتمد): يرتفع ويكبر مع توهّج عند المرور، وينكمش عند الضغط — بحركة Qt فعلية.
    حجمه الأساسي (_base) مش ثابت دائماً: MainWindow يعيد ضبطه (rescale) حسب مقاس النافذة الفعلي، فالأيقونة
    تكبر مع تكبير النافذة وتصغر معها، وتبقى دائماً داخل حدود الشاشة بلا فيض."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("dock")
        self._base = QSize(56, 56)
        self.setMinimumSize(48, 48); self.setMaximumSize(66, 66)
        self._anim = QPropertyAnimation(self, b"geometry", self)
        self._anim.setDuration(160); self._anim.setEasingCurve(QEasingCurve.OutBack)

    def sizeHint(self):
        return self._base

    def set_base(self, size):
        """يغيّر الحجم الأساسي للزر (استدعاؤه من MainWindow.rescale_icons عند تغيّر مقاس النافذة).
        setMinimumSize/setMaximumSize تستدعيان updateGeometry() تلقائياً، فتُعاد صفّ FlowLayout الأب
        بالحجم الجديد بلا حاجة لـ resize() يدوي يتعارض مع نظام التخطيط."""
        self._base = QSize(size, size)
        self.setMinimumSize(max(32, size - 8), max(32, size - 8))
        self.setMaximumSize(size + 10, size + 10)

    def _grow_to(self, delta):
        c = self.geometry().center()
        target = QRect(0, 0, self._base.width() + delta, self._base.height() + delta)
        target.moveCenter(c)
        self._anim.stop(); self._anim.setStartValue(self.geometry()); self._anim.setEndValue(target); self._anim.start()

    def enterEvent(self, e):
        self._grow_to(6); super().enterEvent(e)

    def leaveEvent(self, e):
        self._grow_to(0); super().leaveEvent(e)

    def mousePressEvent(self, e):
        self._grow_to(-4); super().mousePressEvent(e)

    def mouseReleaseEvent(self, e):
        self._grow_to(6 if self.underMouse() else 0); super().mouseReleaseEvent(e)


class DockItem(QWidget):
    """أيقونة الشريط العلوي الزجاجية + اسم القسم الصغير تحتها (حسب التصميم A المعتمد). يحتفظ بأيقونته
    ولونيها ليعيد رسمها بحجم مختلف عند rescale (تكبير/تصغير النافذة) بدل حجم ثابت دائماً."""
    def __init__(self, title, ic, c1, c2, parent=None):
        super().__init__(parent)
        self.title, self.ic, self.c1, self.c2 = title, ic, c1, c2
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(3)
        self.btn = DockButton(); self.btn.setToolTip(title)
        self.cap = QLabel(title); self.cap.setObjectName("dockcap"); self.cap.setAlignment(Qt.AlignCenter)
        self.cap.setWordWrap(True)
        v.addWidget(self.btn, 0, Qt.AlignHCenter); v.addWidget(self.cap, 0, Qt.AlignHCenter)
        self.rescale(1.0)

    def rescale(self, scale):
        """يعيد رسم الأيقونة والتسمية بحجم يتناسب مع scale (1.0 = الحجم الأصلي المصمَّم عليه البرنامج)،
        بحد أدنى وأقصى يمنعان الأيقونة من الاختفاء أو تجاوز حجم معقول مهما كبرت/صغرت النافذة."""
        scale = max(0.62, min(1.35, scale))
        base, icon_sz, cap_w = int(56 * scale), int(42 * scale), int(88 * scale)
        self.btn.set_base(base)
        self.btn.setIcon(theme.badge(self.ic, self.c1, self.c2, int(48 * scale)))
        self.btn.setIconSize(QSize(icon_sz, icon_sz))
        self.cap.setMaximumWidth(cap_w); self.cap.setMinimumWidth(cap_w)
        f = self.cap.font(); f.setPointSizeF(max(7.5, 9 * scale)); self.cap.setFont(f)


class MainWindow(QMainWindow):
    """شاشة رئيسية بأيقونات زجاجية فوق خلفية متحركة؛ كل قسم يفتح بخلفيته اللونية."""
    def __init__(self, repo, lc, user):
        super().__init__()
        self.repo, self.lc, self.user = repo, lc, user
        self.granted = perms.parse(user)
        self.setWindowTitle("OZ_HR %s - %s" % (VERSION, user.get("full_name") or user["username"]))
        QApplication.instance().setLayoutDirection(Qt.LeftToRight if i18n.get_lang() == "en" else Qt.RightToLeft)
        # cap_max=False: المقاس الأولي فقط بيتحسب حسب الشاشة، وبعدها التحكم الكامل بالتكبير/التصغير يدوي
        # بالكامل (زر التكبير + سحب الحواف) بلا أي سقف لاحق يفرضه البرنامج — قبل هيك كان setMaximumSize يقفل
        # التكبير عند مقاس خاطئ (خصوصاً بجلسات AnyDesk اللي بترجع مقاس شاشة أصغر من الحقيقي)، فيصير البرنامج
        # "ثابت" ما بيتكبر ولا بياخد مساحة الشاشة الحقيقية مهما حاول المستخدم.
        # تصميم جديد (حسب طلب المستخدم المباشر): واجهة أصغر بكثير افتراضياً — الشاشة الرئيسية فاضية تقريباً،
        # وكل القوائم والإحصائيات (اللي كانت تاخد مساحة ضخمة دائماً) صارت "درج جانبي" مخفي افتراضياً، ما يظهر
        # إلا بالضغط على زر ☰ الجانبي. هذا يحل المشكلتين الأساسيتين اللي اشتكى منهم المستخدم بالفحص المباشر:
        # (أ) حجم الواجهة أكبر من اللازم دائماً، (ب) الأيقونات تطلع برا حدود الشريط وتختفي تحت الشاشة.
        fit_window(self, 1180, 720, cap_max=False)
        self.bg = AnimatedBackground(); self.setCentralWidget(self.bg)
        root = QVBoxLayout(self.bg); root.setContentsMargins(18, 14, 18, 14); root.setSpacing(10)
        # شريط علوي رفيع: زر القائمة الجانبية + الرئيسية + العنوان + الساعة والمستخدم فقط — بلا أي شبكة
        # أيقونات ضخمة هنا بعد اليوم (انتقلت بالكامل للدرج الجانبي self.drawer تحت).
        self.bar = QFrame(); self.bar.setObjectName("navheader"); bv = QVBoxLayout(self.bar); bv.setContentsMargins(12, 8, 12, 8); bv.setSpacing(4)
        bl = QHBoxLayout(); bl.setContentsMargins(0, 0, 0, 0)
        self.menu_btn = QPushButton("☰"); self.menu_btn.setObjectName("menubtn"); self.menu_btn.setFixedSize(42, 42)
        self.menu_btn.setToolTip(T("إظهار/إخفاء قائمة الأقسام والإحصائيات")); self.menu_btn.clicked.connect(self._toggle_drawer)
        bl.addWidget(self.menu_btn)
        self.back = QPushButton(T("  الرئيسية")); self.back.setObjectName("back"); self.back.setIcon(theme.badge("home", "#d4af37", "#b8860b", 30)); self.back.setIconSize(QSize(26, 26))
        self.back.setFixedHeight(42); self.back.setMinimumWidth(42); self.back.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed); self.back.clicked.connect(lambda: self.open("home"))
        self.crumb = QLabel(""); self.crumb.setObjectName("title"); bl.addWidget(self.back); bl.addWidget(self.crumb); bl.addStretch()
        self.bkb = sys_pages.BackupMenu(self); self.bkb.setIcon(theme.badge("db", "#10b981", "#0ea5e9", 26)); self.bkb.setIconSize(QSize(22, 22)); self.bkb.setToolTip(T("نسخ احتياطي واسترجاع")); self.back.setToolTip(T("العودة للشاشة الرئيسية")); bl.addWidget(self.bkb)
        self.clock = sys_pages.Clock(); self.clock.setToolTip(T("الوقت والتاريخ الآن")); bl.addWidget(self.clock)
        who = QLabel(T("👤 %s") % (user.get("full_name") or user["username"])); who.setObjectName("hint"); bl.addWidget(who)
        langb = QPushButton("EN" if i18n.get_lang() == "ar" else "AR"); langb.setToolTip(T("تغيير اللغة / Switch language")); langb.setFixedWidth(40); langb.setObjectName("iconbtn")
        langb.clicked.connect(self._toggle_lang); bl.addWidget(langb)
        bv.addLayout(bl)
        root.addWidget(self.bar)
        # شريط ذهبي رفيع زخرفي تحت الشريط الداكن مباشرة (كما بتصميم Main-Final.dc.html).
        self.brandstrip = QFrame(); self.brandstrip.setObjectName("brandstrip"); self.brandstrip.setFixedHeight(6); root.addWidget(self.brandstrip)
        # جسم الصفحة: درج جانبي (مخفي افتراضياً) + منطقة المحتوى. QHBoxLayout عادي بيتولى هو نفسه إعادة
        # توزيع المساحة تلقائياً لما الدرج يختفي/يظهر (setVisible فقط، بلا أي حساب مقاسات يدوي).
        body = QHBoxLayout(); body.setSpacing(0); body.setContentsMargins(0, 0, 0, 0)
        self.drawer = QFrame(); self.drawer.setObjectName("navdrawer"); self.drawer.setFixedWidth(300)
        dv = QVBoxLayout(self.drawer); dv.setContentsMargins(0, 0, 0, 0); dv.setSpacing(0)
        drawer_scroll = QScrollArea(); drawer_scroll.setWidgetResizable(True); drawer_scroll.setFrameShape(QFrame.NoFrame)
        drawer_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        drawer_inner = QWidget(); drawer_inner.setObjectName("drawerinner"); dv2 = QVBoxLayout(drawer_inner); dv2.setContentsMargins(14, 14, 14, 14); dv2.setSpacing(12)
        # الدرج صار قائمة تنقّل سريعة فقط (بلا تكرار الإحصائيات — هذي رجعت تظهر مباشرة بالصفحة الرئيسية
        # نفسها حسب التصميم الجديد المعتمد من المستخدم، فبقاؤها هون كمان كان تكراراً بلا داعٍ).
        tag0 = QLabel(T("☰ كل الأقسام")); tag0.setObjectName("navgrouptag"); tag0.setStyleSheet("font-size:13px;color:#6d28d9;font-weight:800"); dv2.addWidget(tag0)
        # أيقونات الأقسام: شبكة مرتّبة "زي الأيفون" — كل مجموعة لها عنوانها الخاص بسطر كامل مستقل، وتحته
        # شبكة FlowLayout منفصلة خاصة بأيقونات هذي المجموعة فقط (بدل خلط كل العناوين والفواصل والأيقونات
        # بتخطيط واحد مشترك، اللي كان يخلي عنوان المجموعة أحياناً يطلع وسط صف الأيقونات نفسه بدل سطر مستقل
        # فوقها — عطل حقيقي شافه المستخدم مباشرة بصورة من شاشته). self.dock_flows تجمع كل شبكات المجموعات
        # حتى نقدر نعيد حساب ارتفاعها كلها عند تغيّر حجم النافذة (_rescale_icons_now).
        self.dock_host = QWidget(); dv3 = QVBoxLayout(self.dock_host); dv3.setContentsMargins(0, 0, 0, 0); dv3.setSpacing(16)
        self.dock_flows = []
        dv2.addWidget(self.dock_host); dv2.addStretch()
        drawer_scroll.setWidget(drawer_inner); dv.addWidget(drawer_scroll)
        body.addWidget(self.drawer)
        self.stack = QStackedWidget(); body.addWidget(self.stack, 1)
        root.addLayout(body, 1)
        self.sections, self.index, self.pages, self.dock_items = {}, {}, {}, []
        self.stack.addWidget(self._home_page()); self.index["home"] = 0
        factory = {"employees": lambda: pages.EmployeesPage(repo, lc), "departments": lambda: pages.departments_page(repo, lc), "shifts": lambda: pages.shifts_page(repo, lc),
                   "leaves": lambda: hr.LeavesPage(repo, lc), "loans": lambda: hr.LoansPage(repo, lc), "adjust": lambda: hr.AdjustPage(repo, lc), "devices": lambda: pages.DevicesPage(repo, lc),
                   "doors": lambda: sys_pages.DoorGatesPage(repo, lc), "reports": lambda: pages.ReportsPage(repo, lc), "payroll": lambda: pages.PayrollPage(repo, lc),
                   "rules": lambda: hr.RulesPage(repo, lc), "users": lambda: hr.UsersPage(repo, lc),
                   "audit": lambda: hr.AuditPage(repo, lc), "license": lambda: LicensePage(repo, lc), "backup": lambda: sys_pages.BackupPage(repo, lc, self),
                   "guide": lambda: sys_pages.GuidePage(repo, lc), "auto": lambda: sys_pages.AutoPage(repo, lc), "mobile": lambda: sys_pages.MobilePage(repo, lc, self),
                   "update": lambda: sys_pages.UpdatePage(repo, lc, self, VERSION), "help": lambda: sys_pages.HelpPage(repo, lc),
                   "status": lambda: sys_pages.ConnectionStatusPage(repo, lc, self, VERSION)}
        # نبني الأقسام حسب GROUPS (لا SECTIONS.items() الخام) حتى ينعكس التجميع فعلياً بالدرج الجانبي —
        # فاصل رفيع + تسمية صغيرة قبل كل مجموعة (تطابقاً مع تجميع Main-Final.dc.html)، بدل كل الأيقونات
        # متتابعة بصفّ واحد بلا أي تمييز بينها كما كان سابقاً.
        for gname, keys in GROUPS:
            visible = []
            for key in keys:
                title, ic, c1, c2, perm, sub = SECTIONS[key]
                w = factory[key](); w.can = self.can; w.username = user["username"]; w.apply_perms()
                self.pages[key] = w; self.index[key] = self.stack.addWidget(w)
                if self.can(perm):
                    visible.append((key, title, ic, c1, c2))
            if not visible:
                continue
            # عنوان المجموعة: QLabel بسطر كامل مستقل داخل dv3 (لا داخل شبكة الأيقونات نفسها)، فيبقى دائماً
            # فوق أيقوناته هو بالذات ولا يختلط بصف الأيقونات زي ما كان يصير سابقاً.
            tag = QLabel(T(gname)); tag.setObjectName("navgrouptag"); tag.setStyleSheet("font-size:12px;font-weight:800;color:#6d28d9"); dv3.addWidget(tag)
            grid_host = QWidget(); grid = FlowLayout(grid_host, margin=0, hspacing=14, vspacing=14)
            dv3.addWidget(grid_host); self.dock_flows.append((grid_host, grid))
            for key, title, ic, c1, c2 in visible:
                item = DockItem(title, ic, c1, c2)
                item.btn.clicked.connect(lambda _=False, k=key: self._open_from_drawer(k))
                grid.addWidget(item); self.dock_items.append(item)
        self.mobile = None
        self.apply_mobile()
        self._auto_busy = False
        self._auto_timer = QTimer(self); self._auto_timer.timeout.connect(self._auto_tick); self._auto_timer.start(60000)
        self._locked, self._closing_restore = False, False
        self.reset_idle(); QApplication.instance().installEventFilter(self)
        self._idle_timer = QTimer(self); self._idle_timer.timeout.connect(self._idle_check); self._idle_timer.start(15000)
        self._rescale_timer = QTimer(self); self._rescale_timer.setSingleShot(True); self._rescale_timer.timeout.connect(self._rescale_icons_now)
        self.cur = "home"; self.open("home")
        self._rescale_icons_now()
        # عطل حقيقي اكتشفناه بالفحص المباشر على جهاز المستخدم: استدعاء setVisible(False) على self.drawer
        # وهو لسا بلا أب (parent) — قبل body.addWidget(self.drawer) — ما كان يثبت فعلياً: بمجرد ما يصير
        # للودجت أب داخل نافذة ظاهرة، Qt بيعيد اعتبارها ظاهرة افتراضياً بصرف النظر عن استدعاء الإخفاء
        # المبكر هذا. النتيجة: الدرج كان يظهر دائماً من أول فتح للبرنامج بدل ما يكون مخفياً كما هو مطلوب
        # بالضبط. الحل: نخفيه هون، بعد اكتمال بناء النافذة بالكامل وتفعيل كل التخطيطات (layout.activate)،
        # فيثبت الإخفاء هذه المرة فعلياً.
        self.drawer.setVisible(False)

    def resizeEvent(self, e):
        """تكبير/تصغير النافذة يدوي بالكامل (cap_max=False أعلاه)، وهون بالذات رح نستخدمه: نعيد حساب حجم
        كل الأيقونات (الشريط العلوي وبلاطات الرئيسية) حسب المقاس الفعلي الجديد، فتكبر الأيقونة مع تكبير
        النافذة وتصغر معها تلقائياً — وما تتجاوز أبداً حجم الشاشة المتاحة. مؤجَّل 120ms (debounce) حتى ما
        يُعاد الحساب مئات المرات أثناء سحب حافة النافذة باستمرار (ثقيل على المعالج بلا داعي)."""
        super().resizeEvent(e)
        t = getattr(self, "_rescale_timer", None)  # قد يصل resizeEvent أول مرة أثناء fit_window داخل __init__
        if t is not None:                          # نفسه، قبل ما يُنشأ المؤقّت بعد — نتجاهله حينها بأمان
            t.start(120)

    def _rescale_icons_now(self):
        """عامل القياس = نسبة المقاس الحالي (الأصغر من العرض/الارتفاع نسبةً لتصميم 1180×720 الأصلي) —
        بحد أدنى وأقصى (انظر DockItem.rescale و GlassTile.set_scale) حتى تبقى الأيقونة مقروءة دائماً ولا
        تكبر بلا حدود على شاشة ضخمة ولا تختفي على نافذة صغيرة جداً."""
        try:
            scale = min(self.width() / 1180.0, self.height() / 720.0)
        except Exception:
            scale = 1.0
        for item in self.dock_items:
            item.rescale(scale)
        for tile in self.findChildren(GlassTile):
            tile.set_scale(scale)
        # ملاحظة: عطل "الأيقونات تطلع برا الحدود" اللي اكتُشف سابقاً كان بسبب احتواء dock_host (بتخطيط
        # FlowLayout) مباشرة داخل QFrame/QVBoxLayout (self.bar) اللي ما كان يحدّث ارتفاعه تلقائياً بشكل
        # موثوق. بعد نقل dock_host ليصير داخل QScrollArea (self.drawer) بدل الشريط العلوي مباشرة، آلية Qt
        # القياسية لـ widgetResizable تتولى حساب الارتفاع والتمرير بشكل صحيح دائماً، فما عاد في حاجة لأي
        # إجبار يدوي هنا.
        # كل مجموعة الآن شبكتها الخاصة (self.dock_flows): نعيد حساب ارتفاع كل شبكة على حدة حسب عرضها
        # الفعلي، بدل شبكة واحدة مشتركة لكل الأيقونات كما كان سابقاً.
        for grid_host, grid in getattr(self, "dock_flows", []):
            try:
                w = grid_host.width()
                if w > 0:
                    grid_host.setMinimumHeight(grid.heightForWidth(w))
            except Exception:
                pass

    def _toggle_stats(self):
        """زر إظهار/إخفاء صف الإحصائيات المصغّرة بالشاشة الرئيسية (طلب المستخدم: تصغيرها وإخفاؤها خلف
        زر ظهور/إخفاء واحد بدل ظهورها دائماً)."""
        showing = not self.stats_box.isVisible()
        self.stats_box.setVisible(showing)
        self.stats_toggle.setText(T("▾ إخفاء الإحصائيات") if showing else T("▸ إظهار الإحصائيات"))

    def _toggle_drawer(self):
        """زر ☰: يظهر/يخفي الدرج الجانبي (القوائم + الإحصائيات) — مخفي افتراضياً حتى تبقى الواجهة صغيرة
        ومرتّبة، ويظهر فقط عند الحاجة الفعلية لاختيار قسم أو مراجعة الإحصائيات."""
        self.drawer.setVisible(not self.drawer.isVisible())

    def _open_from_drawer(self, key):
        """فتح قسم من الدرج الجانبي، ثم إخفاء الدرج تلقائياً بعدها — فما تضل الواجهة مزاحمة الشاشة بعد
        ما المستخدم اختار اللي يريده، وتصغر المساحة المستخدمة أوتوماتيكياً زي ما طلب بالضبط."""
        self.open(key)
        self.drawer.setVisible(False)

    def apply_mobile(self):
        """يشغّل/يوقف خادم ربط الجوال حسب الإعدادات؛ يرجع نص الخطأ إن فشل."""
        from .. import mobile
        try:
            on, port = self.repo.setting("mobile_enabled", "0") == "1", int(self.repo.num_setting("mobile_port", 8787))
            if self.mobile and (not on or self.mobile.port != port):
                self.mobile.stop(); self.mobile = None
            if on and not self.mobile:
                self.mobile = mobile.Server(self.repo, port); self.mobile.start()
            return ""
        except Exception as e:
            self.mobile = None
            return "تعذّر تشغيل خادم الجوال (قد يكون المنفذ مستخدماً): %s" % str(e)[:80]

    def can(self, key):
        return key == "guide" or perms.can(self.granted, key)

    def section_title(self, key):
        return T(SECTIONS[key][0]) if key in SECTIONS else key

    def after_restore(self, tables):
        """بعد الاسترجاع: حدّث كل الصفحات؛ ولو تغيّر المستخدمون يلزم دخول جديد."""
        if tables is None or "users" in tables:
            pages.say(self, "تم استرجاع المستخدمين. سيُغلق البرنامج، افتحه من جديد وادخل بحسابك.", False, "استرجاع")
            self._closing_restore = True
            return self.close()
        for k, w in self.pages.items():
            if hasattr(w, "refresh"):
                try:
                    w.refresh()
                except Exception:
                    pass
        self.dash.refresh()

    # ---- قفل عند عدم النشاط
    def reset_idle(self):
        self._idle_at = __import__("time").time()
        self.idle_min = int(self.repo.num_setting("idle_min", 15))

    def eventFilter(self, o, e):
        if e.type() in (QEvent.MouseButtonPress, QEvent.KeyPress, QEvent.MouseMove):
            self._idle_at = __import__("time").time()
        return False

    def _auto_tick(self):
        """كل دقيقة: سحب تلقائي إن حان وقته + تقارير تيليجرام المستحقة (في خيط خلفي)."""
        if self._auto_busy or self._locked:
            return
        import threading
        self._auto_busy = True

        def work():
            try:
                automation.tick(self.repo, self.lc.limits()[0])
            except Exception:
                pass
            finally:
                self._auto_busy = False
        threading.Thread(target=work, daemon=True).start()

    def _idle_check(self):
        import time
        if not self.idle_min or self._locked or time.time() - self._idle_at < self.idle_min * 60:
            return
        self._locked = True
        self.hide()
        ld = LoginDialog(self.repo.db, False, lock_user=self.user["username"])
        if ld.exec() == QDialog.Accepted:
            self._idle_at = time.time(); self._locked = False; self.show()
        else:
            self._closing_restore = True; self._locked = False; self.close()

    def closeEvent(self, e):
        try:
            if self.mobile:
                self.mobile.stop()
        except Exception:
            pass
        need_backup = (not getattr(self, "_closing_restore", False) and not getattr(self, "_backup_done", False)
                       and self.repo.setting("auto_backup", "1") == "1")
        if need_backup:
            # النسخ الاحتياطي عند الإغلاق كان يصير بشكل متزامن (synchronous) على نفس خيط الواجهة، فيوقف
            # حلقة أحداث Qt بالكامل لحد ما ينتهي — ولقاعدة بيانات فيها مئات الموظفين وسجلات حضور كتيرة، هاد
            # ممكن ياخذ عدة ثواني، فويندوز يعتبر البرنامج "متوقف عن الاستجابة" (النافذة البيضاء/الرسالة
            # المعروفة) رغم إنه فعلياً شغال وعم يخلّص. تشغيله بخيط QThread منفصل بيخلي حلقة الأحداث تستمر
            # تستقبل وتعالج رسائل ويندوز طول فترة النسخ، فما تظهر هاي الرسالة إطلاقاً.
            e.ignore()
            self._start_closing_backup()
            return
        super().closeEvent(e)

    def _start_closing_backup(self):
        if getattr(self, "_backup_thread", None) and self._backup_thread.isRunning():
            return
        self.setEnabled(False)

        class _BackupThread(QThread):
            failed = Signal(str)

            def __init__(self, repo):
                super().__init__()
                self.repo = repo

            def run(self):
                try:
                    backup.auto_backup(self.repo)
                except Exception as ex:
                    self.failed.emit(str(ex))

        def finished():
            self._backup_done = True
            self.setEnabled(True)
            self.close()

        self._backup_thread = _BackupThread(self.repo)
        self._backup_thread.finished.connect(finished)
        self._backup_thread.start()

    def page(self, key):
        return self.pages[key]

    def _home_page(self):
        """الصفحة الرئيسية: لوحة غنية حسب التصميم المرجعي الأخير اللي أرسله المستخدم (شريط بطاقات
        إحصائية + قسمين سريعين + مجموعات أيقونات كبيرة) — عاد هذا المحتوى ليظهر مباشرة هون (لا بالدرج
        الجانبي فقط)، فوق "بانر" ترحيبي بتدرّج داكن/ذهبي بدل صورة فوتوغرافية فعلية (ما قدرنا نجيب صورة
        حقيقية من هون بأمان بعد، بانتظار صورة أو رابط من المستخدم لاحقاً)."""
        from PySide6.QtWidgets import QScrollArea
        inner = QWidget(); v = QVBoxLayout(inner); v.setSpacing(14); v.setContentsMargins(0, 0, 6, 0)
        # بانر ترحيبي كبير (بديل مؤقت لخلفية المكتب الفوتوغرافية بالصورة المرجعية).
        hero = QFrame(); hero.setObjectName("hero"); hl = QHBoxLayout(hero); hl.setContentsMargins(26, 22, 26, 22)
        hl.addWidget(brand_label(84))
        tl = QVBoxLayout(); tl.setSpacing(2)
        t1 = QLabel("OZ_HR"); t1.setObjectName("herotitle")
        t2 = QLabel(T("نظام إدارة الموارد البشرية")); t2.setObjectName("herosub")
        t3 = QLabel(T("معاً .. نحو بيئة عمل أفضل")); t3.setObjectName("herotag")
        tl.addWidget(t1); tl.addWidget(t2); tl.addWidget(t3); hl.addLayout(tl, 1)
        wl = QVBoxLayout(); wl.setSpacing(2); wl.setAlignment(Qt.AlignVCenter | Qt.AlignRight)
        w1 = QLabel(T("مرحباً، %s 👋") % (self.user.get("full_name") or self.user["username"])); w1.setObjectName("herosub"); w1.setAlignment(Qt.AlignRight)
        w2 = QLabel(T("اضغط ☰ لفتح كل الأقسام")); w2.setObjectName("herotag"); w2.setAlignment(Qt.AlignRight)
        wl.addWidget(w1); wl.addWidget(w2); hl.addLayout(wl)
        v.addWidget(hero)
        # صف زر إظهار/إخفاء الإحصائيات: المستخدم طلب تصغير بطاقات الإحصائيات وأرصدة الإجازات/حالة الأجهزة
        # وإخفاءها خلف زر واحد (إظهار/إخفاء) بدل ظهورها دائماً بحجمها الكامل — فصارت بطاقات مصغّرة (mini)
        # داخل قسم واحد قابل للطي بالكامل بضغطة.
        self.stats_box = QWidget(); sv = QVBoxLayout(self.stats_box); sv.setContentsMargins(0, 0, 0, 0); sv.setSpacing(10)
        self.dash = pages.DashboardPage(self.repo, self.lc, compact=True, mini=True); sv.addWidget(self.dash)
        ops = QHBoxLayout(); ops.setSpacing(10)
        ops.addWidget(self._leave_balances_panel(), 1); ops.addWidget(self._devices_status_panel(), 1)
        sv.addLayout(ops)
        self.stats_toggle = QPushButton(T("▾ إخفاء الإحصائيات")); self.stats_toggle.setObjectName("statstoggle")
        self.stats_toggle.clicked.connect(self._toggle_stats)
        v.addWidget(self.stats_toggle, 0, Qt.AlignRight)
        v.addWidget(self.stats_box)

        def group(gname, keys):
            allowed = [k for k in keys if self.can(SECTIONS[k][4])]
            if not allowed:
                return None
            g = QFrame(); g.setObjectName("card"); gl = QVBoxLayout(g); gl.setContentsMargins(14, 8, 14, 12); lab = QLabel(T(gname)); lab.setStyleSheet("font-size:15px;font-weight:700;color:#475569"); gl.addWidget(lab)
            # FlowLayout لا QHBoxLayout: صف ثابت بلا التفاف كان يقصّ (يخفي) آخر بلاطة أو أكثر من المجموعة.
            row = FlowLayout(margin=0, hspacing=12, vspacing=12)
            for k in allowed:
                title, ic, c1, c2, perm, sub = SECTIONS[k]; tile = GlassTile(k, T(title), ic, c1, c2, T(sub)); tile.clicked.connect(lambda _=False, kk=k: self.open(kk)); row.addWidget(tile)
            gl.addLayout(row); g.n = len(allowed); return g
        gs = [group(n, k) for n, k in GROUPS]
        if gs[0]:
            v.addWidget(gs[0])
        row2 = QHBoxLayout(); row2.setSpacing(12)
        for g in gs[1:]:
            if g:
                row2.addWidget(g, g.n)
        v.addLayout(row2)
        footer = QFrame(); footer.setObjectName("navfooter"); fl = QHBoxLayout(footer); fl.setContentsMargins(20, 14, 20, 14)
        fl.addWidget(QLabel(T("OZ_HR — نظام متكامل لإدارة الحضور والرواتب"))); fl.addStretch(); fl.addWidget(QLabel("v%s" % VERSION))
        v.addWidget(footer)
        v.addStretch()
        sc = QScrollArea(); sc.setWidgetResizable(True); sc.setFrameShape(QFrame.NoFrame); sc.setWidget(inner); sc.setStyleSheet("QScrollArea{background:transparent;border:none}"); sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        sc.viewport().setAutoFillBackground(False); inner.setAutoFillBackground(False); inner.setStyleSheet("QWidget#__x{}"); return sc

    def _leave_balances_panel(self):
        """عمود أرصدة الإجازات لأوّل 5 موظفين نشطين (السنة الحالية) — جزء من صف العمليات السريع بالرئيسية."""
        from datetime import date
        f = QFrame(); f.setObjectName("card"); gl = QVBoxLayout(f); gl.setContentsMargins(10, 6, 10, 8); gl.setSpacing(3)
        lab = QLabel(T("📅 أرصدة الإجازات")); lab.setStyleSheet("font-size:12px;font-weight:700;color:#475569"); gl.addWidget(lab)
        try:
            emps = [e for e in self.repo.employees() if e.get("active", 1)][:5]
        except Exception:
            emps = []
        if not emps:
            gl.addWidget(QLabel(T("لا يوجد موظفون نشطون")))
            return f
        year = date.today().year
        for e in emps:
            try:
                ent, used, rem = self.repo.annual_balance(e["id"], year)
            except Exception:
                continue
            row = QHBoxLayout(); nm = QLabel(e.get("name", "")); nm.setMinimumWidth(80); nm.setStyleSheet("font-size:11px"); row.addWidget(nm, 1)
            bar = QProgressBar(); bar.setMaximum(max(int(ent), 1)); bar.setValue(max(0, min(int(used), max(int(ent), 1))))
            bar.setFixedWidth(90); bar.setFixedHeight(11); bar.setFormat("%d/%d" % (used, ent)); bar.setTextVisible(True)
            f2 = bar.font(); f2.setPointSizeF(7.5); bar.setFont(f2)
            row.addWidget(bar); gl.addLayout(row)
        return f

    def _devices_status_panel(self):
        """عمود حالة الأجهزة (متصل تقريباً = سُحب منه خلال 24 ساعة) — جزء من صف العمليات السريع بالرئيسية."""
        import datetime as _dt
        f = QFrame(); f.setObjectName("card"); gl = QVBoxLayout(f); gl.setContentsMargins(10, 6, 10, 8); gl.setSpacing(3)
        lab = QLabel(T("🔌 حالة الأجهزة")); lab.setStyleSheet("font-size:12px;font-weight:700;color:#475569"); gl.addWidget(lab)
        try:
            devs = self.repo.devices()
        except Exception:
            devs = []
        if not devs:
            gl.addWidget(QLabel(T("لا توجد أجهزة مضافة")))
            return f
        now = _dt.datetime.now()
        for d in devs[:5]:
            online = False
            ls = d.get("last_sync")
            if ls:
                try:
                    online = (now - _dt.datetime.strptime(str(ls)[:19], "%Y-%m-%d %H:%M:%S")) < _dt.timedelta(hours=24)
                except Exception:
                    online = False
            dot = "🟢" if online else "⚪"
            lbl = QLabel("%s %s — %s" % (dot, d.get("name", ""), ls or T("لم يُسحب بعد"))); lbl.setWordWrap(True); lbl.setStyleSheet("font-size:11px"); gl.addWidget(lbl)
        return f

    def open(self, key):
        if key != "home" and not self.can(SECTIONS[key][4]):
            return pages.say(self, "ليس لديك صلاحية لهذا القسم.", True, "صلاحيات")
        self.cur = key; self.bg.set_theme(key)
        self.stack.setCurrentIndex(self.index[key])
        w = self.stack.currentWidget()
        if key == "home":
            # ما عاد تُخفى أبداً: تبقى ظاهرة بزاويتها دايماً، وتُعطَّل فقط لأنه أصلاً عالرئيسية.
            self.back.setEnabled(False); self.crumb.setText("OZ_HR"); self.dash.refresh()
        else:
            self.back.setEnabled(True); self.crumb.setText("  " + T(SECTIONS[key][0]))
        if hasattr(w, "refresh") and key != "home":
            w.refresh()
        self._fade(w)

    def _fade(self, w):
        if pages.SYNC:
            return
        eff = QGraphicsOpacityEffect(w); w.setGraphicsEffect(eff)
        an = QPropertyAnimation(eff, b"opacity", w); an.setDuration(320); an.setStartValue(0.0); an.setEndValue(1.0); an.setEasingCurve(QEasingCurve.OutCubic)
        an.finished.connect(lambda: w.setGraphicsEffect(None)); w._fade_anim = an; an.start()

    def _toggle_lang(self):
        from PySide6.QtWidgets import QMessageBox
        i18n.set_lang("en" if i18n.get_lang() == "ar" else "ar")
        QMessageBox.information(self, "Language / اللغة", "سيُعاد فتح البرنامج الآن لتطبيق اللغة.\nThe app will reopen now to apply the language.")
        self._closing_restore = True
        # لازم نوقف خادم الجوال ونقفل اتصال القاعدة صراحةً *قبل* ما نشغّل النسخة الجديدة من البرنامج، وإلا
        # ممكن النسخة الجديدة تحاول تفتح نفس ملف القاعدة وهو لسا مقفول من العملية القديمة (سباق تزامن) —
        # وهذا كان سبب "مشكلة بزر تحويل اللغة" يصير أحياناً بس مو دايماً (حسب توقيت الإقفال).
        try:
            if self.mobile:
                self.mobile.stop(); self.mobile = None
        except Exception:
            pass
        try:
            self.repo.db.close()
        except Exception:
            pass
        import subprocess, sys as _sys
        try:
            # عطل خطير اكتُشف بالتجربة الفعلية على جهاز حقيقي: نسخة exe المجمَّعة onefile (PyInstaller) تضبط
            # متغيّر بيئة داخلي _MEIPASS2 يشير لمجلد الاستخراج المؤقّت الخاص بهذه العملية بالذات. subprocess.Popen
            # بدون env نظيف كان يورّث هذا المتغيّر للعملية الجديدة، فبدل ما تستخرج نسخة جديدة مستقلة لحالها،
            # كانت تحاول تعيد استخدام نفس مجلد العملية القديمة اللي عم تنهي نفسها بنفس اللحظة (os._exit تحت) —
            # سباق توقيت (race) كان يفشل أحياناً (مو دايماً، تماماً زي ما لاحظ المستخدم) بخطأ غريب زي
            # "No module named '_sqlite3'" لأنه ملف .pyd صار لحظياً غير قابل للقراءة/مؤشّر على مجلد انحذف.
            # الحل الموثّق من PyInstaller نفسه لإعادة تشغيل نفس البرنامج: شطب _MEIPASS2 من البيئة قبل Popen
            # حتى تستخرج العملية الجديدة نسخة مستقلة بمجلد مؤقّت خاص فيها، بلا أي اعتماد على العملية القديمة.
            env = os.environ.copy(); env.pop("_MEIPASS2", None)
            subprocess.Popen([_sys.executable] + _sys.argv, close_fds=True, env=env)
        except Exception:
            pass
        os._exit(0)  # إنهاء فوري ومضمون للعملية الحالية (بعد التنظيف فوق) بدل الاعتماد على حلقة أحداث Qt


# ------------------------------------------------------------------ التشغيل
def start_db(app):
    """يفتح قاعدة البيانات بكلمة السر؛ أول مرة ينشئها. يرجع (db, master_key) أو None."""
    first = not (os.path.exists(CONN_FILE) and dbpass.exists(DBKEY_FILE))
    fails = 0
    while True:
        dlg = UnlockDialog(first)
        if dlg.exec() != QDialog.Accepted:
            return None
        pw = dlg.pw.text()
        if first:
            bad = dbpass.check_strength(pw)
            if bad or pw != dlg.pw2.text():
                msg(None, "كلمة السر", bad or "كلمتا السر غير متطابقتين", True); continue
            try:
                key = os.urandom(32)
                want = dlg.server.text().strip() or DEFAULT_SERVER
                sv, err = sqlsrv.detect_server(want)
                if sv:
                    sqlsrv.provision(sv, "ZKAttendancePro4", key, CONN_FILE)
                else:
                    ask = QMessageBox.question(None, "SQL Server", "لم يُعثر على SQL Server على هذا الجهاز أو لا تملك صلاحية عليه.\n\nهل تريد المتابعة بقاعدة بيانات محلية مدمجة؟ (تعمل فوراً دون تثبيت أي شيء، وحقول الرواتب والأسرار تبقى مشفّرة، ويمكنك النقل لاحقاً بالنسخ الاحتياطي).\n\nالسبب: %s" % str(err)[:200])
                    if ask != QMessageBox.Yes:
                        continue
                    sqlsrv.provision_local(CONN_FILE)
                db = sqlsrv.open_db(CONN_FILE, key)
                dbpass.create(DBKEY_FILE, pw, key)
            except Exception as ex:
                msg(None, "SQL Server", "تعذّر الاتصال/التجهيز:\n%s\n\nتأكد أن SQL Server يعمل وأن لديك صلاحية مدير على هذا الجهاز عند أول تشغيل." % str(ex)[:400], True); continue
            (vault.remember("dbpass", pw) if dlg.remember_pw.isChecked() else vault.forget("dbpass"))
            return db, key
        try:
            key = dbpass.unlock(DBKEY_FILE, pw)
            (vault.remember("dbpass", pw) if dlg.remember_pw.isChecked() else vault.forget("dbpass"))
            return sqlsrv.open_db(CONN_FILE, key), key
        except crypto.BadKey:
            fails += 1
            if fails >= UnlockDialog.MAX_FAILS:
                msg(None, "تم القفل", "محاولات كثيرة خاطئة. أُغلق البرنامج.", True); return None
            msg(None, "كلمة السر", "كلمة سر قاعدة البيانات غير صحيحة (المحاولة %d من %d)" % (fails, UnlockDialog.MAX_FAILS), True)
        except Exception as ex:
            msg(None, "SQL Server", "تعذّر فتح القاعدة:\n%s" % str(ex)[:400], True)


def main():
    # يسمح لويندوز بإعطاء الدقة والمقاسات الحقيقية للشاشة بدل تكبيرها/تصغيرها هو بنفسه (DPI virtualization)،
    # وهو السبب المعتاد وراء ظهور النافذة بمقاس أو خط غير صحيحين على شاشات اللابتوب ذات التكبير (125%/150%).
    try:
        from PySide6.QtCore import Qt as _Qt
        QApplication.setHighDpiScaleFactorRoundingPolicy(_Qt.HighDpiScaleFactorRoundingPolicy.PassThroughByDpi)
    except Exception:
        pass
    os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "1")
    app = QApplication(sys.argv)
    app.setApplicationName("OZ_HR"); app.setWindowIcon(QIcon(_oz_pixmap("ICON_PNG_B64")))
    app.setStyle("Fusion"); app.setLayoutDirection(Qt.RightToLeft); app.setFont(QFont("Segoe UI", 10)); theme.apply(app)
    got = start_db(app)
    if not got:
        return 1
    db, key = got
    schema.create(db)
    lc = Licensing(db)
    ok, m = lc.status()
    while not ok:
        if ActivateDialog(lc, "" if m == "البرنامج غير مفعّل" else m).exec() != QDialog.Accepted:
            return 1
        ok, m = lc.status()
    first = not db.one("SELECT id FROM users")
    ld = LoginDialog(db, first)
    if ld.exec() != QDialog.Accepted:
        return 1
    repo = Repo(db, key)
    if not repo.backup_pw():                         # أول تسجيل دخول: كلمة سر النسخ الاحتياطي
        bd = BackupPwDialog()
        bd.exec()
        repo.set_backup_pw(bd.a.text())
    win = MainWindow(repo, lc, ld.user)
    win.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
