"""دخان واجهة Qt بدون شاشة (offscreen): تُنشأ النافذة الرئيسية وصفحاتها وحوار الموظف على بيانات حقيقية."""
import os, sys
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import pytest
pytest.importorskip("PySide6")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PySide6.QtWidgets import QApplication
from zkdesk import schema
from zkdesk.sqlsrv import Db
from zkdesk.repo import Repo
from zkdesk.gui import app as gui

KEY = bytes(range(32))


class FakeLic:
    info = {"features": ["hr"], "name": "اختبار", "exp": None}
    def limits(self): return (2, 1)
    def has(self, f): return True


def test_main_window_and_pages(tmp_path):
    from datetime import date
    from types import SimpleNamespace as NS
    from zkdesk.gui import pages
    pages.SYNC = True
    qa = QApplication.instance() or QApplication([])
    from zkdesk.gui import theme; theme.apply(qa)
    db = Db.sqlite(); schema.create(db); repo = Repo(db, KEY)
    repo.add_department("المحاسبة"); repo.add_shift("صباحية"); repo.add_employee(code="1", name_ar="أحمد", phone="059", hourly_rate=10)
    today = date.today().isoformat()
    repo.add_punches(0, [("1", today + " 08:00:00", 0, 0), ("1", today + " 16:00:00", 0, 0)], "manual")
    w = gui.MainWindow(repo, FakeLic(), {"username": "admin", "full_name": "مدير"})
    assert w.side.count() == 8
    emp_page = w.stack.widget(1)
    assert emp_page.t.rowCount() == 1 and emp_page.t.item(0, 1).text() == "أحمد"
    d = gui.EmployeeDialog(repo, repo.employees()[0]); assert d.name_ar.text() == "أحمد"
    d.name_ar.setText("أحمد علي"); d.hire.setText("2025-01-01"); d.save(); emp_page.refresh()
    assert emp_page.t.item(0, 1).text() == "أحمد علي" and repo.employees()[0]["hire_date"] == "2025-01-01"
    for i in range(w.side.count()):
        w.side.setCurrentRow(i); qa.processEvents()
    dash = w.stack.widget(0); assert dash.c[0].big.text() == "1" and dash.c[1].big.text() == "1"
    # الأجهزة بجهاز وهمي
    dev = w.stack.widget(4)
    class U:  # مستخدم جهاز
        def __init__(s, uid, name): s.user_id, s.name, s.card, s.uid, s.privilege = str(uid), name, 0, uid, 0
    class A_:
        def __init__(s, uid, ts): s.user_id, s.timestamp, s.status, s.punch = str(uid), ts, 0, 0
    from datetime import datetime
    class Conn:
        def get_users(s): return [U(1, "Ahmed"), U(2, "سارة")]
        def get_attendance(s): return [A_(2, datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)), A_(2, datetime.now().replace(hour=17, minute=0, second=0, microsecond=0))]
        def get_serialnumber(s): return "SN123"
        def get_time(s): return datetime.now()
        def get_device_name(s): return "F18"
        def get_firmware_version(s): return "1"
        def set_user(s, **k): pass
        def set_time(s, t): pass
        def enable_device(s): pass
        def disconnect(s): pass
    dev.factory = lambda d: NS(connect=lambda: Conn())
    repo.save_device(None, "المدخل", "10.0.0.5"); dev.refresh(); dev.t.setCurrentCell(0, 0)
    dev.on_test(); dev.on_collect(); dev.on_pull(); dev.on_time()
    assert "SN123" in repo.devices()[0]["serial"] and len(repo.employees()) == 2
    assert "✅" in dev.log.toPlainText() and "❌" not in dev.log.toPlainText(), dev.log.toPlainText()
    rp = w.stack.widget(5); rp.refresh(); assert rp.t.rowCount() == 2
    rp.e.setCurrentIndex(1); assert rp.t.rowCount() >= 28
    pp = w.stack.widget(6); pp.refresh(); assert pp.t.rowCount() == 2
    out = str(tmp_path / "r.pdf"); pages.save_pdf(out, "تقرير", pp.HEAD, pp.data); import os; assert os.path.getsize(out) > 500
    for dlg in (pages.ShiftDialog(), pages.DeviceDialog(repo), pages.HolidaysDialog(repo), pages.ManualPunchDialog(repo)):
        assert dlg.windowTitle()
    from zkdesk.gui.app import brand_label
    assert brand_label().pixmap() is not None
