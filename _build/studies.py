# -*- coding: utf-8 -*-
"""يبني صفحة مستقلة لكل دراسة جاهزة في catalog.py تحت /studies/<id>/ .
لا يُضاف هنا أي رقم غير موجود في catalog.py (السعر، معرّف Payhip، رأس المال). التشغيل ضمن build.py."""
import statistics
from gsite import *
import catalog as C

# دراسات لها صفحة مكتوبة يدويًا تحت /store/ : لا نكرر صفحتها كي لا تتنافس الصفحتان على نفس الكلمات
STORE_PAGES = {
    "7Hxes": "/store/anabib-ekhtebar/", "9oFD8": "/store/dates-paste/", "Gnxam": "/store/insulin-syringes/",
    "7GtXW": "/store/iv-infusion-sets/", "gx6Y8": "/store/patient-wristbands/", "v9D6O": "/store/pipette-tips/",
    "RHQ9O": "/store/surgical-caps/", "2FkR8": "/store/surgical-caps/",
}
# الأقسام التي تُبنى لها صفحات (التطبيقات والأدوات خارجها عمدًا: صفحاتها ستكون متشابهة جدًا)
SECTION_KEYS = ("medical", "opps", "food", "industry", "services", "free")
# صفحات الدراسات مولّدة من قالب واحد ومحتواها قصير، فهي مخفية عن محركات البحث (noindex) وخارج sitemap
# إلى أن يُكتب لها محتوى خاص. لإظهار صفحة أضف معرّفها هنا، مثل: INDEXABLE = {"RG36Z"}
INDEXABLE = set()
NOINDEX = '<meta name="robots" content="noindex,follow">'
AS_IS = ("دراسة", "ملف", "مقارنة", "فرصة", "فرص")

CSS = """<style>
.sp{max-width:900px;margin:0 auto;padding:28px 18px 54px;direction:rtl;color:#12304a;line-height:1.95;font-size:17px}
.sp h2{font-size:22px;margin:30px 0 8px}.sp p{color:#3f5368;margin:8px 0}
.sp .facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin:8px 0 18px}
.sp .fc{background:#fff;border:1px solid #d7e3f0;border-radius:14px;padding:14px 16px}.sp .fc small{display:block;color:#53657a;font-size:14px}.sp .fc b{font-size:22px;color:#0b7a5c}
.sp a.b{display:inline-block;background:#0b7a5c;color:#fff;padding:11px 24px;border-radius:10px;text-decoration:none;font-weight:800;margin:6px 6px 6px 0}.sp a.b.s{background:#2f6aa3}
.sp ul{padding-inline-start:22px}.sp li{margin:5px 0}.sp .rl{list-style:none;padding:0}.sp .rl li{display:flex;justify-content:space-between;gap:10px;border-top:1px solid #edf2f8;padding:9px 0}
.sp .rl a{color:#12304a;text-decoration:none}.sp .rl a:hover{color:#2f6aa3;text-decoration:underline}.sp .rl b{color:#0b7a5c;white-space:nowrap}
.sp .note{font-size:14.5px;color:#53657a}
</style>"""

def slug(pid):
    return pid.lower()

def url_of(pid):
    return STORE_PAGES.get(pid) or f"/studies/{slug(pid)}/"

def cap_num(c):
    return None if c is None else (c[0] if isinstance(c, tuple) else c)

def money(v):
    m = v / 1e6
    if m < 1:
        return f"{int(v/1000)} ألف"
    if m == 1:
        return "مليون"
    if m == 2:
        return "مليونان"
    if m == int(m) and m <= 10:
        return f"{int(m)} ملايين"
    return f"{m:g} مليون"

def cap_phrase(c):
    if c is None:
        return None
    return f"{c[0]/1e6:g}–{money(c[1])}" if isinstance(c, tuple) else money(c)

def title_of(name, key):
    base = name if name.startswith(AS_IS) else "دراسة جدوى " + name
    if key == "medical" and "سعودية" not in name:
        base += " في السعودية"
    return base

def all_items():
    out = []
    for key, sec_title, _url, items in C.SECTIONS:
        if key not in SECTION_KEYS:
            continue
        for n, p, pid in items:
            out.append(dict(key=key, sec=sec_title, name=n, price=p, pid=pid, cap=C.CAPITAL.get(pid)))
    return out

def build():
    items = all_items()
    slugs = [slug(i["pid"]) for i in items]
    assert len(set(slugs)) == len(slugs), "تعارض في معرّفات الصفحات"
    by_key = {}
    for i in items:
        by_key.setdefault(i["key"], []).append(i)
    n = 0
    for it in items:
        if it["pid"] in STORE_PAGES:
            continue
        key, name, p, pid, cap = it["key"], it["name"], it["price"], it["pid"], it["cap"]
        path = url_of(pid)
        h1 = title_of(name, key)
        peers = by_key[key]
        cv = cap_num(cap)
        capv = [cap_num(x["cap"]) for x in peers if x["cap"] is not None]
        price_txt = "مجانية" if p == 0 else f"${p}"
        facts = (f'<div class="fc"><small>سعر الدراسة</small><b>{"مجانية" if p == 0 else "$" + str(p)}</b></div>'
                 f'<div class="fc"><small>رأس المال المقدَّر</small><b>{(cap_phrase(cap) + " ريال") if cap else "غير معلن"}</b></div>'
                 f'<div class="fc"><small>القسم</small><b style="font-size:18px;color:#12304a">{it["sec"]}</b></div>')
        pos = ""
        if cv is not None and len(capv) >= 3:
            rank = sorted(capv).index(cv) + 1
            med = statistics.median(capv)
            rel = "أعلى" if cv > med else ("أقل" if cv < med else "مساوٍ")
            pos = (f'<h2>أين يقع هذا المشروع بين دراسات القسم؟</h2>'
                   f'<p>من بين {len(capv)} دراسة في قسم «{it["sec"]}» أُعلن رأس مالها، يأتي هذا المشروع في الترتيب {rank} من حيث رأس المال من الأقل إلى الأعلى. '
                   f'وسيط رأس المال في القسم نحو {money(med)} ريال، ورأس مال هذا المشروع {rel} من الوسيط.</p>'
                   f'<p class="note">رأس المال هو إجمالي الاستثمار المقدَّر للمشروع كما ورد في ملخص الدراسة، وليس سعر الدراسة.</p>')
        prelim = ("مبدئية" in name) or ("استرشادية" in name) or ("فرصة" in name) or p == 0
        scope = ('<h2>ما الذي تتوقعه من الدراسة؟</h2><p>تلتزم دراسات جدوتي هيكلًا ثابتًا: الدراسة السوقية وتحليل المنافسين، وSWOT وPESTEL، والدراسة الفنية، '
                 'ونموذج مالي لخمس سنوات يشمل صافي القيمة الحالية والعائد الداخلي وفترة الاسترداد، ثم ملخص القرار الاستثماري وقائمة المصادر. '
                 'تفاصيل ذلك في <a href="/methodology/">منهجيتنا</a>.</p>')
        if prelim:
            scope += '<p class="note">هذه الدراسة بصيغة «مبدئية» أو «استرشادية» أو مجانية، فقد يكون نطاقها أضيق من الدراسة المتكاملة. راجع وصفها على Payhip قبل الشراء.</p>'
        near = [x for x in peers if x["pid"] != pid]
        if cv is not None:
            near.sort(key=lambda x: (abs(cap_num(x["cap"]) - cv) if x["cap"] is not None else 1e12, x["name"]))
        rel_items = near[:6]
        rl = "".join(f'<li><a href="{url_of(x["pid"])}">{x["name"]}</a><b>{"مجانية" if x["price"] == 0 else "$" + str(x["price"])}</b></li>' for x in rel_items)
        extra_rel = ""
        if key == "medical":
            extra_rel = '<li><a href="/store/surgical-caps/">دراسة جدوى مصنع كاب جراحة</a><b>$250</b></li>' if "كاب" in name or "أغطية" in name else ""
        lead = (f'صفحة تعريف بدراسة «{name}» من دراسات جدوتي: السعر، ورأس المال المقدَّر للمشروع، وموقعها بين دراسات قسمها، ورابط الشراء المباشر على Payhip.')
        buy = ('<a class="b" href="https://payhip.com/b/' + pid + '" target="_blank" rel="noopener">' + ("حمّل الدراسة مجانًا" if p == 0 else "احصل على الدراسة من Payhip") + '</a>'
               '<a class="b s" href="/contact/">اطلب دراسة مخصصة</a>')
        body = (f'<section class="hero"><div class="wn"><div class="bc" style="color:#9fb6cb"><a href="/" style="color:#9fb6cb">الرئيسية</a><span>›</span>'
                f'<a href="/listing/" style="color:#9fb6cb">الخدمات والأسعار</a><span>›</span>{name}</div>'
                f'<h1>{h1}</h1><p class="lead">{lead}</p><div class="meta"><span>آخر مراجعة للأسعار: <b>{ar_date(C.CAT_DATE)}</b></span></div></div></section>'
                f'<main class="sp"><div class="facts">{facts}</div><p>{buy}</p>{scope}{pos}'
                f'<h2>دراسات أخرى في القسم نفسه</h2><ul class="rl">{rl}{extra_rel}</ul>'
                f'<h2>قبل أن تقرر</h2><ul><li>الشراء والتحميل يتمان مباشرة عبر Payhip، والسعر المعتمد هو الظاهر في صفحة الدراسة هناك.</li>'
                f'<li>تريد تحديث الدراسة لمدينتك أو لحجم استثمارك؟ <a href="/contact/">تواصل معنا</a>.</li>'
                f'<li>جرّب أرقامك أولًا في <a href="/tools/feasibility-calculator/">حاسبة الجدوى المجانية</a>، وتعلّم القراءة في <a href="/blog/">المدونة</a>.</li></ul></main>')
        if cap:
            cap_d = f" رأس المال المقدَّر {cap_phrase(cap)} ريال،"
        else:
            cap_d = ""
        desc = f"{h1}:{cap_d} سعر الدراسة {price_txt}. تفاصيلها وموقعها بين دراسات القسم ورابط الشراء على Payhip."
        ld = [{"@context": "https://schema.org", "@type": "Product", "name": h1, "description": desc,
               "category": "دراسات الجدوى", "image": DOMAIN + OG_IMAGE, "url": DOMAIN + path,
               "brand": {"@type": "Brand", "name": SITE},
               "offers": {"@type": "Offer", "url": "https://payhip.com/b/" + pid, "price": str(p), "priceCurrency": "USD",
                          "availability": "https://schema.org/InStock", "seller": {"@id": DOMAIN + "/#org"}}},
              breadcrumb_ld([("الرئيسية", "/"), ("الخدمات والأسعار", "/listing/"), (name, path)])]
        page(path, h1 + " | جدوتي", desc, body, active="/listing", jsonld=ld, extra=CSS + ("" if pid in INDEXABLE else NOINDEX), og_type="website")
        n += 1
    print("صفحات الدراسات:", n)
