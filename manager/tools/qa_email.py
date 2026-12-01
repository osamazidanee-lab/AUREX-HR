"""اختبار بريد المدير: تعبئة من طلب، mailto، إرسال SMTP (مُحاكى)، حفظ بريد المالك، تحقق الأكواد من نص البريد الكامل."""
import os, re, sys, tempfile
from unittest import mock
sys.path.insert(0, os.getcwd())
os.environ["ZKM_DATA_DIR"] = tempfile.mkdtemp()
from zkapp import licformat as lf
from zkmanager import store
from zkmanager.app import app, V
ok = fail = 0
def check(n, c):
    global ok, fail
    print("PASS" if c else "FAIL", n); ok += bool(c); fail += (not c)
c = app.test_client(); tok = lambda h: re.search(r'name="csrf" content="(\w+)"', h).group(1)
h = c.get("/setup", follow_redirects=True).get_data(as_text=True)
c.post("/setup", data={"_csrf": tok(h), "pw": "Owner-Pass-12345", "pw2": "Owner-Pass-12345"})
def post(path, **d):
    h = c.get("/settings").get_data(as_text=True); d["_csrf"] = tok(h); return c.post(path, data=d)
# إعدادات
r = post("/settings/email", owner_email="owner@example.com", host="smtp.test", port="465", security="ssl", user="me@test.com", password="app-pass", from_name="Osama")
check("settings saved", r.status_code == 302 and V.settings()["owner_email"] == "owner@example.com")
check("owner_email.txt written", open(store.EMAILFILE).read().strip() == "owner@example.com")
page = c.get("/settings").get_data(as_text=True); check("password not echoed", "app-pass" not in page)
r = post("/settings/email", owner_email="owner@example.com", host="smtp.test", port="465", security="ssl", user="me@test.com", password="", from_name="Osama")
check("empty password keeps old", V.settings()["smtp"]["password"] == "app-pass")
# طلب من البريد -> تعبئة
req = lf.build_request("شركة الأمل", "0599", "cust@example.com", "A1B2-C3D4-E5F6")
r = post("/requests", text="Hello\r\n" + req + "\r\nBye"); check("request parsed -> /new prefilled", r.status_code == 302 and "mid=A1B2-C3D4-E5F6" in r.headers["Location"] and "cust%40example.com" in r.headers["Location"])
form = c.get(r.headers["Location"]).get_data(as_text=True); check("form prefilled", 'value="A1B2-C3D4-E5F6"' in form and 'value="cust@example.com"' in form)
# إصدار
h = c.get("/new").get_data(as_text=True)
r = c.post("/new", data={"_csrf": tok(h), "customer": "شركة الأمل", "mid": "A1B2-C3D4-E5F6", "email": "cust@example.com", "mode": "months", "months": "12", "f": ["hr", "payroll"], "max_emp": "10", "max_dev": "1"})
cust = V.customers()[0]; check("issued with email", r.status_code == 302 and cust["email"] == "cust@example.com")
page = c.get("/customers/%s/codes" % cust["id"]).get_data(as_text=True)
check("mailto link + direct send button", "mailto:cust@example.com" in page and "إرسال مباشر" in page)
# إرسال SMTP مُحاكى
sent = []
class FakeSMTP:
    def __init__(s, *a, **k): s.a = a
    def login(s, u, p): sent.append(("login", u, p))
    def send_message(s, m): sent.append(("msg", m))
    def quit(s): pass
with mock.patch("smtplib.SMTP_SSL", FakeSMTP):
    r = post("/customers/%s/send" % cust["id"])
msg = [x[1] for x in sent if x[0] == "msg"]
check("smtp login used saved creds", ("login", "me@test.com", "app-pass") in sent)
check("email sent to customer", msg and msg[0]["To"] == "cust@example.com")
body = msg[0].get_content() if msg else ""
check("email body has both codes", cust["activation"] in body and cust["dbcode"] in body)
# البرنامج يلتقط الكود من البريد كاملاً
pub = lf.pub_from_text(open(store.PUBFILE).read())
act = lf.extract_code(body, lf.TAG_ACT); dbc = lf.extract_code(body, lf.TAG_DB)
check("extract activation from full email", lf.parse_activation(act, pub, "A1B2-C3D4-E5F6")["max_emp"] == 10)
check("extract dbcode from full email", len(lf.verify_dbcode(dbc, pub, "A1B2-C3D4-E5F6")) == 64)
# فشل SMTP يعطي رسالة عربية
import smtplib
class BadSMTP(FakeSMTP):
    def login(s, u, p): raise smtplib.SMTPAuthenticationError(535, b"bad")
with mock.patch("smtplib.SMTP_SSL", BadSMTP):
    r = post("/customers/%s/send" % cust["id"]); page = c.get("/customers/%s/codes" % cust["id"]).get_data(as_text=True)
check("auth failure shown", "فشل تسجيل الدخول" in page)
check("csv has email", "cust@example.com" in c.get("/customers.csv").get_data(as_text=True))
print("\nPASS=%d FAIL=%d" % (ok, fail)); sys.exit(1 if fail else 0)
