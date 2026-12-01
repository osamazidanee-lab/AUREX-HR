"""محرك الحضور والرواتب (دوال نقية قابلة للاختبار): بصمات → سجل يومي → ملخص شهري → راتب.
ملاحظة: الورديات الليلية (التي تعبر منتصف الليل) غير مدعومة في هذا الإصدار."""
import calendar
from datetime import date, datetime, timedelta

FMT = "%Y-%m-%d %H:%M:%S"
DAYS_AR = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
DEFAULT_SHIFT = {"start_t": "08:00", "end_t": "16:00", "grace_min": 10, "break_min": 0, "ot_mult": 1.5, "weekend": "4,5"}


def _m(s):
    h, m = str(s).split(":")[:2]
    return int(h) * 60 + int(m)


def month_range(month):
    y, mo = int(month[:4]), int(month[5:7])
    return date(y, mo, 1), date(y, mo, calendar.monthrange(y, mo)[1])


def next_month_start(month):
    d = month_range(month)[1] + timedelta(days=1)
    return d.isoformat() + " 00:00:00"


def is_weekend(d, shift):
    return str(d.weekday()) in str(shift.get("weekend", "")).split(",")


def day_row(d, shift, times, holiday=None, today=None):
    """times: قائمة datetime لبصمات ذلك اليوم."""
    today = today or date.today()
    sh = {**DEFAULT_SHIFT, **{k: v for k, v in (shift or {}).items() if v is not None}}
    times = sorted(times)
    r = {"date": d.isoformat(), "day": DAYS_AR[d.weekday()], "first": "", "last": "", "hours": 0.0, "late": 0, "early": 0, "ot": 0.0,
         "status": "", "n": len(times), "kind": ""}
    off = is_weekend(d, sh) or bool(holiday)
    if not times:
        if holiday:
            r.update(status="عطلة رسمية: %s" % holiday, kind="off")
        elif is_weekend(d, sh):
            r.update(status="عطلة أسبوعية", kind="off")
        elif d > today:
            r.update(status="", kind="future")
        elif d == today:
            r.update(status="لم يبصم بعد", kind="pending")
        else:
            r.update(status="غياب", kind="absent")
        return r
    f, l = times[0], times[-1]
    r["first"], r["last"] = f.strftime("%H:%M"), l.strftime("%H:%M")
    if (l - f).total_seconds() < 60:
        r.update(status="بصمة ناقصة", kind="incomplete"); return r
    start, end = _m(sh["start_t"]), _m(sh["end_t"])
    fm, lm = f.hour * 60 + f.minute, l.hour * 60 + l.minute
    worked = max(0, (l - f).total_seconds() / 60 - int(sh["break_min"]))
    r["hours"] = round(worked / 60, 2)
    if off:
        r["ot"] = r["hours"]; r.update(status="عمل في عطلة", kind="offwork"); return r
    r["late"] = fm - start if fm - start > int(sh["grace_min"]) else 0
    r["early"] = end - lm if lm < end else 0
    r["ot"] = round(max(0, lm - end) / 60, 2)
    r.update(status="متأخر" if r["late"] else "حاضر", kind="late" if r["late"] else "present")
    return r


def month_rows(shift, punches, month, holidays=None, today=None):
    """punches: [(ts_str)] ضمن الشهر. holidays: {YYYY-MM-DD: name}. يرجع (rows, summary)."""
    holidays = holidays or {}
    by = {}
    for ts in punches:
        t = ts if isinstance(ts, datetime) else datetime.strptime(str(ts)[:19], FMT)
        by.setdefault(t.date(), []).append(t)
    a, b = month_range(month)
    rows, d = [], a
    while d <= b:
        rows.append(day_row(d, shift, by.get(d, []), holidays.get(d.isoformat()), today)); d += timedelta(days=1)
    work_days = sum(1 for r in rows if r["kind"] not in ("off",) and not (r["kind"] == "offwork"))
    s = {"present": sum(1 for r in rows if r["kind"] in ("present", "late", "offwork")), "absent": sum(1 for r in rows if r["kind"] == "absent"),
         "late_days": sum(1 for r in rows if r["late"]), "late_min": sum(r["late"] for r in rows), "early_min": sum(r["early"] for r in rows),
         "hours": round(sum(r["hours"] for r in rows), 2), "ot": round(sum(r["ot"] for r in rows), 2),
         "incomplete": sum(1 for r in rows if r["kind"] == "incomplete"), "work_days": work_days}
    return rows, s


def payroll(emp, shift, s):
    """راتب شهر واحد. بالساعة: (الساعات العادية × الأجر) + (الإضافي × الأجر × المعامل). شهري: الأساسي − خصم أيام الغياب + الإضافي."""
    sh = {**DEFAULT_SHIFT, **{k: v for k, v in (shift or {}).items() if v is not None}}
    rate, base, allow = float(emp.get("hourly_rate") or 0), float(emp.get("base_salary") or 0), float(emp.get("allowances") or 0)
    mult = float(sh["ot_mult"])
    sched_h = max(0.25, (_m(sh["end_t"]) - _m(sh["start_t"]) - int(sh["break_min"])) / 60)
    if emp.get("salary_type") == "monthly":
        wd = max(1, s["work_days"])
        daily = base / wd
        gross = base
        deduct = round(daily * s["absent"], 2)
        ot_pay = round(s["ot"] * (daily / sched_h) * mult, 2)
    else:
        normal = max(0.0, s["hours"] - s["ot"])
        gross = round(normal * rate, 2)
        deduct = 0.0
        ot_pay = round(s["ot"] * rate * mult, 2)
    net = round(gross - deduct + ot_pay + allow, 2)
    return {"gross": round(gross, 2), "deduct": deduct, "ot_pay": ot_pay, "allow": round(allow, 2), "net": net}


def month_all(repo, month, emp_id=None, today=None):
    """يحسب ملخص كل الموظفين النشطين (أو واحد) لشهر: [{emp, shift, rows, s, pay}]"""
    shifts = {s["id"]: s for s in repo.shifts()}
    dflt = next((s for s in shifts.values() if s["active"]), None)
    hol = {h["day"]: h["name"] for h in repo.holidays()}
    a, _ = month_range(month)
    allp = {}
    for p in repo.punches(a.isoformat() + " 00:00:00", next_month_start(month)):
        allp.setdefault(p["code"], []).append(p["ts"])
    out = []
    for e in repo.employees():
        if emp_id and e["id"] != emp_id:
            continue
        sh = shifts.get(e["shift_id"]) or dflt
        rows, s = month_rows(sh, allp.get(e["code"], []), month, hol, today)
        out.append({"emp": e, "shift": sh, "rows": rows, "s": s, "pay": payroll(e, sh, s)})
    return out
