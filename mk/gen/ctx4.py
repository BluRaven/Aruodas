import os, json, re, pickle, sys
sys.path.insert(0,'.')
from ctx import *
import lib
B=pickle.load(open('/tmp/ctxB.pkl','rb'))
EX=json.load(open('prov_ex.json'))
MONO="ui-monospace,Menlo,monospace"
def files_side(active=None):
    rows=[("Aruodas scrape, as saved","1,456 rows"),("Vilnius rental listings, scored","1,456 rows"),("Vilnius districts","48 rows"),("Local rent surface","757 rows"),("Price model effects","25 rows"),("Vilnius base map pictures","60 rows")]
    f="".join(f'<div style="display:flex;justify-content:space-between;padding:9px 10px;border-radius:8px;font-size:14px;{"border:1px solid "+ACC if a==active else ""}"><span>{a}</span><span style="color:{MUT}">{b}</span></div>' for a,b in rows)
    c=f'<div style="display:flex;justify-content:space-between;padding:9px 10px;font-size:14px"><span>Listings scored for you</span><span style="color:{MUT}">1,309 rows</span></div><div style="display:flex;justify-content:space-between;padding:9px 10px;font-size:14px"><span>Value score by rent band</span><span style="color:{MUT}">9 rows</span></div>'
    return f'''<aside aria-label="Sources" style="flex:0 0 340px;border-left:1px solid {LINE};background:#f3f2ee;padding:16px 14px;display:flex;flex-direction:column;gap:4px;box-sizing:border-box">
<div style="display:flex;justify-content:space-between;align-items:center;padding:0 10px 12px"><b style="font-size:16px">Sources</b><span style="display:flex;gap:8px"><button type="button" class="ib" aria-label="About sources" style="width:28px;height:28px">ⓘ</button><button type="button" class="ib" aria-label="Close sources" style="width:28px;height:28px">✕</button></span></div>
<b style="font-size:14px;padding:0 10px">Files</b>{f}<div style="height:1px;background:{LINE};margin:10px 0"></div><b style="font-size:14px;padding:0 10px">Calculations</b>{c}
<div style="margin-top:14px;padding:10px;border-radius:8px;border:1px dashed {TAGC["SAME"]};font-size:12px;line-height:17px;color:{MUT}">Same files as the diagram. Clicking one shows its fields, its code (fetch.py, score.py) and when it was updated. Built into the Data artifact, kept as is.</div></aside>'''
def frame2(title,inner,H,side=True,active=None):
    body=header(True)+f'<div style="display:flex;flex:1;min-height:0"><div style="flex:1;min-width:0;padding:28px 32px;display:flex;flex-direction:column;gap:22px">{inner}</div>{files_side(active) if side else ""}</div>'
    return doc(title,1440,H,body)
TABS=lambda a: f'<div style="padding:4px 0">{title_row()}<nav style="display:flex;gap:4px;border-bottom:1px solid {LINE};margin-top:14px">'+"".join(f'<span style="padding:8px 14px;font-size:14px;{"border-bottom:2px solid "+GOOD+";font-weight:500;color:"+FG if n==a else "color:"+MUT}">{n}</span>' for n in ["Map","All listings","Districts","Where the data comes from"])+'</nav></div>'
# ---------- P1 diagram
def thingb(title,sub,w=None):
    return f'<div style="flex:{"0 0 "+str(w)+"px" if w else "1 1 0"};min-width:0;padding:12px 14px;border-radius:8px;background:#fff;border:1.5px solid #2b2a27;box-shadow:0 1px 0 rgba(0,0,0,.04)"><b style="display:block;font-size:14px;line-height:19px">{title}</b><span style="display:block;margin-top:3px;font-size:12px;line-height:16px;color:{MUT}">{sub}</span></div>'
def areab(name,inner,tint="#f4f7f5",bd="#b9cdbf"):
    return f'<div style="position:relative;padding:22px 16px 14px;border-radius:14px;background:{tint};border:1.5px dashed {bd}"><span style="position:absolute;top:-10px;left:14px;padding:0 8px;background:{PANEL};font-size:11px;font-weight:600;letter-spacing:.05em;text-transform:uppercase;color:#4c5a50">{name}</span>{inner}</div>'
def arr(text,code=None):
    c=f'<code style="font:12px {MONO};padding:1px 6px;border-radius:4px;background:#efeee9">{code}</code> ' if code else ''
    return f'<div style="display:flex;align-items:center;gap:12px;padding:6px 0 6px 40px"><svg width="14" height="34" viewBox="0 0 14 34" aria-hidden="true"><path d="M7 0 V28" stroke="{GOOD}" stroke-width="2"/><path d="M1 24 L7 33 L13 24" fill="none" stroke="{GOOD}" stroke-width="2"/></svg><span style="font-size:13px;line-height:18px">{c}{text}</span></div>'
flow=(areab("Aruodas.lt · their website",thingb("Aruodas search results: Vilnius flats for rent","59 result pages, about 25 listings each"),"#f6f5f1","#cfccc2")
 +arr("Claude reads each result page in your Chrome browser, one at a time")
 +areab("Your Chrome browser · only while scraping",thingb("Scrape in progress","kept in that browser tab until the last page is read, then deleted"),"#f6f5f1","#cfccc2")
 +arr("Copied into this artifact as one file")
 +areab("This artifact · files stored with it",
    f'<div style="display:flex">{thingb("Aruodas scrape, as saved","table 1",300)}</div>'
    +arr("cleans the fields, fits the price model, scores each listing","score.py")
    +f'<div style="display:flex;gap:10px">{thingb("Scored listings","table 2")}{thingb("District summary","Districts tab")}{thingb("Local rent surface","map shading")}{thingb("Price model effects","chart")}</div>')
 +arr("Your preferences applied: distance, era and floor penalties, filters")
 +areab("This page · in your browser, rebuilt on every change",f'<div style="display:flex;gap:10px">{thingb("Your for-you list","table 3")}{thingb("Map dots, top 10, all listings","what you see")}</div>',"#f2f6fc","#bcd0ee"))
legend=f'<div style="display:flex;gap:22px;font-size:12px;color:{MUT};align-items:center"><span style="display:flex;gap:6px;align-items:center"><span style="width:16px;height:12px;border:1.5px solid #2b2a27;border-radius:3px;background:#fff"></span>data</span><span style="display:flex;gap:6px;align-items:center"><span style="color:{GOOD};font-size:16px">↓</span>a step that turns one into the next</span><span style="display:flex;gap:6px;align-items:center"><span style="width:16px;height:12px;border:1.5px dashed #b9cdbf;border-radius:3px"></span>where it is kept</span></div>'
p1=f'<section class="card" style="border:0;display:flex;flex-direction:column;gap:14px"><h2 style="margin:0;font-size:18px;font-weight:500">Where the data comes from</h2>{legend}<div style="max-width:820px;display:flex;flex-direction:column">{flow}</div><span style="font-size:12px;color:{MUT}">Background map pictures are stored here too, but they are only a backdrop and feed no score, so they stay out of the diagram.</span></section>'
P1=frame2("Data flow tab",TABS("Where the data comes from")+hl("NEW","titles that read on their own; details live in the tables below",p1)+wf(120,"Tables 1–3 (next board)"),H=1500,active=None)
# ---------- P2 stage tables
def tbl(cols,rows,maxc=None,mono=True,note=""):
    more=""
    if maxc and len(cols)>maxc: more=f'<span style="font-size:12px;color:{ACC}">scroll → {len(cols)-maxc} more columns</span>'; cols=cols[:maxc]; rows=[r[:maxc] for r in rows]
    th="".join(f'<th scope="col" style="font-family:{MONO if mono else "Inter"};font-size:12px">{E(c)}</th>' for c in cols)
    tr="".join("<tr>"+"".join(f'<td style="font-family:{MONO if mono else "Inter"};font-size:12px">{E(v)}</td>' for v in r)+"</tr>" for r in rows)
    return f'<div style="overflow:hidden;border:1px solid {LINE};border-radius:8px"><table class="t"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div><div style="display:flex;justify-content:space-between;font-size:12px;color:{MUT}"><span>{note}</span>{more}</div>'
def sv(v): return 'null' if v is None else (json.dumps(v,ensure_ascii=False) if isinstance(v,str) else str(v))
ex=EX['ex']
t0rows=[[f"{e['row']['street']}, {e['row']['district']}", f"{int(e['row']['price']):,} €/mėn.".replace(',',' '), f"{e['row']['ppm2']} €/m²", f"{int(e['row']['rooms'] or 0)} kamb.", f"{e['row']['area']:g} m²", f"{int(e['row']['floor'] or 0)}/{int(e['row']['floors'] or 0)} a.", f"aruodas.lt/4-{e['row']['id']}/"] for e in ex]
t1cols=list(ex[0]['raw'].keys()); t1rows=[[e['raw'][c] for c in t1cols] for e in ex]
t2cols=EX['cols']; t2rows=[[sv(e['row'].get(c)) for c in t2cols] for e in ex]
fcols=["fit_rank","fit","value","id","street","district","km_spot","price","tenant_util","expected","area","rooms","floor","year","era","drivers"]
t3rows=[[str(e['rank']),str(e['fit']),str(e['row']['value']),sv(e['row']['id']),sv(e['row']['street']),sv(e['row']['district']),str(e['km']),str(e['row']['price']),str(e['row']['tenant_util']),str(e['row']['expected']),str(e['row']['area']),str(e['row']['rooms']),str(e['row']['floor']),str(e['row']['year']),sv(e['row']['era']),sv(e['row']['drivers'])] for e in ex]
sec=lambda n,t,sub,body,kind="NEW",tagtext=None: hl(kind,tagtext or f"table {n}",f'<section class="card" style="border:0;display:flex;flex-direction:column;gap:10px"><h2 style="margin:0;font-size:17px;font-weight:500">{n}. {t}</h2><span style="font-size:13px;color:{MUT}">{sub}</span>{body}</section>')
p2=(sec(0,"Aruodas search result, as the site shows it","How these five listings read on aruodas.lt.",tbl(["Address","Price","Price per m²","Rooms","Area","Floor","Link"],t0rows,mono=False,note="Reconstructed from the saved fields: the page itself wasn't kept. From the next refresh, one page is saved with the scrape."),"NEW","next refresh: saved page")
 +sec(1,"Aruodas scrape, as saved","Five listings exactly as the file holds them. Empty means the search result didn't show it. d and s point into the file's district and street lists.",tbl(t1cols,t1rows,maxc=18,note="Datasets › Aruodas scrape, as saved · 1,456 rows × 25 fields"))
 +sec(2,"Scored listings","The same five after score.py, every field as stored.",tbl(t2cols,t2rows,maxc=12,note="Datasets › Vilnius rental listings, scored · 1,456 rows × 45 fields"))
 +sec(3,"Your for-you list","The same five as this page scores them with the default preferences. Rebuilt whenever you change a setting.",tbl(fcols,t3rows,maxc=11,note=f"Calculation › Listings scored for you · {EX['nfit']:,} rows pass the default filters")))
P2=frame2("Stage tables",TABS("Where the data comes from")+wf(160,"Data flow diagram (previous board)")+p2,H=2050,active="Aruodas scrape, as saved")
# ---------- P3 how the tables connect
BX=[("Aruodas scrape, as saved",["id","lat, lng","d → district list","s → street list","rooms, area, fl, fls","year, reno, heat","price, dep","19 feature flags, 8 keywords"],20,40),
    ("Scored listings",["id","district","street","lat, lng","price, area, rooms","expected, value","drivers, flags","url"],300,40),
    ("District summary",["district","listings","median_rent, median_eur_m2","adj_eur_m2","district_premium_pct","geometry (outline)"],580,40),
    ("Local rent surface",["lat, lng","district","eur_m2","spot_pct, support","km"],580,330),
    ("Your for-you list",["id","fit, fit_rank","km_spot","+ copies of listing fields"],300,370)]
boxes=""; RH=22; TOPH=44
for t,cols,x,y in BX:
    items="".join(f'<li style="height:{RH}px;line-height:{RH}px;font-family:{MONO};font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{E(c)}</li>' for c in cols)
    boxes+=f'<div style="position:absolute;left:{x}px;top:{y}px;width:240px;border:1.5px solid #2b2a27;border-radius:8px;background:#fff;box-sizing:border-box"><div style="height:{TOPH}px;display:flex;align-items:center;padding:0 12px;border-bottom:1px solid {LINE};font-weight:600;font-size:14px">{t}</div><ul style="margin:0;padding:6px 12px 8px 26px">{items}</ul></div>'
def ry(y,i): return y+TOPH+6+i*RH+RH//2
lines=[]
def link(x1,y1,x2,y2,lab):
    mx=(x1+x2)//2
    lines.append(f'<path d="M{x1} {y1} C{mx} {y1} {mx} {y2} {x2} {y2}" fill="none" stroke="{ACC}" stroke-width="2" marker-end="url(#ah)"><title>{lab}</title></path><circle cx="{x1}" cy="{y1}" r="3.5" fill="{ACC}"/>')
link(260,ry(40,0),300,ry(40,0),"scrape id = listing id")
link(260,ry(40,2),300,ry(40,1),"d picks the district name")
link(540,ry(40,1),580,ry(40,0),"listing district = district summary row")
link(540,ry(370,0),540,ry(40,0),"")  # placeholder replaced below
lines.pop()
lines.append(f'<path d="M300 {ry(370,0)} C250 {ry(370,0)} 250 {ry(40,0)+30} 300 {ry(40,0)+8}" fill="none" stroke="{ACC}" stroke-width="2" marker-end="url(#ah)"><title>for-you id = listing id</title></path><circle cx="300" cy="{ry(370,0)}" r="3.5" fill="{ACC}"/>')
lines.append(f'<path d="M700 330 V {40+TOPH+6+6*RH+14}" fill="none" stroke="{ACC}" stroke-width="2" marker-end="url(#ah)"><title>grid district = district summary row</title></path><circle cx="700" cy="330" r="3.5" fill="{ACC}"/>')
svg=f'<svg width="840" height="560" style="position:absolute;inset:0" role="img" aria-label="Lines joining matching columns across tables"><defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="{ACC}"/></marker></defs>{"".join(lines)}</svg>'
keys=f'<div style="display:flex;flex-direction:column;gap:8px;font-size:13px;line-height:19px;max-width:260px"><b>Joined on</b><span><code>id</code>: the Aruodas listing number. Scrape, scored listings and your for-you list share it.</span><span><code>district</code>: links listings and grid squares to their district summary.</span><span><code>d</code>: in the scrape, a position in the district list at the top of the file.</span><span style="color:{MUT}">Price model effects stand alone: one row per feature, no key.</span></div>'
p3=f'<section class="card" style="border:0;display:flex;flex-direction:column;gap:12px"><h2 style="margin:0;font-size:17px;font-weight:500">How the tables connect</h2><span style="font-size:13px;color:{MUT}">Each box lists a table\'s columns. Lines join the columns that hold the same thing.</span><div style="display:flex;gap:24px"><div style="position:relative;width:840px;height:560px;flex:0 0 840px">{svg}{boxes}</div>{keys}</div></section>'
P3=frame2("How the tables connect",TABS("Where the data comes from")+wf(110,"Data flow diagram")+hl("NEW","columns as bullets, lines between matching columns",p3)+wf(110,"Tables 0–3"),H=1250)
B=[b for b in B if b[0]!="Ctx-Provenance-tab.dc.html"]
B+= [("Ctx-Prov-1-Flow.dc.html","Data flow: plain titles, places, steps",P1),("Ctx-Prov-2-Tables.dc.html","Stage tables: 5 real rows each",P2),("Ctx-Prov-3-Links.dc.html","How the tables connect",P3)]
pickle.dump(B,open('/tmp/ctxB4.pkl','wb')); print(len(B))
