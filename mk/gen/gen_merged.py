import re, json, sys, os, html as H_
sys.path.insert(0,'.')
from ctx4 import *
OUT='/home/user/mk/merged/'; os.makedirs(OUT,exist_ok=True)
RAW='/home/user/mk/raw/'; OLD='/home/user/mk/old/'
def framew(title,inner,W,Hh,side=True,active=None):
    body=header(True)+f'<div style="display:flex;flex:1;min-height:0"><div style="flex:1;min-width:0;padding:28px 32px;display:flex;flex-direction:column;gap:22px">{inner}</div>{files_side(active) if side else ""}</div>'
    return doc(title,W,Hh,body)
MONO_FONT='<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400&amp;display=swap" rel="stylesheet">'
def body_of(path):
    s=open(path).read(); m=re.search(r'<div style="position: relative; width: (\d+)px; height: (\d+)px;[^"]*">',s)
    return int(m.group(1)),int(m.group(2)),s[m.end():s.rindex('</div>\n</x-dc>')]
F={}
# ================= Google-Maps-style controls
ICON_LAY='<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#3c4043" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><path d="M12 3 2 8l10 5 10-5-10-5z"/><path d="M2 13l10 5 10-5"/><path d="M2 17.5l10 5 10-5" opacity=".5"/></svg>'
def ic(svg,label,on):
    return f'<div style="display:flex;flex-direction:column;align-items:center;gap:4px;width:64px"><span style="width:44px;height:44px;border-radius:10px;display:flex;align-items:center;justify-content:center;border:2px solid {"#1a73e8" if on else "#dadce0"};background:{"#e8f0fe" if on else "#fff"}">{svg}</span><span style="font-size:11px;line-height:13px;text-align:center;color:{"#1a73e8" if on else "#3c4043"}">{label}</span></div>'
SV=lambda p: f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#3c4043" stroke-width="1.8" aria-hidden="true">{p}</svg>'
I_SHADE=SV('<rect x="3" y="3" width="8" height="8" fill="#fdae61" stroke="none"/><rect x="13" y="3" width="8" height="8" fill="#d7301f" stroke="none"/><rect x="3" y="13" width="8" height="8" fill="#fee8c8" stroke="none"/><rect x="13" y="13" width="8" height="8" fill="#fc8d59" stroke="none"/>')
I_DOTS=SV('<circle cx="7" cy="8" r="2.5" fill="#2f855a" stroke="none"/><circle cx="16" cy="7" r="2.5" fill="#c0392b" stroke="none"/><circle cx="12" cy="16" r="2.5" fill="#f1c40f" stroke="none"/>')
I_OUT=SV('<path d="M4 6l7-2 8 4-2 9-9 3-4-6z" stroke-dasharray="3 2"/>')
I_NAME=SV('<path d="M5 18 9 6l4 12M6.5 14h5M15 10h5M15 14h4"/>')
I_RING=SV('<circle cx="12" cy="12" r="3"/><circle cx="12" cy="12" r="8" stroke-dasharray="3 2"/>')
I_MY=SV('<path d="M12 3l2.6 5.6 6 .7-4.5 4 1.3 6-5.4-3.1-5.4 3.1 1.3-6-4.5-4 6-.7z" fill="#1d4ed8" stroke="none"/>')
def thumb(img,label,on):
    bg=f'background:url({img}) center/cover' if img else 'background:repeating-linear-gradient(45deg,#f1f3f4 0 6px,#e8eaed 6px 12px)'
    return f'<div style="display:flex;flex-direction:column;align-items:center;gap:4px;width:76px"><span style="width:72px;height:52px;border-radius:8px;{bg};border:2px solid {"#1a73e8" if on else "#dadce0"}"></span><span style="font-size:11px;color:{"#1a73e8" if on else "#3c4043"}">{label}</span></div>'
def gm(base,open_=False,lay=(1,1,1,1,1,0)):
    other=IMGS['B'] if base!="Satellite" else IMGS['A']
    btn=f'<div style="position:absolute;top:12px;right:12px;display:flex;flex-direction:column;gap:8px;z-index:5">'
    btn+=f'<button type="button" aria-label="Map layers" style="width:44px;height:44px;border-radius:10px;border:0;background:#fff;box-shadow:0 1px 4px rgba(0,0,0,.3);display:flex;align-items:center;justify-content:center;{"outline:2px solid #1a73e8" if open_ else ""}">{ICON_LAY}</button>'
    btn+=f'<button type="button" aria-label="Switch background" style="width:44px;height:44px;border-radius:10px;border:2px solid #fff;background:url({other}) center/cover;box-shadow:0 1px 4px rgba(0,0,0,.3)"></button></div>'
    pop=""
    if open_:
        L=[("Rent shading",I_SHADE),("Listings",I_DOTS),("District outlines",I_OUT),("District names",I_NAME),("Rings from centre",I_RING),("Rings round ★",I_MY)]
        pop=f'''<div style="position:absolute;top:12px;right:66px;width:300px;padding:14px;border-radius:12px;background:#fff;box-shadow:0 2px 10px rgba(0,0,0,.25);display:flex;flex-direction:column;gap:12px;z-index:6;color:#202124">
<b style="font-size:13px">Background</b><div style="display:flex;gap:10px">{thumb(IMGS["A"],"Street map",base=="Street map")}{thumb(IMGS["B"],"Satellite",base=="Satellite")}{thumb(None,"None",base=="None")}</div>
<div style="height:1px;background:#e8eaed"></div><b style="font-size:13px">Show on map</b><div style="display:grid;grid-template-columns:repeat(4,64px);gap:10px 8px">{"".join(ic(s,l,lay[i]) for i,(l,s) in enumerate(L))}</div></div>'''
    hint='<span style="position:absolute;left:12px;bottom:10px;padding:3px 8px;border-radius:4px;background:rgba(255,255,255,.85);font-size:11px;color:#3c4043">Scroll or pinch to zoom · drag to move</span>'
    return btn+pop+hint
def gmapcard(key,base,kind,text,open_=False,popup="",**kw):
    ctl=f'<div style="display:flex;gap:12px;align-items:flex-end;margin-bottom:10px"><label class="lbl">Shade by<select class="in" style="width:250px"><option>Local rent per m² (standard flat)</option></select></label></div>'
    return hl(kind,text,f'<section class="card" style="border:0">{H2("Map",3)}{ctl}{mapview(key,popup=popup+gm(base,open_),**kw)}</section>')
pop=B[1][2][B[1][2].index('<div style="position:absolute;left:52%'):]
pop=pop[:pop.index('Open on Aruodas ↗</a></div>')+len('Open on Aruodas ↗</a></div>')]
GMT="map controls as icons top-right, like Google Maps; zoom by scroll or pinch (no + − Reset)"
F['Map-Streets.dc.html']=("M1 · Street map, Google-style controls (layers open)",frame("M1",WF_HEAD+WF_PREFS+gmapcard('A',"Street map","CHANGED",GMT,open_=True,op=.45)+WF_BEST+WF_CHARTS,H=1600))
F['Map-Satellite.dc.html']=("M2 · Satellite + listing card",frame("M2",WF_HEAD+WF_PREFS+gmapcard('B',"Satellite","CHANGED",GMT+"; dot click opens a card",shade=False,popup=pop)+WF_BEST,H=1450))
F['Map-Street-level.dc.html']=("M3 · Zoomed in: price pills",frame("M3",WF_HEAD+WF_PREFS+gmapcard('C',"Street map","CHANGED","zoomed close, dots become price pills; same icon controls",shade=False,dots=False,pills=True)+WF_BEST,H=1450))
# ================= A–C: earlier tile-style map-first mockups, restored, in the frame
helm=open(OLD+'helm.html').read()
oldcss=re.search(r'<style>(.*?)</style>',helm,re.S).group(1).replace('.card{','.oc{').replace('.row{','.orow{')
for f,src,t,txt in [("Main.dc.html","A_body.html","A · Earlier idea: map-first, drawn street map","map-first layout from the first round: the map fills the page, panels float on it"),
                   ("Satellite.dc.html","B_body.html","B · Earlier idea: map-first, satellite, listing open","same layout on a satellite look, with a listing card open"),
                   ("Regia.dc.html","C_body.html","C · Earlier idea: map-first, topo street level","same layout on a topographic look")]:
    b=open(OLD+src).read().replace('class="card"','class="oc"').replace('class="row"','class="orow"')
    b=b.replace('href="Main.dc.html"','href="#"').replace('href="Satellite.dc.html"','href="#"').replace('href="Regia.dc.html"','href="#"')
    inner=f'<div>{title_row()}</div>'+hl("CHANGED",txt,f'<div style="position:relative;width:1280px;height:800px;border-radius:8px;overflow:hidden">{b}</div>')+wf(140,"Top 10, charts, districts (below the map)")
    h=framew(t,inner,1440,1380,side=False).replace('</style>',oldcss+'</style>',1)
    F[f]=(t+" (restored, drawn map, in the dashboard)",h)
# ================= where the data ends up
TOP_COLS=[("#","fit_rank"),("For you","fit"),("Value","value"),("Street","street"),("District","district"),("km away","km_spot"),("Rent €","price"),("+ bills €","tenant_util"),("Expected €","expected"),("m²","area"),("Rooms","rooms"),("Floor","floor / floors"),("Built","year"),("What moves its price","drivers"),("Flags","flags")]
DIST_COLS=[("District","district"),("Listings","listings"),("Median rent €","median_rent"),("Median €/m²","median_eur_m2"),("Adjusted €/m²","adj_eur_m2"),("Premium %","district_premium_pct"),("Median value","median_value")]
def headers(cols):
    return '<div style="display:flex;flex-wrap:wrap;gap:4px">'+"".join(f'<span style="display:inline-flex;flex-direction:column;padding:4px 7px;border-radius:6px;background:#f3f2ee;border:1px solid {LINE}"><b style="font-size:12px;font-weight:500">{E(a)}</b><code style="font:10.5px {MONO};color:{ACC}">{E(b)}</code></span>' for a,b in cols)+'</div>'
def dash_part(title,where,body): return f'<div style="flex:1 1 0;min-width:0;padding:12px;border-radius:10px;background:#fff;border:1.5px solid {GOOD}"><div style="display:flex;justify-content:space-between;gap:8px"><b style="font-size:14px">{title}</b><span style="font-size:11px;color:{MUT};white-space:nowrap">{where}</span></div><div style="margin-top:8px">{body}</div></div>'
def dthing(t): return f'<div style="flex:0 0 190px;padding:10px 12px;border-radius:8px;background:#fff;border:1.5px solid #2b2a27;font-size:13px;font-weight:600">{t}</div>'
def step(t): return f'<div style="flex:0 0 150px;display:flex;align-items:center;gap:6px;font-size:12px;line-height:16px;color:{MUT}"><span style="flex:1;text-align:center">{t}</span><span style="color:{GOOD};font-size:20px">→</span></div>'
ROWS=[("Scored listings","your preferences applied (Listings scored for you)",dash_part("Top 10 table and All listings table","Map page, All listings page",headers(TOP_COLS))),
("Scored listings","your preferences applied",dash_part("Map dots","Map page",headers([("dot position","lat, lng"),("dot colour","fit"),("card","street, price, area, year, fit, value, url")]))),
("Scored listings","grouped by rent band (Value score by rent band)",dash_part("Chart: Does value rise with price?","Map page",headers([("bar label","band, listings"),("bar length","median of value")]))),
("District summary","shown as is",dash_part("Districts table","Districts page",headers(DIST_COLS))),
("Local rent surface","shown as is",dash_part("Map shading and the headline sentence","Map page",headers([("square colour","eur_m2"),("square strength","support"),("hover","district, km, spot_pct")]))),
("Price model effects","shown as is",dash_part("Chart: What each feature is worth","Map page",headers([("bar label","feature"),("bar length","effect_pct")])))]
ends_inner=f'<section class="card" style="border:0;display:flex;flex-direction:column;gap:10px"><h2 style="margin:0;font-size:17px;font-weight:500">Where it ends up: the tables and charts in this dashboard</h2><span style="font-size:13px;color:{MUT}">Each row: the stored data on the left, what happens to it, and the part of the dashboard it fills. Blue under each column name is the field it comes from.</span>'+"".join(f'<div style="display:flex;align-items:center;gap:10px">{dthing(a)}{step(b)}{c}</div>' for a,b,c in ROWS)+'</section>'
ENDS=hl("NEW","where the data ends up",ends_inner)
# ================= wrapped diagrams D, F, G, I
def wrapdiag(fn,lab,extra="",extraH=0,tagtxt=None):
    W,Hh,inner=body_of(RAW+fn)
    blk=f'<div style="position:relative;width:{W}px;height:{Hh}px;background:#faf9f5;font-family:Inter,system-ui,sans-serif;color:#141413;border-radius:10px;flex:0 0 auto">{inner}</div>'
    BW=W+64+340+40
    h=framew(lab,TABS("Where the data comes from")+hl("NEW",tagtxt or f"{lab}: the diagram inside the data tab",blk)+extra,BW,Hh+330+extraH)
    return h.replace('<helmet>','<helmet>'+MONO_FONT,1)
ENDS_H=850
F['Provenance-Flow.dc.html']=("D · Technical data flow, in the data tab",wrapdiag('Provenance-Flow.dc.html',"D · technical data flow",wf(100,"Rest of the tab"),110))
F['Prov-F-Journey.dc.html']=("F · One listing's journey + where it ends up",wrapdiag('Prov-F-Journey.dc.html',"F · one listing's journey",ENDS,ENDS_H))
F['Prov-G-Where.dc.html']=("G · Where each piece of data lives (no map tiles) + where it ends up",wrapdiag('Prov-G-Where.dc.html',"G · where each piece of data lives",ENDS,ENDS_H))
# ---- I + formulas explained
FX=[("For you","Listings scored for you (in this page)",
"let adj = r.expected;\nif (r.era === '1960-1992' && !r.reno) adj *= 1 - soviet;\nif (r.floor === 1) adj *= 1 - ground;\nconst fit = (adj + util - eurKm * Math.max(0, km - freeKm))\n          / (r.price + util);",
"Start from the rent the model expects for this flat. Knock off your Soviet-block % if it's an unrenovated 1960–1992 building, and your ground-floor % if it's on floor 1. Add the monthly bills. Subtract € per km for every km beyond your free distance from ★. Divide by what you'd actually pay: asking rent plus bills.",
"Tauro g.: expected ≈ €1,136, bills €112, 1.0 km away, built 2020 → (1,136 + 112 − 0) ÷ (799 + 112) = 1.37"),
("Value","score.py",
'o["value"] = (o["expected"] + o["tenant_util"]) / (o["price"] + o["tenant_util"])',
"The plain market score, with no personal preferences. What a comparable flat in the same spot rents for, plus bills, divided by the asking rent plus bills. 1.00 is a fair price; 1.20 means you pay 20% less than the market would suggest.",
"Expected €1,000, asking €800, bills €100 → 1,100 ÷ 900 = 1.22"),
("Expected rent","score.py",
'o["expected"] = exp(Σ coef[k] · x[k] + o["local"]) × smear',
"A price model learnt from all 1,456 listings. Each feature (size, rooms, district, distance from the centre, floor, building age, renovation, heating) multiplies the rent by its own factor, then the spot effect below fine-tunes it. 'smear' corrects the small bias you get when converting back from log prices.",
"A 2-room, 50 m² flat built 2015 in Naujamiestis, 1.5 km out → about €700"),
("Spot effect","score.py",
"w = exp(−d² / (2 · 0.6²))\nlocal = Σ w · residual / (Σ w + 3)",
"Looks at listings within roughly 600 m and asks: are they dearer or cheaper than the model says? Closer neighbours count more. The '+3' pulls the effect towards zero where there are few neighbours. The listing itself is left out.",
"Neighbours 8% dearer than the model, with a weight of 9 listings → 8% × 9 ÷ 12 = +6%"),
("Adjusted €/m²","score.py",
"shr = (n · med + K · city_ppm) / (n + K)    # K = 6",
"A district's median rent per m², pulled towards the city median when it has few listings, so a district with 3 flats can't look extreme by chance.",
"6 listings at €16/m², city €13.5 → (6·16 + 6·13.5) ÷ 12 = €14.75/m²"),
("Value by rent band","Value score by rent band (in this page)",
"edges = [0, 400, 500, 600, 700, 800, 1000, 1300, 1800, …]\nmedian_value = median(listings in band → value)",
"Sorts every listing into an asking-rent band and takes the middle value score of each band. Shows whether cheap or dear flats tend to be the better deals.",
"€600–700 band: 212 listings, median value 1.02")]
fx_inner=f'<section class="card" style="border:0;display:flex;flex-direction:column;gap:12px"><h2 style="margin:0;font-size:17px;font-weight:500">The formulas, explained</h2><span style="font-size:13px;color:{MUT}">The exact formula, as the Sources panel shows it when you click a value, next to what it means in plain words, with one worked example.</span>'
for n,where,code,expl,ex1 in FX:
    fx_inner+=f'<div style="display:grid;grid-template-columns:360px minmax(0,1fr);gap:16px;padding:12px;border-radius:10px;border:1px solid {LINE}"><div><b style="font-size:15px">{n}</b><span style="display:block;font-size:11px;color:{MUT};margin:2px 0 6px">{where}</span><pre style="margin:0;padding:10px;border-radius:8px;background:#f3f2ee;font:12px/1.5 {MONO};white-space:pre-wrap">{E(code)}</pre></div><div style="display:flex;flex-direction:column;gap:8px"><span style="font-size:14px;line-height:21px">{expl}</span><span style="font-size:13px;color:{MUT}"><b style="color:{FG}">Example:</b> {ex1}</span></div></div>'
fx_inner+='</section>'
FXB=hl("NEW","each formula in plain words, with an example",fx_inner)
F['Prov-I-Datasets.dc.html']=("I · What score.py makes + formulas explained + where it ends up",wrapdiag('Prov-I-Datasets.dc.html',"I · what score.py makes",FXB+ENDS,ENDS_H+len(FX)*200+120))
# ---- J: flow in context + ends
p1=P1[P1.index('<section class="card"'):]
J_inner=TABS("Where the data comes from")+hl("NEW","titles that read on their own; details in the tables",p1[:p1.index('</section>')+10])+ENDS
F['Prov-J-Tab.dc.html']=("J · Data tab: flow + where it ends up",frame2("J",J_inner,H=1500+ENDS_H))
# ---- E: presence matrix + H lineage + stage tables
RAWMAP={'id':'id','lat':'lat','lng':'lng','d':'district','s':'street','rooms':'rooms','area':'area','fl':'floor','fls':'floors','year':'year','reno':'reno','heat':'heat','price':'price','dep':'deposit','pet':'pet','term':'min_term','bt':'build','pj':'project','age':'age_days','fb':'feature flags','uw':'bills','uc':'bills','ui':'bills','kw':'keywords','det':'det'}
LCOLS=EX['cols']; FLAGS={'furnished','dishwasher','aircon','balcony','parking','high_ceilings','lift'}
FIT=['fit_rank','fit','value','id','street','district','km_spot','price','tenant_util','expected','area','rooms','floor','floors','year','era','reno','drivers','flags','bills','value_lo','value_hi','lat','lng','url']
AR={'street':'address','district':'address','price':'price','ppm2':'price per m²','rooms':'rooms','area':'area','floor':'floor','floors':'floor','url':'link'}
concepts=[]
for c in LCOLS:
    k='feature flags' if c in FLAGS else c
    if k not in concepts: concepts.append(k)
for k in ['keywords','det','fit','fit_rank','km_spot']:
    if k not in concepts: concepts.append(k)
def name_in(stage,k):
    if stage==0: return AR.get(k)
    if stage==1:
        ns=[r for r,c in RAWMAP.items() if c==k]; return " ".join(ns) if ns else None
    if stage==2:
        if k=='feature flags': return '7 flags'
        return k if k in LCOLS else None
    if stage==3: return k if k in FIT else None
th='<th scope="col" style="width:150px"></th>'+"".join(f'<th scope="col" style="height:120px;vertical-align:bottom;padding:4px 2px"><span style="display:inline-block;writing-mode:vertical-rl;transform:rotate(180deg);font:11px {MONO};white-space:nowrap">{E(k)}</span></th>' for k in concepts)
stages=["0 · Aruodas page","1 · Scrape, as saved","2 · Scored listings","3 · Your for-you list"]
tr=""
for i,s in enumerate(stages):
    tr+=f'<tr><th scope="row" style="font-size:12px;font-weight:500;white-space:nowrap">{s}</th>'
    for k in concepts:
        n=name_in(i,k)
        cell='<span style="color:#c9c6bd">—</span>' if not n else (f'<span style="color:{GOOD};font-size:14px">✓</span>' if n==k else f'<span style="font:10px {MONO};color:{ACC}">{E(n)}</span>')
        tr+=f'<td style="text-align:center;padding:6px 2px;border-left:1px solid {LINE}">{cell}</td>'
    tr+='</tr>'
mat=f'<section class="card" style="border:0;display:flex;flex-direction:column;gap:10px"><h2 style="margin:0;font-size:17px;font-weight:500">Which table has which column</h2><span style="font-size:13px;color:{MUT}">Every column of every table. <span style="color:{GOOD}">✓</span> same name · <span style="color:{ACC}">blue</span> the name it has there · — not in that table.</span><div style="overflow:hidden;border:1px solid {LINE};border-radius:8px"><table class="t" style="font-size:12px">{"<thead><tr>"+th+"</tr></thead>"}<tbody>{tr}</tbody></table></div></section>'
_,hH,hinner=body_of(RAW+'Prov-H-Fields.dc.html')
hblk=f'<div style="position:relative;width:1760px;height:{hH}px;background:#faf9f5;border-radius:10px">{hinner}</div>'
import ctx4
p2=ctx4.p2
E_inner=TABS("Where the data comes from")+hl("NEW","which table has which column",mat)+hl("SAME","kept from H: one listing, every field at each step",hblk)+p2
WE=1760+64+40+340
F['Provenance-Page.dc.html']=("E · Stage tables + column matrix + H's field table",framew("E",E_inner,WE,hH+2950,active="Aruodas scrape, as saved").replace('<helmet>','<helmet>'+MONO_FONT,1))
# ---- unique boards from the archived board
NEWP='/home/user/dash/project/'
for f,t in [("Main.dc.html","0 · Before today's build (reference)"),("Ctx-Short-lists.dc.html","K · Short lists: top 10 + tabs (built)"),("Ctx-Listings-tab.dc.html","L · Listings tab with pagination (built)"),("Ctx-Tour.dc.html","N · Tour: welcome bar + card beside the section"),("Ctx-Sources.dc.html","O · Sources sidebar and formula (Data feature, kept)"),("Ctx-Prov-3-Links.dc.html","P · How the tables connect")]:
    F[{"Main.dc.html":"Ref-Before.dc.html"}.get(f,f)]=(t,open(NEWP+f).read())
# old-board asset ids
for k,(t,h) in F.items():
    h=h.replace('7d3e24d084ad5dab3c61473180826dc4','38f13c85600c7e1e1984b574f2bcf544').replace('e5c7828ddca0d14446eb34c1b3e7f3a1','3a7bb0935191ece1debf020eff65c926').replace('685066b4b2a28bfaa92d85dc3b54b61f','c6555d67cf4fb2b45f56a9619596b858')
    open(OUT+k,'w').write(h)
sizes={k:(int(re.search(r'"width":(\d+)',h).group(1)),int(re.search(r'"height":(\d+)',h).group(1)),t) for k,(t,h) in F.items()}
json.dump(sizes,open(OUT+'_sizes.json','w'),ensure_ascii=False)
for k,v in sizes.items(): print(k,v)
