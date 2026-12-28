# -*- coding: utf-8 -*-
"""يضيف الشرطة الأخيرة لروابط الصفحات الداخلية (/store -> /store/) لتفادي تحويلات 301. آمن للإعادة."""
import os, re, glob
from gsite import ROOT

HREF = re.compile(r'(href=")((?:https://www\.gadwaty\.com)?)(/[^"?#]*[^"?#/])(["?#])')


def _fix(m):
    path = m.group(3)
    is_page = os.path.isfile(os.path.join(ROOT, path.strip("/"), "index.html"))
    return m.group(1) + m.group(2) + path + ("/" if is_page else "") + m.group(4)


def patch():
    n = 0
    for p in glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True):
        if os.path.relpath(p, ROOT).split(os.sep)[0] in ("_build", "assets"):
            continue
        s = open(p, encoding="utf-8").read()
        t = HREF.sub(_fix, s)
        if t != s:
            open(p, "w", encoding="utf-8").write(t)
            n += 1
    print("صفحات صُححت روابطها:", n)
