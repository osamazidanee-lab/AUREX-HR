"""الترخيص في نسخة سطح المكتب: نفس صيغة الأكواد، لكن الحفظ في جدول meta بدل SQLite القديمة."""
import time
from zkapp import license as lic, licformat as lf


class Licensing:
    def __init__(self, db):
        self.db = db
        self.info = None

    def _get(self, k, d=""):
        r = self.db.one("SELECT v FROM meta WHERE k=?", (k,))
        return r["v"] if r else d

    def _put(self, k, v):
        if self.db.one("SELECT k FROM meta WHERE k=?", (k,)):
            self.db.x("UPDATE meta SET v=? WHERE k=?", (str(v), k))
        else:
            self.db.insert("meta", {"k": k, "v": str(v)})

    def status(self):
        """(ok, رسالة)"""
        key = self._get("license")
        if not key:
            self.info = None
            return False, "البرنامج غير مفعّل"
        ok, msg, info = lic.parse(key)
        self.info = info if ok else None
        if ok:
            now = int(time.time())
            last = max(int(self._get("last_seen", "0") or 0), lic._file_seen())
            if last and now < last - 86400:
                self.info = None
                return False, "تم اكتشاف تغيير في تاريخ الجهاز - صحّح التاريخ"
            if now - last > 60:
                self._put("last_seen", now)
                lic._touch_seen(now)
        return ok, msg

    def activate(self, text):
        text = lf.extract_code(text, lf.TAG_ACT)
        ok, msg, _ = lic.parse(text)
        if ok:
            self._put("license", "".join(ch for ch in text.upper() if ch.isalnum()))
            now = int(time.time())
            self._put("last_seen", now)
            lic._touch_seen(now)
        return self.status() if ok else (False, msg)

    def has(self, feature):
        return bool(self.info and feature in self.info["features"])

    def limits(self):
        i = self.info or {}
        return i.get("max_emp", 0), i.get("max_dev", 0)
