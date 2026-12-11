import sys; sys.path.insert(0,'.')
exec(open('backfill.py').read().split("order=['Worth'")[0])
exec(open('split.py').read().split("made=[]")[0].split("exec(open('backfill.py')")[1].split("\n",1)[1])
Cm={str(r['id']):r for r in json.load(open('/home/user/aruodas/out/contrib.json'))['rows']}
T=0.4
for r in fit:
    w=r['price']*(r['expected']/r['price'])**T; c=Cm.get(str(r['id']),{})
    adj=r['price']*(r['expected']/r['price'])**T
    if r['era']=='1960-1992' and not r['reno']: adj*=0.85
    if r['floor']==1: adj*=0.95
    dist=r['wy0'] if False else 25*max(0,r['km']-3)
    r['w']=round(w); r['wy2']=round(adj-dist); r['fit2']=(adj+r['u']-dist)/(r['price']+r['u'])
    r['P']=[('Base rent for its size','#9aa0a6',c.get('base',0)),('Rooms','#8e7cc3',c.get('rooms',0)),('Location','#1a73e8',c.get('location',0)),('Building','#e37400',c.get('building',0)),('Extras','#12b5cb',c.get('features',0)),('Realism discount','#5f6368',w-r['expected']),('Your adjustments','#d93025',adj-w),('Distance cost','#a50e0e',-dist)]
F2=sorted(fit,key=lambda r:-r['fit2']); T10=F2[:12]
XM=max(sum(max(0,p[2]) for p in r['P']) for r in T10)
def mini(r,W=130,H=14,full=False):
    s=f'<svg width="{W}" height="{H+2}" viewBox="0 0 {W} {H+2}">';t=0;X=lambda v:v/XM*(W-2)
    for n,c,v in r['P']:
        if v>0: s+=f'<rect x="{X(t):.1f}" y="2" width="{X(v):.1f}" height="{H-2}" fill="{c}"/>'; t+=v
    for n,c,v in r['P']:
        if v<0: s+=f'<rect x="{X(t+v):.1f}" y="{H/2-1:.0f}" width="{X(-v):.1f}" height="4" fill="{c}"/>'; t+=v
    return s+f'<rect x="{X(r["price"])-1:.1f}" y="0" width="2" height="{H+2}" fill="{FG}"/></svg>'
LEG='<div style="display:flex;flex-wrap:wrap;gap:10px;font-size:11.5px;color:%s;margin-top:6px">'%MUT+''.join(f'<span style="display:inline-flex;gap:4px;align-items:center"><span style="width:10px;height:10px;background:{c}"></span>{n}</span>' for n,c,v in T10[0]['P'])+'<span>▏ asking rent</span></div>'
def row(r,cols=("fit","street","price","bar","gap"),hot=False):
    m={"fit":f'<td style="padding:5px 8px;color:{GOOD};text-align:right">{r["fit2"]:.2f}</td>',"street":f'<td style="padding:5px 8px">{r["street"]}<span style="display:block;font-size:11px;color:{MUT}">{r["area"]:.0f} m² · {r["rooms"]:.0f} rooms · built {r["year"] or "?"}</span></td>',"price":f'<td style="padding:5px 8px;text-align:right">{r["price"]:.0f}</td>',"bar":f'<td style="padding:5px 8px">{mini(r)}</td>',"gap":f'<td style="padding:5px 8px;text-align:right;color:{GOOD}">{sg(r["wy2"]-r["price"])}</td>'}
    return f'<tr style="{"background:rgba(26,115,232,.14)" if hot else ""}">'+''.join(m[c] for c in cols)+'</tr>'
TH=lambda cols: '<tr>'+''.join(f'<th style="padding:5px 8px;color:{MUT};font-weight:500;text-align:left;border-bottom:1px solid {LINE}">{c}</th>' for c in cols)+'</tr>'
def gtable(rows,group=True,hot=None):
    s=f'<table style="width:100%;border-collapse:collapse;font-size:12.5px">{TH(["For you","Street","Rent €","What its worth is made of","Under worth €"])}'
    if group:
        from itertools import groupby
        ds={}
        for r in rows: ds.setdefault(r['district'],[]).append(r)
        for d,L in sorted(ds.items(),key=lambda kv:-kv[1][0]['fit2']):
            s+=f'<tr><td colspan="5" style="padding:5px 8px;background:{BG};font-weight:600;font-size:12px">{d} · {len(L)} listings · best {L[0]["fit2"]:.2f}</td></tr>'+''.join(row(r,hot=(r is hot)) for r in L)
    else: s+=''.join(row(r,hot=(r is hot)) for r in rows)
    return s+'</table>'
filt2=filt
def split_card(listhtml,w=470,extra=''): return card("Map",filt2+f'<div style="display:grid;grid-template-columns:1fr {w}px;gap:12px"><div>{mapbox(600,hotdot+gm("Street map"))}</div><div><div style="display:flex;gap:10px;font-size:12.5px;color:{MUT};margin-bottom:6px"><b style="color:{FG}">Listings</b> best 60 of 214<span style="flex:1"></span>☑ Only what the map shows ☑ Group by district</div><div style="border:1px solid {LINE};border-radius:8px;height:560px;overflow:hidden">{listhtml}</div>{extra}</div></div>')
V={}
# split extra 2
V['Split']=[("SL4 · Full-width list under the map, map stays sticky","List below; the map pins to the top while you scroll", card("Map",filt2+mapbox(380,hotdot+gm("Street map"))+'<div style="height:10px"></div>'+gtable(T10[:8],False))),
 ("SL5 · Map with a narrow list of price tags on the right","Minimal list: score + price + street, more on hover", card("Map",filt2+f'<div style="display:grid;grid-template-columns:1fr 260px;gap:12px">{mapbox(600,hotdot+gm("Street map"))}<div style="display:flex;flex-direction:column;gap:6px">'+''.join(f'<div style="display:flex;gap:8px;align-items:center;padding:6px 8px;border:1px solid {LINE};border-radius:18px;font-size:12.5px;{"outline:2px solid #1a73e8" if i==1 else ""}"><b style="color:{GOOD}">{r["fit2"]:.2f}</b><span>€{r["price"]:.0f}</span><span style="color:{MUT};overflow:hidden;white-space:nowrap">{r["street"]}</span></div>' for i,r in enumerate(T10[:12]))+'</div></div>'))]
# grouping 5
ds={}
for r in fit: ds.setdefault(r['district'],[]).append(r)
DS=sorted(ds.items(),key=lambda kv:-max(x['fit2'] for x in kv[1]))[:6]
V['Group']=[("G1 · District header rows inside the list (built live)","Header row per district: count, best score, median rent", split_card(gtable(T10))),
 ("G2 · Collapsible districts, closed by default","One line per district; open one to see its listings", split_card(''.join(f'<div style="padding:8px 10px;border-bottom:1px solid {LINE};font-size:12.5px"><b>{"▾" if i==0 else "▸"} {d}</b> <span style="color:{MUT}">· {len(L)} listings · best {max(x["fit2"] for x in L):.2f} · median €{median([x["price"] for x in L]):.0f}</span>{gtable(sorted(L,key=lambda x:-x["fit2"])[:4],False) if i==0 else ""}</div>' for i,(d,L) in enumerate(DS)))),
 ("G3 · District tabs above the list","Pick a district chip; the map zooms to it", split_card(f'<div style="display:flex;gap:6px;flex-wrap:wrap;padding:8px">'+''.join(btn(f"{d} ({len(L)})",i==0) for i,(d,L) in enumerate(DS))+'</div>'+gtable(sorted(DS[0][1],key=lambda x:-x['fit2'])[:8],False))),
 ("G4 · District summary cards, then listings","Cards compare districts; click one to filter", split_card('<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:8px">'+''.join(f'<div style="border:1px solid {LINE};border-radius:10px;padding:8px;font-size:12px"><b>{d}</b><div style="color:{MUT}">{len(L)} listings · median €{median([x["price"] for x in L]):.0f}</div><div style="color:{GOOD};font-size:18px">{max(x["fit2"] for x in L):.2f}</div></div>' for d,L in DS)+'</div>')),
 ("G5 · Group by district on the map too: one bubble per district","Zoomed out, districts show as bubbles with counts; zoom in for listings", split_card(gtable(T10[:6]),extra='') .replace(hotdot,''.join(pop(f"left:{x}%;top:{y}%;padding:4px 10px;border-radius:16px",f"<b>{n}</b> · best {b}") for x,y,n,b in [(45,40,62,'1.14'),(30,55,41,'1.09'),(60,30,55,'1.12'),(20,30,33,'1.06'),(70,60,28,'1.10')])))]
# mini bars 5
def bar2(r):  # diverging around asking
    W=140;S=W/600;s=f'<svg width="{W}" height="16">';x0=W*0.35
    g=r['wy2']-r['price']; s+=f'<rect x="{x0:.0f}" y="3" width="{max(1,g*S):.0f}" height="10" fill="{GOOD}" opacity=".7"/><rect x="{x0-1:.0f}" y="0" width="2" height="16" fill="{FG}"/></svg>'; return s
def bar3(r):
    W=140;tot=sum(abs(p[2]) for p in r['P'] if p[0]!='Base rent for its size') or 1;s=f'<svg width="{W}" height="16">';t=0
    for n,c,v in r['P']:
        if n=='Base rent for its size': continue
        w=abs(v)/tot*W; s+=f'<rect x="{t:.1f}" y="{3 if v>0 else 6}" width="{w:.1f}" height="{10 if v>0 else 4}" fill="{c}"/>'; t+=w
    return s+'</svg>'
def tbl_with(fn,label):
    s=f'<table style="width:100%;border-collapse:collapse;font-size:12.5px">{TH(["For you","Street","Rent €",label,"Under worth €"])}'
    for i,r in enumerate(T10[:9]):
        s+=f'<tr style="{"background:rgba(26,115,232,.14)" if i==2 else ""}"><td style="padding:5px 8px;color:{GOOD}">{r["fit2"]:.2f}</td><td style="padding:5px 8px">{r["street"]}</td><td style="padding:5px 8px">{r["price"]:.0f}</td><td style="padding:5px 8px">{fn(r)}</td><td style="padding:5px 8px;color:{GOOD}">{sg(r["wy2"]-r["price"])}</td></tr>'
    return s+'</table>'
tipbox=lambda r: pop("right:20px;top:190px;width:240px","<b>"+r['street']+"</b>"+''.join(f"<div style='display:flex;gap:6px;align-items:center;margin-top:3px'><span style='width:10px;height:10px;background:{c}'></span>{n}<span style='flex:1'></span>{sg(v)}</div>" for n,c,v in r['P'])+f"<div style='margin-top:4px;border-top:1px solid #ddd;padding-top:4px'>Worth to you <b>{eur(r['wy2'])}</b> · asks {eur(r['price'])}</div>")
def wrap_tip(h,r): return f'<div style="position:relative">{h}{tipbox(r)}</div>'
V['MiniBar']=[("MB1 · Stacked bar from 0 to worth, tick at the asking rent (built live)","Each colour = what that part adds; hover a block for its €", split_card(wrap_tip(gtable(T10,False),T10[2])+LEG)),
 ("MB2 · Only the gap: asking → worth, green bar","Shows just how far under its worth it asks; parts on hover", split_card(wrap_tip(tbl_with(bar2,"Asks → worth"),T10[2]))),
 ("MB3 · Parts only, without the base rent","Hides the big grey base so the small parts are readable", split_card(tbl_with(bar3,"What moves its worth")+LEG)),
 ("MB4 · Two thin bars: asking rent and worth","Asking (dark) over worth (stacked colours) per row", split_card(tbl_with(lambda r: f'<svg width="140" height="18"><rect x="0" y="1" width="{r["price"]/XM*138:.0f}" height="6" fill="{FG}"/>'+mini(r,140,10).replace('<svg width="140" height="12" viewBox="0 0 140 12">','<g transform="translate(0,7)">').replace('</svg>','</g>')+'</svg>',"Asks / worth"))),
 ("MB5 · Expandable row with a full breakdown","Click a row: a waterfall of its parts opens under it", split_card(f'<table style="width:100%;border-collapse:collapse;font-size:12.5px">{TH(["For you","Street","Rent €","What its worth is made of","Under worth €"])}'+row(T10[0])+row(T10[1],hot=True)+f'<tr><td colspan="5" style="padding:8px 12px;background:{BG}">'+''.join(f'<div style="display:flex;gap:8px;align-items:center;font-size:12px;height:18px"><span style="width:150px;color:{MUT}">{n}</span><span style="display:inline-block;width:{abs(v)/4:.0f}px;height:10px;background:{c}"></span>{sg(v)}</div>' for n,c,v in T10[1]['P'])+'</td></tr>'+''.join(row(r) for r in T10[2:7])+'</table>'))]
# realism 3
ex=[r for r in F2 if r['street'] in ('Pylimo g.','Tauro g.','Šv. Stepono g.','Trimitų g.')][:4]
def realrows(f): return table(["Street","Asks","Model alone","Realistic worth","Under worth by"],[[r['street'],eur(r['price']),eur(r['expected']),eur(f(r)),sg(f(r)-r['price'])] for r in ex],("Realistic worth",))
V['Realism']=[("RW1 · Trust 40% of the model's gap, adjustable (built live)","Realistic worth = asking × (model ÷ asking)^0.4; setting in preferences", card("Your preferences",f'<div style="display:flex;gap:12px;margin-bottom:10px">{inp("Trust in the model’s gap %","40")}</div>'+realrows(lambda r: r['w'])+S("Listings under €400 ask 15% less than the model predicts on average, over €900 ask 10% more: the gap is mostly what list pages can't show."))),
 ("RW2 · Cap the gap at ±20% of the asking rent","Simple rule: worth can't be more than 20% above what it asks", card("Your preferences",realrows(lambda r: min(r['expected'],r['price']*1.2)))),
 ("RW3 · Show a range, not one number","Low–high worth band; the score uses the middle", card("Your preferences",table(["Street","Asks","Worth range","Middle"],[[r['street'],eur(r['price']),f"{eur(r['price']*(r['expected']/r['price'])**0.2)} – {eur(r['price']*(r['expected']/r['price'])**0.6)}",eur(r['w'])] for r in ex])))]
made=[]
notes={'Split':"List beside the map, 2 more ways (SL4–SL5)",'Group':"Group the list by district (G1–G5)",'MiniBar':"Mini bar per row: what the worth is made of (MB1–MB5)",'Realism':"Realistic worth instead of exaggerated gaps (RW1–RW3)"}
y0=15400+7*1800
c=json.load(open(OUT+'canvas.json'))
for gi,k in enumerate(['Split','Group','MiniBar','Realism']):
    y=y0+gi*1900; xs0=-7319+ (2*1520 if k=='Split' else 0)
    if k=='Split': y=15400+6*1800
    for i,(t,tg,cc) in enumerate(V[k]):
        idx=i+4 if k=='Split' else i+1
        fn=f'BF-{k}-{idx}.dc.html'
        h=frame(t,WF_HEAD+WF_PREFS+hl("CHANGED" if (i==0 and k!='Split') else "NEW",tg,cc)+WF_BEST,H=1400)
        h=h.replace('7d3e24d084ad5dab3c61473180826dc4','38f13c85600c7e1e1984b574f2bcf544').replace('e5c7828ddca0d14446eb34c1b3e7f3a1','3a7bb0935191ece1debf020eff65c926')
        open(OUT+fn,'w').write(h); made.append(fn)
        x=(-7319+(3+i)*1520) if k=='Split' else (-7319+i*1520)
        c['boards'][fn]={"h":1400,"is_interactive":True,"title":t,"w":1440,"x":x,"y":y}
        if fn not in c['order']: c['order'].append(fn)
    if k!='Split':
        nk='bf_'+k; c['notes'][nk]={"kind":"title1","maxW":7000,"text":notes[k],"w":240,"x":-7319,"y":y-260}
        if nk not in c['noteOrder']: c['noteOrder'].append(nk)
c['notes']['bf_Split']['text']="List beside the map, sharing the same filters (SL1–SL5)"
for fn in ['BF-Worth-2.dc.html']:
    c['boards'][fn]['title']="W2 · A slider per feature, market value marked (built live as knobs, with €)"
open(OUT+'canvas.json','w').write(json.dumps(c,indent=2,ensure_ascii=False)); print(made)
print([(r['street'],r['price'],r['w'],round(r['fit2'],2)) for r in T10[:5]])
