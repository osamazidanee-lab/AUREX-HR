"""صفحات البرنامج الزجاجية: لوحة التحكم، الموظفون، الأقسام، الورديات، الأجهزة، الحضور والتقارير، الرواتب."""
import os
from datetime import date, datetime, timedelta
from PySide6.QtCore import QDate, QThread, QTime, QTimer, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPageLayout, QPageSize, QPdfWriter, QTextDocument
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QComboBox, QDateEdit, QDialog, QDialogButtonBox, QDoubleSpinBox, QFileDialog, QFormLayout,
                               QFrame, QGridLayout, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMessageBox, QPlainTextEdit, QPushButton, QSpinBox,
                               QTableWidget, QTableWidgetItem, QTabWidget, QTimeEdit, QVBoxLayout, QWidget)
from .. import attendance as A, export, zkdevice

SYNC = False            # الاختبارات تضبطه True لتنفيذ العمليات الطويلة بدون خيوط
STATUS_COL = {"present": "#7CF5B1", "late": "#FFD27C", "absent": "#FF8FA3", "off": "#9fb4e8", "incomplete": "#FFB36B", "offwork": "#a5d8ff", "pending": "#cfe0ff"}


def say(parent, text, error=False, title="ZK Attendance Pro"):
    (QMessageBox.warning if error else QMessageBox.information)(parent, title, text)


def ask(parent, text):
    return QMessageBox.question(parent, "تأكيد", text) == QMessageBox.Yes


def ar(bb):
    for std, text in ((QDialogButtonBox.Ok, "موافق"), (QDialogButtonBox.Cancel, "إلغاء"), (QDialogButtonBox.Save, "حفظ"), (QDialogButtonBox.Close, "إغلاق")):
        b = bb.button(std)
        if b:
            b.setText(text)
    return bb


def make_table(headers, stretch=True):
    t = QTableWidget(0, len(headers)); t.setHorizontalHeaderLabels(headers)
    t.setEditTriggers(QAbstractItemView.NoEditTriggers); t.setSelectionBehavior(QAbstractItemView.SelectRows); t.setSelectionMode(QAbstractItemView.SingleSelection)
    t.setAlternatingRowColors(True); t.verticalHeader().setVisible(False); t.setShowGrid(False)
    h = t.horizontalHeader(); h.setSectionResizeMode(QHeaderView.Stretch if stretch else QHeaderView.ResizeToContents); t.verticalHeader().setDefaultSectionSize(34)
    return t


def fill(t, rows, colors=None):
    t.setRowCount(len(rows))
    for i, r in enumerate(rows):
        for j, c in enumerate(r):
            it = QTableWidgetItem("" if c is None else str(c)); it.setTextAlignment(Qt.AlignCenter)
            if colors and colors[i]:
                it.setForeground(QColor(colors[i]))
            t.setItem(i, j, it)


def card(big="0", cap="", accent="#8fb4ff"):
    f = QFrame(); f.setObjectName("card"); v = QVBoxLayout(f)
    b = QLabel(str(big)); b.setObjectName("big"); b.setAlignment(Qt.AlignCenter); b.setStyleSheet("color:%s" % accent)
    c = QLabel(cap); c.setObjectName("cap"); c.setAlignment(Qt.AlignCenter)
    v.addWidget(b); v.addWidget(c); f.big = b
    return f


def head(title, hint=""):
    w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(0)
    t = QLabel(title); t.setObjectName("title"); v.addWidget(t)
    if hint:
        h = QLabel(hint); h.setObjectName("hint"); h.setWordWrap(True); v.addWidget(h)
    return w


def btn(text, fn, tip=""):
    b = QPushButton(text); b.clicked.connect(lambda *_: fn())
    if tip:
        b.setToolTip(tip)
    return b


class _Worker(QThread):
    done = Signal(object, object)

    def __init__(self, fn):
        super().__init__(); self.fn = fn

    def run(self):
        try:
            self.done.emit(self.fn(), None)
        except Exception as e:
            self.done.emit(None, e)


def run_bg(owner, fn, cb):
    """ينفّذ fn في خيط ثم يستدعي cb(result, error) في الواجهة."""
    if SYNC:
        try:
            r, e = fn(), None
        except Exception as ex:
            r, e = None, ex
        return cb(r, e)
    w = _Worker(fn); owner.__dict__.setdefault("_ws", []).append(w)

    def fin(r, e):
        owner._ws.remove(w); QApplication_restore(); cb(r, e)
    w.done.connect(fin); QApplication_busy(); w.start()


def QApplication_busy():
    from PySide6.QtWidgets import QApplication
    QApplication.setOverrideCursor(Qt.BusyCursor)


def QApplication_restore():
    from PySide6.QtWidgets import QApplication
    QApplication.restoreOverrideCursor()


# ------------------------------------------------------------------ تصدير
def save_pdf(path, title, headers, rows):
    esc = lambda s: str(s).replace("&", "&amp;").replace("<", "&lt;")
    html = "<html dir='rtl'><body style='font-family:Segoe UI;font-size:9pt'><h2 style='color:#2b3a8c'>%s</h2><p>%s &mdash; Osama Zidan IT &amp; Communication Technology</p>" % (esc(title), datetime.now().strftime("%Y-%m-%d %H:%M"))
    html += "<table border='1' cellspacing='0' cellpadding='4' width='100%'><tr style='background:#2b3a8c;color:white'>" + "".join("<th>%s</th>" % esc(h) for h in headers) + "</tr>"
    for r in rows:
        html += "<tr>" + "".join("<td align='center'>%s</td>" % esc(c) for c in r) + "</tr>"
    doc = QTextDocument(); doc.setHtml(html + "</table></body></html>")
    w = QPdfWriter(path); w.setPageSize(QPageSize(QPageSize.A4)); w.setPageOrientation(QPageLayout.Landscape if len(headers) > 7 else QPageLayout.Portrait)
    doc.print_(w)


def export_table(parent, title, headers, rows, name="report"):
    path, flt = QFileDialog.getSaveFileName(parent, "تصدير", name, "Excel (*.xlsx);;PDF (*.pdf);;CSV (*.csv)")
    if not path:
        return None
    try:
        low = path.lower()
        if low.endswith(".pdf") or "PDF" in flt and "." not in os.path.basename(path):
            path = path if low.endswith(".pdf") else path + ".pdf"; save_pdf(path, title, headers, rows)
        elif low.endswith(".csv"):
            export.to_csv(path, headers, rows)
        else:
            path = path if low.endswith(".xlsx") else path + ".xlsx"; export.to_xlsx(path, headers, rows, title)
    except Exception as e:
        say(parent, "تعذّر التصدير: %s" % e, True); return None
    say(parent, "تم الحفظ:\n%s" % path); return path


# ------------------------------------------------------------------ الصفحة الأم
class Page(QWidget):
    def __init__(self, repo, lc, title, hint=""):
        super().__init__()
        self.repo, self.lc = repo, lc
        self.v = QVBoxLayout(self); self.v.setSpacing(10); self.v.addWidget(head(title, hint))

    def refresh(self):
        pass


# ------------------------------------------------------------------ لوحة التحكم
class DashboardPage(Page):
    def __init__(self, repo, lc):
        super().__init__(repo, lc, "لوحة التحكم", "نظرة سريعة على حضور اليوم والأجهزة")
        g = QHBoxLayout(); self.c = [card(0, t, a) for t, a in (("الموظفون النشطون", "#a5d8ff"), ("حضروا اليوم", "#7CF5B1"), ("متأخرون اليوم", "#FFD27C"),
                                                              ("لم يبصموا بعد", "#FF8FA3"), ("الأجهزة", "#d0b0ff"))]
        [g.addWidget(c) for c in self.c]; self.v.addLayout(g)
        row = QHBoxLayout()
        left = QVBoxLayout(); left.addWidget(QLabel("<b>آخر البصمات</b>")); self.t = make_table(["الموظف", "الوقت", "الجهاز"]); left.addWidget(self.t)
        right = QVBoxLayout(); right.addWidget(QLabel("<b>حالة الأجهزة</b>")); self.d = make_table(["الجهاز", "العنوان", "آخر سحب"], False); self.d.horizontalHeader().setStretchLastSection(True); right.addWidget(self.d)
        row.addLayout(left, 3); row.addLayout(right, 2); self.v.addLayout(row, 1)
        self.timer = QTimer(self); self.timer.timeout.connect(self.refresh); self.timer.start(30000)

    def refresh(self):
        r = self.repo; emps = r.employees(); today = date.today()
        shifts = {s["id"]: s for s in r.shifts()}; dflt = next((s for s in shifts.values() if s["active"]), None)
        first = {}
        for p in r.punches(today.isoformat() + " 00:00:00", (today + timedelta(days=1)).isoformat() + " 00:00:00"):
            first.setdefault(p["code"], p["ts"])
        late = 0
        for e in emps:
            if e["code"] in first:
                row = A.day_row(today, shifts.get(e["shift_id"]) or dflt, [datetime.strptime(first[e["code"]][:19], A.FMT), datetime.strptime(first[e["code"]][:19], A.FMT) + timedelta(minutes=5)])
                late += 1 if row["late"] else 0
        present = sum(1 for e in emps if e["code"] in first)
        weekend = A.is_weekend(today, dflt or A.DEFAULT_SHIFT)
        devs = r.devices()
        for c, v in zip(self.c, (len(emps), present, late, 0 if weekend else len(emps) - present, len(devs))):
            c.big.setText(str(v))
        names = {e["code"]: e["name"] for e in emps}; dn = {d["id"]: d["name"] for d in devs}
        fill(self.t, [(names.get(p["code"], p["code"]), p["ts"], dn.get(p["device_id"], "يدوي")) for p in r.recent_punches(12)])
        fill(self.d, [(d["name"], "%s:%s" % (d["ip"], d["port"]), d["last_sync"] or "لم يُسحب بعد") for d in devs])


# ------------------------------------------------------------------ الموظفون
class EmployeeDialog(QDialog):
    METHODS = (("finger", "بصمة إصبع"), ("palm", "بصمة كف"), ("password", "كلمة مرور"), ("card", "بطاقة"), ("face", "وجه"))

    def __init__(self, repo, emp=None):
        super().__init__()
        self.repo, self.emp = repo, emp
        self.setWindowTitle("بيانات الموظف" if emp else "موظف جديد"); self.resize(560, 520)
        e = emp or {}
        v = QVBoxLayout(self); tabs = QTabWidget(); v.addWidget(tabs)
        g = lambda k: str(e.get(k, "") if e.get(k) is not None else "")
        self.code, self.name_ar, self.name_en, self.job, self.hire = QLineEdit(g("code")), QLineEdit(g("name_ar")), QLineEdit(g("name_en")), QLineEdit(g("job_title")), QLineEdit(g("hire_date"))
        self.hire.setPlaceholderText("YYYY-MM-DD")
        self.code.setEnabled(emp is None)
        self.dept, self.shift = QComboBox(), QComboBox()
        self.dept.addItem("— بلا قسم —", None); [self.dept.addItem(d["name_ar"], d["id"]) for d in repo.departments()]
        self.shift.addItem("— الوردية الافتراضية —", None); [self.shift.addItem(s["name"], s["id"]) for s in repo.shifts()]
        for cb, key in ((self.dept, "dept_id"), (self.shift, "shift_id")):
            cb.setCurrentIndex(max(cb.findData(e.get(key)), 0))
        self.active = QCheckBox("موظف نشط"); self.active.setChecked(bool(e.get("active", 1)))
        t1 = QWidget(); f = QFormLayout(t1)
        for lbl, w in (("رقم الموظف", self.code), ("الاسم بالعربي", self.name_ar), ("الاسم بالإنجليزي", self.name_en), ("المسمى الوظيفي", self.job), ("القسم", self.dept),
                       ("الوردية", self.shift), ("تاريخ التعيين", self.hire), ("", self.active)):
            f.addRow(lbl, w)
        tabs.addTab(t1, "الأساسية")
        self.phone, self.nid, self.email, self.notes = QLineEdit(g("phone")), QLineEdit(g("national_id")), QLineEdit(g("email")), QPlainTextEdit(g("notes"))
        t2 = QWidget(); f = QFormLayout(t2)
        for lbl, w in (("الهاتف (مشفّر)", self.phone), ("رقم الهوية (مشفّر)", self.nid), ("البريد (مشفّر)", self.email), ("ملاحظات", self.notes)):
            f.addRow(lbl, w)
        tabs.addTab(t2, "الشخصية")
        self.stype = QComboBox(); self.stype.addItem("بالساعة", "hourly"); self.stype.addItem("شهري ثابت", "monthly"); self.stype.setCurrentIndex(0 if e.get("salary_type", "hourly") == "hourly" else 1)
        self.rate, self.base, self.allow = QDoubleSpinBox(), QDoubleSpinBox(), QDoubleSpinBox()
        for w, k in ((self.rate, "hourly_rate"), (self.base, "base_salary"), (self.allow, "allowances")):
            w.setMaximum(10 ** 7); w.setDecimals(2); w.setValue(float(e.get(k) or 0))
        t3 = QWidget(); f = QFormLayout(t3)
        for lbl, w in (("نوع الراتب", self.stype), ("أجر الساعة", self.rate), ("الراتب الأساسي الشهري", self.base), ("بدلات ثابتة شهرية", self.allow)):
            f.addRow(lbl, w)
        f.addRow(QLabel("الأجور مشفّرة داخل قاعدة البيانات."))
        tabs.addTab(t3, "الراتب")
        self.card, self.uid = QLineEdit(g("card_no")), QSpinBox(); self.uid.setMaximum(65535); self.uid.setValue(int(e.get("device_uid") or 0))
        have = set((e.get("auth_methods") or "finger,palm,password,card,face").split(","))
        self.meth = {k: QCheckBox(t) for k, t in self.METHODS}; [self.meth[k].setChecked(k in have) for k in self.meth]
        t4 = QWidget(); f = QFormLayout(t4); f.addRow("رقم البطاقة", self.card); f.addRow("رقم المستخدم على الجهاز (UID)", self.uid)
        for k in self.meth:
            f.addRow("", self.meth[k])
        f.addRow(QLabel("البصمات نفسها (إصبع/كف/وجه) تُسجَّل على الجهاز مباشرة، والبرنامج يرسل الرقم والاسم والبطاقة."))
        tabs.addTab(t4, "البصمة")
        bb = ar(QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)); bb.accepted.connect(self.save); bb.rejected.connect(self.reject); v.addWidget(bb)

    def save(self):
        hd = self.hire.text().strip()
        if hd:
            try:
                datetime.strptime(hd, "%Y-%m-%d")
            except ValueError:
                return say(self, "تاريخ التعيين يجب أن يكون بصيغة YYYY-MM-DD", True)
        d = dict(name_ar=self.name_ar.text().strip(), name_en=self.name_en.text().strip(), job_title=self.job.text().strip(), phone=self.phone.text().strip(),
                 national_id=self.nid.text().strip(), email=self.email.text().strip(), notes=self.notes.toPlainText(), hire_date=hd,
                 dept_id=self.dept.currentData(), shift_id=self.shift.currentData(), salary_type=self.stype.currentData(), hourly_rate=self.rate.value(),
                 base_salary=self.base.value(), allowances=self.allow.value(), card_no=self.card.text().strip(), device_uid=self.uid.value(),
                 auth_methods=",".join(k for k, c in self.meth.items() if c.isChecked()), active=1 if self.active.isChecked() else 0)
        try:
            if self.emp:
                self.repo.update_employee(self.emp["id"], **d)
            else:
                self.repo.add_employee(code=self.code.text(), **d)
        except ValueError as ex:
            return say(self, str(ex), True)
        self.accept()


class EmployeesPage(Page):
    HEAD = ["الرقم", "الاسم", "الاسم EN", "القسم", "المسمى", "الوردية", "الهاتف", "الراتب", "الحالة"]

    def __init__(self, repo, lc):
        super().__init__(repo, lc, "الموظفون", "إضافة وتعديل وتعطيل الموظفين — الهاتف والهوية والأجور مشفّرة")
        top = QHBoxLayout()
        self.q = QLineEdit(); self.q.setPlaceholderText("🔎  بحث بالاسم / الرقم / الهاتف ..."); self.q.textChanged.connect(self.refresh)
        self.dept = QComboBox(); self.dept.currentIndexChanged.connect(self.refresh)
        self.inactive = QCheckBox("إظهار غير النشطين"); self.inactive.toggled.connect(self.refresh)
        top.addWidget(self.q, 1); top.addWidget(self.dept); top.addWidget(self.inactive); self.v.addLayout(top)
        self.t = make_table(self.HEAD); self.t.doubleClicked.connect(self.on_edit); self.v.addWidget(self.t, 1)
        row = QHBoxLayout()
        for text, fn in (("➕ إضافة", self.on_add), ("✏️ تعديل", self.on_edit), ("⏸ تعطيل / تفعيل", self.on_toggle), ("🗑 حذف", self.on_del), ("📤 تصدير", self.on_export)):
            row.addWidget(btn(text, fn))
        self.count = QLabel(""); row.addStretch(); row.addWidget(self.count); self.v.addLayout(row)
        self.rows = []; self._fill_depts(); self.refresh()

    def _fill_depts(self):
        cur = self.dept.currentData(); self.dept.blockSignals(True); self.dept.clear(); self.dept.addItem("كل الأقسام", None)
        [self.dept.addItem(d["name_ar"], d["id"]) for d in self.repo.departments()]; self.dept.setCurrentIndex(max(self.dept.findData(cur), 0)); self.dept.blockSignals(False)

    def refresh(self):
        r = self.repo; self._fill_depts()
        dn = {d["id"]: d["name_ar"] for d in r.departments()}; sn = {s["id"]: s["name"] for s in r.shifts()}
        q = self.q.text().strip().lower(); did = self.dept.currentData()
        self.rows = [e for e in r.employees(active_only=not self.inactive.isChecked())
                     if (not did or e["dept_id"] == did) and (not q or q in (e["code"] + e["name_ar"] + e["name_en"] + e["phone"] + e["job_title"]).lower())]
        data = [(e["code"], e["name_ar"], e["name_en"], dn.get(e["dept_id"], ""), e["job_title"], sn.get(e["shift_id"], ""), e["phone"],
                 ("%.2f/س" % e["hourly_rate"]) if e["salary_type"] == "hourly" else ("%.2f/ش" % e["base_salary"]), "نشط" if e["active"] else "معطّل") for e in self.rows]
        fill(self.t, data, [None if e["active"] else "#9aa8c7" for e in self.rows]); self.count.setText("%d موظف" % len(self.rows))

    def cur(self):
        i = self.t.currentRow(); return self.rows[i] if 0 <= i < len(self.rows) else None

    def on_add(self):
        mx = self.lc.limits()[0]
        if mx and len(self.repo.employees(False)) >= mx:
            return say(self, "بلغت حد الموظفين في ترخيصك (%d)" % mx, True)
        if EmployeeDialog(self.repo).exec() == QDialog.Accepted:
            self.refresh()

    def on_edit(self, *_):
        e = self.cur()
        if e and EmployeeDialog(self.repo, e).exec() == QDialog.Accepted:
            self.refresh()

    def on_toggle(self):
        e = self.cur()
        if e:
            self.repo.set_employee_active(e["id"], not e["active"]); self.refresh()

    def on_del(self):
        e = self.cur()
        if e and ask(self, "حذف الموظف «%s» نهائياً؟ (بصماته القديمة تبقى في السجل). يمكنك تعطيله بدل الحذف." % e["name"]):
            self.repo.delete_employee(e["id"]); self.refresh()

    def on_export(self):
        export_table(self, "قائمة الموظفين", self.HEAD, [[self.t.item(i, j).text() for j in range(self.t.columnCount())] for i in range(self.t.rowCount())], "employees")


# ------------------------------------------------------------------ الأقسام والورديات
class SimpleDialog(QDialog):
    def __init__(self, title, fields, values=None):
        super().__init__(); self.setWindowTitle(title); self.resize(380, 160); f = QFormLayout(self); self.w = {}
        for k, lbl in fields:
            self.w[k] = QLineEdit((values or {}).get(k, "") or ""); f.addRow(lbl, self.w[k])
        bb = ar(QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)); bb.accepted.connect(self.accept); bb.rejected.connect(self.reject); f.addRow(bb)

    def vals(self):
        return {k: w.text().strip() for k, w in self.w.items()}


class GenericPage(Page):
    """جدول + إضافة/تعديل/حذف بسيط."""
    def __init__(self, repo, lc, title, hint, headers, loader, add=None, edit=None, delete=None, extra=()):
        super().__init__(repo, lc, title, hint)
        self.loader, self._add, self._edit, self._del = loader, add, edit, delete
        self.t = make_table(headers); self.t.doubleClicked.connect(self.on_edit); self.v.addWidget(self.t, 1)
        row = QHBoxLayout()
        for text, fn, ok in (("➕ إضافة", self.on_add, add), ("✏️ تعديل", self.on_edit, edit), ("🗑 حذف", self.on_del, delete)):
            if ok:
                row.addWidget(btn(text, fn))
        for text, fn in extra:
            row.addWidget(btn(text, fn))
        row.addStretch(); self.v.addLayout(row); self.rows = []; self.refresh()

    def refresh(self):
        self.rows = self.loader(); fill(self.t, [r[1] for r in self.rows])

    def cur(self):
        i = self.t.currentRow(); return self.rows[i] if 0 <= i < len(self.rows) else None

    def on_add(self):
        if self._add and self._add():
            self.refresh()

    def on_edit(self, *_):
        c = self.cur()
        if c and self._edit and self._edit(c[2]):
            self.refresh()

    def on_del(self):
        c = self.cur()
        if c and self._del and ask(self, "حذف السجل المحدد؟"):
            try:
                self._del(c[0])
            except Exception as e:
                return say(self, str(e), True)
            self.refresh()


def departments_page(repo, lc):
    def edit(d=None):
        dlg = SimpleDialog("قسم", (("name_ar", "اسم القسم"), ("name_en", "الاسم الإنجليزي"), ("manager", "المدير")), d)
        if dlg.exec() != QDialog.Accepted:
            return False
        v = dlg.vals()
        try:
            repo.update_department(d["id"], **v) if d else repo.add_department(**v)
        except Exception as e:
            say(None, "تعذّر الحفظ: %s" % e, True); return False
        return True
    return GenericPage(repo, lc, "الأقسام", "هيكل الشركة", ["القسم", "الاسم الإنجليزي", "المدير"],
                       lambda: [(d["id"], (d["name_ar"], d["name_en"], d["manager"]), d) for d in repo.departments()], lambda: edit(None), edit, repo.delete_department)


class ShiftDialog(QDialog):
    def __init__(self, shift=None):
        super().__init__(); self.setWindowTitle("وردية"); self.resize(420, 420); s = shift or {}; f = QFormLayout(self)
        self.name = QLineEdit(s.get("name", ""))
        self.start, self.end = QTimeEdit(QTime.fromString(s.get("start_t", "08:00"), "HH:mm")), QTimeEdit(QTime.fromString(s.get("end_t", "16:00"), "HH:mm"))
        for t in (self.start, self.end):
            t.setDisplayFormat("HH:mm")
        self.grace, self.brk = QSpinBox(), QSpinBox(); self.grace.setMaximum(240); self.brk.setMaximum(480); self.grace.setValue(int(s.get("grace_min", 10))); self.brk.setValue(int(s.get("break_min", 0)))
        self.ot = QDoubleSpinBox(); self.ot.setRange(1, 5); self.ot.setSingleStep(0.25); self.ot.setValue(float(s.get("ot_mult", 1.5)))
        for lbl, w in (("اسم الوردية", self.name), ("بداية الدوام", self.start), ("نهاية الدوام", self.end), ("سماح التأخير (دقيقة)", self.grace), ("مدة الاستراحة المخصومة (دقيقة)", self.brk), ("معامل الإضافي", self.ot)):
            f.addRow(lbl, w)
        have = set(str(s.get("weekend", "4,5")).split(",")); self.days = []
        for i, n in enumerate(A.DAYS_AR):
            c = QCheckBox(n); c.setChecked(str(i) in have); self.days.append(c); f.addRow("عطلة أسبوعية" if i == 0 else "", c)
        bb = ar(QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)); bb.accepted.connect(self.accept); bb.rejected.connect(self.reject); f.addRow(bb)

    def vals(self):
        return dict(name=self.name.text().strip(), start_t=self.start.time().toString("HH:mm"), end_t=self.end.time().toString("HH:mm"), grace_min=self.grace.value(),
                    break_min=self.brk.value(), ot_mult=self.ot.value(), weekend=",".join(str(i) for i, c in enumerate(self.days) if c.isChecked()))


class HolidaysDialog(QDialog):
    def __init__(self, repo):
        super().__init__(); self.repo = repo; self.setWindowTitle("العطل الرسمية"); self.resize(460, 420); v = QVBoxLayout(self)
        self.t = make_table(["التاريخ", "المناسبة"]); v.addWidget(self.t)
        r = QHBoxLayout(); self.d = QDateEdit(QDate.currentDate()); self.d.setCalendarPopup(True); self.d.setDisplayFormat("yyyy-MM-dd"); self.n = QLineEdit(); self.n.setPlaceholderText("المناسبة")
        r.addWidget(self.d); r.addWidget(self.n, 1); r.addWidget(btn("إضافة", self.add)); r.addWidget(btn("حذف", self.rm)); v.addLayout(r)
        bb = ar(QDialogButtonBox(QDialogButtonBox.Close)); bb.rejected.connect(self.reject); bb.accepted.connect(self.accept); v.addWidget(bb); self.load()

    def load(self):
        self.rows = self.repo.holidays(); fill(self.t, [(h["day"], h["name"]) for h in self.rows])

    def add(self):
        try:
            self.repo.add_holiday(self.d.date().toString("yyyy-MM-dd"), self.n.text().strip())
        except Exception:
            return say(self, "هذا التاريخ مسجّل مسبقاً", True)
        self.n.clear(); self.load()

    def rm(self):
        i = self.t.currentRow()
        if 0 <= i < len(self.rows):
            self.repo.delete_holiday(self.rows[i]["id"]); self.load()


def shifts_page(repo, lc):
    def edit(s=None):
        dlg = ShiftDialog(s)
        if dlg.exec() != QDialog.Accepted:
            return False
        v = dlg.vals()
        try:
            if s:
                repo.update_shift(s["id"], **v)
            else:
                repo.add_shift(**v)
        except Exception as e:
            say(None, "تعذّر الحفظ: %s" % e, True); return False
        return True
    wk = lambda w: "، ".join(A.DAYS_AR[int(i)] for i in str(w).split(",") if i != "")
    return GenericPage(repo, lc, "الورديات والعطل", "ساعات الدوام وسماح التأخير والإضافي والعطلة الأسبوعية", ["الوردية", "من", "إلى", "سماح (د)", "استراحة (د)", "الإضافي ×", "العطلة"],
                       lambda: [(s["id"], (s["name"], s["start_t"], s["end_t"], s["grace_min"], s["break_min"], s["ot_mult"], wk(s["weekend"])), s) for s in repo.shifts()],
                       lambda: edit(None), edit, repo.delete_shift, extra=(("🎉 العطل الرسمية", lambda: HolidaysDialog(repo).exec()),))


# ------------------------------------------------------------------ الأجهزة
class DeviceDialog(QDialog):
    def __init__(self, repo, dev=None):
        super().__init__(); self.repo, self.dev = repo, dev; self.setWindowTitle("جهاز بصمة"); self.resize(380, 240); d = dev or {}; f = QFormLayout(self)
        self.name, self.ip = QLineEdit(d.get("name", "")), QLineEdit(d.get("ip", "")); self.ip.setPlaceholderText("192.168.1.201"); self.ip.setLayoutDirection(Qt.LeftToRight)
        self.port, self.pw = QSpinBox(), QSpinBox(); self.port.setRange(1, 65535); self.port.setValue(int(d.get("port", 4370))); self.pw.setMaximum(999999); self.pw.setValue(int(d.get("password", 0)))
        for l, w in (("اسم الجهاز", self.name), ("عنوان IP", self.ip), ("المنفذ", self.port), ("كلمة سر الاتصال (0 = بلا)", self.pw)):
            f.addRow(l, w)
        bb = ar(QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)); bb.accepted.connect(self.save); bb.rejected.connect(self.reject); f.addRow(bb)

    def save(self):
        try:
            self.repo.save_device(self.dev["id"] if self.dev else None, self.name.text(), self.ip.text(), self.port.value(), self.pw.value())
        except ValueError as e:
            return say(self, str(e), True)
        self.accept()


class DevicesPage(Page):
    def __init__(self, repo, lc):
        super().__init__(repo, lc, "أجهزة البصمة", "أجهزة ZKTeco على الشبكة: اختبار الاتصال، سحب الحضور والمستخدمين، إرسال الموظفين، ضبط الوقت")
        self.t = make_table(["الجهاز", "العنوان", "المنفذ", "السيريال", "آخر سحب"]); self.v.addWidget(self.t, 1)
        r1, r2 = QHBoxLayout(), QHBoxLayout()
        for text, fn in (("➕ إضافة جهاز", self.on_add), ("✏️ تعديل", self.on_edit), ("🗑 حذف", self.on_del)):
            r1.addWidget(btn(text, fn))
        for text, fn in (("🔌 اختبار الاتصال", self.on_test), ("⬇️ سحب الحضور", self.on_collect), ("👥 سحب المستخدمين", self.on_pull), ("⬆️ إرسال الموظفين للجهاز", self.on_push), ("🕒 ضبط الوقت", self.on_time)):
            r2.addWidget(btn(text, fn))
        r1.addStretch(); self.v.addLayout(r1); self.v.addLayout(r2)
        self.log = QPlainTextEdit(); self.log.setReadOnly(True); self.log.setMaximumHeight(150); self.v.addWidget(self.log)
        self.rows = []; self.factory = None; self.refresh()

    def refresh(self):
        self.rows = self.repo.devices(); fill(self.t, [(d["name"], d["ip"], d["port"], d["serial"], d["last_sync"] or "—") for d in self.rows])

    def cur(self):
        i = self.t.currentRow()
        if not (0 <= i < len(self.rows)):
            say(self, "اختر جهازاً من القائمة أولاً"); return None
        return self.rows[i]

    def on_add(self):
        mx = self.lc.limits()[1]
        if mx and len(self.rows) >= mx:
            return say(self, "بلغت حد الأجهزة في ترخيصك (%d)" % mx, True)
        if DeviceDialog(self.repo).exec() == QDialog.Accepted:
            self.refresh()

    def on_edit(self):
        d = self.cur()
        if d and DeviceDialog(self.repo, d).exec() == QDialog.Accepted:
            self.refresh()

    def on_del(self):
        d = self.cur()
        if d and ask(self, "حذف الجهاز «%s»؟ (بصماته المسحوبة تبقى)" % d["name"]):
            self.repo.delete_device(d["id"]); self.refresh()

    def _go(self, title, fn, show):
        d = self.cur()
        if not d:
            return
        self.log.appendPlainText("⏳ %s ..." % title)

        def done(res, err):
            self.log.appendPlainText(("❌ فشل: %s" % err) if err else "✅ " + show(res)); self.refresh()
        run_bg(self, lambda: fn(d), done)

    def on_test(self):
        def show(steps):
            return "نتيجة الفحص:\n" + "\n".join("   %s %s: %s" % ("✔" if ok else "✘", n, m) for n, ok, m in steps)
        self._go("اختبار الاتصال", lambda d: zkdevice.test(d, self.factory), show)

    def on_collect(self):
        self._go("سحب الحضور", lambda d: zkdevice.collect(self.repo, d, self.lc.limits()[0], self.factory),
                 lambda r: "تم: %(new)d بصمة جديدة من %(total)d (مستخدمو الجهاز %(users)d، جدد %(new_users)d) خلال %(seconds)s ث" % r + ("، تجاوز حد الترخيص: %d" % r["skipped"] if r["skipped"] else ""))

    def on_pull(self):
        self._go("سحب المستخدمين", lambda d: zkdevice.pull_users(self.repo, d, False, self.lc.limits()[0], self.factory),
                 lambda r: "تم: %(total)d مستخدم (جدد %(new)d، محدّثون %(updated)d)" % r)

    def on_push(self):
        if self.cur() and ask(self, "إرسال الموظفين النشطين (الرقم والاسم والبطاقة) إلى الجهاز؟"):
            self._go("إرسال الموظفين", lambda d: zkdevice.push_users(self.repo, d, self.factory),
                     lambda r: "أُرسل %d موظف%s" % (r["sent"], ("، وتخطّى %d بلا رقم جهاز صالح" % len(r["skipped"])) if r["skipped"] else ""))

    def on_time(self):
        self._go("ضبط وقت الجهاز", lambda d: zkdevice.set_time(d, self.factory), lambda r: "تم ضبط وقت الجهاز على وقت هذا الكمبيوتر")


# ------------------------------------------------------------------ الحضور والتقارير
def month_choices(n=18):
    d, out = date.today().replace(day=1), []
    for _ in range(n):
        out.append(d.strftime("%Y-%m")); d = (d - timedelta(days=1)).replace(day=1)
    return out


class ManualPunchDialog(QDialog):
    def __init__(self, repo):
        super().__init__(); self.repo = repo; self.setWindowTitle("إضافة بصمة يدوية"); f = QFormLayout(self)
        self.emp = QComboBox(); [self.emp.addItem("%s — %s" % (e["code"], e["name"]), e["code"]) for e in repo.employees()]
        self.d = QDateEdit(QDate.currentDate()); self.d.setCalendarPopup(True); self.d.setDisplayFormat("yyyy-MM-dd")
        self.t = QTimeEdit(QTime.currentTime()); self.t.setDisplayFormat("HH:mm")
        for l, w in (("الموظف", self.emp), ("التاريخ", self.d), ("الوقت", self.t)):
            f.addRow(l, w)
        bb = ar(QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)); bb.accepted.connect(self.save); bb.rejected.connect(self.reject); f.addRow(bb)

    def save(self):
        if self.emp.currentData() is None:
            return say(self, "لا يوجد موظفون", True)
        ts = self.d.date().toString("yyyy-MM-dd") + " " + self.t.time().toString("HH:mm") + ":00"
        self.repo.add_punches(0, [(self.emp.currentData(), ts, 0, 0)], "manual"); self.accept()


class ReportsPage(Page):
    SUM_H = ["الرقم", "الموظف", "أيام الحضور", "الغياب", "أيام التأخير", "دقائق التأخير", "الساعات", "الإضافي", "بصمات ناقصة"]
    DET_H = ["التاريخ", "اليوم", "دخول", "خروج", "الساعات", "تأخير (د)", "خروج مبكر (د)", "إضافي (س)", "الحالة"]

    def __init__(self, repo, lc):
        super().__init__(repo, lc, "الحضور والتقارير", "اختر الشهر وموظفاً (أو الكل) — تأخير، غياب، ساعات، إضافي، وتصدير Excel / PDF")
        top = QHBoxLayout(); self.m, self.e = QComboBox(), QComboBox(); self.m.addItems(month_choices()); self.m.currentIndexChanged.connect(self.refresh); self.e.currentIndexChanged.connect(self.refresh)
        top.addWidget(QLabel("الشهر")); top.addWidget(self.m); top.addWidget(QLabel("الموظف")); top.addWidget(self.e, 1); top.addWidget(btn("➕ بصمة يدوية", self.manual)); top.addWidget(btn("📤 تصدير", self.export)); self.v.addLayout(top)
        g = QHBoxLayout(); self.c = [card(0, t, a) for t, a in (("أيام حضور", "#7CF5B1"), ("أيام غياب", "#FF8FA3"), ("أيام تأخير", "#FFD27C"), ("ساعات العمل", "#a5d8ff"), ("ساعات إضافية", "#d0b0ff"))]
        [g.addWidget(c) for c in self.c]; self.v.addLayout(g)
        self.t = make_table(self.SUM_H); self.v.addWidget(self.t, 1); self.cur_rows = ([], []); self._fill_emps(); self.refresh()

    def _fill_emps(self):
        cur = self.e.currentData(); self.e.blockSignals(True); self.e.clear(); self.e.addItem("كل الموظفين (ملخص)", None)
        [self.e.addItem("%s — %s" % (x["code"], x["name"]), x["id"]) for x in self.repo.employees()]; self.e.setCurrentIndex(max(self.e.findData(cur), 0)); self.e.blockSignals(False)

    def manual(self):
        if ManualPunchDialog(self.repo).exec() == QDialog.Accepted:
            self.refresh()

    def refresh(self):
        if not self.m.count():
            return
        self._fill_emps(); month, eid = self.m.currentText(), self.e.currentData()
        res = A.month_all(self.repo, month, eid)
        tot = {k: sum(r["s"][k] for r in res) for k in ("present", "absent", "late_days", "hours", "ot")}
        for c, k in zip(self.c, ("present", "absent", "late_days", "hours", "ot")):
            c.big.setText(("%g" % round(tot[k], 1)))
        if eid and res:
            rows = res[0]["rows"]; self.t.setColumnCount(len(self.DET_H)); self.t.setHorizontalHeaderLabels(self.DET_H)
            data = [(r["date"], r["day"], r["first"], r["last"], r["hours"] or "", r["late"] or "", r["early"] or "", r["ot"] or "", r["status"]) for r in rows]
            fill(self.t, data, [STATUS_COL.get(r["kind"]) for r in rows]); self.cur_rows = (self.DET_H, data)
        else:
            self.t.setColumnCount(len(self.SUM_H)); self.t.setHorizontalHeaderLabels(self.SUM_H)
            data = [(x["emp"]["code"], x["emp"]["name"], x["s"]["present"], x["s"]["absent"], x["s"]["late_days"], x["s"]["late_min"], x["s"]["hours"], x["s"]["ot"], x["s"]["incomplete"]) for x in res]
            fill(self.t, data); self.cur_rows = (self.SUM_H, data)

    def export(self):
        h, d = self.cur_rows
        export_table(self, "تقرير الحضور %s" % self.m.currentText(), h, d, "attendance_%s" % self.m.currentText())


class PayrollPage(Page):
    HEAD = ["الرقم", "الموظف", "النوع", "الساعات", "الإضافي", "أيام الغياب", "الأساسي", "الخصم", "أجر الإضافي", "البدلات", "الصافي"]

    def __init__(self, repo, lc):
        super().__init__(repo, lc, "كشف الرواتب", "يُحسب من البصمات والورديات: بالساعة = الساعات × الأجر، شهري = الأساسي − خصم الغياب، + الإضافي + البدلات")
        top = QHBoxLayout(); self.m = QComboBox(); self.m.addItems(month_choices()); self.m.currentIndexChanged.connect(self.refresh)
        top.addWidget(QLabel("الشهر")); top.addWidget(self.m); top.addStretch(); self.total = QLabel(""); top.addWidget(self.total); top.addWidget(btn("📤 تصدير", self.export)); self.v.addLayout(top)
        self.t = make_table(self.HEAD); self.v.addWidget(self.t, 1); self.data = []; self.refresh()

    def refresh(self):
        res = A.month_all(self.repo, self.m.currentText())
        self.data = [(x["emp"]["code"], x["emp"]["name"], "بالساعة" if x["emp"]["salary_type"] == "hourly" else "شهري", x["s"]["hours"], x["s"]["ot"], x["s"]["absent"],
                      x["pay"]["gross"], x["pay"]["deduct"], x["pay"]["ot_pay"], x["pay"]["allow"], x["pay"]["net"]) for x in res]
        fill(self.t, self.data); self.total.setText("<b>إجمالي الصافي: %.2f</b>" % sum(r[-1] for r in self.data))

    def export(self):
        export_table(self, "كشف الرواتب %s" % self.m.currentText(), self.HEAD, self.data + [("", "الإجمالي", "", "", "", "", "", "", "", "", round(sum(r[-1] for r in self.data), 2))], "payroll_%s" % self.m.currentText())
