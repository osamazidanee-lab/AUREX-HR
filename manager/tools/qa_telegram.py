"""اختبار بوت تيليجرام بواجهة API مُحاكاة: ربط المالك، طلب، موافقة، رفض، وضع تلقائي، إعادة إرسال، حدّ الطلبات، صلاحيات."""
import os, re, sys, tempfile
sys.path.insert(0, os.getcwd())
os.environ["ZKM_DATA_DIR"] = tempfile.mkdtemp()
from zkapp import licformat as lf
from zkmanager import telegram_bot as tb
from zkmanager.app import app, V, BOT
ok = fail = 0
def check(n, c):
    global ok, fail
    print("PASS" if c else "FAIL", n); ok += bool(c); fail += (not c)
sent = []
def fake_factory(token):
    def call(method, **p):
        if method == "getMe":
            if token != "good": raise tb.TgError("Unauthorized")
            return {"username": "zk_test_bot"}
        sent.append((method, p)); return {} if method != "getUpdates" else []
    return call
BOT.api_factory = fake_factory
c = app.test_client(); tok = lambda h: re.search(r'name="csrf" content="(\w+)"', h).group(1)
h = c.get("/setup", follow_redirects=True).get_data(as_text=True)
c.post("/setup", data={"_csrf": tok(h), "pw": "Owner-Pass-12345", "pw2": "Owner-Pass-12345"})
def post(path, **d):
    h = c.get("/telegram").get_data(as_text=True); d["_csrf"] = tok(h); return c.post(path, data=d)
r = post("/telegram/save", token="bad", mode="ask", months="12", preset="full", enabled="on")
check("bad token rejected", V.tg().get("token") != "bad")
r = post("/telegram/save", token="good", mode="ask", months="12", preset="full", enabled="on")
check("good token saved, bot name stored", V.tg()["bot"] == "zk_test_bot" and V.tg()["enabled"])
BOT.on = False  # لا نشغّل الخيط الحقيقي في الاختبار
BOT.api = fake_factory("good")
check("token not echoed in page", "good" not in c.get("/telegram").get_data(as_text=True).replace("goodbye", ""))
check("build_config has bot", '"zk_test_bot"' in open(os.path.join(os.environ["ZKM_DATA_DIR"], "build_config.json"), encoding="utf-8").read())
def msg(chat, text, typ="private", fr=None):
    BOT.handle({"update_id": 1, "message": {"chat": {"id": chat, "type": typ}, "text": text, "from": fr or {"first_name": "Ali", "username": "ali"}}})
def texts(chat): return [p["text"] for m, p in sent if m == "sendMessage" and p["chat_id"] == chat]
# ربط المالك
msg(111, "/owner WRONG"); check("wrong bind code refused", V.tg()["owner"] == 0)
post("/telegram/bind"); code = V.tg()["bind"]
msg(111, "/owner " + code); check("owner bound", V.tg()["owner"] == 111 and V.tg()["bind"] == "")
# طلب جديد
MID = "A1B2-C3D4-E5F6"
msg(222, "/start A1B2C3D4E5F6"); check("asks for business name", any("اسم المنشأة" in t for t in texts(222)))
msg(222, "شركة الأمل"); check("customer ack", any("استلمنا" in t for t in texts(222)))
check("owner notified with buttons", any(m == "sendMessage" and p["chat_id"] == 111 and "reply_markup" in p and "شركة الأمل" in p["text"] for m, p in sent))
check("pending listed in UI", "شركة الأمل" in c.get("/telegram").get_data(as_text=True))
# ضغط غير المالك
BOT.handle({"update_id": 2, "callback_query": {"id": "x", "data": "ok:A1B2C3D4E5F6", "message": {"chat": {"id": 999}}}})
check("non-owner cannot approve", MID in BOT.pending and not V.customers())
# موافقة المالك
BOT.handle({"update_id": 3, "callback_query": {"id": "y", "data": "ok:A1B2C3D4E5F6", "message": {"chat": {"id": 111}}}})
cu = V.customers(); check("issued after owner approval", len(cu) == 1 and cu[0]["mid"] == MID and cu[0]["customer"] == "شركة الأمل" and MID not in BOT.pending)
body = "\n".join(texts(222)); check("codes sent to customer with tags", "[ZK-ACT]" in body and "[ZK-DB]" in body)
check("codes verify with pasted message", lf.extract_code(body, "ZK-ACT").replace("\n", "").strip().startswith(cu[0]["activation"][:20]))
# إعادة إرسال تلقائي
n = len(texts(222)); msg(222, "/start A1B2C3D4E5F6"); check("registered mid gets codes automatically", "[ZK-ACT]" in "\n".join(texts(222)[n:]))
# رفض
msg(333, "/start 0011223344FF"); msg(333, "مؤسسة النور")
BOT.handle({"update_id": 4, "callback_query": {"id": "z", "data": "no:0011223344FF", "message": {"chat": {"id": 111}}}})
check("reject notifies customer, no license", "0011-2233-44FF" not in BOT.pending and len(V.customers()) == 1 and any("لم تتم الموافقة" in t for t in texts(333)))
# مدخلات سيئة
msg(444, "/start ZZZ"); check("bad mid refused", any("غير صحيح" in t for t in texts(444)))
msg(444, "hello"); check("random text guided", any("زر" in t for t in texts(444)))
msg(555, "/start A1B2C3D4E5F6", typ="group"); check("groups ignored", not texts(555))
# حد الطلبات
for i in range(8): msg(666, "/start 0011223344%02X" % i)
check("rate limited", any("كثيرة" in t for t in texts(666)))
# وضع تلقائي
post("/telegram/save", token="", mode="auto", months="6", preset="basic", enabled="on")
msg(777, "/start 99AABBCCDDEE"); msg(777, "متجر السلام")
c2 = [x for x in V.customers() if x["mid"] == "99AA-BBCC-DDEE"]
check("auto mode issues immediately (6 months, basic)", len(c2) == 1 and c2[0]["features"] == lf.PRESETS["basic"][1] and "[ZK-ACT]" in "\n".join(texts(777)))
# UI approve
msg(888, "/start 5555AAAA6666"); msg(888, "ورشة")
post("/telegram/save", token="", mode="ask", months="12", preset="full", enabled="on")
msg(889, "/start 7777AAAA8888"); msg(889, "مخبز")
r = post("/telegram/approve/7777-AAAA-8888"); check("UI approve works", any(x["mid"] == "7777-AAAA-8888" for x in V.customers()))
r = post("/telegram/reject/5555-AAAA-6666") if "5555-AAAA-6666" in BOT.pending else None
# قفل الواجهة مع بقاء البوت
BOT.on = True
c.get("/lock"); check("lock keeps vault for bot", V.unlocked)
check("UI redirected to unlock after lock", c.get("/telegram").status_code == 302)
BOT.on = False
print("\nPASS=%d FAIL=%d" % (ok, fail)); sys.exit(1 if fail else 0)
