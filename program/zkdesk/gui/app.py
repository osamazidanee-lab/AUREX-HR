"""نوافذ PySide6: تشغيل ← كود قاعدة البيانات ← SQL Server ← تفعيل ← دخول ← النافذة الرئيسية."""
import os, sys, json, urllib.parse
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices, QFont
from PySide6.QtWidgets import (QApplication, QDialog, QDialogButtonBox, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget, QMainWindow,
                               QMessageBox, QPlainTextEdit, QPushButton, QStackedWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
                               QAbstractItemView, QComboBox, QDoubleSpinBox)
from zkapp import license as lic, licformat as lf, security, vault
from zkapp.config import DATA_DIR
from .. import schema, sqlsrv
from ..licensing import Licensing
from ..repo import Repo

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
        self.resize(520, 380)
        v = QVBoxLayout(self)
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
        self.resize(520, 340)
        v = QVBoxLayout(self)
        v.addWidget(QLabel("رقم الجهاز:  <b>%s</b>" % lic.machine_id()))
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
        f = QFormLayout(self)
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


class EmployeeDialog(QDialog):
    def __init__(self, repo, emp=None):
        super().__init__()
        self.repo, self.emp = repo, emp
        self.setWindowTitle("موظف")
        f = QFormLayout(self)
        e = emp or {}
        self.code, self.name_ar, self.name_en, self.job, self.phone = (QLineEdit(str(e.get(k, ""))) for k in ("code", "name_ar", "name_en", "job_title", "phone"))
        self.code.setEnabled(emp is None)
        self.dept, self.shift = QComboBox(), QComboBox()
        self.dept.addItem("— بلا قسم —", None); [self.dept.addItem(d["name_ar"], d["id"]) for d in repo.departments()]
        self.shift.addItem("— بلا وردية —", None); [self.shift.addItem(s["name"], s["id"]) for s in repo.shifts()]
        for cb, key in ((self.dept, "dept_id"), (self.shift, "shift_id")):
            i = cb.findData(e.get(key)); cb.setCurrentIndex(max(i, 0))
        self.stype = QComboBox(); self.stype.addItem("بالساعة", "hourly"); self.stype.addItem("شهري", "monthly")
        self.stype.setCurrentIndex(0 if e.get("salary_type", "hourly") == "hourly" else 1)
        self.rate, self.base = QDoubleSpinBox(), QDoubleSpinBox()
        for w, k in ((self.rate, "hourly_rate"), (self.base, "base_salary")):
            w.setMaximum(10 ** 7); w.setValue(float(e.get(k, 0) or 0))
        for lbl, w in (("رقم الموظف", self.code), ("الاسم بالعربي", self.name_ar), ("الاسم بالإنجليزي", self.name_en), ("المسمى الوظيفي", self.job),
                       ("الهاتف", self.phone), ("القسم", self.dept), ("الوردية", self.shift), ("نوع الراتب", self.stype),
                       ("أجر الساعة", self.rate), ("الراتب الأساسي", self.base)):
            f.addRow(lbl, w)
        bb = ar(bb = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)); bb.accepted.connect(self.save); bb.rejected.connect(self.reject); f.addRow(bb)

    def save(self):
        d = dict(name_ar=self.name_ar.text().strip(), name_en=self.name_en.text().strip(), job_title=self.job.text().strip(), phone=self.phone.text().strip(),
                 dept_id=self.dept.currentData(), shift_id=self.shift.currentData(), salary_type=self.stype.currentData(),
                 hourly_rate=self.rate.value(), base_salary=self.base.value())
        try:
            if self.emp:
                self.repo.update_employee(self.emp["id"], **d)
            else:
                self.repo.add_employee(code=self.code.text(), **d)
        except ValueError as ex:
            return msg(self, "خطأ", str(ex), True)
        self.accept()


# ------------------------------------------------------------------ صفحات
class TablePage(QWidget):
    """صفحة جدول عامة: أعمدة + صفوف + أزرار."""
    def __init__(self, headers, loader, add=None, edit=None, delete=None):
        super().__init__()
        self.loader, self.add, self.edit, self.delete = loader, add, edit, delete
        v = QVBoxLayout(self)
        row = QHBoxLayout()
        for text, fn in (("إضافة", self.on_add), ("تعديل", self.on_edit), ("حذف", self.on_del), ("تحديث", self.refresh)):
            if text in ("إضافة", "تعديل", "حذف") and not {"إضافة": add, "تعديل": edit, "حذف": delete}[text]:
                continue
            b = QPushButton(text); b.clicked.connect(fn); row.addWidget(b)
        row.addStretch(); v.addLayout(row)
        self.t = QTableWidget(0, len(headers)); self.t.setHorizontalHeaderLabels(headers)
        self.t.setEditTriggers(QAbstractItemView.NoEditTriggers); self.t.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.t.horizontalHeader().setStretchLastSection(True); v.addWidget(self.t)
        self.rows = []
        self.refresh()

    def refresh(self):
        self.rows = self.loader()
        self.t.setRowCount(len(self.rows))
        for i, (rid, cells, _) in enumerate(self.rows):
            for j, c in enumerate(cells):
                self.t.setItem(i, j, QTableWidgetItem(str(c)))

    def cur(self):
        r = self.t.currentRow()
        return self.rows[r] if 0 <= r < len(self.rows) else None

    def on_add(self):
        if self.add and self.add():
            self.refresh()

    def on_edit(self):
        c = self.cur()
        if c and self.edit and self.edit(c[2]):
            self.refresh()

    def on_del(self):
        c = self.cur()
        if c and self.delete and QMessageBox.question(self, "حذف", "حذف السجل المحدد؟") == QMessageBox.Yes:
            self.delete(c[0]); self.refresh()


class MainWindow(QMainWindow):
    def __init__(self, repo, lc, user):
        super().__init__()
        self.repo, self.lc, self.user = repo, lc, user
        self.setWindowTitle("ZK Attendance Pro 4 - %s" % (user.get("full_name") or user["username"]))
        self.resize(1180, 740)
        body = QWidget(); h = QHBoxLayout(body); self.setCentralWidget(body)
        self.side, self.stack = QListWidget(), QStackedWidget()
        self.side.setFixedWidth(210); h.addWidget(self.stack, 1); h.addWidget(self.side)
        pages = [("الموظفون", self.employees_page()), ("الأقسام", self.departments_page()), ("الورديات", self.shifts_page()),
                 ("الأجهزة والبصمات", self.soon("المرحلة 2")), ("التقارير", self.soon("المرحلة 2")), ("الرواتب", self.soon("المرحلة 3")), ("الترخيص", self.license_page())]
        for name, w in pages:
            self.side.addItem(name); self.stack.addWidget(w)
        self.side.currentRowChanged.connect(self.stack.setCurrentIndex); self.side.setCurrentRow(0)

    def soon(self, when):
        w = QLabel("قيد الإنشاء (%s)" % when); w.setAlignment(Qt.AlignCenter); return w

    def employees_page(self):
        r = self.repo

        def load():
            names = {d["id"]: d["name_ar"] for d in r.departments()}
            return [(e["id"], [e["code"], e["name"], names.get(e["dept_id"], ""), e["job_title"], e["phone"]], e) for e in r.employees()]

        def add():
            mx = self.lc.limits()[0]
            if mx and len(r.employees()) >= mx:
                msg(self, "الحد الأقصى", "بلغت حد الموظفين في ترخيصك (%d)" % mx, True); return False
            return EmployeeDialog(r).exec() == QDialog.Accepted
        return TablePage(["الرقم", "الاسم", "القسم", "المسمى", "الهاتف"], load, add, lambda e: EmployeeDialog(r, e).exec() == QDialog.Accepted, r.delete_employee)

    def departments_page(self):
        r = self.repo

        def add():
            from PySide6.QtWidgets import QInputDialog
            n, ok = QInputDialog.getText(self, "قسم جديد", "اسم القسم:")
            if ok:
                try:
                    r.add_department(n); return True
                except Exception as ex:
                    msg(self, "خطأ", str(ex), True)
            return False
        return TablePage(["القسم", "الاسم الإنجليزي", "المدير"], lambda: [(d["id"], [d["name_ar"], d["name_en"], d["manager"]], d) for d in r.departments()], add, None, r.delete_department)

    def shifts_page(self):
        r = self.repo

        def add():
            from PySide6.QtWidgets import QInputDialog
            n, ok = QInputDialog.getText(self, "وردية جديدة", "اسم الوردية (08:00-16:00 افتراضياً):")
            if ok:
                try:
                    r.add_shift(n); return True
                except Exception as ex:
                    msg(self, "خطأ", str(ex), True)
            return False
        return TablePage(["الوردية", "من", "إلى", "سماح (د)", "عطلة"], lambda: [(s["id"], [s["name"], s["start_t"], s["end_t"], s["grace_min"], s["weekend"]], s) for s in r.shifts()], add)

    def license_page(self):
        i = self.lc.info or {}
        feats = "، ".join(dict(lf.FEATURES).get(k, k) for k in i.get("features", []))
        w = QLabel("<h3>الترخيص</h3><p>رقم الجهاز: <b>%s</b></p><p>المرخّص له: <b>%s</b></p><p>الانتهاء: %s</p><p>الميزات: %s</p>" %
                   (lic.machine_id(), i.get("name", ""), i.get("exp") or "دائم", feats))
        w.setAlignment(Qt.AlignTop | Qt.AlignRight); w.setWordWrap(True); return w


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
    app.setLayoutDirection(Qt.RightToLeft); app.setFont(QFont("Segoe UI", 10))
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
