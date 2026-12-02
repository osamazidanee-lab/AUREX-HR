"""5.0.1: بطاقة الموظف، تقارير تيليجرام (جدول)، الجدولة، السحب التلقائي وتنبيه الانقطاع."""
import os, sys, json
from datetime import date, datetime
from types import SimpleNamespace as NS
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
from zkdesk import automation, schema, summary, tgreport
from zkdesk.sqlsrv import Db
from zkdesk.repo import Repo


def mk():
    db = Db.sqlite(); schema.create(db); r = Repo(db, bytes(range(32))); r.add_shift("ص"); return r


class Tg:
    def __init__(s, ok=True, desc=""): s.sent, s.ok, s.desc = [], ok, desc
    def __call__(s, req):
        s.sent.append(json.loads(req.data.decode("utf-8")))
        return json.dumps({"ok": s.ok, "description": s.desc}).encode()


def seed(repo):
    e = repo.add_employee(code="1", name_ar="أحمد", hourly_rate=10, salary_type="hourly")
    repo.add_punches(1, [("1", "2026-11-02 08:00:00", 0, 0), ("1", "2026-11-02 17:00:00", 0, 0)])
    repo.add_loan(e, 300, 100, "2026-11")
    return e


def test_employee_card():
    repo = mk(); e = seed(repo)
    c = summary.employee_card(repo, e, "2026-11", date(2026, 11, 3))
    assert c["days_worked"] == 1 and c["ot_hours"] == 1 and c["loans_new_count"] == 1 and c["loans_new_amount"] == 300 and c["loan_installment"] == 100


def test_reports_are_tables():
    repo = mk(); seed(repo)
    d = summary.daily_report(repo, date(2026, 11, 2), "شركة"); w = summary.weekly_report(repo, date(2026, 11, 5), "شركة")
    assert "<pre>" in d and "أحمد" in d and "<pre>" in w and len(d) < 4000 and len(w) < 4000


def test_due_and_run(monkeypatch):
    repo = mk(); seed(repo)
    assert tgreport.due(repo, datetime(2026, 11, 2, 21, 0)) == []                  # بلا توكن
    repo.set_secret("tg_token", "1:abc"); repo.set_setting("tg_chat", "5"); repo.set_setting("tg_daily", "1"); repo.set_setting("tg_daily_time", "20:00")
    assert tgreport.due(repo, datetime(2026, 11, 2, 19, 0)) == []
    tg = Tg(); now = datetime(2026, 11, 2, 21, 0)
    assert tgreport.run_due(repo, now, tg) == [("daily", True, "تم الإرسال")] and len(tg.sent) == 1 and tg.sent[0]["chat_id"] == "5"
    assert tgreport.run_due(repo, now, tg) == [] and len(tg.sent) == 1                # لا تكرار في اليوم نفسه
    repo.set_setting("tg_weekly", "1"); repo.set_setting("tg_weekly_day", now.weekday())
    assert tgreport.due(repo, now) == ["weekly"]


def test_send_errors():
    repo = mk(); repo.set_secret("tg_token", "x"); repo.set_setting("tg_chat", "5")
    with pytest.raises(tgreport.SendError, match="التوكن"):
        tgreport.send("x", "5", "hi", Tg(False, "Unauthorized"))
    with pytest.raises(tgreport.SendError, match="/start"):
        tgreport.send("x", "5", "hi", Tg(False, "Bad Request: chat not found"))
    repo.set_setting("tg_daily", "1"); repo.set_setting("tg_daily_time", "00:00")
    r = tgreport.run_due(repo, datetime(2026, 11, 2, 21, 0), Tg(False, "Unauthorized"))
    assert r[0][1] is False and "Unauthorized" in repo.setting("tg_last_error")


def test_auto_sync_and_alert(monkeypatch):
    repo = mk(); seed(repo); repo.save_device(None, "الباب", "10.0.0.9"); repo.set_secret("tg_token", "1:abc"); repo.set_setting("tg_chat", "5")
    automation._alerted.clear()
    def boom(d):
        raise OSError("timeout")
    tg = Tg(); res = automation.sync_all(repo, 0, boom, tg)
    assert res[0][1] is False and len(tg.sent) == 1 and "الباب" in tg.sent[0]["text"] and "⚠️" in repo.setting("sync_status")
    automation.sync_all(repo, 0, boom, tg); assert len(tg.sent) == 1                  # لا إزعاج: تنبيه واحد كل 6 ساعات


def test_sync_due_interval():
    repo = mk(); now = datetime(2026, 11, 2, 12, 0, 0)
    assert automation.sync_due(repo, now) is False
    repo.set_setting("sync_min", 10); assert automation.sync_due(repo, now) is True
    repo.set_setting("sync_last", "2026-11-02 11:55:00"); assert automation.sync_due(repo, now) is False
    repo.set_setting("sync_last", "2026-11-02 11:49:00"); assert automation.sync_due(repo, now) is True


def test_local_fallback_roundtrip(tmp_path):
    from zkdesk import sqlsrv
    cf = str(tmp_path / "conn.json"); sqlsrv.provision_local(cf)
    db = sqlsrv.open_db(cf, b"k" * 32); schema.create(db); r = Repo(db, bytes(range(32))); r.add_shift("ص"); db.raw.commit()
    db2 = sqlsrv.open_db(cf, b"k" * 32); assert db2.one("select count(*) c from shifts")["c"] >= 1


def test_doctor_accepts_local_config(tmp_path):
    from zkdoctor import checks as C
    x = C.Ctx(str(tmp_path / "a"), str(tmp_path / "b")); import os; os.makedirs(x.app_dir)
    from zkdesk import sqlsrv; sqlsrv.provision_local(os.path.join(x.app_dir, "conn.json"))
    open(os.path.join(x.app_dir, "dbkey.json"), "w").write('{"a":1,"b":2}')
    assert [c for c in C.run_all(x) if c.id == "config"][0].status == C.OK


def test_multi_key_trust(monkeypatch):
    """الكود المُصدر بمفتاح مالك قديم يُقبل ما دام المفتاح في قائمة الثقة؛ والغريب يُرفض."""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives import serialization as S
    from zkapp import licformat as lf, license as lic, license_pub
    from datetime import date, timedelta
    def pair():
        k = Ed25519PrivateKey.generate(); return k, lf.b32(k.public_key().public_bytes(S.Encoding.Raw, S.PublicFormat.Raw))
    old, oldp = pair(); new, newp = pair(); _, stranger = pair()
    code = lf.make_activation(old, "AAAA-BBBB-CCCC", date.today() + timedelta(days=30), ["hr"], 10, 1, "عميل")
    monkeypatch.setattr(license_pub, "PUBLIC_KEYS", (newp, oldp), raising=False)
    ok, msg, info = lic.parse(code, "AAAA-BBBB-CCCC"); assert ok, msg
    monkeypatch.setattr(license_pub, "PUBLIC_KEYS", (newp, stranger), raising=False)
    ok, msg, _ = lic.parse(code, "AAAA-BBBB-CCCC"); assert not ok and "build_config.json" in msg
