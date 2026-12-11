import json, html
E=lambda s: html.escape(str(s), quote=False)
TOP=json.load(open('top.json')); DIST=json.load(open('dist.json')); MOD=json.load(open('model.json')); BANDS=json.load(open('bands.json'))
OV=json.load(open('/home/user/mk/maps/overlay.json'))['A']
IMG='/_blob/7d3e24d084ad5dab3c61473180826dc4'
import os
LIGHT=os.environ.get("THEME")=="light"
if LIGHT: BG="#faf9f5";PANEL="#ffffff";LINE="#e4e2da";FG="#1f1e1d";MUT="#6b6a65";GOOD="#2f855a";BAD="#c0392b";ACC="#2563eb"
else: BG="#1a1a19";PANEL="#232322";LINE="#3a3a37";FG="#ececea";MUT="#a9a79f";GOOD="#7cc79a";BAD="#ec9a88";ACC="#8ab4f8"
NSRC=int(os.environ.get("NSRC","4"))
LMAP=[("background:#141413","background:#f3f2ee"),("background:#2c2c2a","background:#f3f2ee"),("background:#34342f","background:#e6e4dc"),
("#1f1f1e 0 10px,#222221 10px 20px","#f5f4f0 0 10px,#efeee9 10px 20px"),("#4a4a46","#cfccc2"),("color:#77756e","color:#8a887f"),("background:#2a2a28","background:#e6e4dc"),
("#202a24","#eef5f0"),("#34463a","#c9dccf"),("#9cc7aa","#2e6b45"),("#24303f","#eaf1fb"),("#3b5878","#bcd0ee"),("rgba(0,0,0,.45)","rgba(0,0,0,.12)"),("rgba(0,0,0,.4)","rgba(0,0,0,.12)"),("a:hover{color:#b3cdfb}","a:hover{color:#1d4ed8}")]
OUT='/home/user/dash/project/'
HELM=f'''<helmet>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;family=Source+Serif+4:opsz,wght@8..60,500;8..60,600&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0;background:{BG}}}
a{{color:{ACC}}}a:hover{{color:#b3cdfb}}
.t{{border-collapse:separate;border-spacing:0;overflow:clip;width:100%;font-size:13px;font-variant-numeric:tabular-nums}}
.t th,.t td{{padding:7px 10px;border-bottom:1px solid {LINE};text-align:left;white-space:nowrap;color:{FG}}}
.t thead th{{color:{MUT};font-weight:500;font-size:12px}}
.t tbody tr:last-child td,.t tbody tr:last-child th{{border-bottom:0}}
.btn{{height:32px;padding:0 12px;border-radius:8px;border:1px solid {LINE};background:#2c2c2a;color:{FG};font:500 13px Inter,sans-serif}}
.ib{{width:36px;height:36px;border:0;border-radius:8px;background:transparent;color:{FG};display:inline-flex;align-items:center;justify-content:center}}
.help{{width:22px;height:22px;border-radius:11px;border:1px solid {LINE};background:#2c2c2a;color:{MUT};font-size:12px;padding:0}}
.card{{background:{PANEL};border:1px solid {LINE};border-radius:12px;padding:18px;box-sizing:border-box;min-width:0}}
.lbl{{display:flex;flex-direction:column;gap:4px;font-size:12px;color:{MUT}}}
.in{{width:96px;height:30px;box-sizing:border-box;padding:4px 8px;border-radius:6px;border:1px solid {LINE};background:{BG};color:{FG};font:13px Inter,sans-serif}}
</style>
</helmet>'''
ICON_F='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/></svg>'
ICON_S='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v6c0 1.7 3.1 3 7 3s7-1.3 7-3V6M5 12v6c0 1.7 3.1 3 7 3"/></svg>'
ICON_C='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M20 12a8 8 0 1 1-3.5-6.6L21 4l-1 4.5A8 8 0 0 1 20 12z"/></svg>'
ICON_U='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 15V4M8 8l4-4 4 4M5 14v5h14v-5"/></svg>'
def header(src_on=False):
    s=f"background:#34342f" if src_on else ""
    return f'''<div style="height:56px;flex:0 0 56px;display:flex;align-items:center;gap:6px;padding:0 16px 0 20px;border-bottom:1px solid {LINE};background:#141413">
<span style="font-size:14px;color:{MUT}">Updated 11 hours ago</span><div style="flex:1"></div>
<button type="button" class="ib" aria-label="Filters">{ICON_F}</button>
<button type="button" class="ib" aria-label="Sources, {NSRC} files" style="position:relative;{s}">{ICON_S}<span style="position:absolute;right:5px;bottom:4px;font-size:10px">{NSRC}</span></button>
<span style="width:1px;height:22px;background:{LINE};margin:0 6px"></span>
<button type="button" class="ib" aria-label="Comments">{ICON_C}</button>
<button type="button" class="btn" style="border:0;background:transparent;display:inline-flex;align-items:center;gap:6px">{ICON_U}Share</button>
</div>'''
def sources(open_formula=False):
    rows=[("Local rent surface","11h ago"),("Vilnius rental listings, scored","11h ago"),("Vilnius districts","11h ago"),("Price model effects","11h ago")]
    f="".join(f'<div style="display:flex;justify-content:space-between;padding:9px 10px;border-radius:8px;font-size:14px;{"border:1px solid "+ACC if i==0 and not open_formula else ""}"><span>{a}</span><span style="color:{MUT}">{b}</span></div>' for i,(a,b) in enumerate(rows))
    c=f'<div style="display:flex;justify-content:space-between;padding:9px 10px;font-size:14px;{"border:1px solid "+ACC+";border-radius:8px" if open_formula else ""}"><span>Listings scored for you</span><span style="color:{MUT}">1,309 rows</span></div><div style="display:flex;justify-content:space-between;padding:9px 10px;font-size:14px"><span>Value score by rent band</span><span style="color:{MUT}">9 rows</span></div>'
    body=f'<b style="font-size:14px;padding:0 10px">Files</b>{f}<div style="height:1px;background:{LINE};margin:10px 0"></div><b style="font-size:14px;padding:0 10px">Calculations</b>{c}'
    if open_formula:
        code="(listings) =&gt; {\n  const p = dash.params() || {};\n  …\n  let adj = r.expected;\n  if (r.era === '1960-1992' &amp;&amp; !r.reno) adj *= 1 - soviet;\n  if (r.floor === 1) adj *= 1 - ground;\n  const util = r.tenant_util || 0;\n  const fit = (adj + util - eurKm * Math.max(0, km - freeKm))\n            / (r.price + util);\n  …\n}"
        body=f'''<div style="display:flex;flex-direction:column;gap:10px"><span style="font-size:13px;color:{MUT}">← Listings scored for you</span><b style="font-size:15px">For you, 1.59 · Pylimo g.</b>
<span style="font-size:13px;line-height:19px;color:{MUT}">Listings that pass your filters, with the for-you score: expected rent after your era and floor penalties, plus bills, minus a cost per km beyond your free distance, divided by asking rent plus bills.</span>
<b style="font-size:14px;margin-top:6px">Formula</b><span style="font-size:13px;color:{MUT}">Inputs: Vilnius rental listings, scored</span>
<pre style="margin:0;padding:12px;border-radius:8px;background:#141413;border:1px solid {LINE};font:12px/1.55 ui-monospace,Menlo,monospace;color:{FG};white-space:pre-wrap">{code}</pre></div>'''
    return f'''<aside aria-label="Sources" style="flex:0 0 360px;border-left:1px solid {LINE};background:#141413;padding:16px 14px;display:flex;flex-direction:column;gap:4px;box-sizing:border-box">
<div style="display:flex;justify-content:space-between;align-items:center;padding:0 10px 12px"><b style="font-size:16px">Sources</b><span style="display:flex;gap:8px"><button type="button" class="ib" aria-label="About sources" style="width:28px;height:28px">ⓘ</button><button type="button" class="ib" aria-label="Close sources" style="width:28px;height:28px">✕</button></span></div>
{body}</aside>'''
def fcol(v): return GOOD if v>=1.15 else (BAD if v<0.9 else FG)
def best_table(n, extra_cols=True):
    head=["#","For you","Value","Street","District","km away","Rent €","+ bills €"]+(["Expected €","m²","Built"] if extra_cols else [])
    w=["4%","8%","7%","18%","13%","8%","8%","8%"]+(["9%","6%","6%"] if extra_cols else [])
    th="".join(f'<th scope="col" style="width:{w[i]};{"text-align:right" if i not in (3,4) else ""}">{h}</th>' for i,h in enumerate(head))
    tr=""
    for i,r in enumerate(TOP[:n]):
        cells=[str(i+1),f'<b style="color:{fcol(r["fit"])}">{r["fit"]:.2f}</b>',f'<span style="color:{MUT}">{r["value"]:.2f}</span>',f'<a href="https://www.aruodas.lt/">{E(r["street"])} ↗</a>',E(r["district"]),f'{r["km"]:.1f}',f'{r["price"]:,}',str(r["bills"])]
        if extra_cols: cells+= [f'{r["expected"]:,}',f'{r["area"]:g}',str(r["year"])]
        tr+="<tr>"+"".join(f'<td style="{"text-align:right" if j not in (3,4) else ""}">{c}</td>' for j,c in enumerate(cells))+"</tr>"
    return f'<table class="t"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'
def dist_table(n):
    head=["District","Listings","Median rent €","Median €/m²","Adjusted €/m²","Premium %","Median value"]
    th="".join(f'<th scope="col" style="width:{"22%" if i==0 else "13%"};{"text-align:right" if i else ""}">{h}</th>' for i,h in enumerate(head))
    tr=""
    for d in DIST[:n]:
        p=d['district_premium_pct']
        cells=[E(d['district']),d['listings'],f"{d['median_rent']:,}",f"{d['median_eur_m2']:.1f}",f"{d['adj_eur_m2']:.1f}",("+" if p>0 else "")+str(p),f'<span style="color:{fcol(d["median_value"]) if d["median_value"]>=1.05 or d["median_value"]<0.95 else FG}">{d["median_value"]:.2f}</span>']
        tr+="<tr>"+"".join(f'<td style="{"text-align:right" if j else ""}">{c}</td>' for j,c in enumerate(cells))+"</tr>"
    return f'<table class="t"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'
def hbars(rows,ref,lw=150,W=560):
    vals=[v for _,v in rows]; lo=min(min(vals),ref); hi=max(max(vals),ref); sc=lambda v: lw+(v-lo)/(hi-lo)*(W-lw-60)
    out=f'<svg width="100%" viewBox="0 0 {W} {len(rows)*24+8}" role="img" aria-label="bar chart" style="display:block">'
    for i,(l,v) in enumerate(rows):
        y=i*24+4; x0=sc(ref); x1=sc(v)
        out+=f'<text x="{lw-8}" y="{y+13}" text-anchor="end" font-size="12" fill="{MUT}" font-family="Inter">{E(l)}</text><rect x="{min(x0,x1):.1f}" y="{y}" width="{max(1,abs(x1-x0)):.1f}" height="17" fill="{GOOD if v>=ref else BAD}" opacity=".8"></rect><text x="{max(x0,x1)+4:.1f}" y="{y+13}" font-size="12" fill="{FG}" font-family="Inter">{v}</text>'
    out+=f'<line x1="{sc(ref):.1f}" x2="{sc(ref):.1f}" y1="0" y2="{len(rows)*24+4}" stroke="{MUT}"></line></svg>'
    return out
def ycol(e):
    t=max(0,min(1,(e-9)/11)); A=(255,237,160);M=(253,141,60);B=(189,0,38)
    P,Q,u=(A,M,t*2) if t<.5 else (M,B,(t-.5)*2)
    return '#%02x%02x%02x'%tuple(round(P[i]+(Q[i]-P[i])*u) for i in range(3))
def vcol(v):
    t=max(0,min(1,(v-0.8)/0.4)); A=(215,48,39);M=(255,255,191);B=(26,152,80)
    P,Q,u=(A,M,t*2) if t<.5 else (M,B,(t-.5)*2)
    return '#%02x%02x%02x'%tuple(round(P[i]+(Q[i]-P[i])*u) for i in range(3))
def mapsvg(W,H,base=False,op=.85):
    sx=W/1280; sy=H/800
    s=f'<svg width="{W}" height="{H}" viewBox="0 0 1280 800" preserveAspectRatio="none" style="position:absolute;inset:0" aria-hidden="true">'
    s+=f'<g opacity="{op}"{" style=\"mix-blend-mode:multiply\"" if base else ""}>'
    for c in OV['cells']: s+=f'<rect x="{c["x"]-c["w"]/2:.0f}" y="{c["y"]-c["h"]/2:.0f}" width="{c["w"]+.6:.0f}" height="{c["h"]+.6:.0f}" fill="{ycol(c["e"])}"></rect>'
    s+='</g>'
    for d in OV['dots'][::2]: s+=f'<circle cx="{d["x"]:.0f}" cy="{d["y"]:.0f}" r="{4.5 if d["v"]>=1.25 else 2.8}" fill="{vcol(d["v"])}" stroke="#222" stroke-width=".6"></circle>'
    s+='<text x="640" y="404" text-anchor="middle" font-size="22" fill="#1d4ed8" stroke="#fff" stroke-width="1">★</text></svg>'
    return s
def doc(title,W,H,inner):
    out=doc0(title,W,H,inner)
    if LIGHT:
        for a,b in LMAP: out=out.replace(a,b)
    return out
def doc0(title,W,H,inner):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
{HELM}
<div style="width:{W}px;min-height:{H}px;background:{BG};color:{FG};font-family:Inter,system-ui,sans-serif;display:flex;flex-direction:column">
{inner}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":{H}}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
H2=lambda t,step: f'<h2 style="margin:0 0 10px;font-size:17px;font-weight:500;display:flex;align-items:center;gap:8px">{t}<button type="button" class="help" aria-label="Help">?</button></h2>'
