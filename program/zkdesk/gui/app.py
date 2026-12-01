"""نوافذ PySide6: تشغيل ← كود قاعدة البيانات ← SQL Server ← تفعيل ← دخول ← النافذة الرئيسية."""
import os, sys, json, urllib.parse
from PySide6.QtCore import QSize, Qt, QUrl
from PySide6.QtGui import QDesktopServices, QFont
from PySide6.QtWidgets import (QApplication, QDialog, QDialogButtonBox, QFormLayout, QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
                               QMainWindow, QMessageBox, QPlainTextEdit, QPushButton, QStackedWidget, QVBoxLayout, QWidget)
from zkapp import license as lic, licformat as lf, security, vault
from zkapp.config import DATA_DIR
from .. import schema, sqlsrv
from ..licensing import Licensing
from ..repo import Repo
from . import pages, theme
from .pages import EmployeeDialog

VERSION = "4.1"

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
    def __init__(self, repo_db, first):
        super().__init__()
        self.db, self.first, self.user = repo_db, first, None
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
        bb = ar(bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)); bb.accepted.connect(self.go); bb.rejected.connect(self.reject); f.addRow(bb)

    def go(self):
        u, p = self.u.text().strip().lower(), self.p.text()
        if self.first:
            if p != self.p2.text():
                return msg(self, "خطأ", "كلمتا السر غير متطابقتين", True)
            bad = security.strong_enough(p, u)
            if bad or not u:
                return msg(self, "خطأ", bad or "اسم المستخدم مطلوب", True)
            self.db.insert("users", {"username": u, "full_name": self.fn.text().strip(), "pass_hash": security.hash_pw(p), "role": "admin", "perms": "*"})
        r = self.db.one("SELECT * FROM users WHERE username=? AND active=1", (u,))
        if not r or not security.check_pw(p, r["pass_hash"]):
            return msg(self, "خطأ", "بيانات الدخول غير صحيحة", True)
        self.user = r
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


class MainWindow(QMainWindow):
    def __init__(self, repo, lc, user):
        super().__init__()
        self.repo, self.lc, self.user = repo, lc, user
        self.setWindowTitle("ZK Attendance Pro %s - %s" % (VERSION, user.get("full_name") or user["username"]))
        self.resize(1280, 800)
        body = QWidget(); h = QHBoxLayout(body); h.setContentsMargins(14, 14, 14, 14); h.setSpacing(14); self.setCentralWidget(body)
        self.side, self.stack = QListWidget(), QStackedWidget(); self.side.setObjectName("side"); self.side.setFixedWidth(235); self.side.setIconSize(QSize(26, 26))
        self.side.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff); self.side.setStyleSheet("QListWidget#side::item { padding: 8px 10px; margin: 2px; }")
        nav = QVBoxLayout(); nav.addWidget(brand_label(150)); nav.addWidget(self.side, 1)
        who = QLabel("👤 %s" % (user.get("full_name") or user["username"])); who.setObjectName("hint"); who.setAlignment(Qt.AlignCenter); nav.addWidget(who)
        h.addWidget(self.stack, 1); h.addLayout(nav)
        self.pages = [("لوحة التحكم", "dash", pages.DashboardPage(repo, lc)), ("الموظفون", "emp", pages.EmployeesPage(repo, lc)), ("الأقسام", "dept", pages.departments_page(repo, lc)),
                      ("الورديات والعطل", "shift", pages.shifts_page(repo, lc)), ("أجهزة البصمة", "device", pages.DevicesPage(repo, lc)),
                      ("الحضور والتقارير", "chart", pages.ReportsPage(repo, lc)), ("الرواتب", "money", pages.PayrollPage(repo, lc)), ("الترخيص", "key", LicensePage(repo, lc))]
        for name, ic, w in self.pages:
            self.side.addItem(QListWidgetItem(theme.icon(ic), name)); self.stack.addWidget(w)
        self.side.currentRowChanged.connect(self.go); self.side.setCurrentRow(0)

    def go(self, i):
        self.stack.setCurrentIndex(i)
        w = self.stack.currentWidget()
        if hasattr(w, "refresh"):
            w.refresh()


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
