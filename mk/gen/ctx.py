from dash import *
import json
IMGS={'A':'/_blob/7d3e24d084ad5dab3c61473180826dc4','B':'/_blob/e5c7828ddca0d14446eb34c1b3e7f3a1','C':'/_blob/685066b4b2a28bfaa92d85dc3b54b61f'}
ALL=json.load(open('/home/user/mk/maps/overlay.json'))
TAGC={"NEW":"#f0a35e","CHANGED":"#8ab4f8","SAME":"#6b6a65"}
def tag(kind,text):
    return f'<span style="display:inline-flex;align-items:center;gap:6px;height:24px;padding:0 10px;border-radius:12px;background:{TAGC[kind]};color:#141413;font-size:11px;font-weight:600;letter-spacing:.04em">{kind}<span style="font-weight:500;letter-spacing:0">· {text}</span></span>'
def wf(h,label):
    return f'<div style="height:{h}px;border:1px dashed #4a4a46;border-radius:12px;background:repeating-linear-gradient(135deg,#1f1f1e 0 10px,#222221 10px 20px);display:flex;align-items:center;justify-content:center;color:#77756e;font-size:13px">{label} · unchanged</div>'
def hl(kind,text,inner):
    return f'<div style="position:relative;border:2px solid {TAGC[kind]};border-radius:14px;padding:6px"><div style="position:absolute;top:-13px;left:16px">{tag(kind,text)}</div>{inner}</div>'
def title_row(tabs=False,active="Map"):
    t=""
    if tabs:
        t='<nav aria-label="Pages" style="display:flex;gap:4px;padding:4px;background:#2c2c2a;border-radius:20px">'+"".join(f'<a href="#" style="padding:7px 14px;border-radius:16px;font-size:13px;text-decoration:none;{"background:"+FG+";color:"+BG if n==active else "color:"+MUT}">{n}</a>' for n in ["Map","Listings","Districts","Provenance"])+'</nav>'
    return f'<div style="display:flex;align-items:center;gap:14px"><h1 style="margin:0;font-family:\'Source Serif 4\',Georgia,serif;font-weight:500;font-size:30px">Vilnius rent value map</h1>{t}</div>'
def frame(title,inner,W=1440,H=1400,src=None):
    side=sources(src=="formula") if src else ""
    body=header(bool(src))+f'<div style="display:flex;flex:1;min-height:0"><div style="flex:1;min-width:0;padding:28px 32px;display:flex;flex-direction:column;gap:22px">{inner}</div>{side}</div>'
    return doc(title,W,H,body)
def mapview(key,h=560,shade=True,op=.45,dots=True,pills=False,popup=""):
    o=ALL[key]
    s=f'<svg viewBox="0 0 1280 800" preserveAspectRatio="xMidYMid slice" style="position:absolute;inset:0;width:100%;height:100%" aria-hidden="true">'
    if shade:
        s+=f'<g opacity="{op}" style="mix-blend-mode:multiply">'+"".join(f'<rect x="{c["x"]-c["w"]/2:.0f}" y="{c["y"]-c["h"]/2:.0f}" width="{c["w"]+.6:.0f}" height="{c["h"]+.6:.0f}" fill="{ycol(c["e"])}"></rect>' for c in o['cells'])+'</g>'
    if dots: s+="".join(f'<circle cx="{d["x"]:.0f}" cy="{d["y"]:.0f}" r="{5 if d["v"]>=1.25 else 3.2}" fill="{vcol(d["v"])}" stroke="#fff" stroke-width=".9"></circle>' for d in o['dots'])
    if pills:
        g={}
        for d in o['dots']: g.setdefault((d['x'],d['y']),[]).append(d)
        for (x,y),L in g.items():
            b=max(L,key=lambda d:d['v']); t=f"€{b['p']}"+(f" +{len(L)-1}" if len(L)>1 else ""); w=len(t)*7.4+18
            s+=f'<rect x="{x-w/2:.0f}" y="{y-12:.0f}" width="{w:.0f}" height="24" rx="12" fill="{vcol(b["v"])}" stroke="#fff" stroke-width="1.5"></rect><text x="{x:.0f}" y="{y+4.5:.0f}" text-anchor="middle" font-size="12" font-weight="600" font-family="Inter" fill="#141413">{t}</text>'
    s+='</svg>'
    return f'<div style="position:relative;height:{h}px;border-radius:8px;overflow:hidden;background:#ddd"><img src="{IMGS[key]}" alt="Map of Vilnius" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">{s}{popup}<span style="position:absolute;right:8px;bottom:8px;padding:2px 8px;border-radius:4px;background:rgba(255,255,255,.88);font-size:11px;color:#333">{"Imagery © Esri, Maxar, Earthstar Geographics" if key=="B" else "© LR aplinkos ministerija, VšĮ SSVA · geoportal.lt"}</span></div>'
def basebar(active):
    return '<div style="display:flex;gap:4px;padding:4px;background:#2c2c2a;border-radius:18px">'+"".join(f'<button type="button" style="height:28px;padding:0 12px;border:0;border-radius:14px;font:500 12px Inter;{"background:"+FG+";color:"+BG if n==active else "background:transparent;color:"+MUT}">{n}</button>' for n in ["Street map","Satellite","None"])+'</div>'
def mapcard(key,active,kind,text,**kw):
    ctl=f'''<div style="display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-bottom:10px">{basebar(active)}
{"".join(f'<label style="display:flex;gap:6px;align-items:center;font-size:13px"><input type="checkbox"{" checked" if c else ""}>{t}</label>' for t,c in [("Rent shading",kw.get('shade',True)),("Listings",1),("District outlines",0),("Rings around my spot",0)])}
<div style="flex:1"></div><span style="display:flex;gap:4px"><button type="button" class="btn" aria-label="Zoom in">+</button><button type="button" class="btn" aria-label="Zoom out">−</button><button type="button" class="btn">Reset view</button></span></div>'''
    return hl(kind,text,f'<section class="card" style="border:0">{H2("Map",3)}{ctl}{mapview(key,**kw)}</section>')
WF_PREFS=wf(150,"Your preferences"); WF_BEST=wf(220,"Best for you"); WF_CHARTS=wf(200,"Charts"); WF_DIST=wf(160,"Districts"); WF_HEAD=f'<div>{title_row()}<div style="height:14px;margin-top:10px;width:60%;border-radius:7px;background:#2a2a28"></div></div>'
B=[]
# 1 Street base
B.append(("Ctx-Map-Streets.dc.html","Map · street map base",frame("Map with street base",WF_HEAD+WF_PREFS+mapcard('A',"Street map","CHANGED","real Vilnius street map under the rent shading; base switcher",op=.45)+WF_BEST+WF_CHARTS,H=1600)))
# 2 Satellite + popup
pop=f'''<div style="position:absolute;left:52%;top:20%;width:300px;padding:14px;border-radius:12px;background:{PANEL};border:2px solid {TAGC["NEW"]};box-shadow:0 6px 24px rgba(0,0,0,.4);display:flex;flex-direction:column;gap:8px;color:{FG}">
<div style="position:absolute;top:-13px;left:12px">{tag("NEW","click a dot")}</div>
<div style="display:flex;justify-content:space-between"><b style="font-size:16px">Tauro g.</b><button type="button" class="ib" aria-label="Close" style="width:24px;height:24px">✕</button></div>
<span style="font-size:12px;color:{MUT}">Senamiestis · 1.0 km from ★ · 4 listings at this address</span>
<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px"><span><b>€799</b><br><span style="font-size:11px;color:{MUT}">+ €112 bills</span></span><span><b>45 m²</b><br><span style="font-size:11px;color:{MUT}">built 2020</span></span><span><b style="color:{GOOD}">1.37</b><br><span style="font-size:11px;color:{MUT}">For you · #10</span></span></div>
<span style="font-size:12px;color:{MUT}">Also here: €760 (1.32) · €799 (1.27) · €299 (1.49)</span>
<a href="https://www.aruodas.lt/4-1516950/" style="height:34px;border-radius:8px;background:{FG};color:{BG};display:flex;align-items:center;justify-content:center;text-decoration:none;font-size:13px;font-weight:500">Open on Aruodas ↗</a></div>'''
B.append(("Ctx-Map-Satellite.dc.html","Map · satellite + listing popup",frame("Map with satellite base",WF_HEAD+WF_PREFS+mapcard('B',"Satellite","CHANGED","satellite base; dot click opens a popup instead of leaving the page",shade=False,popup=pop)+WF_BEST,H=1450)))
# 3 street level pills
B.append(("Ctx-Map-Street-level.dc.html","Map · zoomed in, price pills",frame("Map zoomed to street level",WF_HEAD+WF_PREFS+mapcard('C',"Street map","CHANGED","when zoomed close, dots become price pills (best listing per address, +N more)",shade=False,dots=False,pills=True)+WF_BEST,H=1450)))
import pickle
if __name__=='__main__': pickle.dump(B,open('/tmp/ctxB.pkl','wb'))
print('ok',len(B))
