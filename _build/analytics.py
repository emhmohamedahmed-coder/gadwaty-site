# -*- coding: utf-8 -*-
"""كود Google Analytics (GA4) في كل صفحات الموقع. يعمل آخر خطوة في build.py وآمن للإعادة."""
import os, re, glob
from gsite import ROOT

GA_ID = "G-PG6RPQFCM2"
START, END = "<!--ga4-->", "<!--/ga4-->"
TAG = (START + '<script async src="https://www.googletagmanager.com/gtag/js?id=' + GA_ID + '"></script>'
       "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
       "gtag('js',new Date());gtag('config','" + GA_ID + "');</script>" + END)
OLD = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)


def patch():
    n = total = 0
    for p in glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True):
        if os.path.relpath(p, ROOT).split(os.sep)[0] in ("_build", "assets"):
            continue
        s = open(p, encoding="utf-8").read()
        if "</head>" not in s:
            print("!! بلا head:", p)
            continue
        total += 1
        t = OLD.sub("", s).replace("</head>", TAG + "</head>", 1)
        if t != s:
            open(p, "w", encoding="utf-8").write(t)
            n += 1
    print("Analytics في", total, "صفحة، محدّث:", n)
