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
