"""المهام الآلية: سحب البصمات من كل الأجهزة كل N دقيقة + تنبيه عند انقطاع جهاز (يُرسل لتيليجرام إن كان مضبوطاً)."""
import time
from datetime import datetime
from . import tgreport, zkdevice

_alerted = {}          # اسم الجهاز -> وقت آخر تنبيه
ALERT_EVERY = 6 * 3600


def sync_all(repo, limit=0, factory=None, opener=None, now=None):
    """يسحب بصمات كل الأجهزة النشطة. يرجع [(الجهاز، نجح؟، رسالة)] ويحفظ الحالة، ويرسل تنبيهاً عند الفشل."""
    res = []
    for d in repo.devices():
        if not d.get("active", 1):
            continue
        try:
            r = zkdevice.collect(repo, d, limit, factory)
            res.append((d["name"], True, "جديد %d بصمة" % r["new"]))
        except Exception as e:
            res.append((d["name"], False, str(e)[:120]))
    stamp = (now or datetime.now()).strftime("%Y-%m-%d %H:%M")
    ok = sum(1 for _, o, _ in res if o)
    repo.set_setting("sync_status", "%s — %d/%d جهاز بنجاح" % (stamp, ok, len(res)) + ("" if ok == len(res) else " ⚠️ " + "، ".join(n for n, o, _ in res if not o)))
    bad = [(n, m) for n, o, m in res if not o]
    c = tgreport.conf(repo)
    if bad and c["token"] and c["chat"]:
        t = time.time()
        for n, m in bad:
            if t - _alerted.get(n, 0) > ALERT_EVERY:
                _alerted[n] = t
                try:
                    tgreport.send(c["token"], c["chat"], "⚠️ <b>تعذّر الاتصال بجهاز البصمة</b>: %s\n%s" % (n.replace("<", ""), m.replace("<", "")), opener)
                except tgreport.SendError:
                    pass
    for n, o, _ in res:
        if o:
            _alerted.pop(n, None)
    return res


def sync_due(repo, now=None):
    mins = int(repo.num_setting("sync_min", 0))
    if mins <= 0:
        return False
    last = repo.setting("sync_last", "")
    now = now or datetime.now()
    try:
        return (now - datetime.strptime(last, "%Y-%m-%d %H:%M:%S")).total_seconds() >= mins * 60
    except ValueError:
        return True


def tick(repo, limit=0, factory=None, opener=None, now=None):
    """يُستدعى كل دقيقة من النافذة الرئيسية (في خيط): يسحب إن حان الوقت ويرسل التقارير المستحقة."""
    out = {"sync": None, "reports": []}
    now = now or datetime.now()
    if sync_due(repo, now):
        repo.set_setting("sync_last", now.strftime("%Y-%m-%d %H:%M:%S"))
        out["sync"] = sync_all(repo, limit, factory, opener, now)
    out["reports"] = tgreport.run_due(repo, now, opener)
    try:
        tgreport.poll_commands(repo, opener)
    except Exception:
        pass
    return out
