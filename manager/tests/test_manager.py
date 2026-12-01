"""اختبارات مدير التراخيص (سطح المكتب): البوت (API مُحاكى)، البريد، الواجهة بدون شاشة."""
import os, sys, tempfile, smtplib
from unittest import mock
os.environ["ZKM_DATA_DIR"] = tempfile.mkdtemp()
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
from zkapp import licformat as lf
from zkmanager import mailer, store, telegram_bot as tb

PW = "Owner-Pass-12345"
MID = "A1B2-C3D4-E5F6"


@pytest.fixture(scope="module")
def vault():
    v = store.Vault(); v.create(PW); return v


def fake_factory(sent):
    def f(token):
        def call(method, **p):
            if method == "getMe":
                if token != "good": raise tb.TgError("Unauthorized")
                return {"username": "OsamaZidanIT_bot"}
            sent.append((method, p)); return [] if method == "getUpdates" else {}
        return call
    return f


def msg(bot, chat, text, typ="private"):
    bot.handle({"update_id": 1, "message": {"chat": {"id": chat, "type": typ}, "text": text, "from": {"first_name": "Ali", "username": "ali"}}})


def texts(sent, chat):
    return [p["text"] for m, p in sent if m == "sendMessage" and p["chat_id"] == chat]


def test_codes_roundtrip(vault):
    c = vault.issue(None, "شركة", MID, None, list(lf.FKEYS), 10, 2, email="a@b.c")
    body = lf.codes_email_body(c["customer"], c["mid"], c["exp"], c["activation"])
    pub = vault.priv.public_key()
    assert "[ZK-DB]" not in body
    info = lf.parse_activation(lf.extract_code(body, lf.TAG_ACT), pub, MID)
    assert info["max_emp"] == 10
    with pytest.raises(lf.LicError):
        lf.parse_activation(body, pub, "0000-0000-0000")      # جهاز آخر
    c2 = vault.issue(None, "شركة", MID, None, list(lf.FKEYS), 10, 2)
    assert c2["serial"] != c["serial"] and c2["activation"] != c["activation"]      # كل إصدار له رقم تسلسلي جديد


def test_build_config_has_key_and_bot(vault):
    vault.save_settings("me@x.com", {}); vault.save_tg(bot="OsamaZidanIT_bot")
    import json
    cfg = json.load(open(store.BUILDCFG, encoding="utf-8"))
    assert cfg["public_key"] == vault.public_text() and cfg["owner_email"] == "me@x.com" and cfg["telegram_bot"] == "OsamaZidanIT_bot"


def test_bot_flow(vault):
    sent = []; bot = tb.Bot(vault, fake_factory(sent)); bot.api = fake_factory(sent)("good")
    vault.save_tg(owner=0, bind="abc12345", mode="ask", months=12, preset="full")
    msg(bot, 111, "/owner WRONG"); assert vault.tg()["owner"] == 0
    msg(bot, 111, "/owner abc12345"); assert vault.tg()["owner"] == 111
    M2 = "0102-0304-0506"
    msg(bot, 222, "/start 010203040506"); msg(bot, 222, "شركة النور")
    assert any(m == "sendMessage" and p["chat_id"] == 111 and "reply_markup" in p for m, p in sent)
    bot.handle({"update_id": 2, "callback_query": {"id": "x", "data": "ok:010203040506", "message": {"chat": {"id": 999}}}})
    assert M2 in bot.pending                                              # غير المالك لا يوافق
    bot.handle({"update_id": 3, "callback_query": {"id": "y", "data": "ok:010203040506", "message": {"chat": {"id": 111}}}})
    assert M2 not in bot.pending and any(c["mid"] == M2 for c in vault.customers())
    body = "\n".join(texts(sent, 222)); assert "[ZK-ACT]" in body and "[ZK-DB]" not in body
    pub = vault.priv.public_key(); lf.parse_activation(lf.extract_code(body, lf.TAG_ACT), pub, M2)
    n = len(texts(sent, 222)); msg(bot, 222, "/start 010203040506")      # لا يُعاد إرسال الكود القديم: طلب جديد يحتاج موافقة المالك
    assert "[ZK-ACT]" not in "\n".join(texts(sent, 222)[n:])
    msg(bot, 333, "/start 0A0B0C0D0E0F"); msg(bot, 333, "مؤسسة")
    bot.handle({"update_id": 4, "callback_query": {"id": "z", "data": "no:0A0B0C0D0E0F", "message": {"chat": {"id": 111}}}})
    assert not any(c["mid"] == "0A0B-0C0D-0E0F" for c in vault.customers())
    msg(bot, 444, "/start ZZZ"); assert any("غير صحيح" in t for t in texts(sent, 444))
    msg(bot, 555, "/start 010203040506", typ="group"); assert not texts(sent, 555)
    for i in range(8): msg(bot, 666, "/start 0011223344%02X" % i)
    assert any("كثيرة" in t for t in texts(sent, 666))


def test_bot_never_auto_issues(vault):
    """حتى لو بقي mode=auto في إعدادات قديمة: لا يصدر البوت شيئاً بدون موافقة المالك."""
    sent = []; bot = tb.Bot(vault, fake_factory(sent)); bot.api = fake_factory(sent)("good")
    vault.save_tg(mode="auto", months=6, preset="basic")
    msg(bot, 777, "/start 99AABBCCDDEE"); msg(bot, 777, "متجر")
    assert not [x for x in vault.customers() if x["mid"] == "99AA-BBCC-DDEE"]
    assert "[ZK-ACT]" not in "\n".join(texts(sent, 777))
    vault.save_tg(mode="ask", months=12, preset="full")


def test_mail_send(vault):
    sent = []
    class S:
        def __init__(s, *a, **k): pass
        def login(s, u, p): sent.append(("login", u, p))
        def send_message(s, m): sent.append(("msg", m))
        def quit(s): pass
        def __enter__(s): return s
        def __exit__(s, *a): pass
    with mock.patch.object(smtplib, "SMTP_SSL", S):
        mailer.send({"host": "h", "port": 465, "security": "ssl", "user": "u@x.com", "password": "pw", "from_name": "O"}, "to@x.com", "موضوع", "نص")
    assert sent[0] == ("login", "u@x.com", "pw") and sent[1][0] == "msg"


def test_gui_smoke(vault):
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication
    from zkmanager import gui
    qa = QApplication.instance() or QApplication([])
    gui.store_v = vault; gui.BOT = tb.Bot(vault, fake_factory([]))
    w = gui.MainWindow()
    for i in range(w.side.count()):
        w.side.setCurrentRow(i)
    f = w.form
    f.paste.setPlainText(lf.build_request("عميل واجهة", "059", "c@x.com", "1111-2222-3333")); f.read_request()
    assert f.mid.text() == "1111-2222-3333" and f.customer.text() == "عميل واجهة"
    c = vault.issue(None, f.customer.text(), f.mid.text(), f.expiry(), [k for k, cb in f.feats.items() if cb.isChecked()], 65535, 255, email=f.email.text())
    w.side.setCurrentRow(2); assert any(r["customer"] == "عميل واجهة" for r in w.cust.rows)
    w.cust.q.setText("واجهة"); assert len(w.cust.rows) == 1
    w.form.load(c); assert w.form.mid.isReadOnly() and w.form.max_emp.value() == 0
    dlg = gui.CodesDialog(c); assert c["activation"] in dlg.body()


def test_telegram_paste_robust_and_keyid():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey as K
    k, k2 = K.generate(), K.generate()
    pub, mid = k.public_key(), "B43C-6AA1-8763"
    a = lf.make_activation(k, mid, None, ["hr"], 0, 0, "Test")
    body = lf.codes_email_body("x", mid, None, a, lf.pub_key_id(pub))
    for noise in ("", "‏", "​", "﻿"):
        t = body.replace("\n", "\n" + noise)
        assert lf.parse_activation(t, pub, mid)["mid"] == mid
    assert lf.parse_activation("[ZK-ACT] " + a + "\nThanks Osama", pub, mid)["mid"] == mid
    assert lf.parse_activation("`" + a.lower() + "`", pub, mid)["mid"] == mid
    import pytest
    with pytest.raises(lf.LicError) as e:
        lf.parse_activation(body, k2.public_key(), mid)
    assert "مفتاح" in str(e.value) and "KEY-" in str(e.value)
