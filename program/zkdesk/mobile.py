"""ربط تطبيق الجوال (OZ_HR Mobile) بالبرنامج: خادم HTTPS محلي + اقتران بكود + توقيع كل طلب.

الأمان (طبقات):
  1) التشفير: HTTPS بشهادة ذاتية؛ التطبيق يثبّت بصمتها (تصل في رمز QR) فلا يمكن اعتراضها.
  2) الاقتران: كود من 8 أرقام، صالح 5 دقائق ولمرة واحدة، قفل بعد 5 محاولات خاطئة، وموافقة صريحة من المدير على الكمبيوتر.
  3) سرّ لكل جهاز لا يُرسل بعد الاقتران: كل طلب يُوقَّع (HMAC-SHA256 + وقت + nonce) فلا يُعاد استخدامه ولا يُنسخ.
  4) جدار حماية: شبكات خاصة فقط افتراضياً، حد طلبات لكل عنوان، وحظر مؤقت بعد محاولات فاشلة.
  5) إلغاء أي جهاز فوراً، وكل عملية كتابة تُسجَّل في سجل التدقيق.
لا علاقة لهذه الوحدة بالتفعيل/الترخيص إطلاقاً (لا تقرأ ولا تكتب أي شيء منه).
"""
import hashlib, hmac, ipaddress, json, os, secrets, socket, ssl, threading, time
from datetime import date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
from . import attendance as A
from . import summary

API = "/api/v1"
CODE_TTL, PAIR_TTL, SKEW = 300, 180, 120
MAX_BODY = 64 * 1024
CERT_APP_SHA256 = "1136d9b254eb42bcbfa7c8d2e91c8cee9147dee2f0c3d393a23f413f58176347"   # بصمة شهادة توقيع تطبيق OZ_HR Mobile الرسمي


class ApiError(Exception):
    def __init__(self, status, msg):
        super().__init__(msg); self.status, self.msg = status, msg


def data_dir():
    d = os.environ.get("ZK_DESK_DIR") or os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~/.local/share"), "ZKAttendancePro4")
    os.makedirs(d, exist_ok=True)
    return d


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1)); return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()


def public_ip(opener=None):
    """يكتشف عنوان IP الخارجي لهذا الإنترنت (يحتاج اتصالاً). يرجع نصاً أو يرمي ValueError."""
    import urllib.request
    last = None
    for url in ("https://api.ipify.org", "https://ipv4.icanhazip.com"):
        try:
            raw = (opener or (lambda u: urllib.request.urlopen(u, timeout=8).read()))(url)
            ip = (raw.decode() if isinstance(raw, bytes) else str(raw)).strip()
            ipaddress.ip_address(ip)
            return ip
        except Exception as e:
            last = e
    raise ValueError("تعذّر معرفة العنوان الخارجي (تحقق من الإنترنت): %s" % str(last)[:60])


def clean_host(h):
    """يقبل IP أو اسم نطاق فقط (يرفض الروابط والمسافات والرموز)."""
    h = (h or "").strip()
    if not h:
        return ""
    try:
        ipaddress.ip_address(h); return h
    except ValueError:
        pass
    import re
    if re.fullmatch(r"[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?(\.[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+", h):
        return h.lower()
    raise ValueError("العنوان غير صالح: اكتب IP أو اسم نطاق فقط")


def ensure_cert(d=None):
    """شهادة TLS ذاتية (تُنشأ مرة واحدة). ترجع (مسار الشهادة، مسار المفتاح، بصمة SHA-256 بالهيكس)."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import NameOID
    d = d or data_dir(); cp, kp = os.path.join(d, "mobile_cert.pem"), os.path.join(d, "mobile_key.pem")
    if not (os.path.exists(cp) and os.path.exists(kp)):
        key = ec.generate_private_key(ec.SECP256R1())
        name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "OZ_HR")])
        now = datetime.utcnow()
        cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key()).serial_number(x509.random_serial_number())
                .not_valid_before(now - timedelta(days=1)).not_valid_after(now + timedelta(days=3650)).sign(key, hashes.SHA256()))
        with open(kp, "wb") as f:
            f.write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
        try:
            os.chmod(kp, 0o600)
        except OSError:
            pass
        with open(cp, "wb") as f:
            f.write(cert.public_bytes(serialization.Encoding.PEM))
    from cryptography.hazmat.primitives.serialization import Encoding
    with open(cp, "rb") as f:
        der = x509.load_pem_x509_certificate(f.read()).public_bytes(Encoding.DER)
    return cp, kp, hashlib.sha256(der).hexdigest()


def is_private(ip, allow_public=False):
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return False
    if allow_public:
        return True
    return a.is_private or a.is_loopback or a.is_link_local or a in ipaddress.ip_network("100.64.0.0/10")   # 100.64/10 = Tailscale


def sign(secret, method, path, ts, nonce, body=b""):
    msg = "\n".join([method.upper(), path, str(ts), nonce, hashlib.sha256(body).hexdigest()]).encode()
    return hmac.new(secret.encode(), msg, hashlib.sha256).hexdigest()


class State:
    """حالة الخادم: الأكواد، طلبات الاقتران، الأجهزة، حدود الطلبات والحظر."""
    def __init__(self, repo, now=time.time):
        self.repo, self.now = repo, now
        self.lock = threading.RLock()
        self.code, self.code_exp, self.code_bad, self.locked_until = "", 0, 0, 0
        self.pending = {}                # pair_id -> {name, dev, ip, exp, secret_poll, status, device_id, secret}
        self.nonces = {}                 # nonce -> expiry
        self.hits, self.fails, self.blocked = {}, {}, {}

    # ---------- الأجهزة (تُحفظ في الإعدادات؛ أسرارها مشفّرة بمفتاح القاعدة)
    def devices(self):
        try:
            return json.loads(self.repo.setting("mobile_devices", "{}"))
        except ValueError:
            return {}

    def _save(self, devs):
        self.repo.set_setting("mobile_devices", json.dumps(devs, ensure_ascii=False))

    def revoke(self, did):
        devs = self.devices()
        if did in devs:
            devs[did]["active"] = False; self._save(devs); self.repo.set_secret("mdev_" + did, "")
            self.repo.audit("mobile", "إلغاء ربط جهاز: %s" % devs[did]["name"])

    # ---------- الكود
    def new_code(self):
        with self.lock:
            self.code = "%08d" % secrets.randbelow(10 ** 8); self.code_exp = self.now() + CODE_TTL; self.code_bad = 0
            return self.code

    def pair(self, code, name, dev, app_cert, ip):
        t = self.now()
        with self.lock:
            if t < self.locked_until:
                raise ApiError(429, "الاقتران مقفل مؤقتاً بسبب محاولات خاطئة")
            if not self.code or t > self.code_exp:
                raise ApiError(403, "لا يوجد كود صالح — أنشئ كوداً جديداً من البرنامج")
            if not hmac.compare_digest(str(code), self.code):
                self.code_bad += 1
                if self.code_bad >= 5:
                    self.locked_until = t + 900; self.code = ""
                raise ApiError(403, "الكود غير صحيح")
            if CERT_APP_SHA256 and not hmac.compare_digest((app_cert or "").lower(), CERT_APP_SHA256.lower()):
                raise ApiError(403, "نسخة التطبيق غير معتمدة")
            self.code = ""                                   # لمرة واحدة
            pid, poll = secrets.token_hex(8), secrets.token_urlsafe(24)
            self.pending[pid] = {"name": (name or "جوال")[:40], "dev": (dev or "")[:64], "ip": ip, "exp": t + PAIR_TTL, "poll": poll, "status": "pending"}
        self.repo.audit("mobile", "طلب ربط جوال: %s من %s" % (self.pending[pid]["name"], ip))
        return {"pair_id": pid, "poll": poll}

    def pending_list(self):
        t = self.now()
        with self.lock:
            for k in [k for k, v in self.pending.items() if v["exp"] < t]:
                self.pending.pop(k)
            return [{"pair_id": k, "name": v["name"], "ip": v["ip"]} for k, v in self.pending.items() if v["status"] == "pending"]

    def decide(self, pid, ok):
        with self.lock:
            p = self.pending.get(pid)
            if not p or p["status"] != "pending":
                return False
            if not ok:
                p["status"] = "rejected"; return True
            did, secret = secrets.token_hex(6), secrets.token_urlsafe(32)
            devs = self.devices(); devs[did] = {"name": p["name"], "dev": p["dev"], "created": datetime.now().strftime("%Y-%m-%d %H:%M"), "last_seen": "", "ip": p["ip"], "active": True}
            self._save(devs); self.repo.set_secret("mdev_" + did, secret)
            p.update(status="approved", device_id=did, secret=secret)
        self.repo.audit("mobile", "تمت الموافقة على ربط جوال: %s" % p["name"])
        return True

    def poll(self, pid, poll):
        with self.lock:
            p = self.pending.get(pid)
            if not p or not hmac.compare_digest(p["poll"], poll or ""):
                raise ApiError(404, "طلب غير موجود أو انتهى")
            if p["status"] == "approved":
                self.pending.pop(pid); return {"status": "approved", "device_id": p["device_id"], "secret": p["secret"]}     # يُسلَّم مرة واحدة
            if p["status"] == "rejected":
                self.pending.pop(pid); return {"status": "rejected"}
            return {"status": "pending"}

    # ---------- جدار الحماية
    def firewall(self, ip):
        t = self.now()
        if not is_private(ip, self.repo.setting("mobile_public", "0") == "1"):
            raise ApiError(403, "العنوان غير مسموح")
        with self.lock:
            if self.blocked.get(ip, 0) > t:
                raise ApiError(429, "محظور مؤقتاً")
            h = [x for x in self.hits.get(ip, []) if x > t - 60] + [t]; self.hits[ip] = h
            if len(h) > 120:
                raise ApiError(429, "طلبات كثيرة")

    def fail(self, ip):
        t = self.now()
        with self.lock:
            f = [x for x in self.fails.get(ip, []) if x > t - 600] + [t]; self.fails[ip] = f
            if len(f) >= 8:
                self.blocked[ip] = t + 900; self.fails[ip] = []

    # ---------- التحقق من توقيع الطلب
    def verify(self, method, path, headers, body, ip):
        did, ts, nonce, sig = (headers.get("X-Device", ""), headers.get("X-Ts", ""), headers.get("X-Nonce", ""), headers.get("X-Sig", ""))
        try:
            ts = int(ts)
        except ValueError:
            self.fail(ip); raise ApiError(401, "طلب غير موقّع")
        devs = self.devices(); d = devs.get(did)
        secret = self.repo.secret("mdev_" + did) if d and d.get("active") else ""
        if not secret or abs(self.now() - ts) > SKEW or len(nonce) < 8 or not sig:
            self.fail(ip); raise ApiError(401, "غير مصرّح")
        if not hmac.compare_digest(sig, sign(secret, method, path, ts, nonce, body)):
            self.fail(ip); raise ApiError(401, "توقيع غير صحيح")
        with self.lock:
            t = self.now()
            for k in [k for k, v in self.nonces.items() if v < t]:
                self.nonces.pop(k)
            if nonce in self.nonces:
                self.fail(ip); raise ApiError(401, "طلب مكرر")
            self.nonces[nonce] = t + 2 * SKEW
        d["last_seen"] = datetime.now().strftime("%Y-%m-%d %H:%M"); d["ip"] = ip; devs[did] = d
        try:
            self._save(devs)
        except Exception:
            pass
        return did, d


# ---------------------------------------------------------------- بيانات الواجهة
def now_data(repo, day=None):
    day = day or date.today()
    acc = _days_rows(repo, day)
    out = {"date": day.isoformat(), "time": datetime.now().strftime("%H:%M"), "inside": 0, "left": 0, "late": 0, "absent": 0, "absent_list": [], "late_list": [], "left_list": []}
    for emp, drs in sorted(acc.values(), key=lambda x: x[0]["code"]):
        r = drs[0]
        if r["kind"] == "absent":
            out["absent"] += 1; out["absent_list"].append({"name": emp["name"], "code": emp["code"]})
        elif r["first"]:
            if r["last"] != r["first"]:
                out["left"] += 1; out["left_list"].append({"name": emp["name"], "code": emp["code"], "last": r["last"]})
            else:
                out["inside"] += 1
            if r["kind"] == "late" or r["late"]:
                out["late"] += 1; out["late_list"].append({"name": emp["name"], "first": r["first"], "late": r["late"]})
    return out


def _days_rows(repo, day):
    return summary._days_rows(repo, day, day, day)


def employees_data(repo, day=None):
    day = day or date.today(); acc = _days_rows(repo, day); out = []
    for e in repo.employees():
        row = acc.get(e["id"], (e, [{}]))[1][0] if e["id"] in acc else {}
        state = "none"
        if row:
            if row.get("kind") == "absent":
                state = "absent"
            elif row.get("first"):
                state = "late" if row.get("kind") == "late" else ("in" if row["last"] == row["first"] else "left")
            else:
                state = row.get("kind") or "none"
        out.append({"id": e["id"], "code": e["code"], "name": e["name"], "job": e.get("job_title", ""), "state": state})
    return out


def report_data(repo, month):
    rows_e, rows_p, net = [], [], 0.0
    for r in sorted(A.month_all(repo, month), key=lambda x: x["emp"]["code"]):
        s, p = r["s"], r["pay"]
        late = sum(x["late"] for x in r["rows"])
        rows_e.append({"name": r["emp"]["name"], "days": sum(1 for x in r["rows"] if x["kind"] in ("present", "late", "offwork")), "absent": s["absent"], "late_min": late, "ot": s["ot"]})
        rows_p.append({"name": r["emp"]["name"], "gross": p["gross"], "deduct": round(p["deduct"] + p["other_deduct"] + p["ins"] + p["tax"], 2), "loan": p["loan"], "net": p["net"]})
        net += p["net"]
    return {"month": month, "employees": rows_e, "payroll": rows_p, "total_net": round(net, 2)}


def requests_data(repo):
    names = {e["id"]: e["name"] for e in repo.employees(False)}
    return [{"id": l["id"], "kind": repo.LEAVE_KINDS.get(l["kind"], (l["kind"], 0))[0], "emp": names.get(l["emp_id"], "؟"), "start": l["start_d"], "end": l["end_d"], "days": l["days"], "note": l["note"]}
            for l in repo.leaves() if l["status"] == "pending"]


def apk_path():
    return os.path.join(data_dir(), "OZ_HR_Mobile.apk")


def handle(st, method, raw_path, body, headers, ip):
    """يعالج طلباً ويرجع (status, content_type, bytes). كل الأخطاء ApiError."""
    st.firewall(ip)
    u = urlparse(raw_path); path, q = u.path, {k: v[0] for k, v in parse_qs(u.query).items()}
    J = lambda o, s=200: (s, "application/json; charset=utf-8", json.dumps(o, ensure_ascii=False).encode("utf-8"))
    if st.repo.setting("mobile_enabled", "0") != "1":
        raise ApiError(503, "الربط غير مفعّل")
    if method == "GET" and path == API + "/ping":
        return J({"ok": True, "app": "OZ_HR"})
    try:
        data = json.loads(body.decode("utf-8")) if body else {}
    except ValueError:
        raise ApiError(400, "JSON غير صالح")
    if method == "POST" and path == API + "/pair":
        try:
            return J(st.pair(str(data.get("code", "")), str(data.get("name", "")), str(data.get("dev", "")), str(data.get("cert", "")), ip))
        except ApiError:
            st.fail(ip); raise
    if method == "POST" and path == API + "/pair/status":
        return J(st.poll(str(data.get("pair_id", "")), str(data.get("poll", ""))))
    did, dev = st.verify(method, raw_path, headers, body, ip)
    repo = st.repo
    if method == "GET" and path == API + "/now":
        return J(now_data(repo))
    if method == "GET" and path == API + "/employees":
        return J(employees_data(repo))
    if method == "GET" and path.startswith(API + "/employees/"):
        try:
            eid = int(path.rsplit("/", 1)[1])
        except ValueError:
            raise ApiError(400, "رقم غير صالح")
        c = summary.employee_card(repo, eid, q.get("month") or date.today().strftime("%Y-%m"))
        if not c:
            raise ApiError(404, "غير موجود")
        return J(c)
    if method == "GET" and path == API + "/reports/monthly":
        return J(report_data(repo, q.get("month") or date.today().strftime("%Y-%m")))
    if method == "GET" and path == API + "/requests":
        return J(requests_data(repo))
    if method == "POST" and path.startswith(API + "/requests/"):
        try:
            lid = int(path.rsplit("/", 1)[1])
        except ValueError:
            raise ApiError(400, "رقم غير صالح")
        act = data.get("action"); key = str(data.get("key", ""))[:64]
        if act not in ("approve", "reject"):
            raise ApiError(400, "إجراء غير معروف")
        l = next((x for x in repo.leaves() if x["id"] == lid), None)
        if not l or l["status"] != "pending":
            return J({"ok": True, "already": True})               # idempotent: مُعالج سابقاً
        repo.set_leave_status(lid, "approved" if act == "approve" else "rejected", "mobile:" + dev["name"])
        repo.audit("mobile", "%s طلب إجازة #%d من جوال %s" % ("موافقة على" if act == "approve" else "رفض", lid, dev["name"]))
        return J({"ok": True})
    if method == "GET" and path == API + "/app/version":
        p = apk_path()
        return J({"version": repo.setting("mobile_apk_version", ""), "size": os.path.getsize(p) if os.path.exists(p) else 0,
                  "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else ""})
    if method == "GET" and path == API + "/app/apk":
        p = apk_path()
        if not os.path.exists(p):
            raise ApiError(404, "لا يوجد تحديث منشور")
        return 200, "application/vnd.android.package-archive", open(p, "rb").read()
    raise ApiError(404, "غير موجود")


class _H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    timeout = 10
    server_version = "OZ_HR"
    sys_version = ""

    def log_message(self, *a):
        pass

    def _do(self, method):
        st = self.server.state
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n > MAX_BODY:
                raise ApiError(413, "كبير")
            body = self.rfile.read(n) if n else b""
            code, ctype, out = handle(st, method, self.path, body, self.headers, self.client_address[0])
        except ApiError as e:
            code, ctype, out = e.status, "application/json; charset=utf-8", json.dumps({"error": e.msg}, ensure_ascii=False).encode("utf-8")
        except Exception:
            code, ctype, out = 500, "application/json", b'{"error":"internal"}'
        self.send_response(code)
        for k, v in (("Content-Type", ctype), ("Content-Length", str(len(out))), ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"), ("Connection", "close")):
            self.send_header(k, v)
        self.end_headers(); self.wfile.write(out)

    def do_GET(self):
        self._do("GET")

    def do_POST(self):
        self._do("POST")


class Server:
    def __init__(self, repo, port=8787):
        self.repo, self.port, self.state, self.httpd, self.thread = repo, port, State(repo), None, None
        self.fingerprint = ""

    def start(self):
        if self.httpd:
            return
        cp, kp, self.fingerprint = ensure_cert()
        h = ThreadingHTTPServer(("0.0.0.0", self.port), _H); h.state = self.state; h.daemon_threads = True
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.minimum_version = ssl.TLSVersion.TLSv1_2; ctx.load_cert_chain(cp, kp)
        h.socket = ctx.wrap_socket(h.socket, server_side=True)
        self.httpd = h; self.thread = threading.Thread(target=h.serve_forever, daemon=True); self.thread.start()

    def stop(self):
        if self.httpd:
            self.httpd.shutdown(); self.httpd.server_close(); self.httpd = None

    def qr_payload(self, code):
        d = {"v": 1, "h": lan_ip(), "p": self.port, "c": code, "f": self.fingerprint}
        x = self.repo.setting("mobile_external", "")
        if x:
            d["x"] = x                       # عنوان خارجي احتياطي: يجرّبه التطبيق إن لم يجد الكمبيوتر على الشبكة المحلية
        return json.dumps(d, separators=(",", ":"))
