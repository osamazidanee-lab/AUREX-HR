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


def test_main_window_and_dialogs():
    qa = QApplication.instance() or QApplication([])
    db = Db.sqlite(); schema.create(db); repo = Repo(db, KEY)
    repo.add_department("المحاسبة"); repo.add_shift("صباحية"); repo.add_employee(code="1", name_ar="أحمد", phone="059")
    w = gui.MainWindow(repo, FakeLic(), {"username": "admin", "full_name": "مدير"})
    assert w.side.count() == 7
    emp_page = w.stack.widget(0)
    assert emp_page.t.rowCount() == 1 and emp_page.t.item(0, 1).text() == "أحمد"
    d = gui.EmployeeDialog(repo, repo.employees()[0]); assert d.name_ar.text() == "أحمد"
    d.name_ar.setText("أحمد علي"); d.save(); emp_page.refresh()
    assert emp_page.t.item(0, 1).text() == "أحمد علي"
    for i in range(w.side.count()):
        w.side.setCurrentRow(i)
