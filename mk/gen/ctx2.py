from ctx import *
import pickle
B=pickle.load(open('/tmp/ctxB.pkl','rb'))
B[1]=(B[1][0],B[1][1],B[1][2].replace("For you · #10","For you"))
WF_MAP=wf(320,"Map")
# 4 short lists + tabs
best10=f'''<section class="card" style="border:0"><div style="display:flex;justify-content:space-between;align-items:center">{H2("Best for you right now",4)}<span style="font-size:13px;color:{MUT}">Top 10 of 1,309 matching</span></div>{best_table(10)}
<div style="display:flex;justify-content:space-between;align-items:center;margin-top:12px"><button type="button" class="btn">Show 10 more</button><a href="Ctx-Listings-tab.dc.html" style="font-size:14px">See all 1,309 in Listings →</a></div></section>'''
dist8=f'''<section class="card" style="border:0">{H2("Districts",6)}{dist_table(8)}<div style="margin-top:12px"><a href="#" style="font-size:14px">All 48 districts in the Districts tab →</a></div></section>'''
B.append(("Ctx-Short-lists.dc.html","Short lists: top 10 + tabs",frame("Top 10 instead of long lists",hl("NEW","page tabs: Map · Listings · Districts · Provenance",f'<div style="padding:8px">{title_row(True)}</div>')+WF_PREFS+WF_MAP+hl("CHANGED","top 10, “Show 10 more”, link to the full list",best10)+WF_CHARTS+hl("CHANGED","top 8 districts, the rest in their own tab",dist8),H=2000)))
# 5 listings tab with pagination
pag='<div style="display:flex;align-items:center;gap:6px;font-size:13px"><button type="button" class="btn" disabled>‹ Prev</button>'+"".join(f'<button type="button" class="btn" style="{"background:"+FG+";color:"+BG if p=="1" else ""}">{p}</button>' for p in ["1","2","3","…","53"])+'<button type="button" class="btn">Next ›</button><span style="color:'+MUT+';margin-left:8px">25 per page · 1–25 of 1,309</span></div>'
filt=f'<div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center"><input class="in" style="width:240px" placeholder="Search street or district" aria-label="Search"><select class="in" style="width:150px" aria-label="District"><option>All districts</option></select><select class="in" style="width:150px" aria-label="Sort"><option>Sort: For you ↓</option></select><label style="display:flex;gap:6px;align-items:center;font-size:13px"><input type="checkbox">Only ≥ 1.25</label></div>'
lt=f'<section class="card" style="border:0;display:flex;flex-direction:column;gap:12px">{filt}{best_table(25)}{pag}</section>'
B.append(("Ctx-Listings-tab.dc.html","Listings tab with pagination",frame("Listings tab",f'<div style="padding:8px">{title_row(True,"Listings")}</div>'+hl("NEW","Listings tab: search, sort, 25 per page",lt),H=1400)))
# 6 tour
tourcard=f'''<div style="width:420px;padding:16px;border-radius:12px;background:{PANEL};border:2px solid {TAGC["NEW"]};box-shadow:0 6px 24px rgba(0,0,0,.45);display:flex;flex-direction:column;gap:10px;position:relative">
<div style="position:absolute;top:-13px;left:12px">{tag("CHANGED","card sits beside the part it explains")}</div>
<span style="font-size:12px;color:{MUT}">Step 3 of 7 · Map</span><b style="font-size:16px">How the map shading works</b>
<span style="font-size:13px;line-height:19px">Each square is 400 × 400 m. Its colour is what a standard 50 m², 2-room flat would rent for there, per m².</span>
<pre style="margin:0;padding:10px;border-radius:8px;background:#141413;border:1px solid {LINE};font:12px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap">cell €/m² = model rent for the standard flat at that spot ÷ 50</pre>
<span style="font-size:12px;color:{MUT}">Fainter squares have fewer listings nearby.</span>
<div style="display:flex;align-items:center;gap:8px"><span style="display:flex;gap:5px">{"".join(f'<span style="width:{18 if i==2 else 7}px;height:7px;border-radius:4px;background:{FG if i==2 else LINE}"></span>' for i in range(7))}</span><div style="flex:1"></div><button type="button" class="btn">Back</button><button type="button" class="btn" style="background:{FG};color:{BG}">Next</button><button type="button" class="ib" aria-label="Close tour" style="width:30px;height:30px">✕</button></div></div>'''
welcome=f'''<div style="display:flex;align-items:center;gap:14px;padding:14px 16px;border-radius:12px;background:#24303f;border:1px solid #3b5878"><b style="font-size:14px">New here? A 7-step tour explains every number and formula.</b><div style="flex:1"></div><button type="button" class="btn" style="background:{FG};color:{BG}">Start the tour</button><button type="button" class="btn">Not now</button></div>'''
mapwithtour=f'<div style="display:flex;gap:16px;align-items:flex-start"><div style="flex:1;min-width:0;outline:3px solid {GOOD};border-radius:12px">{wf(420,"Map (highlighted)")}</div>{tourcard}</div>'
B.append(("Ctx-Tour.dc.html","Tour: welcome bar + card beside the section",frame("Tour in context",WF_HEAD+hl("NEW","shown on first visit, and from the ? buttons",welcome)+WF_PREFS+mapwithtour+WF_BEST,H=1300)))
# 7 Sources + formula (Data features, unchanged)
B.append(("Ctx-Sources.dc.html","Sources sidebar and formula (Data features, kept)",frame("Sources and formula",WF_HEAD+WF_PREFS+hl("SAME","clicking a value opens its formula in Sources: kept as is",f'<section class="card" style="border:0">{H2("Best for you right now",4)}{best_table(6,False)}</section>')+WF_MAP,H=1150,src="formula")))
pickle.dump(B,open('/tmp/ctxB.pkl','wb')); print(len(B))
