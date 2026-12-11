import sys, json, math
sys.path.insert(0,'.')
from ctx4 import *
from ctx import mapview, wf
from gen_merged import gm
OUT='/home/user/mk/merged/'
L=json.load(open('/home/user/aruodas/out/listings.json'))['rows']
M=json.load(open('/home/user/aruodas/out/model.json'))['rows']
pin=(54.6860,25.2870); kx=111.32*math.cos(54.69*math.pi/180)
fit=[]
for r in L:
    if r['area']<25 or r['room_risk'] or r['flags']: continue
    km=math.hypot((r['lat']-pin[0])*110.57,(r['lng']-pin[1])*kx)
    adj=r['expected']
    if r['era']=='1960-1992' and not r['reno']: adj*=0.85
    if r['floor']==1: adj*=0.95
    u=r['tenant_util'] or 0; dist=25*max(0,km-3)
    fit.append(dict(r,fit=(adj+u-dist)/(r['price']+u),wy=round(adj-dist),km=round(km,1),u=u))
fit.sort(key=lambda r:-r['fit']); top=fit[:10]
def median(a): a=sorted(a); n=len(a); return a[n//2] if n%2 else (a[n//2-1]+a[n//2])/2
edges=list(range(0,400,50))+list(range(400,1801,100))
bands=[]
for a,b in zip(edges,edges[1:]):
    X=[r['value'] for r in L if r.get('value') and a<=r['price']<b]
    if X: bands.append((f'{a}–{b}',len(X),median(X),sorted(X)[len(X)//4],sorted(X)[3*len(X)//4]))
typ=median([r['expected'] for r in L if r.get('expected')])
eff=sorted([m for m in M if m['feature']!='log_area'],key=lambda m:-m['effect_pct'])
def nice(f): return {'km_0_3':'per km, 0–3 km out','km_3_7':'per km, 3–7 km out','km_7plus':'per km, beyond 7 km'}.get(f,f.replace('era:','built ').replace('heat:','heating: ').replace('dist:','').replace('_',' '))
S=lambda t: f'<p style="font-size:12px;color:{MUT};margin:4px 0 8px">{t}</p>'
def card(title,body,sub=''): return f'<section class="card" style="border:0"><h2 style="font-size:17px;font-weight:500;margin:0 0 6px">{title}</h2>{S(sub) if sub else ""}{body}</section>'
def btn(t,on=False): return f'<span style="display:inline-block;padding:5px 12px;border-radius:8px;border:1px solid {LINE};font-size:12.5px;{"outline:2px solid "+GOOD+";" if on else ""}background:{PANEL}">{t}</span>'
def pill(t): return f'<span style="display:inline-flex;align-items:center;gap:6px;padding:4px 12px;border-radius:18px;border:1px solid {LINE};font-size:12.5px;color:{MUT}">{t}</span>'
def mapbox(h,over=''): return f'<div style="position:relative;height:{h}px;border-radius:8px;overflow:hidden">{mapview("A",h=h)}{over}</div>'
def pop(style,inner): return f'<div style="position:absolute;{style};background:#fff;color:#202124;border-radius:12px;box-shadow:0 2px 10px rgba(0,0,0,.25);padding:12px 14px;font-size:12.5px;z-index:6">{inner}</div>'
def slider(lbl,v=60): return f'<div style="font-size:12px">{lbl}<div style="position:relative;height:6px;border-radius:3px;background:#dadce0;margin:8px 0"><div style="width:{v}%;height:6px;border-radius:3px;background:#1a73e8"></div><div style="position:absolute;left:calc({v}% - 7px);top:-5px;width:14px;height:14px;border-radius:50%;background:#1a73e8"></div></div></div>'
VC=lambda v: '#1a9850' if v>=1.2 else '#91cf60' if v>=1.1 else '#fee08b' if v>=0.9 else '#d73027'
def legend_strip(): return f'<div style="font-size:12px;color:{MUT};margin-top:8px;display:flex;gap:10px;flex-wrap:wrap;align-items:center"><span>€9/m²</span><span style="width:160px;height:10px;border-radius:3px;background:linear-gradient(90deg,#ffffb2,#fd8d3c,#bd0026)"></span><span>€22/m²</span><span style="margin-left:12px">Dots, For you:</span>'+''.join(f'<span style="width:11px;height:11px;border-radius:50%;background:{VC(v)};border:1.5px solid #fff;box-shadow:0 0 0 1px rgba(0,0,0,.25)"></span>{t}' for v,t in [(0.8,'under 0.90 poor'),(1.0,'0.90–1.10 fair'),(1.15,'1.10–1.20 good'),(1.25,'1.20+ great')])+'</div>'
def table(cols,rows,hl_cols=()):
    h=''.join(f'<th style="text-align:{"right" if i else "left"};padding:5px 8px;color:{MUT};font-weight:500;border-bottom:1px solid {LINE};{"background:rgba(240,163,94,.12)" if c in hl_cols else ""}">{c}</th>' for i,c in enumerate(cols))
    b=''.join('<tr>'+''.join(f'<td style="text-align:{"right" if i else "left"};padding:5px 8px;border-bottom:1px solid {LINE};{"background:rgba(240,163,94,.12)" if cols[i] in hl_cols else ""}">{v}</td>' for i,v in enumerate(r))+'</tr>' for r in rows)
    return f'<table style="width:100%;border-collapse:collapse;font-size:12.5px;font-variant-numeric:tabular-nums"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'
eur=lambda v: f'€{v:,.0f}'
sg=lambda v: ('+' if v>0 else '−' if v<0 else '')+f'€{abs(v):,.0f}'
FEAT={}
# 1 opacity
FEAT['Opacity']=("Shading strength control (O1–O3): how see-through the rent shading is",[
 ("O1 · Slider inside the layers panel (built live)","Shading strength slider in the layers panel", card("Map",mapbox(520,pop("top:12px;right:66px;width:260px","<b>Background</b><div style='display:flex;gap:8px;margin:6px 0 10px'>"+''.join(f"<span style='width:62px;height:44px;border-radius:8px;border:2px solid {c};display:inline-block;background:#e8eaed'></span>" for c in ['#1a73e8','#dadce0','#dadce0'])+"</div>"+slider("Shading strength",60)+"<b>Show on map</b><div style='font-size:11px;color:#5f6368'>▦ Rent shading · ● Listings · ⬡ Outlines · Aa Names · ◎ Rings</div>")+gm("Street map")))),
 ("O2 · Floating slider on the map, bottom left","A small always-visible slider over the map", card("Map",mapbox(520,pop("left:12px;bottom:12px;width:220px",slider("Shading 60%",60))+gm("Street map")))),
 ("O3 · Three steps: Faint, Medium, Strong","Three buttons instead of a slider", card("Map",f'<div style="display:flex;gap:6px;margin-bottom:8px"><span style="font-size:12.5px;color:{MUT};margin-right:6px">Shading</span>{btn("Faint")}{btn("Medium",True)}{btn("Strong")}</div>'+mapbox(480,gm("Street map")))),
])
# 2 dot legend
FEAT['Legend']=("Legend for the dot colours (D1–D3)",[
 ("D1 · One strip under the map (built live)","Legend strip: shading ramp + dot colour classes", card("Map",mapbox(470,gm("Street map"))+legend_strip())),
 ("D2 · Floating legend card on the map","Legend sits on the map, bottom left, collapsible", card("Map",mapbox(520,pop("left:12px;bottom:12px;width:230px","<b>Dots: For you</b>"+''.join(f"<div style='display:flex;gap:8px;align-items:center;margin-top:5px'><span style='width:12px;height:12px;border-radius:50%;background:{VC(v)}'></span>{t}</div>" for v,t in [(1.25,'1.20+ great'),(1.15,'1.10–1.20 good'),(1.0,'0.90–1.10 fair'),(0.8,'under 0.90 poor')])+"<div style='margin-top:8px'><b>Shading</b> €9 → €22 per m²</div>")+gm("Street map")))),
 ("D3 · Legend with counts, click a class to show only it","Clickable classes with how many listings each", card("Map",mapbox(450,gm("Street map"))+'<div style="display:flex;gap:8px;margin-top:10px">'+''.join(f'<span style="display:inline-flex;gap:6px;align-items:center;padding:5px 10px;border-radius:16px;border:1px solid {LINE};font-size:12.5px"><span style="width:11px;height:11px;border-radius:50%;background:{VC(v)}"></span>{t} · <b>{n}</b></span>' for v,t,n in [(1.25,'great',23),(1.15,'good',61),(1.0,'fair',512),(0.8,'poor',318)])+'</div>')),
])
# 3 presets + map filters
pre=''.join(btn(t) for t in ["Best deals","Under €600","Couple: 2+ rooms, 45 m²+","Family: 3+ rooms, 60 m²+","Newer buildings","Pre-war","Clear filters"])
mf=''.join(pill(t) for t in ["Rent € <b style='color:inherit'>from 500 – to 900</b>","Rooms <b>from 2 – to any</b>","Size m² <b>from 45 – to any</b>","For you from <b>any</b>","Built <b>any year</b>"])
FEAT['Presets']=("Map filters and presets (P1–P3)",[
 ("P1 · Preset buttons + filter pills above the map (built live)","Presets row and from–to filter pills", card("Map",f'<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px">{pre}</div><div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px">{mf}<span style="margin-left:auto;font-size:12.5px;color:{MUT}">412 listings on the map</span></div>'+mapbox(440,gm("Street map")))),
 ("P2 · Filter drawer on the left of the map","Filters in a side drawer; map keeps its full height", card("Map",mapbox(560,pop("left:12px;top:12px;bottom:12px;width:250px","<b>Filters</b>"+''.join(f"<div style='margin-top:10px;color:#5f6368'>{a}<div style='border:1px solid #dadce0;border-radius:6px;padding:4px 8px;margin-top:3px;color:#202124'>{b}</div></div>" for a,b in [("Rent €","500 – 900"),("Rooms","2 – any"),("Size m²","45 – any"),("For you from","1.10"),("Built","after 1992")])+"<div style='margin-top:12px;color:#1a73e8'>Presets: Best deals · Couple · Family</div>")+gm("Street map")))),
 ("P3 · Preset cards with live counts","Each preset shows how many listings it leaves", card("Map",'<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-bottom:10px">'+''.join(f'<div style="border:1px solid {LINE};border-radius:10px;padding:10px;{"outline:2px solid "+GOOD if i==0 else ""}"><b style="font-size:13px">{t}</b><div style="font-size:12px;color:{MUT}">{s}</div><div style="font-size:20px;margin-top:4px">{n}</div></div>' for i,(t,s,n) in enumerate([("Best deals","For you 1.20+",84),("Under €600","any size",377),("Couple","2+ rooms, 45 m²+, ≤ €900",298),("Family","3+ rooms, 60 m²+",161)]))+'</div>'+mapbox(400,gm("Street map")))),
])
# 4 from-to
inp=lambda a,b: f'<label style="display:flex;flex-direction:column;font-size:12px;color:{MUT}">{a}<span style="border:1px solid {LINE};border-radius:6px;padding:4px 8px;width:80px;color:{FG}">{b}</span></label>'
def dual(lbl,lo,hi,hist):
    bars=''.join(f'<div style="flex:1;height:{h}px;background:{"#8ab4f8" if lo<=i<=hi else LINE};border-radius:2px 2px 0 0"></div>' for i,h in enumerate(hist))
    return f'<div style="flex:1;font-size:12px;color:{MUT}">{lbl}<div style="display:flex;align-items:flex-end;gap:2px;height:40px;margin-top:6px">{bars}</div><div style="position:relative;height:6px;background:{LINE};border-radius:3px"><div style="position:absolute;left:{lo/len(hist)*100}%;width:{(hi-lo+1)/len(hist)*100}%;height:6px;background:#1a73e8;border-radius:3px"></div></div></div>'
FEAT['FromTo']=("From–to filters for rent, size and rooms (R1–R3)",[
 ("R1 · Paired from / to boxes (built live)","Each limit has a from and a to box", card("Your preferences",'<div style="display:flex;gap:12px;flex-wrap:wrap">'+inp("Rent from €","500")+inp("to €","900")+inp("Size from m²","45")+inp("to m²","any")+inp("Rooms from","2")+inp("to","any")+'</div>')),
 ("R2 · Two-handle sliders over a histogram","Drag both ends; bars show how many listings sit at each value", card("Your preferences",'<div style="display:flex;gap:24px">'+dual("Rent € 500 – 900",4,8,[6,14,26,34,38,30,24,18,12,8,5,3])+dual("Size m² 45 – 80",3,6,[8,22,36,30,24,16,10,6,4,2])+dual("Rooms 2 – 3",1,2,[20,36,28,10,4])+'</div>')),
 ("R3 · Type a range in one box","One box per field: 500–900, 45+, 2–3", card("Your preferences",'<div style="display:flex;gap:12px">'+''.join(f'<label style="display:flex;flex-direction:column;font-size:12px;color:{MUT}">{a}<span style="border:1px solid {LINE};border-radius:6px;padding:4px 8px;width:120px;color:{FG}">{b}</span></label>' for a,b in [("Rent €","500–900"),("Size m²","45+"),("Rooms","2–3")])+'</div>'+S("Understands 500–900, 45+, up to 900, 2-3."))),
])
# 5 pickers
sel=lambda a,b: f'<label style="display:flex;flex-direction:column;font-size:12px;color:{MUT}">{a}<span style="border:1px solid {LINE};border-radius:6px;padding:4px 8px;color:{FG}">{b} ▾</span></label>'
FEAT['Pickers']=("Choose what dot colour, dot size, labels and district shading show (K1–K3)",[
 ("K1 · Four pickers above the map (built live)","Shade by, Dot colour, Dot size, Dot label", card("Map",'<div style="display:flex;gap:10px;margin-bottom:8px">'+sel("Shade by","District median rent €")+sel("Dot colour","Rent per m²")+sel("Dot size","Size m²")+sel("Dot label","Rent €")+'</div>'+mapbox(460,gm("Street map")))),
 ("K2 · Pickers in the layers panel","Same choices, inside the map's layers button", card("Map",mapbox(540,pop("top:12px;right:66px;width:270px","<b>Shade districts by</b><div style='color:#5f6368;margin:4px 0 8px'>◉ Local €/m² ○ Median rent ○ Premium % ○ Listings</div><b>Dot colour</b><div style='color:#5f6368;margin:4px 0 8px'>◉ For you ○ Value ○ Rent ○ €/m² ○ Year</div><b>Dot size</b><div style='color:#5f6368;margin:4px 0 8px'>○ Fixed ◉ m² ○ Rent ○ Rooms</div><b>Label</b><div style='color:#5f6368;margin-top:4px'>◉ Rent ○ €/m² ○ Score ○ None</div>")+gm("Street map")))),
 ("K3 · Ready-made views","One click sets colour, size and label together", card("Map",'<div style="display:flex;gap:6px;margin-bottom:8px">'+btn("Deals: colour = For you, label = score",True)+btn("Cost: colour = €/m², label = rent")+btn("Space: size = m², label = rooms")+btn("Age: colour = year built")+'</div>'+mapbox(460,gm("Street map")))),
])
# 6 rent bands
def hb(rows):
    s='';mx=1.3;W=520
    for b,n,v,lo,hi in rows:
        w=abs(v-1)/0.35*W/2; x=W/2 if v>=1 else W/2-w
        s+=f'<div style="display:flex;align-items:center;gap:6px;font-size:11.5px;height:18px"><span style="width:120px;text-align:right;color:{MUT}">€{b} ({n})</span><div style="position:relative;width:{W}px;height:14px"><div style="position:absolute;left:{x:.0f}px;width:{max(1,w):.0f}px;height:14px;background:{GOOD if v>=1 else BAD};opacity:.75"></div><div style="position:absolute;left:{W/2}px;width:1px;height:14px;background:{MUT}"></div></div><span>{v:.2f}</span></div>'
    return s
def cols(rows):
    W=1180;bw=W/len(rows);H=260
    s=f'<svg viewBox="0 0 {W} {H+70}" width="100%">'
    for i,(b,n,v,lo,hi) in enumerate(rows):
        y=lambda t: H-(t-0.6)/0.8*H
        s+=f'<rect x="{i*bw+4:.0f}" width="{bw-8:.0f}" y="{min(y(v),y(1)):.0f}" height="{abs(y(v)-y(1)):.0f}" fill="{"#7cc79a" if v>=1 else "#e8837c"}"/><text x="{i*bw+bw/2:.0f}" y="{H+14}" font-size="10" text-anchor="middle" fill="{MUT}">{b.split("–")[0]}</text><rect x="{i*bw+8:.0f}" width="{bw-16:.0f}" y="{H+22+40-n/6:.0f}" height="{n/6:.0f}" fill="{LINE}"/>'
    s+=f'<line x1="0" x2="{W}" y1="{H-(0.4)/0.8*H:.0f}" y2="{H-(0.4)/0.8*H:.0f}" stroke="{MUT}" stroke-dasharray="4 3"/></svg>'
    return s
def dots(rows):
    s='';W=520
    X=lambda t: (t-0.6)/0.9*W
    for b,n,v,lo,hi in rows:
        s+=f'<div style="display:flex;align-items:center;gap:6px;font-size:11.5px;height:18px"><span style="width:120px;text-align:right;color:{MUT}">€{b}</span><div style="position:relative;width:{W}px;height:14px"><div style="position:absolute;left:{X(lo):.0f}px;width:{X(hi)-X(lo):.0f}px;top:6px;height:3px;background:#8ab4f8"></div><div style="position:absolute;left:{X(v)-5:.0f}px;top:2px;width:10px;height:10px;border-radius:50%;background:#1a73e8"></div><div style="position:absolute;left:{X(1):.0f}px;width:1px;height:14px;background:{MUT}"></div></div><span>{v:.2f}</span></div>'
    return s
FEAT['Bands']=("Rent bands: €50 steps to €400, €100 steps to €1,800, nothing above (B1–B3)",[
 ("B1 · Horizontal bars around 1.00 (built live)","€50/€100 bands, capped at €1,800", card("Does value rise with price?",hb(bands),"Median market value score per asking-rent band, (listings) in brackets.")),
 ("B2 · Columns, with the number of listings underneath","Value columns over a listing-count strip", card("Does value rise with price?",cols(bands),"Top: median value per band, dashed line at 1.00. Bottom grey bars: how many listings in each band.")),
 ("B3 · Middle value plus the middle half range","Dot = median, line = middle 50% of listings", card("Does value rise with price?",dots(bands),"Wide lines mean the band holds both bargains and overpriced flats.")),
])
# 7 per-bar formulas
ef=eff[:8]
def ebars(extra=None,inline=None):
    s='';W=420
    for i,m in enumerate(ef):
        v=m['effect_pct'];w=abs(v)/40*W/2;x=W/2 if v>=0 else W/2-w
        s+=f'<div style="display:flex;align-items:center;gap:6px;font-size:11.5px;min-height:18px"><span style="width:150px;text-align:right;color:{MUT}">{nice(m["feature"])}</span><div style="position:relative;width:{W}px;height:14px"><div style="position:absolute;left:{x:.0f}px;width:{w:.0f}px;height:14px;background:{GOOD if v>=0 else BAD};opacity:.75;{"outline:2px solid #1a73e8" if i==0 and (extra or inline) else ""}"></div></div><span>{v:+.1f}%</span>{f"<span style=\"color:{MUT};font-family:{MONO};font-size:11px\">= (e^{m[chr(99)+chr(111)+chr(101)+chr(102)]:.3f} − 1) × 100 · {m[chr(108)+chr(105)+chr(115)+chr(116)+chr(105)+chr(110)+chr(103)+chr(115)+chr(95)+chr(119)+chr(105)+chr(116)+chr(104)]} listings</span>" if extra=="all" else ""}</div>'
        if inline and i==0: s+=f'<div style="margin:4px 0 6px 156px;padding:8px 10px;border:1px solid {LINE};border-radius:8px;font-family:{MONO};font-size:11.5px">effect % = (e<sup>coef</sup> − 1) × 100 = (e<sup>{m["coef"]:.3f}</sup> − 1) × 100 = {v:+.1f}%<br>{m["compared_with"]} · {m["listings_with"]} listings have it · source: model.json row "{m["feature"]}"</div>'
    return s
side=f'<div style="width:300px;border-left:1px solid {LINE};padding:12px;font-size:12px"><b>Sources</b><div style="margin-top:8px;color:{MUT}">What each feature is worth · effect_pct</div><div style="font-family:{MONO};font-size:11.5px;margin-top:6px;padding:8px;border:1px solid {LINE};border-radius:8px">effect % = (e^coefficient − 1) × 100<br>feature = era:2020+<br>coef = 0.290 → +33.6%</div><div style="margin-top:8px;color:{MUT}">From: Price model effects (model.json), 1 row</div></div>'
FEAT['PerBar']=("Every bar opens its own formula and source (F1–F3)",[
 ("F1 · Hover for a tooltip, click for the Sources panel (built live)","Each bar is tagged with its dataset, field and row", card("What each feature is worth",f'<div style="display:flex;gap:10px"><div style="flex:1">{ebars(extra="tip")}</div>{side}</div>')),
 ("F2 · Click a bar to open its formula right under it","The working shows inline, with this bar's numbers", card("What each feature is worth",ebars(inline=True))),
 ("F3 · The formula printed beside every bar","No clicking: each row carries its own working", card("What each feature is worth",ebars(extra="all"))),
])
# 8 tour + narration
tcard=lambda: f'<div style="width:440px;border:2px solid {GOOD};border-radius:12px;padding:12px;background:{PANEL};font-size:13px"><div style="color:{MUT};font-size:12px">4 / 8 · Top 10 for you</div><div style="font-family:{MONO};font-size:12px;margin:6px 0;padding:6px 8px;border:1px solid {LINE};border-radius:8px">For you = (your expected rent + bills − distance cost) ÷ (asking rent + bills)</div><div style="color:{MUT};font-size:12px">Tauro g.: (1,136 + 112) ÷ (799 + 112) = 1.37</div><div style="display:flex;gap:6px;margin-top:8px">{btn("🔊 Narrate",True)}{btn("Back")}{btn("Next")}{btn("Close")}</div></div>'
FEAT['Tour']=("Tour beside each section, with a recorded voice (T1–T3)",[
 ("T1 · Card beside the section + 🔊 Narrate, auto-advances (built live)","Tour card pinned to the section it explains", card("Top 10 for you",tcard()+'<div style="height:14px"></div>'+wf(200,"Top 10 table"))),
 ("T2 · Player bar at the bottom of the screen","Play/pause, step dots and captions; the page scrolls itself", card("Top 10 for you",wf(260,"Top 10 table (outlined while its step plays)")+f'<div style="margin-top:14px;display:flex;align-items:center;gap:12px;padding:10px 14px;border-radius:12px;background:{PANEL};border:1px solid {LINE}"><span style="font-size:20px">⏸</span><span style="display:flex;gap:6px">'+''.join(f'<span style="width:10px;height:10px;border-radius:50%;background:{"#1a73e8" if i<4 else LINE}"></span>' for i in range(8))+f'</span><span style="font-size:13px;flex:1">“For you takes the rent the model expects, adds bills, subtracts your distance cost…”</span><span style="font-size:12px;color:{MUT}">0:21 / 0:48</span>{btn("Close")}</div>')),
 ("T3 · Spotlight: the rest of the page dims","Only the explained part stays bright, with a caption", card("Top 10 for you",f'<div style="position:relative;height:420px;border-radius:10px;background:rgba(0,0,0,.45)"><div style="position:absolute;left:40px;top:40px;right:40px;height:200px;background:{BG};border-radius:10px;box-shadow:0 0 0 4px {GOOD}">{wf(200,"Top 10 table")}</div><div style="position:absolute;left:40px;top:270px;width:520px;padding:12px;border-radius:10px;background:#fff;color:#202124;font-size:13px">4 / 8 · <b>Top 10 for you</b>: the best listings after your own settings. 🔊 playing… <span style="color:#1a73e8">Next ›</span></div></div>')),
])
# 9 top10 + pagination
rows=[[i+1,f'{r["fit"]:.2f}',r['street'],r['district'],eur(r['price']),eur(r['expected'])] for i,r in enumerate(top)]
FEAT['Lists']=("Short lists: top 10 on the main page, the rest on demand (L1–L3)",[
 ("L1 · Top 10 + “See all listings” tab, 25 a page (built live)","Main page keeps 10 rows; the tab has a pager", card("Top 10 for you",table(["#","For you","Street","District","Rent","Market worth"],rows)+f'<div style="margin-top:8px;display:flex;gap:10px;align-items:center;font-size:12px;color:{MUT}">Top 10 of 914 listings {btn("See all listings")}</div>')),
 ("L2 · “Show 10 more” under the table","Grows in steps of 10, no second page", card("Top 10 for you",table(["#","For you","Street","District","Rent","Market worth"],rows[:7])+f'<div style="margin-top:8px;text-align:center">{btn("Show 10 more (11–20)")}</div>')),
 ("L3 · Cards, 6 at a time, numbered pages","Bigger cards with the key numbers, paged", card("Top 10 for you",'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px">'+''.join(f'<div style="border:1px solid {LINE};border-radius:10px;padding:10px"><div style="font-size:22px;color:{GOOD}">{r["fit"]:.2f}</div><b style="font-size:13px">{r["street"]}</b><div style="font-size:12px;color:{MUT}">{r["district"]} · {r["area"]:.0f} m² · built {r["year"] or "?"}</div><div style="font-size:12px">{eur(r["price"])} asks · worth {eur(r["expected"])}</div></div>' for r in top[:6])+f'</div><div style="margin-top:10px;display:flex;gap:6px;justify-content:center">{btn("‹")}{btn("1",True)}{btn("2")}{btn("3")}<span style="color:{MUT}">…</span>{btn("153")}{btn("›")}</div>')),
])
# 10 feature worth editor
we=eff[:7]
W1=table(["Feature","Market worth","Your worth, %","On a typical flat"],[[nice(m['feature']),f'{m["effect_pct"]:+.1f}%',f'<span style="border:1px solid {LINE};border-radius:6px;padding:2px 8px;display:inline-block;width:60px;text-align:right">{"15" if i==0 else ""}</span>',(f'€{typ*0.15:,.0f} (market €{typ*m["effect_pct"]/100:,.0f})' if i==0 else f'€{typ*m["effect_pct"]/100:,.0f}')] for i,m in enumerate(we)])
def wsl(m,yours=None):
    v=m['effect_pct'];X=lambda t:(t+20)/60*100
    return f'<div style="display:flex;align-items:center;gap:10px;font-size:12px;height:30px"><span style="width:170px;text-align:right;color:{MUT}">{nice(m["feature"])}</span><div style="position:relative;width:420px;height:6px;background:{LINE};border-radius:3px"><div style="position:absolute;left:{X(v):.0f}%;top:-6px;width:2px;height:18px;background:{MUT}"></div><div style="position:absolute;left:calc({X(yours if yours is not None else v):.0f}% - 7px);top:-4px;width:14px;height:14px;border-radius:50%;background:#1a73e8"></div></div><span>{(yours if yours is not None else v):+.1f}%{" ✎" if yours is not None else ""}</span></div>'
def drag(m,yours=None):
    v=m['effect_pct'];W=420;w=abs(v)/40*W/2;x=W/2 if v>=0 else W/2-w
    yw=abs(yours)/40*W/2 if yours is not None else 0
    return f'<div style="display:flex;align-items:center;gap:6px;font-size:11.5px;height:22px"><span style="width:150px;text-align:right;color:{MUT}">{nice(m["feature"])}</span><div style="position:relative;width:{W}px;height:16px"><div style="position:absolute;left:{x:.0f}px;width:{w:.0f}px;height:16px;background:{GOOD if v>=0 else BAD};opacity:.35"></div>{f"<div style=\"position:absolute;left:{W/2:.0f}px;width:{yw:.0f}px;height:16px;background:#1a73e8;opacity:.8\"></div><div style=\"position:absolute;left:{W/2+yw-3:.0f}px;top:-3px;width:6px;height:22px;border-radius:3px;background:#1a73e8\"></div>" if yours is not None else ""}</div><span>{v:+.1f}%{f" → yours {yours:+.0f}%" if yours is not None else ""}</span></div>'
FEAT['Worth']=("Set what each feature is worth to you (W1–W3)",[
 ("W1 · A box per feature under the chart (built live)","Type your own %; empty = the market's", card("What each feature is worth",f'<div style="display:flex;gap:6px;margin-bottom:8px">{btn("% of rent",True)}{btn("€ a month, typical flat")}</div>'+ebars()+f'<div style="margin-top:10px;font-weight:600;font-size:13px">▾ Set what each feature is worth to you</div>'+W1+f'<div style="margin-top:8px">{btn("Use the market’s worth for every feature")}</div>')),
 ("W2 · A slider per feature, market value marked","Drag; the grey tick is the market's worth", card("What each feature is worth to you",''.join(wsl(m,15 if i==0 else None) for i,m in enumerate(we))+S("Built 2020+ moved from +33.6% to +15%: Tauro g. worth to you drops from €1,136 to €978 and it falls from #10 to #31."))),
 ("W3 · Drag the bar itself on the chart","Grab a bar's end to set your own worth", card("What each feature is worth",''.join(drag(m,15 if i==0 else None) for i,m in enumerate(we))+S("Pale bar = market. Blue bar = yours. Double-click a bar to go back to the market's."))),
])
# 11 worth price
def dumb(rs):
    W=900;lo=200;hi=1300;X=lambda v:(v-lo)/(hi-lo)*W
    s=''
    for r in rs:
        a,b=sorted([r['price'],r['wy']])
        s+=f'<div style="display:flex;align-items:center;gap:8px;font-size:12px;height:26px"><span style="width:190px;text-align:right">#{rs.index(r)+1} {r["street"][:22]}</span><div style="position:relative;width:{W}px;height:14px"><div style="position:absolute;left:{X(a):.0f}px;width:{X(b)-X(a):.0f}px;top:4px;height:6px;background:{GOOD};opacity:.4"></div><div style="position:absolute;left:{X(r["expected"])-5:.0f}px;top:2px;width:10px;height:10px;background:#9aa0a6;transform:rotate(45deg)"></div><div style="position:absolute;left:{X(r["wy"])-5:.0f}px;top:2px;width:10px;height:10px;background:#1a73e8"></div><div style="position:absolute;left:{X(r["price"])-6:.0f}px;top:1px;width:12px;height:12px;border-radius:50%;background:{FG}"></div></div><b style="color:{GOOD}">{sg(r["wy"]-r["price"])}</b></div>'
    return s
def grouped(rs):
    W=1180;H=260;bw=W/len(rs);mx=1300
    s=f'<svg viewBox="0 0 {W} {H+40}" width="100%">'
    for i,r in enumerate(rs):
        for j,(v,c) in enumerate([(r['price'],FG),(r['wy'],'#1a73e8')]):
            h=v/mx*H; s+=f'<rect x="{i*bw+10+j*(bw-20)/2:.0f}" y="{H-h:.0f}" width="{(bw-24)/2:.0f}" height="{h:.0f}" fill="{c}" opacity=".8"/>'
        s+=f'<text x="{i*bw+bw/2:.0f}" y="{H+14}" font-size="10" text-anchor="middle" fill="{MUT}">{r["street"][:12]}</text><text x="{i*bw+bw/2:.0f}" y="{H+28}" font-size="11" text-anchor="middle" fill="{GOOD}">{sg(r["wy"]-r["price"])}</text>'
    return s+'</svg>'+S("Dark = asking rent, blue = worth to you. The green figure is how far under its worth it asks.")
def inbar(rs):
    out=[]
    for i,r in enumerate(rs):
        g=r['wy']-r['price']
        out.append([i+1,r['street'],eur(r['price']),eur(r['expected']),eur(r['wy']),f'<span style="display:inline-flex;align-items:center;gap:6px"><span style="display:inline-block;width:{g/3:.0f}px;height:10px;background:{GOOD};opacity:.7"></span>{sg(g)}</span>'])
    return table(["#","Street","Asks","Market worth","Worth to you","Under worth by"],out,("Market worth","Worth to you","Under worth by"))
FEAT['WorthPrice']=("Real price next to what it should be worth, in € (V1–V3)",[
 ("V1 · Dumbbell: ● asks, ◆ market worth, ■ worth to you (built live)","Top 10 in euros, gap on the right", card("Asking rent vs what it's worth",dumb(top),"● what they ask · ◆ market worth · ■ worth to you after your settings")),
 ("V2 · Paired columns","Asking rent and worth to you side by side", card("Asking rent vs what it's worth",grouped(top))),
 ("V3 · In the table: three € columns + a gap bar (columns built live)","Market worth €, Worth to you €, Under worth by €", card("Top 10 for you",inbar(top))),
])
# 12 saved view
FEAT['Saved']=("Your view is remembered after a refresh or a new version (S1–S3)",[
 ("S1 · Silent: everything comes back as you left it (built live)","Tab, zoom, background, layers, pickers, filters, tour step", card("Map",f'<div style="font-size:12px;color:{MUT};margin-bottom:6px">Nothing to press. Saved in this browser after every change; a broken or old saved field falls back to its default, the rest is kept.</div>'+mapbox(470,gm("Satellite")))),
 ("S2 · A small note with “Reset view”","Says the view was restored, one click to start fresh", card("Map",f'<div style="display:flex;gap:10px;align-items:center;padding:8px 12px;border-radius:8px;border:1px solid {LINE};margin-bottom:8px;font-size:12.5px">↺ Restored your last view: Satellite, zoomed on Senamiestis, dots by €/m². <span style="flex:1"></span>{btn("Reset view")}</div>'+mapbox(440,gm("Satellite")))),
 ("S3 · Named views you can switch between","Save several views and pick one", card("Map",f'<div style="display:flex;gap:8px;align-items:center;margin-bottom:8px">{sel("View","Old Town, by €/m²")}{btn("Save as new view")}{btn("Rename")}</div>'+mapbox(450,gm("Satellite")))),
])
order=['Worth','WorthPrice','Saved','Opacity','Legend','Presets','FromTo','Pickers','Bands','PerBar','Tour','Lists']
made=[]
for k in order:
    note,vs=FEAT[k]
    for i,(title,tagt,c) in enumerate(vs):
        fn=f'BF-{k}-{i+1}.dc.html'
        kind="NEW" if i else "CHANGED"
        h=frame(title,WF_HEAD+WF_PREFS+hl(kind,tagt,c)+WF_BEST,H=1300)
        open(OUT+fn,'w').write(h); made.append((k,note,fn,title))
json.dump(made,open('/tmp/bf_made.json','w'),ensure_ascii=False)
print(len(made))
