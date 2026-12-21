# -*- coding: utf-8 -*-
"""سلسلة «قصص من الميدان»: حالات من ملفات عمل جدوتي، تُروى دون أسماء، مع تحليل بطريقة جدوتي."""
import datetime as dt
from lib import *
from stories_a import A
from stories_b import B
from stories_c import C

from more_a import M as MA
from more_b import M as MB
from more_c import M as MC
MORE = {**MA, **MB, **MC}
ALL = A + B + C
BASE = dt.datetime(2026, 12, 21, 18, 0)   # أول موعد: 18:00 بتوقيت القاهرة، ثم كل 12 ساعة

def make(n):
    s = next(x for x in ALL if x["n"] == n)
    when = BASE + dt.timedelta(hours=12 * (n - 1))
    meta = dict(
        slug=s["slug"], date=when.strftime("%Y-%m-%d"), time=when.strftime("%H:%M"),
        title=s["title"], desc=s["desc"], cat="قصص من الميدان", emoji=s["emoji"],
        rel=s["rel"], takeaways=s["takeaways"],
        sources=[("من ملفات عمل جدوتي: حالة بلا أسماء عملاء أو جهات، وأرقامها كما وردت في الملف", None),
                 ("منهجية جدوتي في إعداد الدراسات ومراجعتها", "/methodology/")],
        cta=s.get("cta", ("هل لديك مشروع يشبه هذه الحالة؟", "/contact", "اطلب مراجعة لفكرتك")),
    )
    def body():
        b = P(s["intro"])
        b += H2("ما الذي حدث في الحالة؟")
        if s.get("table"):
            b += TABLE(*s["table"])
        if s.get("facts"):
            b += UL(s["facts"])
        if s.get("chart"):
            b += BARS(*s["chart"][:2], **s["chart"][2]) if len(s["chart"]) > 2 else BARS(*s["chart"])
        for h, paras in s["sections"] + MORE.get(n, []):
            b += H2(h)
            for p in paras:
                b += P(p)
        b += H2("قائمة فحص عملية")
        b += UL(s["check"])
        b += CO("tip", "سؤال للتأمل", s["close"])
        b += NOTE("حالة من ملفات عمل جدوتي رُويت دون أسماء. الأرقام الواردة كما سُجلت في الملف، وأي رقم مشتق نشرح كيف حُسب.")
        return b
    return meta, body
