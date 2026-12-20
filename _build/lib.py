# -*- coding: utf-8 -*-
import math
PAL = ["#1769d1","#0f9d8a","#e4572e","#7a5af8","#f59e0b","#0a2540","#14a3c7"]

def fm(n, d=0): return f"{n:,.{d}f}"
def P(t): return f"<p>{t}</p>"
import re as _re
def slug(t): return _re.sub(r"[^\w]+","-",_re.sub(r"<[^>]+>","",t)).strip("-")[:40]
def H(t): return f"<h3>{t}</h3>"
def H2(t, id=None): return f'<h2 id="{id or slug(t)}">{t}</h2>'
def UL(items): return "<ul class=\"g-ul\">" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"
def CO(kind, title, text):
    ic = {"tip":"💡","warn":"⚠️","note":"📌"}[kind]
    return f"<div class=\"g-co g-{kind}\"><b>{ic} {title}</b><p>{text}</p></div>"
def FORM(t): return f"<div class=\"g-form\" dir=\"rtl\">{t}</div>"
def STATS(items):
    return "<div class=\"g-stats\">" + "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a,b in items) + "</div>"
def FLOW(items, title=""):
    h = f"<div class=\"g-fl\"><div class=\"g-ft\">{title}</div><div class=\"g-flow\">" if title else "<div class=\"g-fl\"><div class=\"g-flow\">"
    parts=[]
    for i,t in enumerate(items):
        parts.append(f"<span class=\"g-fs\"><em>{i+1}</em>{t}</span>")
    return h + "<i>◀</i>".join(parts) + "</div></div>"
def STEPS(items):
    return "<ol class=\"g-steps\">" + "".join(f"<li><h4>{a}</h4><p>{b}</p></li>" for a,b in items) + "</ol>"
def GRID(items):
    return "<div class=\"g-grid\">" + "".join(f"<div class=\"g-c2\"><em>{e}</em><h4>{a}</h4><p>{b}</p></div>" for e,a,b in items) + "</div>"
def TABLE(head, rows):
    h = "".join(f"<th>{x}</th>" for x in head)
    r = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
    return f"<div class=\"g-tw\"><table class=\"g-t\"><thead><tr>{h}</tr></thead><tbody>{r}</tbody></table></div>"
def SUM(items):
    return "<div class=\"g-sum\"><b>الخلاصة</b>" + UL(items) + "</div>"
def NOTE(t): return f"<div class=\"g-cap\">{t}</div>"

def BARS(title, items, unit="", note=""):
    mx = max(v for _,v in items) or 1
    rows=""
    for i,(l,v) in enumerate(items):
        w = max(3, v/mx*100)
        rows += f"<div class=\"g-br\"><span class=\"g-bl\">{l}</span><div class=\"g-bt\"><div class=\"g-bf\" style=\"width:{w:.1f}%;background:{PAL[i%len(PAL)]}\"></div></div><b class=\"g-bv\">{fm(v,0) if abs(v)>=10 or v==int(v) else v}{unit}</b></div>"
    return f"<div class=\"g-ch\"><div class=\"g-ft\">{title}</div>{rows}{NOTE(note) if note else ''}</div>"

def DONUT(title, items, note=""):
    tot = sum(p for _,p in items)
    off = 0; circ=""; leg=""
    for i,(l,p) in enumerate(items):
        pc = p/tot*100; c = PAL[i%len(PAL)]
        circ += f"<circle r=\"15.9155\" cx=\"21\" cy=\"21\" fill=\"transparent\" stroke=\"{c}\" stroke-width=\"7\" stroke-dasharray=\"{pc:.2f} {100-pc:.2f}\" stroke-dashoffset=\"{-off:.2f}\"></circle>"
        off += pc
        leg += f"<li><i style=\"background:{c}\"></i>{l}<b>{p:g}%</b></li>"
    svg = f"<svg viewBox=\"0 0 42 42\" class=\"g-dn\" role=\"img\" aria-label=\"{title}\"><g transform=\"rotate(-90 21 21)\">{circ}</g></svg>"
    return f"<div class=\"g-ch\"><div class=\"g-ft\">{title}</div><div class=\"g-dw\">{svg}<ul class=\"g-lg\">{leg}</ul></div>{NOTE(note) if note else ''}</div>"

def COLS(title, values, labels, unit="", note="", scale=1.0, dec=1):
    W,Hh=600,290; ml,mr,mt,mb=12,12,34,46
    lo=min(0,min(values)); hi=max(0,max(values)); span=(hi-lo) or 1
    ph=Hh-mt-mb; y0=mt+hi/span*ph
    n=len(values); bw=(W-ml-mr)/n; s=""
    s+=f"<line x1=\"{ml}\" x2=\"{W-mr}\" y1=\"{y0:.1f}\" y2=\"{y0:.1f}\" stroke=\"#7b8794\" stroke-width=\"1.5\"/>"
    for i,v in enumerate(values):
        h=abs(v)/span*ph; x=ml+i*bw+bw*0.18; w=bw*0.64
        y= y0-h if v>=0 else y0
        c="#0f9d8a" if v>=0 else "#e4572e"
        s+=f"<rect x=\"{x:.1f}\" y=\"{y:.1f}\" width=\"{w:.1f}\" height=\"{max(h,1):.1f}\" rx=\"5\" fill=\"{c}\"/>"
        ty = y-7 if v>=0 else y+h+16
        s+=f"<text x=\"{x+w/2:.1f}\" y=\"{ty:.1f}\" text-anchor=\"middle\" font-size=\"15\" font-weight=\"700\" fill=\"#0a2540\">{v*scale:.{dec}f}{unit}</text>"
        s+=f"<text x=\"{x+w/2:.1f}\" y=\"{Hh-16}\" text-anchor=\"middle\" font-size=\"14\" fill=\"#5b6b7c\">{labels[i]}</text>"
    return f"<div class=\"g-ch\"><div class=\"g-ft\">{title}</div><svg viewBox=\"0 0 {W} {Hh}\" class=\"g-sv\" role=\"img\" aria-label=\"{title}\">{s}</svg>{NOTE(note) if note else ''}</div>"

def LINES(title, series, xl, note="", yfmt=lambda v:f"{v:,.0f}"):
    W,Hh=600,300; ml,mr,mt,mb=58,14,20,56
    allv=[v for _,_,ys in series for v in ys]; lo=min(0,min(allv)); hi=max(allv)*1.08; span=(hi-lo) or 1
    pw=W-ml-mr; ph=Hh-mt-mb; n=len(xl)
    X=lambda i: ml+(i/(n-1))*pw; Y=lambda v: mt+(hi-v)/span*ph
    s=""
    for k in range(5):
        v=lo+(hi-lo)*k/4; y=Y(v)
        s+=f"<line x1=\"{ml}\" x2=\"{W-mr}\" y1=\"{y:.1f}\" y2=\"{y:.1f}\" stroke=\"#e3ebf3\"/><text x=\"{ml-6}\" y=\"{y+4:.1f}\" text-anchor=\"end\" font-size=\"12\" fill=\"#5b6b7c\">{yfmt(v)}</text>"
    for i,l in enumerate(xl):
        s+=f"<text x=\"{X(i):.1f}\" y=\"{Hh-30}\" text-anchor=\"middle\" font-size=\"12\" fill=\"#5b6b7c\">{l}</text>"
    leg=""
    for j,(nm,c,ys) in enumerate(series):
        pts=" ".join(f"{X(i):.1f},{Y(v):.1f}" for i,v in enumerate(ys))
        s+=f"<polyline points=\"{pts}\" fill=\"none\" stroke=\"{c}\" stroke-width=\"3.2\" stroke-linejoin=\"round\" stroke-linecap=\"round\"/>"
        for i,v in enumerate(ys): s+=f"<circle cx=\"{X(i):.1f}\" cy=\"{Y(v):.1f}\" r=\"4\" fill=\"{c}\"/>"
        leg+=f"<span><i style=\"background:{c}\"></i>{nm}</span>"
    return f"<div class=\"g-ch\"><div class=\"g-ft\">{title}</div><svg viewBox=\"0 0 {W} {Hh}\" class=\"g-sv\" role=\"img\" aria-label=\"{title}\">{s}</svg><div class=\"g-lgx\">{leg}</div>{NOTE(note) if note else ''}</div>"

def npv(r, cfs): return sum(cf/((1+r)**t) for t,cf in enumerate(cfs))
def irr(cfs):
    lo,hi=-0.9,5.0
    for _ in range(200):
        m=(lo+hi)/2
        if npv(m,cfs)>0: lo=m
        else: hi=m
    return m