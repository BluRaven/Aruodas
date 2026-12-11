import sys, json, math
sys.path.insert(0,'.')
from ctx4 import *
OUT='/home/user/mk/merged/'
L=json.load(open('/home/user/aruodas/out/listings.json'))['rows']
C={str(r['id']):r for r in json.load(open('/home/user/aruodas/out/contrib.json'))['rows']}
pin=(54.6860,25.2870); kx=111.32*math.cos(54.69*math.pi/180)
fit=[]
for r in L:
    if r['area']<25 or r['room_risk'] or r['flags']: continue
    km=math.hypot((r['lat']-pin[0])*110.57,(r['lng']-pin[1])*kx)
    adj=r['expected']
    if r['era']=='1960-1992' and not r['reno']: adj*=0.85
    if r['floor']==1: adj*=0.95
    u=r['tenant_util'] or 0; dist=25*max(0,km-3)
    f=(adj+u-dist)/(r['price']+u)
    fit.append(dict(r,fit=f,adj=adj,dist=dist,u=u))
fit.sort(key=lambda r:-r['fit']); top=fit[:10]
PARTS=[('Base rent for its size','#9aa0a6'),('Rooms','#8e7cc3'),('Location','#1a73e8'),('Building','#e37400'),('Extras','#12b5cb'),('Bills','#c5c9ce'),('Your penalties','#d93025'),('Distance cost','#a50e0e')]
def parts(r):
    c=C[str(r['id'])]; D=r['price']+r['u']
    e=[c['base'],c['rooms'],c['location'],c['building'],c['features'],r['u'],r['adj']-r['expected'],-r['dist']]
    return [(n,col,v,v/D) for (n,col),v in zip(PARTS,e)]
def hatch(col,i): return f'<pattern id="h{i}" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#fff"/><rect width="3" height="6" fill="{col}"/></pattern>'
DEFS='<defs>'+''.join(hatch(c,i) for i,(n,c) in enumerate(PARTS))+'</defs>'
def legend():
    return '<div style="display:flex;flex-wrap:wrap;gap:12px;font-size:12px;color:%s;margin-top:8px">'%MUT+''.join(f'<span style="display:inline-flex;gap:5px;align-items:center"><span style="width:12px;height:12px;border-radius:2px;background:{c if i<6 else f"repeating-linear-gradient(45deg,{c} 0 3px,#fff 3px 6px)"}"></span>{n}</span>' for i,(n,c) in enumerate(PARTS))+'</div>'
W,H=1180,380
def v1():
    m=dict(l=40,b=60,t=20); n=len(top); bw=(W-m['l']-20)/n
    y=lambda v: H-m['b']-v/2.0*(H-m['b']-m['t'])
    s=f'<svg viewBox="0 0 {W} {H}" width="100%">{DEFS}'
    for t in [0,0.5,1,1.5,2]: s+=f'<line x1="{m["l"]}" x2="{W}" y1="{y(t):.0f}" y2="{y(t):.0f}" stroke="#eee"/><text x="{m["l"]-6}" y="{y(t)+4:.0f}" text-anchor="end" font-size="11" fill="{MUT}">{t:.1f}</text>'
    s+=f'<line x1="{m["l"]}" x2="{W}" y1="{y(1):.0f}" y2="{y(1):.0f}" stroke="#888" stroke-dasharray="4 3"/>'
    for i,r in enumerate(top):
        x=m['l']+i*bw+bw*.18; w=bw*.64; t=0
        P=parts(r)
        for j,(nm,col,e,sc) in enumerate(P):
            if sc>0: s+=f'<rect x="{x:.0f}" width="{w:.0f}" y="{y(t+sc):.1f}" height="{y(t)-y(t+sc):.1f}" fill="{col}" stroke="#fff" stroke-width=".6"/>'; t+=sc
        for j,(nm,col,e,sc) in enumerate(P):
            if sc<0: s+=f'<rect x="{x:.0f}" width="{w:.0f}" y="{y(t):.1f}" height="{y(t+sc)-y(t):.1f}" fill="url(#h{j})" stroke="#fff" stroke-width=".6"/>'; t+=sc
        tp=sum(p[3] for p in P if p[3]>0)
        s+=f'<line x1="{x-3:.0f}" x2="{x+w+3:.0f}" y1="{y(r["fit"]):.1f}" y2="{y(r["fit"]):.1f}" stroke="#202124" stroke-width="2"/><text x="{x+w/2:.0f}" y="{y(tp)-5:.0f}" text-anchor="middle" font-size="12" font-weight="600">{r["fit"]:.2f}</text><text x="{x+w/2:.0f}" y="{H-m["b"]+16}" text-anchor="middle" font-size="11" fill="{MUT}">#{i+1}</text><text x="{x+w/2:.0f}" y="{H-m["b"]+30}" text-anchor="middle" font-size="10" fill="{MUT}">{(r["street"] or "")[:14]}</text>'
    return s+'</svg>'+legend()
def v2():
    m=dict(l=40,b=60,t=20); n=len(top); bw=(W-m['l']-20)/n; z=H*0.62
    sc_=(z-m['t'])/1.9
    y=lambda v: z-v*sc_
    s=f'<svg viewBox="0 0 {W} {H}" width="100%">{DEFS}<line x1="{m["l"]}" x2="{W}" y1="{z}" y2="{z}" stroke="#444"/>'
    for t in [-0.5,0,0.5,1,1.5]: s+=f'<text x="{m["l"]-6}" y="{y(t)+4:.0f}" text-anchor="end" font-size="11" fill="{MUT}">{t:+.1f}</text>'
    for i,r in enumerate(top):
        x=m['l']+i*bw+bw*.18; w=bw*.64; up=0; dn=0
        for j,(nm,col,e,sc) in enumerate(parts(r)):
            if sc>=0: s+=f'<rect x="{x:.0f}" width="{w:.0f}" y="{y(up+sc):.1f}" height="{y(up)-y(up+sc):.1f}" fill="{col}" stroke="#fff" stroke-width=".6"/>'; up+=sc
            else: s+=f'<rect x="{x:.0f}" width="{w:.0f}" y="{y(dn):.1f}" height="{y(dn+sc)-y(dn):.1f}" fill="{col}" opacity=".85" stroke="#fff" stroke-width=".6"/>'; dn+=sc
        s+=f'<circle cx="{x+w/2:.0f}" cy="{y(r["fit"]):.1f}" r="6" fill="#fff" stroke="#202124" stroke-width="2"/><text x="{x+w+4:.0f}" y="{y(r["fit"])+4:.1f}" font-size="12" font-weight="600">{r["fit"]:.2f}</text><text x="{x+w/2:.0f}" y="{H-14}" text-anchor="middle" font-size="11" fill="{MUT}">#{i+1} {(r["street"] or "")[:10]}</text>'
    return s+'</svg>'+legend()+f'<p style="font-size:12px;color:{MUT}">Gains stack up from 0, losses hang below it. The ○ marks the net For you score (gains − losses).</p>'
def v3():
    out=''
    for i,r in enumerate(top[:3]):
        P=parts(r); w_=360; h_=230; x0=40; n=len(P)+1; bw=(w_-x0)/n
        y=lambda v: h_-30-v/1.8*(h_-50)
        s=f'<svg viewBox="0 0 {w_} {h_}" width="100%">'; t=0
        for j,(nm,col,e,sc) in enumerate(P):
            a,b=t,t+sc; s+=f'<rect x="{x0+j*bw+3:.0f}" width="{bw-6:.0f}" y="{y(max(a,b)):.1f}" height="{max(1,abs(y(a)-y(b))):.1f}" fill="{col}"/>'
            s+=f'<text x="{x0+j*bw+bw/2:.0f}" y="{y(max(a,b))-3:.0f}" text-anchor="middle" font-size="9">{sc:+.2f}</text>'
            s+=f'<text x="{x0+j*bw+bw/2:.0f}" y="{h_-14}" text-anchor="middle" font-size="8.5" fill="{MUT}">{nm.split()[0]}</text>'
            if j<len(P)-1: s+=f'<line x1="{x0+(j+1)*bw-3:.0f}" x2="{x0+(j+1)*bw+3:.0f}" y1="{y(b):.1f}" y2="{y(b):.1f}" stroke="#999"/>'
            t=b
        s+=f'<rect x="{x0+len(P)*bw+3:.0f}" width="{bw-6:.0f}" y="{y(t):.1f}" height="{y(0)-y(t):.1f}" fill="#202124"/><text x="{x0+len(P)*bw+bw/2:.0f}" y="{y(t)-3:.0f}" text-anchor="middle" font-size="10" font-weight="700">{t:.2f}</text><text x="{x0+len(P)*bw+bw/2:.0f}" y="{h_-14}" text-anchor="middle" font-size="8.5">For you</text>'
        s+=f'<line x1="{x0}" x2="{w_}" y1="{y(1):.0f}" y2="{y(1):.0f}" stroke="#888" stroke-dasharray="3 3"/></svg>'
        out+=f'<div style="flex:1;min-width:300px;border:1px solid #e3e3e0;border-radius:8px;padding:8px"><b style="font-size:13px">#{i+1} {r["street"]}, {r["district"]}</b><div style="font-size:11px;color:{MUT}">€{r["price"]:.0f} + €{r["u"]:.0f} bills · {r["area"]:.0f} m² · built {r["year"] or "?"}</div>{s}</div>'
    return f'<div style="display:flex;gap:12px;flex-wrap:wrap">{out}</div><p style="font-size:12px;color:{MUT}">One waterfall per listing, read left to right: each step adds or takes away part of the score, the dark bar is where it lands. Shown for the top 3; the rest open on click.</p>'
V=[("Parts-1-Stacked.dc.html","S1 · Stacked bar per listing, losses striped at the top (built live)",v1),
   ("Parts-2-Diverging.dc.html","S2 · Gains above zero, losses below, ○ at the net score",v2),
   ("Parts-3-Waterfall.dc.html","S3 · One waterfall per listing, top 3",v3)]
for fn,title,f in V:
    card=hl("NEW",title.split(" · ")[1],f'<section class="card" style="border:0">{H2("What makes up each top-10 score",None) if False else "<h2 style=\"font-size:17px;margin:0 0 6px\">What makes up each top-10 score</h2>"}<p style="font-size:12px;color:{MUT};margin:0 0 8px">Each part = its euros a month ÷ (asking rent + bills). The parts add up to the For you score.</p>{f()}</section>')
    h=frame(title,WF_HEAD+WF_PREFS+WF_BEST+card,H=1300)
    open(OUT+fn,'w').write(h); print(fn, len(h))
print([ (r['street'], round(r['fit'],2)) for r in top])
