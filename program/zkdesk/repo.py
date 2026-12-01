"""مستودع البيانات: موظفون، أقسام، ورديات. الحقول الحساسة تُشفَّر قبل الحفظ."""
from . import crypto

SENSITIVE_TEXT = ("phone", "national_id", "email")
SENSITIVE_NUM = ("hourly_rate", "base_salary", "allowances")
EMP_COLS = ("code", "name_ar", "name_en", "dept_id", "job_title", "shift_id", "hire_date", "salary_type", "phone", "national_id", "email",
            "hourly_rate", "base_salary", "allowances", "auth_methods", "card_no", "device_uid", "notes", "active")


class Repo:
    def __init__(self, db, master_key):
        self.db, self.f = db, crypto.Fields(master_key)

    # ---------------- أقسام
    def departments(self):
        return self.db.q("SELECT id,name_ar,name_en,manager FROM departments ORDER BY name_ar")

    def add_department(self, name_ar, name_en="", manager=""):
        if not name_ar.strip():
            raise ValueError("اسم القسم مطلوب")
        return self.db.insert("departments", {"name_ar": name_ar.strip(), "name_en": name_en.strip(), "manager": manager.strip()})

    def delete_department(self, did):
        self.db.x("DELETE FROM departments WHERE id=?", (did,))

    # ---------------- ورديات
    def shifts(self):
        return self.db.q("SELECT id,name,start_t,end_t,grace_min,break_min,ot_mult,weekend,active FROM shifts ORDER BY name")

    def add_shift(self, name, start_t="08:00", end_t="16:00", grace_min=10, break_min=0, ot_mult=1.5, weekend="4,5"):
        if not name.strip():
            raise ValueError("اسم الوردية مطلوب")
        return self.db.insert("shifts", {"name": name.strip(), "start_t": start_t, "end_t": end_t, "grace_min": int(grace_min),
                                         "break_min": int(break_min), "ot_mult": float(ot_mult), "weekend": weekend})

    # ---------------- موظفون
    def _enc(self, d):
        out = dict(d)
        for k in SENSITIVE_TEXT + SENSITIVE_NUM:
            if k in out:
                out[k] = self.f.enc(k, out[k])
        return out

    def _dec(self, r):
        r = dict(r)
        for k in SENSITIVE_TEXT:
            r[k] = self.f.dec(k, r.get(k, ""))
        for k in SENSITIVE_NUM:
            r[k] = self.f.dec_num(k, r.get(k, ""))
        r["name"] = r.get("name_ar") or r.get("name_en") or r.get("code")
        return r

    def add_employee(self, **kw):
        code = str(kw.get("code", "")).strip()
        if not code:
            raise ValueError("رقم الموظف مطلوب")
        if self.db.one("SELECT id FROM employees WHERE code=?", (code,)):
            raise ValueError("رقم الموظف مستخدم مسبقاً")
        kw["code"] = code
        data = {k: kw[k] for k in EMP_COLS if k in kw}
        return self.db.insert("employees", self._enc(data))

    def update_employee(self, eid, **kw):
        data = self._enc({k: kw[k] for k in EMP_COLS if k in kw and k != "code"})
        if not data:
            return
        sets = ",".join("%s=?" % k for k in data)
        self.db.x("UPDATE employees SET %s WHERE id=?" % sets, tuple(data.values()) + (eid,))

    def employees(self, active_only=True):
        sql = "SELECT * FROM employees" + (" WHERE active=1" if active_only else "") + " ORDER BY code"
        return [self._dec(r) for r in self.db.q(sql)]

    def employee(self, eid):
        r = self.db.one("SELECT * FROM employees WHERE id=?", (eid,))
        return self._dec(r) if r else None

    def delete_employee(self, eid):
        self.db.x("DELETE FROM employees WHERE id=?", (eid,))


    # ---------------- تعديلات الأقسام والورديات
    def update_department(self, did, name_ar, name_en="", manager=""):
        if not name_ar.strip():
            raise ValueError("اسم القسم مطلوب")
        self.db.x("UPDATE departments SET name_ar=?,name_en=?,manager=? WHERE id=?", (name_ar.strip(), name_en.strip(), manager.strip(), did))

    def update_shift(self, sid, **kw):
        cols = [k for k in ("name", "start_t", "end_t", "grace_min", "break_min", "ot_mult", "weekend", "active") if k in kw]
        if not cols:
            return
        self.db.x("UPDATE shifts SET %s WHERE id=?" % ",".join(c + "=?" for c in cols), tuple(kw[c] for c in cols) + (sid,))

    def delete_shift(self, sid):
        self.db.x("DELETE FROM shifts WHERE id=?", (sid,))

    def set_employee_active(self, eid, flag):
        self.db.x("UPDATE employees SET active=? WHERE id=?", (1 if flag else 0, eid))

    # ---------------- أجهزة
    def devices(self):
        return self.db.q("SELECT * FROM devices ORDER BY name")

    def device(self, did):
        return self.db.one("SELECT * FROM devices WHERE id=?", (did,))

    def save_device(self, did, name, ip, port=4370, password=0):
        name, ip = name.strip(), ip.strip()
        if not name or not ip:
            raise ValueError("اسم الجهاز وعنوانه (IP) مطلوبان")
        data = {"name": name, "ip": ip, "port": int(port), "password": int(password or 0)}
        if did:
            self.db.x("UPDATE devices SET name=?,ip=?,port=?,password=? WHERE id=?", (name, ip, data["port"], data["password"], did)); return did
        return self.db.insert("devices", data)

    def delete_device(self, did):
        self.db.x("DELETE FROM devices WHERE id=?", (did,))

    def mark_synced(self, did, serial=""):
        from datetime import datetime
        self.db.x("UPDATE devices SET last_sync=?, serial=CASE WHEN ?='' THEN serial ELSE ? END WHERE id=?",
                  (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), serial, serial, did))

    # ---------------- بصمات
    def add_punches(self, device_id, rows, source="sync"):
        """rows: [(code, 'YYYY-MM-DD HH:MM:SS', status, punch)] → عدد الجديد (يتجاهل المكرر)."""
        rows = [(str(c), t[:19], int(s or 0), int(p or 0)) for c, t, s, p in rows if c and t]
        if not rows:
            return 0
        lo, hi = min(r[1] for r in rows), max(r[1] for r in rows)
        have = {(r["code"], r["ts"]) for r in self.db.q("SELECT code,ts FROM punches WHERE device_id=? AND ts>=? AND ts<=?", (device_id, lo, hi))}
        new, seen = [], set()
        for c, t, s, p in rows:
            if (c, t) in have or (c, t) in seen:
                continue
            seen.add((c, t)); new.append((device_id, c, t, s, p, source))
        return self.db.many("INSERT INTO punches(device_id,code,ts,status,punch,source) VALUES(?,?,?,?,?,?)", new)

    def punches(self, start, end_excl):
        return self.db.q("SELECT code,ts,device_id FROM punches WHERE ts>=? AND ts<? ORDER BY ts", (start, end_excl))

    def recent_punches(self, n=12):
        rows = self.db.q("SELECT code,ts,device_id FROM punches ORDER BY ts DESC")
        return rows[:n]

    def holidays(self):
        return self.db.q("SELECT id,day,name FROM holidays ORDER BY day")

    def add_holiday(self, day, name=""):
        self.db.insert("holidays", {"day": day, "name": name})

    def delete_holiday(self, hid):
        self.db.x("DELETE FROM holidays WHERE id=?", (hid,))
