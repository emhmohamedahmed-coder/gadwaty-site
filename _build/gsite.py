# -*- coding: utf-8 -*-
"""قوالب الموقع المشتركة: الرأس والتذييل وهيكل الصفحات والبيانات المنظمة."""
import json, re, html, os, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOMAIN = "https://www.gadwaty.com"
SITE = "جدوتي"
import datetime as _dt
try:
    from zoneinfo import ZoneInfo
    _now = _dt.datetime.now(ZoneInfo("Africa/Cairo"))
except Exception:
    _now = _dt.datetime.utcnow() + _dt.timedelta(hours=2)
TODAY = os.environ.get("GDW_DATE") or _now.date().isoformat()
NOW_HM = os.environ.get("GDW_TIME") or _now.strftime("%H:%M")
MONTHS = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]

NAV = [("/", "الرئيسية"), ("/store/", "المتجر"), ("/store/tech/", "المشروعات التقنية"),
       ("/blog/", "المدونة"), ("/tools/feasibility-calculator/", "الحاسبة"),
       ("/listing/", "الخدمات والأسعار"), ("/about/", "من نحن"), ("/contact/", "تواصل معنا")]
OG_IMAGE = "/assets/img/og-gadwaty.png"

CATS = {
    "أساسيات الجدوى": ("#1f5f99", "#0d2a45"),
    "أسواق وبيانات": ("#0b7a5c", "#0d3f4f"),
    "مشروعات طبية": ("#2f6aa3", "#0e6a5a"),
    "منهجية": ("#4b5fa8", "#12304a"),
    "قصص من الميدان": ("#5b4fa0", "#1b2a5c"),
    "مشروعات تقنية": ("#0b7a5c", "#0f3557"),
    "مطاعم ومقاهي": ("#a8482a", "#4a1f2e"),
}

def ar_date(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS[int(m)-1]} {y}"

def esc(s):
    return html.escape(s, quote=True)

def header(active=""):
    links = "".join(
        f'<a href="{h}"' + (' class="on"' if active and h.rstrip("/") == active.rstrip("/") else "") + f'>{t}</a>' for h, t in NAV)
    return f'<header class="gh"><div><b>جدوتي</b>{links}</div></header>'

FOOTER = ('<footer class="gf"><a href="/blog/">المدونة</a><a href="/tools/feasibility-calculator/">الحاسبة</a>'
          '<a href="/methodology/">منهجيتنا</a><a href="/privacy-policy/">سياسة الخصوصية</a><a href="/terms/">الشروط والأحكام</a><br>'
          '<a href="https://payhip.com/GADWATY">متجر Payhip</a><a href="https://g-adwa.com">المحاكاة</a>'
          '<a href="https://x.com/Derasat_Gadwa">X</a><a href="mailto:connect@gadwaty.com">connect@gadwaty.com</a><br>'
          '© جدوتي GADWATY — دراسات جدوى للمشاريع في المملكة العربية السعودية</footer>')

def head(title, desc, path, og_type="website", jsonld=None, extra="", image=None):
    img = DOMAIN + (image or OG_IMAGE)
    url = DOMAIN + path
    ld = ""
    for j in (jsonld or []):
        ld += '<script type="application/ld+json">' + json.dumps(j, ensure_ascii=False) + '</script>\n'
    return (f'<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">'
            f'<link rel="canonical" href="{url}">\n'
            f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">'
            f'<meta property="og:type" content="{og_type}"><meta property="og:url" content="{url}">'
            f'<meta property="og:locale" content="ar_SA"><meta property="og:site_name" content="{SITE}">'
            f'<meta property="og:image" content="{img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{img}"><meta name="theme-color" content="#12304a">\n'
            f'<link rel="stylesheet" href="/assets/css/site.css">{extra}\n{ld}</head><body>')

def write(path, content):
    """path مثل /blog/xyz/ أو /privacy-policy/"""
    d = os.path.join(ROOT, path.strip("/"))
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
        f.write(content)

def breadcrumb_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i+1, "name": n, "item": DOMAIN + u}
                                for i, (n, u) in enumerate(items)]}

def strip(h):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))

def words(h):
    return len(strip(h).split())

def read_min(h):
    return max(3, round(words(h) / 170))

def page(path, title, desc, body, active="", jsonld=None, extra="", og_type="website", image=None):
    out = head(title, desc, path, og_type, jsonld, extra, image) + header(active) + body + FOOTER + "</body></html>"
    write(path, out)

def card(a):
    c1, c2 = CATS[a["cat"]]
    return (f'<a class="cd" href="/blog/{a["slug"]}/" data-cat="{a["cat"]}"><div class="cb" style="background:linear-gradient(135deg,{c1},{c2})">'
            f'<em>{a["emoji"]}</em><b>{a["cat"]}</b></div><div class="cx"><small>{a["mins"]} دقائق قراءة</small>'
            f'<h3>{a["title"]}</h3><p>{a["desc"]}</p><i>اقرأ المقال ←</i></div></a>')

def article_page(a, all_arts):
    c1, c2 = CATS[a["cat"]]
    body = a["body"]
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)
    toc = ""
    if len(heads) >= 3:
        toc = '<nav class="toc" aria-label="محتويات المقال"><b>محتويات المقال</b><ol>' + "".join(
            f'<li><a href="#{i}">{strip(t).strip()}</a></li>' for i, t in heads) + "</ol></nav>"
    kt = ""
    if a.get("takeaways"):
        kt = '<div class="kt"><b>أبرز ما في المقال</b><ul>' + "".join(f"<li>{t}</li>" for t in a["takeaways"]) + "</ul></div>"
    src = ""
    if a.get("sources"):
        items = ""
        for t, u in a["sources"]:
            inner = ('<a href="%s" target="_blank" rel="noopener">%s</a>' % (u, t)) if u else t
            items += "<li>%s</li>" % inner
        src = f'<div class="src"><b>المصادر والمراجع</b><ul>{items}</ul></div>'
    by_slug = {x["slug"]: x for x in all_arts}
    rel = "".join(card(by_slug[s]) for s in a.get("rel", []) if s in by_slug)
    relsec = f'<section class="rel"><h2>اقرأ أيضًا</h2><div class="cards">{rel}</div></section>' if rel else ""
    cta_t, cta_h, cta_b = a.get("cta", ("هل تفكر في مشروع صناعي؟", "/store", "تصفّح دراسات الجدوى"))
    url = f"/blog/{a['slug']}/"
    ld = [{
        "@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["desc"],
        "inLanguage": "ar", "datePublished": a["date"], "dateModified": a.get("updated", a["date"]),
        "mainEntityOfPage": DOMAIN + url, "articleSection": a["cat"],
        "author": {"@type": "Organization", "name": "جدوتي (GADWATY)", "url": DOMAIN + "/about/"},
        "publisher": {"@type": "Organization", "name": "جدوتي (GADWATY)", "url": DOMAIN + "/"},
        "wordCount": words(body), **a.get("article_ld", {})},
        breadcrumb_ld([("الرئيسية", "/"), ("المدونة", "/blog/"), (a["title"], url)])] + a.get("ld", [])
    html_body = (
        f'<section class="hero"><div class="wn"><div class="bc" style="color:#9fb6cb"><a href="/" style="color:#9fb6cb">الرئيسية</a><span>›</span>'
        f'<a href="/blog/" style="color:#9fb6cb">المدونة</a><span>›</span>{a["cat"]}</div>'
        f'<span class="pill">{a["emoji"]} {a["cat"]}</span><h1>{a["title"]}</h1><p class="lead">{a["desc"]}</p>'
        f'<div class="meta"><span>نشر: <b>{ar_date(a["date"])}</b></span><span>آخر مراجعة: <b>{ar_date(a.get("updated", a["date"]))}</b></span>'
        f'<span>قراءة: <b>{a["mins"]} دقائق</b></span><span>تحرير: <b>فريق جدوتي</b></span></div></div></section>'
        f'<main class="wn" style="padding-bottom:10px">{kt}{toc}<article class="gdw">{body}</article>{src}'
        f'<div class="auth"><i>ج</i><p><b>فريق جدوتي</b><br>نُعدّ دراسات الجدوى للمشروعات الصناعية والطبية والتقنية في المملكة العربية السعودية، '
        f'ونبني مقالاتنا على بيانات دراساتنا المنشورة. تعرّف على <a href="/methodology/">منهجيتنا في جمع الأرقام ومراجعتها</a>.</p></div>'
        f'{relsec}<div class="cta"><h2>{cta_t}</h2><p>نحدّد معك النطاق والمدة والسعر قبل البدء.</p>'
        f'<a class="btn" href="{cta_h}">{cta_b}</a><a class="btn o" href="/contact">تواصل معنا</a></div>'
        f'<p class="disc">المحتوى لأغراض معلوماتية وتعليمية ولا يُعدّ استشارة مالية أو قانونية. الأرقام المصنّفة «توضيحية» أمثلة لشرح الفكرة وليست توقعات سوقية. '
        f'راجع <a href="/terms/">الشروط والأحكام</a>.</p></main>')
    page(url, a["title"] + " | جدوتي", a["desc"], html_body, active="/blog", jsonld=ld, og_type="article", image=a.get("image"))
