# -*- coding: utf-8 -*-
"""بناء مدونة جدوتي وصفحاتها وأدواتها. التشغيل:  python3 _build/build.py"""
import sys, os, re, glob, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "content"))
from gsite import *
import pages, calculator, listing, catalog, seo, studies, analytics, links

LEGACY_DATE = "2026-12-21"
ORDER = ["a06_compare", "a01_read_study", "a02_npv_irr", "a03_payback_breakeven", "a04_sensitivity",
         "a05_market_sizing", "a07_nupco", "a08_mistakes"]

def load():
    """يكتشف كل ملفات content/a*.py، وينشر فقط ما تاريخه <= اليوم (النشر المجدول)."""
    arts, held = [], []
    cdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content")
    for f in sorted(glob.glob(os.path.join(cdir, "a*.py"))):
        m = os.path.splitext(os.path.basename(f))[0]
        mod = importlib.import_module(m)
        a = dict(mod.META)
        a["date"] = a.get("date") or LEGACY_DATE
        a["time"] = a.get("time") or "06:00"
        if (a["date"], a["time"]) > (TODAY, NOW_HM):
            held.append((a["date"] + " " + a["time"], a["slug"]))
            continue
        a["body"] = mod.body()
        a["mins"] = read_min(a["body"])
        a["wc"] = words(a["body"])
        a["_o"] = ORDER.index(m) if m in ORDER else 99
        arts.append(a)
    arts.sort(key=lambda a: (a["date"], a["time"], -a["_o"]), reverse=True)
    for d, s in sorted(held):
        print("مجدول:", d, s)
    return arts

HOME_MARK = "<!--blog-teaser-->"

def home_teaser(arts):
    pick = [a for a in arts if a["slug"] in ("medical-projects-compared", "sensitivity-analysis", "market-sizing-import-data-hs-codes")]
    cards = ""
    for a in pick:
        c1, c2 = CATS[a["cat"]]
        cards += (f'<a class="hb-c" href="/blog/{a["slug"]}/"><div class="hb-t" style="background:linear-gradient(135deg,{c1},{c2})"><em>{a["emoji"]}</em><small>{a["cat"]}</small></div>'
                  f'<div class="hb-b"><h3>{a["title"]}</h3><p>{a["desc"]}</p><span>اقرأ المقال ←</span></div></a>')
    return (f'{HOME_MARK}<style>.hb{{max-width:1000px;margin:0 auto;padding:44px 18px 10px;direction:rtl;font-family:\'Tajawal\',Tahoma,Arial,sans-serif;color:#12304a}}'
            '.hb h2{margin:0 0 6px;font-size:clamp(24px,5vw,34px);font-weight:800}.hb .sb{margin:0 0 22px;color:#53657a}'
            '.hb-g{display:grid;grid-template-columns:1fr;gap:16px}@media(min-width:820px){.hb-g{grid-template-columns:1fr 1fr 1fr}}'
            '.hb-c{display:flex;flex-direction:column;background:#fff;border:1px solid #dbe4ee;border-radius:16px;overflow:hidden;color:inherit;text-decoration:none;box-shadow:0 4px 18px rgba(15,42,67,.08);transition:transform .18s,box-shadow .18s}'
            '.hb-c:hover{transform:translateY(-4px);box-shadow:0 12px 28px rgba(15,42,67,.16)}'
            '.hb-t{height:84px;display:flex;align-items:center;justify-content:space-between;padding:0 18px;color:#fff}.hb-t em{font-style:normal;font-size:40px}.hb-t small{background:rgba(255,255,255,.18);padding:0 12px;border-radius:20px;font-weight:700;font-size:13px}'
            '.hb-b{padding:12px 18px 16px;display:flex;flex-direction:column;gap:6px;flex:1}.hb-b h3{margin:0;font-size:17.5px;line-height:1.7}.hb-b p{margin:0;font-size:14.5px;color:#53657a;line-height:1.85}.hb-b span{margin-top:auto;color:#2f6aa3;font-weight:800;font-size:14px}'
            '.hb-m{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px}.hb-m a{display:inline-block;font-weight:800;padding:10px 22px;border-radius:10px;text-decoration:none}'
            '.hb-m .p{background:#0b7a5c;color:#fff}.hb-m .s{border:2px solid #12304a;color:#12304a}</style>'
            '<section class="hb"><h2>من مدونة جدوتي</h2><p class="sb">مقالات مبنية على أرقام دراساتنا المنشورة: كيف تقرأ دراسة، وكيف تختبر مشروعك، وكيف تقدّر السوق.</p>'
            f'<div class="hb-g">{cards}</div><div class="hb-m"><a class="p" href="/blog/">كل المقالات</a><a class="s" href="/tools/feasibility-calculator/">🧮 حاسبة الجدوى المجانية</a></div></section>')

def patch_existing(arts):
    """تحديث القائمة والتذييل في الصفحات القديمة، وإضافة قسم المدونة للرئيسية."""
    old_footer_re = re.compile(r'<footer class="gf">.*?</footer>', re.S)
    old_header_re = re.compile(r'<header class="gh">.*?</header>', re.S)
    new_header = header()
    n = 0
    for p in glob.glob(os.path.join(ROOT, "**", "index.html"), recursive=True) + [os.path.join(ROOT, "404.html")]:
        rel = os.path.relpath(p, ROOT)
        if rel.startswith("_build") or rel.startswith("blog") or rel.startswith("tools") or rel.startswith("studies") or rel in (
                "privacy-policy/index.html", "terms/index.html", "methodology/index.html", "about/index.html"):
            continue
        s = open(p, encoding="utf-8").read()
        o = s
        s = old_header_re.sub(new_header, s, count=1)
        s = old_footer_re.sub(FOOTER, s, count=1)
        if rel == "index.html" and HOME_MARK not in s:
            marker = '<div class="cta"><h2>هل أنت مستعد لبدء مشروعك؟</h2>'
            if marker in s:
                s = s.replace(marker, home_teaser(arts) + marker, 1)
            else:
                print("!! لم يُعثر على موضع قسم المدونة في الرئيسية")
        elif rel == "index.html" and HOME_MARK in s:
            s = re.sub(re.escape(HOME_MARK) + r".*?</section>", lambda m: home_teaser(arts).replace("\\", "\\\\"), s, count=1, flags=re.S)
        if s != o:
            open(p, "w", encoding="utf-8").write(s)
            n += 1
    print("صفحات محدّثة:", n)

def studies_urls():
    d = os.path.join(ROOT, 'studies')
    return [f'/studies/{x}/' for x in os.listdir(d)] if os.path.isdir(d) else []

def sitemap(arts):
    urls = []
    lastmod = {f"/blog/{a['slug']}/": a.get("updated", a["date"]) for a in arts}
    skip = ("_build", "assets")
    indexable = {studies.url_of(p) for p in studies.INDEXABLE}
    lastmod.update({u: catalog.CAT_DATE for u in studies_urls()})
    for p in sorted(glob.glob(os.path.join(ROOT, "**", "index.html"), recursive=True)):
        rel = os.path.relpath(os.path.dirname(p), ROOT)
        if rel.split(os.sep)[0] in skip:
            continue
        loc = "/" if rel == "." else "/" + rel.replace(os.sep, "/") + "/"
        if loc.startswith("/studies/") and loc not in indexable:
            continue
        if loc == "/privacy-dirasat-jadwa/":
            continue
        urls.append(loc)
    # الأولوية: الرئيسية ثم الباقي
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        out.append(f"<url><loc>{DOMAIN}{u}</loc><lastmod>{lastmod.get(u, TODAY)}</lastmod></url>")
    out.append("</urlset>")
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(
        "User-agent: *\nAllow: /\nDisallow: /_build/\nSitemap: https://www.gadwaty.com/sitemap.xml\n")
    print("روابط في sitemap:", len(urls))


HOME_FEATURED = ["gx6Y8", "7Hxes", "Gnxam", "7GtXW", "v9D6O", "DyQCo", "RG36Z", "48r9V", "p2PkB"]

def home_prices():
    """يزامن قائمة الأسعار في قسم Payhip بالصفحة الرئيسية مع catalog.py."""
    byid = {pid: (n, pr) for sec in catalog.SECTIONS for (n, pr, pid) in sec[3]}
    lis = "".join(f'<li><span>{byid[i][0].replace("مصنع ", "", 1)}</span><b>${byid[i][1]}</b></li>' for i in HOME_FEATURED)
    total = sum(len(sec[3]) for sec in catalog.SECTIONS if sec[0] != "free") + len(catalog.APPS)
    path = os.path.join(ROOT, "index.html")
    s = open(path, encoding="utf-8").read()
    n = re.sub(r'(<ul class="pl">).*?(</ul>)', lambda m: m.group(1) + lis + m.group(2), s, count=1, flags=re.S)
    n = re.sub(r"<span>أكثر من \d+ دراسة جدوى</span>", f"<span>أكثر من {total // 10 * 10} دراسة جدوى</span>", n, count=1)
    if n != s:
        open(path, "w", encoding="utf-8").write(n)
    print("أسعار الرئيسية محدّثة")

def main():
    arts = load()
    if not arts:
        sys.exit('لا مقالات منشورة، إيقاف البناء لحماية الموقع')
    import shutil
    keep = {a['slug'] for a in arts}
    bd = os.path.join(ROOT, 'blog')
    for d in (os.listdir(bd) if os.path.isdir(bd) else []):
        if os.path.isdir(os.path.join(bd, d)) and d not in keep:
            shutil.rmtree(os.path.join(bd, d))
    pages.blog_index(arts)
    for a in arts:
        article_page(a, arts)
    calculator.build()
    pages.privacy(); pages.terms(); pages.methodology(); pages.about()
    studies.build()
    listing.build()
    patch_existing(arts)
    home_prices()
    seo.patch_legacy()
    links.patch()
    analytics.patch()
    sitemap(arts)
    for a in arts:
        print(f'{a["wc"]:>5} كلمة | {a["mins"]} د | {a["slug"]}')

if __name__ == "__main__":
    main()
