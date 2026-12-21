# -*- coding: utf-8 -*-
"""يبني صفحة /listing (الخدمات والأسعار) من catalog.py ليطابق متجر Payhip."""
from gsite import *
import catalog as C
import studies as ST

CSS = """<style>
.lp{max-width:960px;margin:0 auto;padding:30px 18px 54px;direction:rtl;color:#12304a;line-height:1.9;font-size:17px}
.lp h2{font-size:23px;margin:34px 0 6px;color:#12304a}.lp p{color:#4f6176;margin:6px 0}
.lp .tiers{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:16px 0}
.lp .tier{background:#fff;border:1px solid #d7e3f0;border-radius:14px;padding:14px 16px}
.lp .tier b{display:block;font-size:26px;color:#0b7a5c}.lp .tier span{color:#4f6176;font-size:15px}
.lp .srch{width:100%;box-sizing:border-box;padding:12px 14px;border:1px solid #c5d5e6;border-radius:10px;font:inherit;margin:12px 0}
.lp .flt{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;margin:8px 0}.lp .flt select{padding:11px 12px;border:1px solid #c5d5e6;border-radius:10px;font:inherit;background:#fff;color:#12304a}.lp #cnt{color:#53657a;font-size:15px;margin:4px 0}
.lp details{background:#fff;border:1px solid #d7e3f0;border-radius:14px;margin:12px 0;overflow:hidden}
.lp summary{cursor:pointer;padding:14px 18px;font-weight:800;font-size:18px;display:flex;justify-content:space-between;gap:10px;list-style:none}
.lp summary::-webkit-details-marker{display:none}.lp summary small{color:#53657a;font-weight:500;font-size:14px}
.lp ul.pl{list-style:none;margin:0;padding:0 18px 8px}.lp ul.pl li{display:flex;justify-content:space-between;gap:12px;padding:9px 0;border-top:1px solid #edf2f8}
.lp ul.pl a{color:#12304a;text-decoration:none}.lp ul.pl a:hover{color:#2f6aa3;text-decoration:underline}
.lp ul.pl b{white-space:nowrap;color:#0b7a5c}.lp ul.pl b.fr{color:#2f6aa3}
.lp .more{padding:4px 18px 14px}.lp .more a,.lp a.b{display:inline-block;background:#2f6aa3;color:#fff;padding:9px 20px;border-radius:10px;text-decoration:none;font-weight:700}
.lp a.b.g{background:#0b7a5c}.lp .c{background:#fff;border:1px solid #d7e3f0;border-radius:14px;padding:18px 20px;margin:14px 0}
.lp .apps{columns:2;column-gap:24px;padding:0 18px 8px;margin:0;list-style:none}.lp .apps li{padding:5px 0;break-inside:avoid;border-top:1px solid #edf2f8}.lp .apps a{color:#12304a;text-decoration:none}
@media(max-width:640px){.lp .apps{columns:1}}
.lp .note{font-size:14.5px;color:#53657a}.lp .cp{display:block;color:#53657a;font-size:13.5px;line-height:1.5}.lp .cp.na{color:#8a99aa}.lp ul.pl li>span,.lp .apps li>span{display:block}.lp li.hide,.lp details.hide{display:none}
</style>"""

JS = """<script>(function(){var q=document.getElementById('q'),fp=document.getElementById('fp'),fk=document.getElementById('fk'),fc=document.getElementById('fc'),cnt=document.getElementById('cnt');if(!q)return;
function ok(p,r){if(r==='all')return true;if(r==='free')return p===0;var a=r.split('-');return p>0&&p>=+a[0]&&p<=+a[1];}
function okc(c,r){if(r==='all')return true;if(r==='na')return c<0;var a=r.split('-');return c>=0&&c>=+a[0]&&c<=+a[1];}
function run(){var v=q.value.trim(),r=fp.value,k=fk.value,rc=fc.value,tot=0;
document.querySelectorAll('.lp details').forEach(function(d){var any=false,kd=(k==='all'||d.dataset.k===k);
d.querySelectorAll('li').forEach(function(li){var m=kd&&(!v||li.textContent.indexOf(v)>-1)&&ok(+li.dataset.p,r)&&okc(+li.dataset.c,rc);li.classList.toggle('hide',!m);if(m){any=true;tot++;}});
d.classList.toggle('hide',!any);if(any&&(v||r!=='all'||k!=='all'||rc!=='all'))d.open=true;});
cnt.textContent='عدد النتائج: '+tot;}
[q,fp,fk,fc].forEach(function(e){e.addEventListener('input',run);});run();})();</script>"""

def cap_lo(c):
    return -1 if c is None else (c[0] if isinstance(c, tuple) else c)

def cap_txt(c):
    if c is None:
        return '<small class="cp na">رأس المال: غير معلن</small>'
    def f(v):
        m = v / 1e6
        return (f"{m:g}" + " مليون") if m >= 1 else f"{int(v/1000)} ألف"
    t = f"{f(c[0]).replace(' مليون','')}–{f(c[1])}" if isinstance(c, tuple) else f(c)
    return f'<small class="cp">رأس المال: {t} ريال</small>'

def price(p):
    return '<b class="fr">مجاني</b>' if p == 0 else f"<b>${p}</b>"

def build():
    paid = [p for s in C.SECTIONS if s[0] != 'tools' for (_, p, _) in s[3] if p > 0] + [C.APPS_PRICE] * len(C.APPS)
    n_total = sum(len(s[3]) for s in C.SECTIONS) + len(C.APPS)
    lo, hi = min(paid), max(paid)
    tiers = [("$150", "دراسات مبدئية وتطبيقات ومنصات ومشروعات خدمية"),
             ("$250", "الشريحة الأكثر شيوعًا: مصانع طبية وغذائية وصناعية"),
             ("$300 – $400", "مصانع متخصصة بتحليل أعمق وعروض موردين"),
             ("$500 – $750", "دراسات متكاملة وفرص استثمارية موسّعة")]
    th = "".join(f'<div class="tier"><b>{a}</b><span>{b}</span></div>' for a, b in tiers)

    kopts = "".join(f'<option value="{k}">{t}</option>' for k, t, _, _ in C.SECTIONS) + '<option value="apps">التطبيقات والمنصات الرقمية</option>'
    secs = ""
    for key, title, url, items in C.SECTIONS:
        lis = "".join(f'<li data-p="{p}" data-c="{cap_lo(C.CAPITAL.get(pid))}"><span><a href="{ST.url_of(pid) if key in ST.SECTION_KEYS else "https://payhip.com/b/" + pid}"{"" if key in ST.SECTION_KEYS else " target=\"_blank\" rel=\"noopener\""}>{n}</a>'
                      f'{cap_txt(C.CAPITAL.get(pid)) if key not in ("tools", "free") else ""}</span>{price(p)}</li>'
                      for n, p, pid in items)
        secs += (f'<details data-k="{key}"{" open" if key == "medical" else ""}><summary><span>{title}</span><small>{len(items)} دراسة</small></summary>'
                 f'<ul class="pl">{lis}</ul></details>')
    app_lis = "".join(f'<li data-p="{C.APPS_PRICE}" data-c="{C.APP_CAPITAL[n]}"><span><a href="https://payhip.com/b/{pid}" target="_blank" rel="noopener">{n}</a>{cap_txt(C.APP_CAPITAL[n])}</span></li>' for n, pid in C.APPS)
    secs += (f'<details data-k="apps"><summary><span>التطبيقات والمنصات الرقمية</span><small>{len(C.APPS)} دراسة · ${C.APPS_PRICE} للدراسة</small></summary>'
             f'<ul class="apps">{app_lis}</ul><div class="more"><a href="{C.APPS_URL}" target="_blank" rel="noopener">كل دراسات التطبيقات على Payhip</a></div></details>')

    body = (f'<section class="hero"><div class="wn"><div class="bc" style="color:#9fb6cb"><a href="/" style="color:#9fb6cb">الرئيسية</a><span>›</span>الخدمات والأسعار</div>'
            f'<h1>الخدمات والأسعار</h1><p class="lead">أسعار دراسات الجدوى الجاهزة كما هي في متجر Payhip، مع رابط مباشر لكل دراسة، وخدمة الدراسات المخصصة.</p>'
            f'<div class="meta"><span>آخر مراجعة للأسعار: <b>{ar_date(C.CAT_DATE)}</b></span></div></div></section>'
            f'<main class="lp"><h2>شرائح الأسعار</h2><p>تتراوح أسعار الدراسات الجاهزة بين <b>${lo}</b> و<b>${hi}</b> بالدولار الأمريكي. الشراء والتحميل يتمان مباشرة عبر Payhip.</p>'
            f'<div class="tiers">{th}</div>'
            f'<h2>الدراسات الجاهزة ({n_total} دراسة)</h2><input id="q" class="srch" type="search" placeholder="ابحث عن دراسة: قسطرة، تمور، تطبيق توصيل ..." aria-label="بحث في الدراسات">'
            f'<div class="flt"><select id="fp" aria-label="فلتر السعر"><option value="all">كل الأسعار</option><option value="free">مجاني</option><option value="1-150">حتى $150</option><option value="151-250">$151 – $250</option><option value="251-400">$251 – $400</option><option value="401-1000">$401 فأكثر</option></select>'
            f'<select id="fc" aria-label="فلتر رأس المال"><option value="all">كل رؤوس الأموال</option><option value="0-499999">أقل من 500 ألف ريال</option><option value="500000-999999">500 ألف – أقل من مليون</option><option value="1000000-1999999">1 – أقل من 2 مليون</option><option value="2000000-4999999">2 – أقل من 5 مليون</option><option value="5000000-999999999">5 مليون فأكثر</option><option value="na">رأس المال غير معلن</option></select>'
            f'<select id="fk" aria-label="فلتر القسم"><option value="all">كل الأقسام</option>{kopts}</select></div><div id="cnt"></div>'
            f'{secs}'
            f'<p class="note">رأس المال (إجمالي الاستثمار المقدَّر) بالريال السعودي كما ورد في ملخص كل دراسة، وهو تقدير للمشروع المدروس وليس سعر الدراسة. «غير معلن» تعني أن الرقم غير مذكور في وصف الدراسة على Payhip.</p><p class="note">الأسعار بالدولار الأمريكي وتُدار من متجر Payhip، وقد يطرأ عليها خصم أو تغيير. السعر المعتمد هو الظاهر في صفحة الدراسة عند الشراء.</p>'
            f'<p><a class="b g" href="{C.STORE}" target="_blank" rel="noopener">افتح المتجر الكامل على Payhip</a> <a class="b" href="/store">المعروض في موقعنا</a></p>'
            f'<h2>دراسة مخصصة حسب الطلب</h2>'
            f'<div class="c"><p>لم تجد مشروعك بين الدراسات الجاهزة؟ نعدّ دراسة جدوى مخصصة لفكرتك أو مصنعك: نطاق العمل والمدة والسعر نتفق عليها قبل البدء، ويشمل ذلك دراسة السوق والبيانات الفعلية والنموذج المالي.</p>'
            f'<p><a class="b" href="/contact">اطلب دراسة مخصصة</a></p></div>'
            f'<h2>خدمات أخرى</h2><div class="c"><ul style="margin:0;padding-inline-start:20px"><li>تحديث دراسة جاهزة لتناسب مدينتك وحجم استثمارك.</li>'
            f'<li>تسويق مصنعك أو مشروعك الصناعي لمستثمرين مناسبين.</li><li>عروض أسعار رسمية من موردي الآلات ضمن الدراسة.</li></ul>'
            f'<p class="note" style="margin-top:10px">للاستفسار عن أي خدمة تواصل معنا عبر <a href="/contact">صفحة التواصل</a> أو connect@gadwaty.com.</p></div>'
            f'</main>')
    ld = [{"@context": "https://schema.org", "@type": "ItemList", "name": "دراسات جدوى جدوتي على Payhip",
           "numberOfItems": n_total, "url": DOMAIN + "/listing/"}, breadcrumb_ld([("الرئيسية", "/"), ("الخدمات والأسعار", "/listing/")])]
    page("/listing/", "الخدمات والأسعار | جدوتي",
         f"أسعار {n_total} دراسة جدوى جاهزة في متجر Payhip من ${lo} إلى ${hi}، مع روابط الشراء المباشرة، وخدمة الدراسات المخصصة.",
         body + JS, active="/listing", jsonld=ld, extra=CSS)
    print("صفحة الخدمات والأسعار:", n_total, "دراسة")
