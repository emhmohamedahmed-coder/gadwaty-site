# -*- coding: utf-8 -*-
"""إنشاء هيكل مقال جديد جاهز للتعبئة.
   python3 _build/new_article.py my-slug "عنوان المقال" 2026-12-22 06:00|18:00 [التصنيف]
   التاريخ = يوم النشر؛ لو في المستقبل يبقى المقال محجوزًا وينزل تلقائيًا في يومه."""
import sys, os, glob, re
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content")
slug, title, date, slot = sys.argv[1:5]
cat = sys.argv[5] if len(sys.argv) > 5 else "أساسيات الجدوى"
n = max([int(re.match(r"a(\d+)_", os.path.basename(f)).group(1)) for f in glob.glob(d + "/a*_*.py")] + [0]) + 1
path = os.path.join(d, f"a{n:02d}_{slug.replace('-', '_')}.py")
open(path, "w", encoding="utf-8").write(f'''# -*- coding: utf-8 -*-
from lib import *

META = dict(
    slug="{slug}",
    date="{date}",
    time="{slot}",  # 06:00 صباحًا أو 18:00 مساءً بتوقيت القاهرة
    title="{title}",
    desc="وصف من 140–160 حرفًا يلخّص ما سيتعلمه القارئ.",
    cat="{cat}", emoji="📈",
    rel=["how-to-read-a-feasibility-study"],
    takeaways=[
        "أهم نتيجة في المقال بجملة واحدة تحمل رقمًا.",
        "نتيجة ثانية.",
        "قاعدة عملية يخرج بها القارئ.",
    ],
    sources=[
        ("اسم المصدر، الجهة، السنة", "https://..."),
    ],
    cta=("عنوان دعوة لاتخاذ إجراء", "/store", "نص الزر"),
)

def body():
    b = ""
    b += P("فقرة افتتاحية: المشكلة التي يحلها المقال، ولماذا تهم المستثمر.")
    b += H2("أول قسم")
    b += P("نص يعتمد على رقم أو مصدر حقيقي. الأرقام التوضيحية تُوصف بأنها توضيحية.")
    # أدوات جاهزة: BARS COLS LINES DONUT FLOW STEPS GRID TABLE SUM NOTE UL
    return b
''')
print(path)
