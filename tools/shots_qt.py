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
    class FakeLic:
        info = {"features": ["hr"], "name": "شركة النور", "exp": None}
        def limits(self): return (100, 5)
        def has(self, f): return True
    db = Db.sqlite(); schema.create(db); repo = Repo(db, bytes(range(32)))
    for d in ("المحاسبة", "المبيعات", "المستودع"): repo.add_department(d)
    repo.add_shift("صباحية"); repo.add_shift("مسائية")
    for i, (n, ph) in enumerate((("أحمد خالد", "0591111111"), ("سارة محمود", "0592222222"), ("محمد علي", "0593333333"), ("ليلى حسن", "0594444444")), 1):
        repo.add_employee(code=str(i), name_ar=n, phone=ph)
    w = gui.MainWindow(repo, FakeLic(), {"username": "admin", "full_name": "مدير النظام"}); w.resize(1100, 700)
    for i in range(w.side.count()):
        w.side.setCurrentRow(i); snap(w, "%02d_page_%d" % (i + 1, i + 1), (1100, 700))
    snap(gui.EmployeeDialog(repo, repo.employees()[0]), "20_employee_dialog")
    snap(gui.DbCodeDialog(True), "21_db_code_dialog")
    snap(gui.LoginDialog(db, True), "22_first_login_dialog")
