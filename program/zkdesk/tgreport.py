"""تقارير تيليجرام الآلية (يومي/أسبوعي) + إرسال + جدولة. البوت بوت العميل نفسه (توكن يضعه في البرنامج)."""
import json, urllib.request
from datetime import date, datetime
from . import summary

DAYS_AR = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]


class SendError(Exception):
    pass


def send(token, chat_id, text, opener=None):
    """يرسل رسالة HTML. opener(req) للاختبار. يرمي SendError برسالة واضحة."""
    req = urllib.request.Request("https://api.telegram.org/bot%s/sendMessage" % token,
                                 json.dumps({"chat_id": chat_id, "text": text[:4000], "parse_mode": "HTML", "disable_web_page_preview": True}).encode("utf-8"),
                                 {"Content-Type": "application/json"})
    try:
        r = json.loads((opener or (lambda q: urllib.request.urlopen(q, timeout=20).read()))(req).decode("utf-8"))
    except Exception as e:
        raise SendError("تعذّر الاتصال بتيليجرام (تحقق من الإنترنت): %s" % str(e)[:80])
    if not r.get("ok"):
        d = r.get("description", "خطأ")
        raise SendError("تيليجرام: %s%s" % (d, " — تأكد من التوكن" if "nauthorized" in d else " — تأكد من رقم المحادثة وأنك أرسلت /start للبوت" if "chat not found" in d else ""))
    return True


def conf(repo):
    return {"token": repo.secret("tg_token"), "chat": repo.setting("tg_chat", ""), "daily": repo.setting("tg_daily", "0") == "1", "daily_time": repo.setting("tg_daily_time", "20:00"),
            "weekly": repo.setting("tg_weekly", "0") == "1", "weekly_time": repo.setting("tg_weekly_time", "20:00"), "weekly_day": int(repo.num_setting("tg_weekly_day", 3)),
            "company": repo.setting("company", "")}


def due(repo, now=None):
    """أنواع التقارير المستحقة الآن ولم تُرسَل اليوم: ['daily', 'weekly']."""
    c = conf(repo); now = now or datetime.now()
    if not (c["token"] and c["chat"]):
        return []
    out, hm, today = [], now.strftime("%H:%M"), now.date().isoformat()
    if c["daily"] and hm >= c["daily_time"] and repo.setting("tg_last_daily", "") != today:
        out.append("daily")
    if c["weekly"] and now.weekday() == c["weekly_day"] and hm >= c["weekly_time"] and repo.setting("tg_last_weekly", "") != today:
        out.append("weekly")
    return out


def build(repo, kind, day=None):
    c = conf(repo)
    return (daily if kind == "daily" else weekly)(repo, day, c["company"])


def daily(repo, day, company):
    return summary.daily_report(repo, day, company)


def weekly(repo, day, company):
    return summary.weekly_report(repo, day, company)


def send_report(repo, kind, opener=None, day=None, mark=True):
    c = conf(repo)
    if not (c["token"] and c["chat"]):
        raise SendError("أدخل توكن البوت ورقم المحادثة أولاً")
    send(c["token"], c["chat"], build(repo, kind, day), opener)
    if mark:
        repo.set_setting("tg_last_" + kind, (day or date.today()).isoformat() if kind == "daily" else date.today().isoformat())
    return True


def run_due(repo, now=None, opener=None):
    """ينفّذ المستحق؛ يرجع [(النوع، نجح؟، رسالة)] ويسجل الفشل في التدقيق."""
    res = []
    for kind in due(repo, now):
        try:
            send_report(repo, kind, opener, (now or datetime.now()).date()); res.append((kind, True, "تم الإرسال"))
            repo.audit("auto", "تقرير تيليجرام %s أُرسل" % ("يومي" if kind == "daily" else "أسبوعي"))
        except SendError as e:
            res.append((kind, False, str(e)))
            repo.set_setting("tg_last_error", "%s %s: %s" % (datetime.now().strftime("%Y-%m-%d %H:%M"), kind, e))
    return res
