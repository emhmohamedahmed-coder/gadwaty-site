# -*- coding: utf-8 -*-
from gsite import *

CALC_HTML = r'''
<div class="calc" id="calc">
 <div class="tabs" role="tablist"><button class="on" data-t="t1" type="button">جدوى المشروع (NPV وIRR)</button><button data-t="t2" type="button">نقطة التعادل</button></div>

 <section id="t1">
  <div class="fg">
   <label>الاستثمار الأولي (ريال)<input id="inv" inputmode="decimal" value="10,000,000" autocomplete="off"></label>
   <label>معدل الخصم السنوي (%)<input id="rate" inputmode="decimal" value="12" autocomplete="off"></label>
   <label>عدد سنوات التشغيل<input id="yrs" type="number" min="1" max="10" value="5"></label>
   <label>قيمة متبقية في آخر سنة (ريال، اختياري)<input id="salv" inputmode="decimal" value="0" autocomplete="off"></label>
  </div>
  <p style="margin:14px 0 2px;font-weight:800;color:#12304a">صافي التدفق النقدي في كل سنة (ريال)</p>
  <div class="cfs" id="cfs"></div>
  <div class="row"><button class="btn2" type="button" id="ex1">مثال توضيحي</button><button class="btn2" type="button" id="clr1">مسح</button><button class="btn" type="button" id="go1">احسب</button></div>
  <div id="out1" aria-live="polite"></div>
 </section>

 <section id="t2" hidden>
  <div class="fg">
   <label>سعر بيع الوحدة (ريال)<input id="p" inputmode="decimal" value="10" autocomplete="off"></label>
   <label>التكلفة المتغيرة للوحدة (ريال)<input id="vc" inputmode="decimal" value="6" autocomplete="off"></label>
   <label>التكاليف الثابتة السنوية (ريال)<input id="fc" inputmode="decimal" value="400,000" autocomplete="off"></label>
   <label>الكمية المخططة سنويًا (وحدة)<input id="q" inputmode="decimal" value="150,000" autocomplete="off"></label>
  </div>
  <div class="row"><button class="btn2" type="button" id="ex2">مثال توضيحي</button><button class="btn" type="button" id="go2">احسب</button></div>
  <div id="out2" aria-live="polite"></div>
 </section>
</div>
<script>
(function(){
  var AR='٠١٢٣٤٥٦٧٨٩', FA='۰۱۲۳۴۵۶۷۸۹';
  function num(v){
    if(v==null) return NaN;
    v=String(v).replace(/[٠-٩]/g,function(d){return AR.indexOf(d)}).replace(/[۰-۹]/g,function(d){return FA.indexOf(d)});
    v=v.replace(/[,،٬\s]/g,'').replace('٫','.');
    if(v==='') return NaN; return Number(v);
  }
  var nf=new Intl.NumberFormat('en-US',{maximumFractionDigits:0});
  function f0(x){return nf.format(Math.round(x));}
  function f2(x){return x.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});}
  function $(id){return document.getElementById(id);}
  // tabs
  var tabs=document.querySelectorAll('.tabs button');
  tabs.forEach(function(b){b.addEventListener('click',function(){
    tabs.forEach(function(x){x.classList.remove('on')}); b.classList.add('on');
    $('t1').hidden=(b.dataset.t!=='t1'); $('t2').hidden=(b.dataset.t!=='t2');
  });});
  // cash flow inputs
  var cfBox=$('cfs');
  function buildCf(n,vals){
    cfBox.innerHTML='';
    for(var i=1;i<=n;i++){
      var l=document.createElement('label'); l.textContent='السنة '+i;
      var inp=document.createElement('input'); inp.inputMode='decimal'; inp.autocomplete='off';
      inp.value=(vals&&vals[i-1]!=null)?nf.format(vals[i-1]):'';
      l.appendChild(inp); cfBox.appendChild(l);
    }
  }
  function curVals(){return [].slice.call(cfBox.querySelectorAll('input')).map(function(i){return i.value;});}
  $('yrs').addEventListener('change',function(){
    var n=Math.max(1,Math.min(10,parseInt(this.value)||1)); this.value=n;
    var old=curVals(); buildCf(n,null);
    [].slice.call(cfBox.querySelectorAll('input')).forEach(function(inp,i){if(old[i]!=null) inp.value=old[i];});
  });
  buildCf(5,[2000000,2800000,3400000,3800000,4200000]);
  $('ex1').addEventListener('click',function(){
    $('inv').value='10,000,000'; $('rate').value='12'; $('yrs').value=5; $('salv').value='0';
    buildCf(5,[2000000,2800000,3400000,3800000,4200000]); calc1();
  });
  $('clr1').addEventListener('click',function(){
    $('inv').value=''; $('salv').value='0'; buildCf(parseInt($('yrs').value)||5,null); $('out1').innerHTML='';
  });
  function npv(r,cfs){var s=0;for(var t=0;t<cfs.length;t++)s+=cfs[t]/Math.pow(1+r,t);return s;}
  function irr(cfs){
    var lo=-0.95,hi=10,flo=npv(lo,cfs),fhi=npv(hi,cfs);
    if(isNaN(flo)||isNaN(fhi)||flo*fhi>0) return null;
    for(var i=0;i<200;i++){var m=(lo+hi)/2,fm=npv(m,cfs); if(flo*fm<=0){hi=m;fhi=fm;}else{lo=m;flo=fm;}}
    return (lo+hi)/2;
  }
  function payback(cfs){ // cfs[0] negative
    var c=cfs[0];
    for(var t=1;t<cfs.length;t++){var prev=c;c+=cfs[t]; if(c>=0&&cfs[t]>0) return (t-1)+(-prev)/cfs[t];}
    return null;
  }
  function ym(y){var Y=Math.floor(y),M=Math.round((y-Y)*12); if(M===12){Y++;M=0;} return Y+' سنة'+(M?' و'+M+' أشهر':'');}
  function chart(cum){
    var W=600,H=250,ml=10,mr=10,mt=28,mb=34,n=cum.length;
    var lo=Math.min.apply(null,cum.concat([0])),hi=Math.max.apply(null,cum.concat([0])),span=(hi-lo)||1;
    var ph=H-mt-mb,y0=mt+hi/span*ph,bw=(W-ml-mr)/n,s='';
    s+='<line x1="'+ml+'" x2="'+(W-mr)+'" y1="'+y0+'" y2="'+y0+'" stroke="#7b8794" stroke-width="1.5"/>';
    cum.forEach(function(v,i){
      var h=Math.abs(v)/span*ph,x=ml+i*bw+bw*0.2,w=bw*0.6,y=v>=0?y0-h:y0,c=v>=0?'#0b7a5c':'#c9482a';
      s+='<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+Math.max(h,1).toFixed(1)+'" rx="5" fill="'+c+'"/>';
      var ty=v>=0?y-6:y+h+14;
      s+='<text x="'+(x+w/2).toFixed(1)+'" y="'+ty.toFixed(1)+'" text-anchor="middle" font-size="12" font-weight="700" fill="#12304a">'+(Math.round(v/1e5)/10)+'</text>';
      s+='<text x="'+(x+w/2).toFixed(1)+'" y="'+(H-12)+'" text-anchor="middle" font-size="12" fill="#53657a">'+i+'</text>';
    });
    return '<div class="g-ch" style="margin:14px 0"><div class="g-ft">التدفق النقدي التراكمي (مليون ريال) حسب السنة</div><svg viewBox="0 0 '+W+' '+H+'" class="g-sv" role="img" aria-label="التدفق التراكمي">'+s+'</svg></div>';
  }
  function calc1(){
    var inv=num($('inv').value), r=num($('rate').value)/100, salv=num($('salv').value)||0;
    var vals=curVals().map(num);
    var out=$('out1');
    if(!(inv>0)||isNaN(r)||vals.some(isNaN)){out.innerHTML='<div class="verdict bad">أدخل الاستثمار ومعدل الخصم وتدفق كل سنة بأرقام صحيحة.</div>';return;}
    vals[vals.length-1]+=salv;
    var cfs=[-inv].concat(vals);
    var N=npv(r,cfs), I=irr(cfs), pb=payback(cfs);
    var disc=cfs.map(function(c,t){return c/Math.pow(1+r,t);});
    var dc=disc[0],dpb=null;
    for(var t=1;t<disc.length;t++){var pv=dc;dc+=disc[t]; if(dc>=0&&disc[t]>0&&dpb===null) dpb=(t-1)+(-pv)/disc[t];}
    var pvIn=disc.slice(1).reduce(function(a,b){return a+b;},0), PI=pvIn/inv;
    var avg=vals.reduce(function(a,b){return a+b;},0)/vals.length/inv*100;
    var cum=[],c=0; cfs.forEach(function(x){c+=x;cum.push(c);});
    var cls=function(v){return v<0?' class="neg"':'';};
    var h='<div class="res">'+
      '<div><b'+cls(N)+'>'+f0(N)+'</b><span>صافي القيمة الحالية NPV (ريال)</span></div>'+
      '<div><b'+(I!==null&&I<r?' class="neg"':'')+'>'+(I===null?'—':(I*100).toFixed(1)+'%')+'</b><span>معدل العائد الداخلي IRR</span></div>'+
      '<div><b>'+(pb===null?'لا يسترد':ym(pb))+'</b><span>فترة الاسترداد البسيطة</span></div>'+
      '<div><b>'+(dpb===null?'لا يسترد':ym(dpb))+'</b><span>فترة الاسترداد المخصومة</span></div>'+
      '<div><b'+(PI<1?' class="neg"':'')+'>'+PI.toFixed(2)+'</b><span>مؤشر الربحية (قيمة حالية للتدفقات ÷ الاستثمار)</span></div>'+
      '<div><b>'+avg.toFixed(1)+'%</b><span>متوسط التدفق السنوي إلى الاستثمار</span></div></div>';
    var v,k;
    if(N>0&&(I===null||I>r)){k='good';v='<b>قراءة النتيجة:</b> صافي القيمة الحالية موجب، أي أن التدفقات المتوقعة تغطي الاستثمار وتحقق عائدًا أعلى من معدل الخصم المطلوب ('+(r*100).toFixed(1)+'%). تحقق الآن من حساسية النتيجة لتغيّر التدفقات ومعدل الخصم.';}
    else if(N<0){k='bad';v='<b>قراءة النتيجة:</b> صافي القيمة الحالية سالب، أي أن التدفقات لا تحقق العائد المطلوب بمعدل الخصم الحالي. قد يتحول إلى موجب بتحسين الإيرادات أو خفض الاستثمار أو قبول عائد أقل، لكن راجع الافتراضات أولًا.';}
    else{k='';v='<b>قراءة النتيجة:</b> النتيجة قريبة من نقطة التعادل مع تكلفة المال؛ أي تغيّر صغير في الافتراضات قد يقلبها.';}
    h+='<div class="verdict '+k+'">'+v+'</div>'+chart(cum);
    // sensitivity on rate
    var rs=[r-0.04,r-0.02,r,r+0.02,r+0.04].filter(function(x){return x>-0.5;});
    h+='<div class="g-tw"><table class="g-t"><thead><tr><th>معدل الخصم</th>'+rs.map(function(x){return '<th class="n">'+(x*100).toFixed(1)+'%</th>';}).join('')+'</tr></thead><tbody><tr><td>NPV (ريال)</td>'+rs.map(function(x){var n=npv(x,cfs);return '<td class="n"'+(n<0?' style="color:#c9482a;font-weight:700"':'')+'>'+f0(n)+'</td>';}).join('')+'</tr></tbody></table></div>';
    h+='<p class="g-cap">الحساب افتراضي ومبسّط: يفترض أن التدفقات تقع في نهاية كل سنة، وأن الاستثمار كله في السنة صفر. لا يُعدّ توصية استثمارية.</p>';
    out.innerHTML=h;
  }
  $('go1').addEventListener('click',calc1);

  // break-even
  $('ex2').addEventListener('click',function(){$('p').value='10';$('vc').value='6';$('fc').value='400,000';$('q').value='150,000';calc2();});
  function calc2(){
    var p=num($('p').value),vc=num($('vc').value),fc=num($('fc').value),q=num($('q').value),out=$('out2');
    if(!(p>0)||isNaN(vc)||isNaN(fc)||!(q>0)){out.innerHTML='<div class="verdict bad">أدخل أرقامًا صحيحة في كل الحقول.</div>';return;}
    var cm=p-vc;
    if(cm<=0){out.innerHTML='<div class="verdict bad">سعر البيع أقل من أو يساوي التكلفة المتغيرة للوحدة، فلا تتحقق نقطة تعادل مهما زادت الكمية.</div>';return;}
    var beu=fc/cm, ber=beu*p, use=beu/q*100, bep=fc/q+vc, ms=(p-bep)/p*100, profit=(p-vc)*q-fc;
    var h='<div class="res">'+
     '<div><b>'+f0(beu)+'</b><span>نقطة التعادل (وحدة سنويًا)</span></div>'+
     '<div><b>'+f0(ber)+'</b><span>الإيراد عند التعادل (ريال)</span></div>'+
     '<div><b>'+f2(bep)+'</b><span>سعر التعادل عند الكمية المخططة (ريال)</span></div>'+
     '<div><b'+(ms<0?' class="neg"':'')+'>'+ms.toFixed(1)+'%</b><span>هامش الأمان في السعر</span></div>'+
     '<div><b>'+use.toFixed(0)+'%</b><span>نسبة الكمية المخططة اللازمة للتعادل</span></div>'+
     '<div><b'+(profit<0?' class="neg"':'')+'>'+f0(profit)+'</b><span>الربح السنوي المتوقع (ريال)</span></div></div>';
    var k=ms>=20?'good':(ms<5?'bad':'');
    h+='<div class="verdict '+k+'"><b>قراءة النتيجة:</b> ينخفض سعر البيع '+(ms>0?ms.toFixed(1)+'%':'')+' قبل أن يتوقف الربح عند الكمية المخططة. '+(ms<5?'الهامش ضيق جدًا؛ أي ضغط على السعر يحوّل المشروع إلى خسارة.':(ms<20?'الهامش متوسط؛ يستحسن اختبار السيناريوهات المتحفظة.':'الهامش مريح نسبيًا.'))+'</div>';
    var ps=[-0.2,-0.1,0,0.1,0.2];
    h+='<div class="g-tw"><table class="g-t"><thead><tr><th>تغير السعر</th>'+ps.map(function(x){return '<th class="n">'+(x>0?'+':'')+(x*100)+'%</th>';}).join('')+'</tr></thead><tbody>'+
      '<tr><td>الربح السنوي (ريال)</td>'+ps.map(function(x){var pr=(p*(1+x)-vc)*q-fc;return '<td class="n"'+(pr<0?' style="color:#c9482a;font-weight:700"':'')+'>'+f0(pr)+'</td>';}).join('')+'</tr></tbody></table></div>';
    h+='<p class="g-cap">التعادل هنا محاسبي (تغطية التكاليف)، ولا يعني استرداد الاستثمار. اجمع الإهلاك ضمن التكاليف الثابتة إن أردت تقدير التعادل الكامل.</p>';
    out.innerHTML=h;
  }
  $('go2').addEventListener('click',calc2);
  calc1();
})();
</script>
'''

FAQ = [
    ("ما معدل الخصم المناسب؟", "لا يوجد معدل واحد صحيح. يعكس معدل الخصم تكلفة التمويل ومخاطر المشروع والعائد الذي تطلبه. يتفاوت المعدل بحسب القطاع والمخاطرة وتكلفة التمويل، وعلى الدراسة أن تفصح عن المعدل المعتمد، كما في دراسة التمور التي اعتمدت 10%. جرّب أكثر من معدل لترى حساسية النتيجة."),
    ("ما الفرق بين فترة الاسترداد البسيطة والمخصومة؟", "البسيطة تجمع التدفقات كما هي حتى تغطي الاستثمار. أما المخصومة فتحوّل كل تدفق إلى قيمته الحالية أولًا، ولذلك تكون أطول، وهي أدق لأنها تراعي القيمة الزمنية للمال."),
    ("ماذا يعني مؤشر الربحية؟", "هو القيمة الحالية للتدفقات المستقبلية مقسومة على الاستثمار الأولي. إن زاد عن 1 فالمشروع يحقق قيمة مضافة، وكلما ارتفع كان العائد على كل ريال مستثمر أعلى."),
    ("هل يصلح هذا الحساب بديلًا عن دراسة جدوى؟", "لا. الحاسبة تحسب المؤشرات من الأرقام التي تدخلها فقط، ولا تتحقق من صحة الافتراضات. دراسة الجدوى تبني تلك الأرقام من السوق والتكاليف والتراخيص والمنافسة. استخدم الحاسبة للفهم والمقارنة الأولية."),
    ("ما هو هامش الأمان في نقطة التعادل؟", "هو نسبة الانخفاض الممكنة في سعر البيع قبل أن تتلاشى الأرباح عند الكمية المخططة. كلما زاد كان المشروع أكثر قدرة على تحمّل ضغط الأسعار."),
]

def build():
    faq_html = "".join(f'<details class="fq"><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ)
    ld = [
        {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": "ar",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
        {"@context": "https://schema.org", "@type": "WebApplication", "name": "حاسبة جدوى المشروع من جدوتي", "inLanguage": "ar",
         "applicationCategory": "BusinessApplication", "operatingSystem": "Web", "url": DOMAIN + "/tools/feasibility-calculator/",
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "SAR"},
         "publisher": {"@type": "Organization", "name": "جدوتي (GADWATY)"}},
        breadcrumb_ld([("الرئيسية", "/"), ("الحاسبة", "/tools/feasibility-calculator/")]),
    ]
    body = (
        '<section class="hero"><div class="wn"><span class="pill">🧮 أداة مجانية</span>'
        '<h1>حاسبة جدوى المشروع: NPV وIRR وفترة الاسترداد ونقطة التعادل</h1>'
        '<p class="lead">أدخل استثمارك وتدفقاتك النقدية المتوقعة لتحصل فورًا على أهم مؤشرات دراسات الجدوى، مع رسم للتدفق التراكمي وجدول حساسية. تعمل كاملةً في متصفحك، ولا تُرسل أي أرقام إلى أي خادم.</p></div></section>'
        '<main class="wn" style="padding-bottom:10px">'
        + CALC_HTML +
        '<div class="gdw">'
        '<h2 id="how">كيف تستخدم الحاسبة؟</h2>'
        '<ol class="g-ul"><li>أدخل الاستثمار الأولي بالريال، ومعدل الخصم الذي تراه مناسبًا لمشروعك.</li>'
        '<li>حدد عدد سنوات التشغيل، ثم اكتب صافي التدفق النقدي المتوقع لكل سنة (الربح الصافي بعد الضرائب مضافًا إليه الإهلاك، أو التدفق التشغيلي الصافي).</li>'
        '<li>اضغط «احسب» لترى NPV وIRR وفترة الاسترداد، وجدول حساسية لمعدل الخصم.</li>'
        '<li>انتقل إلى تبويب «نقطة التعادل» لحساب أقل كمية وأقل سعر يغطيان تكاليفك.</li></ol>'
        '<div class="g-co g-note"><b>📌 ملاحظة</b><p>الحاسبة أداة تعليمية للفهم والمقارنة الأولية. مخرجاتها نتيجة لأرقامك أنت، ولا تقيّم واقعية افتراضاتك. للتعمق اقرأ '
        '<a href="/blog/npv-irr-explained/">شرح NPV وIRR بمثال محسوب</a>، و<a href="/blog/payback-and-break-even/">فترة الاسترداد ونقطة التعادل</a>، و<a href="/blog/sensitivity-analysis/">تحليل الحساسية</a>.</p></div>'
        '<h2 id="faq">أسئلة شائعة</h2>' + faq_html +
        '</div>'
        '<div class="cta" style="margin-top:28px"><h2>هل تحتاج دراسة جدوى كاملة لمشروعك؟</h2><p>نبني الأرقام من السوق والموردين والتراخيص، لا من الافتراضات العامة.</p>'
        '<a class="btn" href="/store">تصفّح دراسات الجدوى</a><a class="btn o" href="/contact">اطلب دراسة مخصصة</a></div>'
        '</main>')
    page("/tools/feasibility-calculator/", "حاسبة جدوى المشروع: NPV وIRR وفترة الاسترداد ونقطة التعادل | جدوتي",
         "حاسبة مجانية بالعربية لحساب صافي القيمة الحالية NPV ومعدل العائد الداخلي IRR وفترة الاسترداد ونقطة التعادل وهامش الأمان لأي مشروع، مع رسم وجدول حساسية.",
         body, active="/tools/feasibility-calculator", jsonld=ld)
