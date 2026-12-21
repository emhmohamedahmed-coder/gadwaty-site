# -*- coding: utf-8 -*-
"""طبقة السيو للصفحات المكتوبة يدويًا (الرئيسية، المتجر، صفحات الدراسات، التواصل، 404).
الصفحات المولّدة (المدونة، الأدوات، من نحن...) تأخذ نفس الوسوم من gsite.head().
التشغيل يتم تلقائيًا من build.py، وهو آمن للإعادة (idempotent)."""
import os, re, glob, json
from gsite import ROOT, DOMAIN, SITE, OG_IMAGE, breadcrumb_ld, esc

START, END = "<!--gseo-->", "<!--/gseo-->"
PRODUCT_PAGES = {
    "store/surgical-caps": [
        ("مصنع كاب جراحة", "RHQ9O", 250),
        ("مصنع كاب جراحة طبي", "2FkR8", 250)],
}
GENERATED = ("privacy-policy", "terms", "methodology", "about")


def _ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"


def _meta(head, name, content, attr="property"):
    """يضيف وسم meta فقط إن لم يكن موجودًا."""
    if re.search(r'%s="%s"' % (attr, re.escape(name)), head):
        return ""
    return '<meta %s="%s" content="%s">' % (attr, name, esc(content))


def _title(s):
    m = re.search(r"<title>(.*?)</title>", s, re.S)
    return re.sub(r"\s*\|\s*" + SITE + r"\s*$", "", m.group(1).strip()) if m else SITE


def _desc(s):
    m = re.search(r'<meta name="description" content="(.*?)"', s, re.S)
    return m.group(1) if m else ""


def _page_ld(rel, s):
    url = DOMAIN + ("/" if rel == "." else "/" + rel + "/")
    org = {"@type": "Organization", "@id": DOMAIN + "/#org", "name": SITE, "alternateName": "GADWATY",
           "url": DOMAIN + "/", "logo": DOMAIN + OG_IMAGE, "email": "connect@gadwaty.com",
           "description": "دراسات جدوى جاهزة ومخصصة للمشاريع الصناعية والطبية في المملكة العربية السعودية.",
           "areaServed": {"@type": "Country", "name": "المملكة العربية السعودية"},
           "knowsLanguage": "ar",
           "sameAs": ["https://payhip.com/GADWATY", "https://x.com/Derasat_Gadwa"]}
    if rel == ".":
        return [{"@context": "https://schema.org", "@graph": [
            org,
            {"@type": "WebSite", "@id": DOMAIN + "/#site", "url": DOMAIN + "/", "name": SITE,
             "inLanguage": "ar", "publisher": {"@id": DOMAIN + "/#org"}},
            {"@type": "WebPage", "url": url, "name": _title(s), "description": _desc(s), "inLanguage": "ar",
             "isPartOf": {"@id": DOMAIN + "/#site"}, "about": {"@id": DOMAIN + "/#org"}}]}]
    crumbs = [("الرئيسية", "/")]
    parts = rel.split("/")
    names = {"store": "المتجر", "tech": "المشروعات التقنية", "contact": "تواصل معنا"}
    acc = ""
    for i, part in enumerate(parts):
        acc += "/" + part
        crumbs.append((_title(s) if i == len(parts) - 1 else names.get(part, part), acc + "/"))
    extra = []
    for name, pid, usd in PRODUCT_PAGES.get(rel, []):
        extra.append({"@context": "https://schema.org", "@type": "Product", "name": "دراسة جدوى " + name,
                      "description": _desc(s), "brand": {"@type": "Brand", "name": SITE},
                      "category": "دراسات الجدوى", "image": DOMAIN + OG_IMAGE,
                      "offers": {"@type": "Offer", "url": "https://payhip.com/b/" + pid, "price": str(usd),
                                 "priceCurrency": "USD", "availability": "https://schema.org/InStock",
                                 "seller": {"@id": DOMAIN + "/#org"}}})
    kind = "CollectionPage" if rel in ("store", "store/tech") else ("ContactPage" if rel == "contact" else "WebPage")
    return [{"@context": "https://schema.org", "@type": kind, "url": url, "name": _title(s),
             "description": _desc(s), "inLanguage": "ar", "isPartOf": {"@id": DOMAIN + "/#site"},
             "publisher": {"@id": DOMAIN + "/#org"}}, breadcrumb_ld(crumbs)] + extra


def patch_legacy():
    n = 0
    files = glob.glob(os.path.join(ROOT, "**", "index.html"), recursive=True) + [os.path.join(ROOT, "404.html")]
    for p in files:
        rel = os.path.relpath(os.path.dirname(p), ROOT) if p.endswith("index.html") else "404"
        top = rel.split(os.sep)[0]
        if top in ("_build", "assets", "blog", "tools", "listing", "studies") or rel in GENERATED:
            continue
        rel = rel.replace(os.sep, "/")
        s = open(p, encoding="utf-8").read()
        o = s
        s = re.sub(re.escape(START) + r".*?" + re.escape(END), "", s, flags=re.S)
        head = s.split("</head>")[0]
        img = DOMAIN + OG_IMAGE
        tags = (_meta(head, "og:site_name", SITE) + _meta(head, "og:image", img)
                + _meta(head, "og:image:width", "1200") + _meta(head, "og:image:height", "630")
                + _meta(head, "twitter:card", "summary_large_image", "name")
                + _meta(head, "twitter:image", img, "name") + _meta(head, "theme-color", "#12304a", "name"))
        if rel == "404":
            tags += '<meta name="robots" content="noindex,follow">'
            ld = ""
        else:
            ld = "".join(_ld(j) for j in _page_ld(rel, s))
        s = s.replace("</head>", START + tags + ld + END + "</head>", 1)
        if s != o:
            open(p, "w", encoding="utf-8").write(s)
            n += 1
    print("صفحات سيو محدّثة:", n)
