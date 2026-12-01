"""لقطات حقيقية لواجهتي PySide6 (offscreen): python tools/shots_qt.py manager|desktop OUTDIR"""
import os, sys, tempfile
os.environ.setdefault("QT_QPA_PLATFORM", "windows" if sys.platform == "win32" else "offscreen")
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
mode, out = sys.argv[1], os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True)
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt
app = QApplication([]); app.setLayoutDirection(Qt.RightToLeft); app.setFont(QFont("Segoe UI", 10))


def snap(w, name, size=None):
    if size: w.resize(*size)
    w.show(); app.processEvents(); app.processEvents()
    w.grab().save(os.path.join(out, name + ".png")); print("saved", name)


if mode == "manager":
    os.environ["ZKM_DATA_DIR"] = tempfile.mkdtemp()
    sys.path[:0] = [os.path.join(root, "manager"), os.path.join(root, "manager")]
    from datetime import date, timedelta
    from zkapp import licformat as lf
    from zkmanager import gui, store, telegram_bot, theme
    theme.apply(app)
    V = store.Vault(); V.create("Owner-Pass-12345"); gui.store_v = V; gui.BOT = telegram_bot.Bot(V)
    V.save_tg(token="", enabled=False, bot="OsamaZidanIT_bot", mode="ask", months=12, preset="standard")
    data = [("شركة النور للتجارة", "B43C-6AA1-8763", 365, "full"), ("مصنع الأمل", "A1B2-C3D4-E5F6", 20, "standard"),
            ("مكتب الريان", "0F1E-2D3C-4B5A", -10, "basic"), ("مدارس المستقبل", "1A2B-3C4D-5E6F", 200, "full")]
    for n, m, d, p in data:
        V.issue(None, n, m, date.today() + timedelta(days=d), lf.PRESETS[p][1], 100, 5, phone="059000000", email="info@example.com")
    w = gui.MainWindow(); w.resize(1180, 760)
    names = ["01_dashboard", "02_new_license", "03_customers", "04_db_code", "05_telegram", "06_settings"]
    for i, n in enumerate(names):
        w.side.setCurrentRow(i); snap(w, n, (1180, 760))
    snap(gui.CodesDialog(V.customers()[0]), "07_codes_dialog", (680, 600))
    snap(gui.PasswordDialog(first=True), "00_first_run_password", (460, 240))
else:
    os.environ["ZK_DATA_DIR"] = tempfile.mkdtemp()
    sys.path.insert(0, os.path.join(root, "program"))
    from zkdesk import schema
    from zkdesk.sqlsrv import Db
    from zkdesk.repo import Repo
    from zkdesk.gui import app as gui
    from datetime import date, datetime, timedelta
    from zkdesk.gui import pages, theme
    theme.apply(app); pages.SYNC = True
    class FakeLic:
        info = {"features": ["hr", "payroll", "devices"], "name": "شركة النور", "exp": None}
        def limits(self): return (100, 5)
        def has(self, f): return True
    db = Db.sqlite(); schema.create(db); repo = Repo(db, bytes(range(32)))
    for d, m in (("المحاسبة", "سامر"), ("المبيعات", "هدى"), ("المستودع", "خالد")): repo.add_department(d, manager=m)
    repo.add_shift("صباحية"); repo.add_shift("مسائية", "14:00", "22:00")
    names = (("أحمد خالد", "0591111111", "محاسب", 1, "hourly", 22), ("سارة محمود", "0592222222", "مسؤولة مبيعات", 2, "monthly", 2600), ("محمد علي", "0593333333", "أمين مستودع", 3, "hourly", 18),
             ("ليلى حسن", "0594444444", "سكرتيرة", 1, "monthly", 2200), ("يوسف نبيل", "0595555555", "مندوب", 2, "hourly", 20), ("هنادي سامي", "0596666666", "محاسبة", 1, "monthly", 3000))
    import random; random.seed(7)
    for i, (n, ph, job, dep, st, pay) in enumerate(names, 1):
        repo.add_employee(code=str(i), name_ar=n, phone=ph, job_title=job, dept_id=dep, shift_id=1, salary_type=st, hourly_rate=pay if st == "hourly" else 0, base_salary=pay if st == "monthly" else 0, allowances=100, hire_date="2024-03-01")
    repo.save_device(None, "بوابة الدخول الرئيسية", "192.168.1.201"); repo.save_device(None, "مدخل المستودع", "192.168.1.202"); repo.mark_synced(1, "CKPA2133700012")
    today = date.today(); rows = []
    for back in range(0, 40):
        d = today - timedelta(days=back)
        if d.weekday() in (4, 5): continue
        for i in range(1, 7):
            if random.random() < 0.08 and back: continue
            inn = datetime(d.year, d.month, d.day, 8, 0) + timedelta(minutes=random.choice([-10, -3, 0, 4, 9, 25, 40]))
            outt = datetime(d.year, d.month, d.day, 16, 0) + timedelta(minutes=random.choice([-30, 0, 5, 20, 60, 90]))
            if back == 0 and outt > datetime.now(): outt = None
            rows.append((str(i), inn.strftime("%Y-%m-%d %H:%M:%S"), 0, 0))
            if outt: rows.append((str(i), outt.strftime("%Y-%m-%d %H:%M:%S"), 0, 1))
    repo.add_punches(1, rows)
    w = gui.MainWindow(repo, FakeLic(), {"username": "admin", "full_name": "أسامة زيدان"}); w.resize(1280, 800)
    for i, n in enumerate(("dashboard", "employees", "departments", "shifts", "devices", "reports", "payroll", "license")):
        w.side.setCurrentRow(i); app.processEvents()
        if n == "reports": w.stack.widget(5).m.setCurrentIndex(1)
        if n == "payroll": w.stack.widget(6).m.setCurrentIndex(1)
        snap(w, "%02d_%s" % (i + 1, n), (1280, 800))
    w.side.setCurrentRow(5); rp = w.stack.widget(5); rp.m.setCurrentIndex(1); rp.e.setCurrentIndex(1); app.processEvents(); snap(w, "09_report_detail", (1280, 800))
    w.side.setCurrentRow(4); dv = w.stack.widget(4); dv.log.setPlainText("✅ نتيجة الفحص:\n   ✔ الوصول للشبكة: المنفذ 4370 مفتوح\n   ✔ الاتصال بالجهاز: تم الاتصال بنجاح\n   ✔ ساعة الجهاز: فرق 2 ثانية\n✅ تم: 128 بصمة جديدة من 340 (مستخدمو الجهاز 6)"); snap(w, "10_devices_log", (1280, 800))
    snap(gui.EmployeeDialog(repo, repo.employees()[0]), "20_employee_dialog", (580, 540))
    snap(pages.ShiftDialog(repo.shifts()[0]), "21_shift_dialog", (440, 520))
    snap(pages.DeviceDialog(repo, repo.devices()[0]), "22_device_dialog", (400, 260))
    snap(gui.DbCodeDialog(True), "30_db_code_dialog")
    snap(gui.LoginDialog(db, True), "31_first_login_dialog")
