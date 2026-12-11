import json
D=json.load(open('/home/user/mk/maps/overlay.json'))
IMG={'A':'/_blob/017dd42b8522378f5ae4addc702591c7','B':'/_blob/6117128076a54a8efa8613e67deb0225','C':'/_blob/e35d4b87ea819fdb4d46f7cad70abbeb'}
def vcol(v):
    # poor -> good : #b8432f (red) -> #f2e8cf -> #1f7a4d (green)
    t=max(0,min(1,(v-0.8)/0.4)); A=(184,67,47);M=(242,232,207);Bc=(31,122,77)
    P,Q,u=(A,M,t*2) if t<.5 else (M,Bc,(t-.5)*2)
    return '#%02x%02x%02x'%tuple(round(P[i]+(Q[i]-P[i])*u) for i in range(3))
def ecol(e):
    t=max(0,min(1,(e-9)/11)); A=(255,237,160);M=(253,141,60);Bc=(189,0,38)
    P,Q,u=(A,M,t*2) if t<.5 else (M,Bc,(t-.5)*2)
    return '#%02x%02x%02x'%tuple(round(P[i]+(Q[i]-P[i])*u) for i in range(3))
HELMET='''<helmet>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;family=Source+Serif+4:opsz,wght@8..60,600&amp;display=swap" rel="stylesheet">
<style>
body{margin:0}
a{color:#141413}a:hover{color:#000}
.card{background:rgba(255,255,255,.96);border-radius:12px;box-shadow:0 2px 14px rgba(20,20,19,.22);box-sizing:border-box}
.pill{display:inline-flex;align-items:center;height:32px;padding:0 14px;border-radius:16px;font-size:13px;font-weight:500;text-decoration:none;color:#3d3d3a}
.pill.on{background:#141413;color:#fff}
.zb{width:40px;height:40px;border:0;background:#fff;font:500 18px Inter,sans-serif;color:#141413;border-bottom:1px solid #e5e2da}
.chk{display:flex;align-items:center;gap:8px;font-size:13px;color:#141413}
.chk input{margin:0;accent-color:#141413}
</style>
</helmet>'''
def bar(active):
    p=lambda n,h,l:f'<a class="pill{" on" if n==active else ""}" href="{h}">{l}</a>'
    return f'''<div class="card" style="position:absolute;top:16px;left:16px;right:16px;height:56px;display:flex;align-items:center;gap:20px;padding:0 12px 0 20px">
<h1 style="margin:0;font-family:'Source Serif 4',Georgia,serif;font-size:22px;font-weight:600;color:#141413">Vilnius rent</h1>
<nav aria-label="Base map" style="display:flex;gap:4px;padding:4px;background:#f0ede6;border-radius:20px">{p("map","Map-Streets.dc.html","Map")}{p("sat","Map-Satellite.dc.html","Satellite")}{p("close","Map-Street-level.dc.html","Street level")}</nav>
<div style="flex:1"></div>
<span style="font-size:13px;color:#5e5d59">1,440 listings · 10 Dec 2026</span>
<button type="button" style="height:36px;padding:0 16px;border-radius:18px;border:1px solid #141413;background:#fff;font:500 13px Inter,sans-serif;color:#141413">Take the tour</button>
</div>'''
ZOOM='''<div class="card" style="position:absolute;right:16px;bottom:48px;width:40px;overflow:hidden;display:flex;flex-direction:column">
<button type="button" class="zb" aria-label="Zoom in">+</button>
<button type="button" class="zb" aria-label="Zoom out">−</button>
<button type="button" class="zb" aria-label="Reset view" style="font-size:14px;border-bottom:0">⌂</button>
</div>'''
def attrib(t): return f'<span style="position:absolute;right:16px;bottom:16px;padding:3px 8px;border-radius:4px;background:rgba(255,255,255,.88);font-size:11px;color:#3d3d3a">{t}</span>'
def doc(title,body,vals):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
{HELMET}
<div style="position:relative;width:1280px;height:800px;overflow:hidden;font-family:Inter,system-ui,sans-serif;background:#e8e4da">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"shading":{{"editor":"range","default":45,"min":0,"max":90,"step":5,"unit":"%"}},"$preview":{{"width":1280,"height":800}}}}'>
class Component extends DCLogic {{
renderVals() {{
const V = {json.dumps(vals,ensure_ascii=False,separators=(',',':'))};
V.shadeOp = (this.props.shading ?? 45) / 100;
return V;
}}
}}
</script>
</body>
</html>
'''
# ---------- M1 streets overview
A=D['A']
cells=[{'x':round(c['x']-c['w']/2,1),'y':round(c['y']-c['h']/2,1),'w':round(c['w']+.6,1),'h':round(c['h']+.6,1),'f':ecol(c['e'])} for c in A['cells']]
dots=[{'x':d['x'],'y':d['y'],'f':vcol(d['v']),'r':4.5 if d['v']>=1.25 else 3} for d in A['dots']]
body=f'''<img src="{IMG['A']}" alt="Street map of Vilnius" style="position:absolute;inset:0;width:1280px;height:800px">
<svg width="1280" height="800" viewBox="0 0 1280 800" style="position:absolute;inset:0" aria-hidden="true">
<g opacity="{{{{shadeOp}}}}" style="mix-blend-mode:multiply"><sc-for list="{{{{cells}}}}" as="c" hint-placeholder-count="50"><rect x="{{{{c.x}}}}" y="{{{{c.y}}}}" width="{{{{c.w}}}}" height="{{{{c.h}}}}" fill="{{{{c.f}}}}"></rect></sc-for></g>
<sc-for list="{{{{dots}}}}" as="d" hint-placeholder-count="50"><circle cx="{{{{d.x}}}}" cy="{{{{d.y}}}}" r="{{{{d.r}}}}" fill="{{{{d.f}}}}" stroke="#1e1e1c" stroke-width=".8"></circle></sc-for>
<path d="M640 384 l4 8.5 9 1 -6.8 6.1 1.9 8.9 -8.1 -4.6 -8.1 4.6 1.9 -8.9 -6.8 -6.1 9 -1z" fill="#1d4ed8" stroke="#fff" stroke-width="1.6"></path>
</svg>
{bar("map")}
<div class="card" style="position:absolute;left:16px;top:88px;width:248px;padding:14px 16px;display:flex;flex-direction:column;gap:9px">
<h2 style="margin:0 0 2px;font-size:12px;font-weight:600;letter-spacing:.04em;text-transform:uppercase;color:#5e5d59">Layers</h2>
<label class="chk"><input type="checkbox" checked>Rent per m² (400 m grid)</label>
<label class="chk"><input type="checkbox" checked>Listings</label>
<label class="chk"><input type="checkbox">District outlines</label>
<label class="chk"><input type="checkbox">Rings around ★</label>
</div>
<div class="card" style="position:absolute;left:16px;bottom:16px;padding:12px 14px;display:flex;flex-direction:column;gap:8px">
<div style="display:flex;align-items:center;gap:8px;font-size:12px;color:#3d3d3a"><span>€9/m²</span><span style="width:140px;height:8px;border-radius:4px;background:linear-gradient(90deg,#ffeda0,#fd8d3c,#bd0026)"></span><span>€20/m²</span></div>
<div style="display:flex;align-items:center;gap:8px;font-size:12px;color:#3d3d3a"><span>poor value</span><span style="width:140px;height:8px;border-radius:4px;background:linear-gradient(90deg,#b8432f,#f2e8cf,#1f7a4d)"></span><span>good value</span></div>
</div>
{ZOOM}
{attrib("© Lietuvos Respublikos aplinkos ministerija, VšĮ SSVA · geoportal.lt")}'''
open('/home/user/mk/project/Map-Streets.dc.html','w').write(doc('Rent over the Vilnius street map',body,{'cells':cells,'dots':dots}))
# ---------- M2 satellite with popup
Bd=D['B']
dots=[{'x':d['x'],'y':d['y'],'f':vcol(d['v']),'r':5 if d['v']>=1.25 else 3.5} for d in Bd['dots']]
body=f'''<img src="{IMG['B']}" alt="Satellite image of central Vilnius" style="position:absolute;inset:0;width:1280px;height:800px">
<svg width="1280" height="800" viewBox="0 0 1280 800" style="position:absolute;inset:0" aria-hidden="true">
<sc-for list="{{{{dots}}}}" as="d" hint-placeholder-count="50"><circle cx="{{{{d.x}}}}" cy="{{{{d.y}}}}" r="{{{{d.r}}}}" fill="{{{{d.f}}}}" stroke="#ffffff" stroke-width="1"></circle></sc-for>
<circle cx="640.6" cy="403.4" r="11" fill="none" stroke="#ffffff" stroke-width="3"></circle>
</svg>
{bar("sat")}
<div class="card" style="position:absolute;left:668px;top:250px;width:300px;padding:16px;display:flex;flex-direction:column;gap:10px">
<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px">
<div style="display:flex;flex-direction:column;gap:3px"><h2 style="margin:0;font-size:17px;font-weight:600;color:#141413">Tauro g.</h2><span style="font-size:12px;color:#5e5d59">Senamiestis · 1.0 km from ★ · 4 listings at this address</span></div>
<button type="button" aria-label="Close" style="width:28px;height:28px;border:0;border-radius:14px;background:#f0ede6;color:#3d3d3a;font-size:14px">×</button>
</div>
<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px">
<div style="display:flex;flex-direction:column;gap:2px"><b style="font-size:17px">€ 799</b><span style="font-size:11px;color:#5e5d59">+ € 112 bills</span></div>
<div style="display:flex;flex-direction:column;gap:2px"><b style="font-size:17px">45 m²</b><span style="font-size:11px;color:#5e5d59">built 2020</span></div>
<div style="display:flex;flex-direction:column;gap:2px"><b style="font-size:17px;color:#1f7a4d">1.37</b><span style="font-size:11px;color:#5e5d59">For you · #9</span></div>
</div>
<div style="display:flex;flex-direction:column;gap:4px;font-size:12px;color:#3d3d3a">
<span>Also here: € 760 (1.32) · € 799 (1.27) · € 299 (1.49, likely a room)</span>
</div>
<a href="https://www.aruodas.lt/4-1516950/" style="height:38px;border-radius:8px;background:#141413;color:#fff;font-size:13px;font-weight:500;display:flex;align-items:center;justify-content:center;text-decoration:none">Open on Aruodas</a>
</div>
{ZOOM}
{attrib("Imagery © Esri, Maxar, Earthstar Geographics")}'''
open('/home/user/mk/project/Map-Satellite.dc.html','w').write(doc('Listings over satellite imagery',body,{'dots':dots}))
# ---------- M3 street level price pills
Cd=D['C']; groups={}
for d in Cd['dots']: groups.setdefault((d['x'],d['y']),[]).append(d)
pills=[]
for (x,y),g in groups.items():
    best=max(g,key=lambda d:d['v']); t=f"€{best['p']}"+(f" +{len(g)-1}" if len(g)>1 else "")
    w=len(t)*7.4+18; sel=best['id']=='1516950' or any(d['id']=='1516950' for d in g)
    pills.append({'x':round(x-w/2,1),'y':round(y-12,1),'w':round(w,1),'tx':x,'ty':round(y+4.5,1),'t':t,'f':'#141413' if sel else vcol(best['v']),'c':'#ffffff' if sel or best['v']>=1.15 or best['v']<0.9 else '#141413'})
body=f'''<img src="{IMG['C']}" alt="Detailed street map around Tauro hill" style="position:absolute;inset:0;width:1280px;height:800px">
<svg width="1280" height="800" viewBox="0 0 1280 800" style="position:absolute;inset:0" aria-hidden="true">
<sc-for list="{{{{pills}}}}" as="p" hint-placeholder-count="30"><g><rect x="{{{{p.x}}}}" y="{{{{p.y}}}}" width="{{{{p.w}}}}" height="24" rx="12" fill="{{{{p.f}}}}" stroke="#ffffff" stroke-width="1.5"></rect><text x="{{{{p.tx}}}}" y="{{{{p.ty}}}}" font-family="Inter,sans-serif" font-size="12" font-weight="600" fill="{{{{p.c}}}}" text-anchor="middle">{{{{p.t}}}}</text></g></sc-for>
</svg>
{bar("close")}
<div class="card" style="position:absolute;left:16px;top:88px;width:300px;padding:16px;display:flex;flex-direction:column;gap:10px">
<h2 style="margin:0;font-size:14px;font-weight:600">In view, best for you</h2>
<div style="display:flex;justify-content:space-between;font-size:13px"><span><b>Tauro g.</b> · 45 m²</span><span>€ 799 · <b style="color:#1f7a4d">1.37</b></span></div>
<div style="display:flex;justify-content:space-between;font-size:13px"><span><b>Tauro g.</b></span><span>€ 760 · <b style="color:#1f7a4d">1.32</b></span></div>
<span style="font-size:12px;color:#5e5d59">Pills show the best listing at each address; +N means more at the same spot.</span>
</div>
{ZOOM}
{attrib("© Lietuvos Respublikos aplinkos ministerija, VšĮ SSVA · geoportal.lt")}'''
open('/home/user/mk/project/Map-Street-level.dc.html','w').write(doc('Street-level price pills',body,{'pills':pills}))
print('ok', len(pills))
