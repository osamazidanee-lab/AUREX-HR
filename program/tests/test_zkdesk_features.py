"""منطق الحضور والرواتب والأجهزة والتصدير (بدون واجهة)."""
import os, sys
from datetime import date, datetime
from types import SimpleNamespace as NS
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from zkdesk import attendance as A, export, schema, zkdevice
from zkdesk.sqlsrv import Db
from zkdesk.repo import Repo

KEY = bytes(range(32))


def mk():
    db = Db.sqlite(); schema.create(db); return Repo(db, KEY)


def test_day_rules():
    sh = {"start_t": "08:00", "end_t": "16:00", "grace_min": 10, "break_min": 0, "ot_mult": 1.5, "weekend": "4,5"}
    D = lambda d, t: datetime.strptime("2026-11-%02d %s" % (d, t), "%Y-%m-%d %H:%M")
    r = A.day_row(date(2026, 11, 2), sh, [D(2, "08:05"), D(2, "16:30")], today=date(2026, 12, 1))
    assert r["status"] == "حاضر" and r["late"] == 0 and r["ot"] == 0.5 and r["hours"] == 8.42
    r = A.day_row(date(2026, 11, 3), sh, [D(3, "08:30"), D(3, "15:00")], today=date(2026, 12, 1)); assert r["late"] == 30 and r["early"] == 60 and r["status"] == "متأخر"
    assert A.day_row(date(2026, 11, 4), sh, [D(4, "08:00")], today=date(2026, 12, 1))["status"] == "بصمة ناقصة"
    assert A.day_row(date(2026, 11, 5), sh, [], today=date(2026, 12, 1))["status"] == "غياب"
    assert A.day_row(date(2026, 11, 6), sh, [], today=date(2026, 12, 1))["status"] == "عطلة أسبوعية"
    assert A.day_row(date(2026, 11, 9), sh, [], "عيد", date(2026, 12, 1))["status"].startswith("عطلة رسمية")
    assert A.day_row(date(2026, 11, 7), sh, [D(7, "09:00"), D(7, "13:00")], today=date(2026, 12, 1))["kind"] == "offwork"


def test_payroll_and_month():
    repo = mk(); repo.add_shift("ص")
    e1 = repo.add_employee(code="1", name_ar="ساعة", hourly_rate=10, salary_type="hourly", allowances=50)
    e2 = repo.add_employee(code="2", name_ar="شهري", base_salary=2100, salary_type="monthly")
    repo.add_punches(1, [("1", "2026-11-02 08:00:00", 0, 0), ("1", "2026-11-02 17:00:00", 0, 0), ("2", "2026-11-02 08:00:00", 0, 0), ("2", "2026-11-02 16:00:00", 0, 0)])
    res = {x["emp"]["code"]: x for x in A.month_all(repo, "2026-11", today=date(2026, 11, 1))}
    assert res["1"]["s"]["hours"] == 9 and res["1"]["s"]["ot"] == 1 and res["1"]["pay"]["net"] == round(8 * 10 + 1 * 15 + 50, 2)
    assert res["2"]["s"]["absent"] == 0 and res["2"]["pay"]["net"] == 2100        # لا غياب حتى 1/11
    late = {x["emp"]["code"]: x for x in A.month_all(repo, "2026-11", today=date(2026, 12, 1))}
    assert late["2"]["s"]["absent"] > 0 and late["2"]["pay"]["net"] < 2100


def test_punch_dedupe_and_holidays():
    repo = mk()
    assert repo.add_punches(1, [("1", "2026-11-02 08:00:00", 0, 0), ("1", "2026-11-02 08:00:00", 0, 0)]) == 1
    assert repo.add_punches(1, [("1", "2026-11-02 08:00:00", 0, 0), ("1", "2026-11-02 09:00:00", 0, 0)]) == 1
    repo.add_holiday("2026-11-09", "عيد"); assert repo.holidays()[0]["name"] == "عيد"


class U:
    def __init__(s, uid, name, card=0): s.user_id, s.name, s.card, s.uid, s.privilege = str(uid), name, card, int(uid), 0


class FakeConn:
    sent = []
    def get_users(s): return [U(5, "Omar", 77), U(6, "ليلى")]
    def get_attendance(s): return [NS(user_id="5", timestamp=datetime(2026, 11, 2, 8, 0), status=1, punch=0), NS(user_id="5", timestamp=datetime(2026, 11, 2, 16, 0), status=1, punch=1)]
    def get_serialnumber(s): return "SN9"
    def get_time(s): return datetime.now()
    def set_user(s, **k): FakeConn.sent.append(k)
    def set_time(s, t): FakeConn.t = t
    def enable_device(s): pass
    def disconnect(s): pass


def test_device_flow():
    repo = mk(); did = repo.save_device(None, "D1", "10.0.0.2"); dev = repo.device(did)
    f = lambda d: NS(connect=lambda: FakeConn())
    r = zkdevice.collect(repo, dev, 0, f); assert r["new"] == 2 and r["new_users"] == 2
    assert repo.device(did)["serial"] == "SN9"
    assert {e["code"]: e for e in repo.employees()}["6"]["name_ar"] == "ليلى" and {e["code"]: e for e in repo.employees()}["5"]["name_en"] == "Omar"
    assert zkdevice.collect(repo, dev, 0, f)["new"] == 0                      # لا تكرار
    p = zkdevice.push_users(repo, dev, f); assert p["sent"] == 2 and FakeConn.sent[0]["user_id"] in ("5", "6")
    zkdevice.set_time(dev, f); assert FakeConn.t
    steps = zkdevice.test(dev, f); assert all(ok for _, ok, _ in steps)
    lim = mk(); d2 = lim.device(lim.save_device(None, "x", "1.1.1.1"))
    assert zkdevice.collect(lim, d2, 1, f)["skipped"] == 1                    # حد الترخيص


def test_export(tmp_path):
    export.to_csv(str(tmp_path / "a.csv"), ["a", "b"], [(1, "ع")]); assert "ع" in open(tmp_path / "a.csv", encoding="utf-8-sig").read()
    try:
        import openpyxl
    except ImportError:
        return
    export.to_xlsx(str(tmp_path / "a.xlsx"), ["a", "b"], [(1, 2)]); assert openpyxl.load_workbook(str(tmp_path / "a.xlsx")).active["A2"].value == 1
