"""نوافذ PySide6: تشغيل ← كود قاعدة البيانات ← SQL Server ← تفعيل ← دخول ← النافذة الرئيسية."""
import os, sys, json, urllib.parse
from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QSize, Qt, QUrl
from PySide6.QtGui import QDesktopServices, QFont
from PySide6.QtWidgets import (QApplication, QDialog, QDialogButtonBox, QFormLayout, QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
                               QGraphicsOpacityEffect, QMainWindow, QMessageBox, QPlainTextEdit, QPushButton, QStackedWidget, QVBoxLayout, QWidget)
from zkapp import license as lic, licformat as lf, security, vault
from zkapp.config import DATA_DIR
from .. import schema, sqlsrv
from ..licensing import Licensing
from ..repo import Repo
from .. import perms
from . import hr_pages as hr, pages, theme
from .bg import AnimatedBackground, GlassTile
from .pages import EmployeeDialog

VERSION = "4.2"

CONN_FILE = os.path.join(os.environ.get("ZK_DESK_DIR") or os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~/.local/share"), "ZKAttendancePro4"), "conn.json")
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
class DbCodeDialog(QDialog):
    def __init__(self, first_time):
        super().__init__()
        self.setWindowTitle("ZK Attendance Pro - كود قاعدة البيانات")
        self.resize(560, 520)
        v = QVBoxLayout(self); v.addWidget(brand_label(190))
        v.addWidget(QLabel("رقم هذا الجهاز:  <b>%s</b> &nbsp;&nbsp; بصمة مفتاح البرنامج: <b>%s</b>" % (lic.machine_id(), lf.pub_key_id(lic._pub()) if lic._pub() else "—")))
        v.addWidget(QLabel("الصق كود قاعدة البيانات الذي أرسله لك المالك:"))
        self.code = QPlainTextEdit(); v.addWidget(self.code)
        self.server = QLineEdit(DEFAULT_SERVER)
        if first_time:
            f = QFormLayout(); f.addRow("خادم SQL Server", self.server); v.addLayout(f)
        row = QHBoxLayout()
        for text, fn in (("طلب الأكواد بالبريد", self.mail), ("طلب عبر تيليجرام", self.tg)):
            b = QPushButton(text); b.clicked.connect(fn); row.addWidget(b)
        v.addLayout(row)
        bb = ar(bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)); bb.accepted.connect(self.accept); bb.rejected.connect(self.reject); v.addWidget(bb)

    def mail(self):
        to = lic.owner_email()
        if not to:
            return msg(self, "البريد", "لم يُضبط بريد المالك في هذه النسخة.", True)
        body = lf.build_request("", "", "", lic.machine_id())
        QDesktopServices.openUrl(QUrl(lf.mailto(to, "طلب تفعيل ZK Attendance Pro", body)))

    def tg(self):
        bot = lic.telegram_bot()
        if not bot:
            return msg(self, "تيليجرام", "لم يُضبط بوت تيليجرام في هذه النسخة.", True)
        QDesktopServices.openUrl(QUrl("https://t.me/%s?start=%s" % (bot, lic.machine_id().replace("-", ""))))


class ActivateDialog(QDialog):
    def __init__(self, lc, reason=""):
        super().__init__()
        self.lc = lc
        self.setWindowTitle("تفعيل البرنامج")
        self.resize(560, 480)
        v = QVBoxLayout(self); v.addWidget(brand_label(190))
        v.addWidget(QLabel("رقم الجهاز:  <b>%s</b> &nbsp; بصمة مفتاح البرنامج: <b>%s</b>" % (lic.machine_id(), lf.pub_key_id(lic._pub()) if lic._pub() else "—")))
        if reason:
            v.addWidget(QLabel("<span style='color:#b00'>%s</span>" % reason))
        v.addWidget(QLabel("الصق كود التفعيل (أو رسالة الأكواد كاملة):"))
        self.code = QPlainTextEdit(); v.addWidget(self.code)
        bb = ar(bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)); bb.accepted.connect(self.go); bb.rejected.connect(self.reject); v.addWidget(bb)

    def go(self):
        ok, m = self.lc.activate(self.code.toPlainText())
        if ok:
            self.accept()
        else:
            msg(self, "التفعيل", m, True)


class LoginDialog(QDialog):
    MAX_FAILS = 5

    def __init__(self, repo_db, first):
        super().__init__()
        self.db, self.first, self.user, self.fails = repo_db, first, None, 0
        self.setWindowTitle("إنشاء حساب المدير" if first else "تسجيل الدخول")
        f = QFormLayout(self); f.addRow(brand_label(190))
        self.fn, self.u, self.p, self.p2 = QLineEdit(), QLineEdit(), QLineEdit(), QLineEdit()
        for w in (self.p, self.p2):
            w.setEchoMode(QLineEdit.Password)
        if first:
            f.addRow("الاسم الكامل", self.fn)
        f.addRow("اسم المستخدم", self.u); f.addRow("كلمة السر", self.p)
        if first:
            f.addRow("تأكيد كلمة السر", self.p2)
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
        self.accept()


def brand_label(width=150):
    import base64
    from PySide6.QtGui import QPixmap
    from zkapp import brand
    pm = QPixmap(); pm.loadFromData(brand.LOGO_JPG)
    l = QLabel(); l.setPixmap(pm.scaledToWidth(width, Qt.SmoothTransformation)); l.setAlignment(Qt.AlignCenter)
    l.setStyleSheet("background:white;border-radius:14px;padding:6px"); return l


class LicensePage(pages.Page):
    def __init__(self, repo, lc):
        super().__init__(repo, lc, "الترخيص", "معلومات ترخيص هذا الجهاز")
        i = lc.info or {}
        feats = "، ".join(dict(lf.FEATURES).get(k, k) for k in i.get("features", [])) or "—"
        mx = lc.limits()
        f = QFrame(); f.setObjectName("card"); v = QVBoxLayout(f)
        w = QLabel("<table cellpadding='6'><tr><td>رقم الجهاز</td><td><b>%s</b></td></tr><tr><td>المرخّص له</td><td><b>%s</b></td></tr><tr><td>الانتهاء</td><td>%s</td></tr>"
                   "<tr><td>الميزات</td><td>%s</td></tr><tr><td>حد الموظفين / الأجهزة</td><td>%s / %s</td></tr><tr><td>بصمة مفتاح البرنامج</td><td><b>%s</b></td></tr></table>" %
                   (lic.machine_id(), i.get("name", ""), i.get("exp") or "دائم", feats, mx[0] or "بلا حد", mx[1] or "بلا حد", lf.pub_key_id(lic._pub()) if lic._pub() else "—"))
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
    "reports": ("الحضور والتقارير", "chart", "#8b5cf6", "#3b82f6", "reports", "تأخير وغياب"),
    "payroll": ("كشف الرواتب", "money", "#10b981", "#22d3ee", "payroll", "قسائم وتصدير"),
    "rules": ("قواعد الرواتب", "settings", "#64748b", "#6366f1", "payroll.rules", "تأمين وضريبة ورصيد"),
    "users": ("المستخدمون", "shield", "#d946ef", "#6366f1", "users", "الصلاحيات"),
    "audit": ("سجل التدقيق", "list", "#0ea5e9", "#a78bfa", "audit", "من فعل ماذا"),
    "license": ("الترخيص", "key", "#f59e0b", "#ec4899", "license", "معلومات الجهاز"),
}
GROUPS = [("👥 الموارد البشرية", ("employees", "departments", "shifts", "leaves", "loans", "adjust")), ("🕒 الحضور والبصمة", ("devices", "reports")),
          ("💰 الرواتب", ("payroll", "rules")), ("🛡 الإدارة", ("users", "audit", "license"))]


class MainWindow(QMainWindow):
    """شاشة رئيسية بأيقونات زجاجية فوق خلفية متحركة؛ كل قسم يفتح بخلفيته اللونية."""
    def __init__(self, repo, lc, user):
        super().__init__()
        self.repo, self.lc, self.user = repo, lc, user
        self.granted = perms.parse(user)
        self.setWindowTitle("ZK Attendance Pro %s - %s" % (VERSION, user.get("full_name") or user["username"]))
        self.resize(1320, 840)
        self.bg = AnimatedBackground(); self.setCentralWidget(self.bg)
        root = QVBoxLayout(self.bg); root.setContentsMargins(18, 14, 18, 14); root.setSpacing(10)
        # شريط علوي
        self.bar = QFrame(); self.bar.setObjectName("card"); bl = QHBoxLayout(self.bar); bl.setContentsMargins(12, 6, 12, 6)
        self.back = QPushButton("  الرئيسية"); self.back.setObjectName("back"); self.back.setIcon(theme.icon("home")); self.back.setIconSize(QSize(20, 20)); self.back.clicked.connect(lambda: self.open("home"))
        self.crumb = QLabel(""); self.crumb.setObjectName("title"); bl.addWidget(self.back); bl.addWidget(self.crumb); bl.addStretch()
        self.dock_l = QHBoxLayout(); self.dock_l.setSpacing(6); bl.addLayout(self.dock_l)
        who = QLabel("👤 %s" % (user.get("full_name") or user["username"])); who.setObjectName("hint"); bl.addWidget(who)
        root.addWidget(self.bar); self.stack = QStackedWidget(); root.addWidget(self.stack, 1)
        self.sections, self.index, self.pages = {}, {}, {}
        self.stack.addWidget(self._home_page()); self.index["home"] = 0
        factory = {"employees": lambda: pages.EmployeesPage(repo, lc), "departments": lambda: pages.departments_page(repo, lc), "shifts": lambda: pages.shifts_page(repo, lc),
                   "leaves": lambda: hr.LeavesPage(repo, lc), "loans": lambda: hr.LoansPage(repo, lc), "adjust": lambda: hr.AdjustPage(repo, lc), "devices": lambda: pages.DevicesPage(repo, lc),
                   "reports": lambda: pages.ReportsPage(repo, lc), "payroll": lambda: pages.PayrollPage(repo, lc), "rules": lambda: hr.RulesPage(repo, lc), "users": lambda: hr.UsersPage(repo, lc),
                   "audit": lambda: hr.AuditPage(repo, lc), "license": lambda: LicensePage(repo, lc)}
        for key, (title, ic, c1, c2, perm, sub) in SECTIONS.items():
            w = factory[key](); w.can = self.can; w.username = user["username"]; w.apply_perms()
            self.pages[key] = w; self.index[key] = self.stack.addWidget(w)
            if self.can(perm):
                b = QPushButton(); b.setObjectName("dock"); b.setIcon(theme.icon(ic)); b.setIconSize(QSize(22, 22)); b.setToolTip(title); b.clicked.connect(lambda _=False, k=key: self.open(k)); self.dock_l.addWidget(b)
        self.cur = "home"; self.open("home")

    def can(self, key):
        return perms.can(self.granted, key)

    def page(self, key):
        return self.pages[key]

    def _home_page(self):
        from PySide6.QtWidgets import QScrollArea
        inner = QWidget(); v = QVBoxLayout(inner); v.setSpacing(12); v.setContentsMargins(0, 0, 6, 0)
        hd = QHBoxLayout(); hd.addWidget(brand_label(150))
        tl = QVBoxLayout(); t = QLabel("مرحباً، %s 👋" % (self.user.get("full_name") or self.user["username"])); t.setObjectName("title"); t.setStyleSheet("font-size:26px")
        s = QLabel("اختر قسماً من الأيقونات — كل قسم له خلفيته الملوّنة المتحركة"); s.setObjectName("hint"); tl.addStretch(); tl.addWidget(t); tl.addWidget(s); tl.addStretch(); hd.addLayout(tl, 1); v.addLayout(hd)
        self.dash = pages.DashboardPage(self.repo, self.lc, compact=True); v.addWidget(self.dash)

        def group(gname, keys):
            allowed = [k for k in keys if self.can(SECTIONS[k][4])]
            if not allowed:
                return None
            g = QFrame(); g.setObjectName("card"); gl = QVBoxLayout(g); gl.setContentsMargins(14, 8, 14, 12); lab = QLabel(gname); lab.setStyleSheet("font-size:15px;font-weight:700;color:#cfe0ff"); gl.addWidget(lab)
            row = QHBoxLayout(); row.setSpacing(12)
            for k in allowed:
                title, ic, c1, c2, perm, sub = SECTIONS[k]; tile = GlassTile(k, title, ic, c1, c2, sub); tile.clicked.connect(lambda _=False, kk=k: self.open(kk)); row.addWidget(tile)
            gl.addLayout(row); g.n = len(allowed); return g
        gs = [group(n, k) for n, k in GROUPS]
        if gs[0]:
            v.addWidget(gs[0])
        row2 = QHBoxLayout(); row2.setSpacing(12)
        for g in gs[1:]:
            if g:
                row2.addWidget(g, g.n)
        v.addLayout(row2); v.addStretch()
        sc = QScrollArea(); sc.setWidgetResizable(True); sc.setFrameShape(QFrame.NoFrame); sc.setWidget(inner); sc.setStyleSheet("QScrollArea{background:transparent;border:none}"); sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        sc.viewport().setAutoFillBackground(False); inner.setAutoFillBackground(False); inner.setStyleSheet("QWidget#__x{}"); return sc

    def open(self, key):
        if key != "home" and not self.can(SECTIONS[key][4]):
            return pages.say(self, "ليس لديك صلاحية لهذا القسم.", True, "صلاحيات")
        self.cur = key; self.bg.set_theme(key)
        self.stack.setCurrentIndex(self.index[key])
        w = self.stack.currentWidget()
        if key == "home":
            self.back.hide(); self.crumb.setText("ZK Attendance Pro"); self.dash.refresh()
        else:
            self.back.show(); self.crumb.setText("  " + SECTIONS[key][0])
        if hasattr(w, "refresh") and key != "home":
            w.refresh()
        self._fade(w)

    def _fade(self, w):
        if pages.SYNC:
            return
        eff = QGraphicsOpacityEffect(w); w.setGraphicsEffect(eff)
        an = QPropertyAnimation(eff, b"opacity", w); an.setDuration(320); an.setStartValue(0.0); an.setEndValue(1.0); an.setEasingCurve(QEasingCurve.OutCubic)
        an.finished.connect(lambda: w.setGraphicsEffect(None)); w._fade_anim = an; an.start()


# ------------------------------------------------------------------ التشغيل
def start_db(app):
    """يرجع (db, master_key) أو None."""
    sig = vault.recall()
    key = lic.key_from_sig(sig) if sig else None
    first = not os.path.exists(CONN_FILE)
    if key is not None and first:          # مفتاح محفوظ لكن لا يوجد ملف اتصال: ابدأ من جديد
        vault.forget(); key = None
    while key is None:
        dlg = DbCodeDialog(first)
        if dlg.exec() != QDialog.Accepted:
            return None
        ok, m, key = lic.verify_dbcode(dlg.code.toPlainText())
        if not ok:
            msg(None, "كود قاعدة البيانات", m, True); key = None; continue
        try:
            if first:
                sqlsrv.provision(dlg.server.text().strip() or DEFAULT_SERVER, "ZKAttendancePro4", key, CONN_FILE)
            db = sqlsrv.open_db(CONN_FILE, key)
        except Exception as ex:
            msg(None, "SQL Server", "تعذّر الاتصال/التجهيز:\n%s\n\nتأكد أن SQL Server يعمل وأن لديك صلاحية مدير على هذا الجهاز عند أول تشغيل." % str(ex)[:400], True); key = None; continue
        sig2 = lf.verify_dbcode(dlg.code.toPlainText(), lic._pub(), lic.machine_id())
        vault.remember(sig2)
        return db, key
    return sqlsrv.open_db(CONN_FILE, key), key


def main():
    app = QApplication(sys.argv)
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
    win = MainWindow(Repo(db, key), lc, ld.user)
    win.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
