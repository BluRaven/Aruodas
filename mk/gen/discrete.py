import sys, json, re
sys.path.insert(0,'.')
from ctx4 import *
from gen_merged import gm, IMGS as _I
OUT='/home/user/mk/merged/'
o=ALL['A']; es=sorted(c['e'] for c in o['cells'])
def q(p): return es[int(p*(len(es)-1))]
V=[
 ("Disc-1-Quintiles.dc.html","Q1 · 5 steps, equal numbers of squares",[q(.2),q(.4),q(.6),q(.8)],["#fef0d9","#fdcc8a","#fc8d59","#e34a33","#b30000"]),
 ("Disc-2-Euro-steps.dc.html","Q2 · 7 steps of €2/m²",[10,12,14,16,18,20],["#ffffcc","#ffeda0","#fed976","#feb24c","#fd8d3c","#f03b20","#bd0026"]),
 ("Disc-3-Three-classes.dc.html","Q3 · 3 classes: cheaper, typical, dearer than the city",[q(.33),q(.67)],["#2c7bb6","#f7f7f7","#d7191c"])]
def labels(br,cols):
    lo=["under"]+[f"{br[i]:.0f}–" for i in range(len(br))]
    out=[]
    for i,c in enumerate(cols):
        t=(f"under €{br[0]:.1f}" if i==0 else (f"€{br[-1]:.1f}+" if i==len(cols)-1 else f"€{br[i-1]:.1f}–{br[i]:.1f}"))
        out.append(f'<span style="display:inline-flex;align-items:center;gap:5px;margin-right:10px"><span style="width:22px;height:12px;border-radius:2px;background:{c};border:1px solid rgba(0,0,0,.15)"></span>{t}</span>')
    return "".join(out)
for fn,title,br,cols in V:
    def col(e):
        for i,b in enumerate(br):
            if e<b: return cols[i]
        return cols[-1]
    s=f'<svg viewBox="0 0 1280 800" preserveAspectRatio="xMidYMid slice" style="position:absolute;inset:0;width:100%;height:100%" aria-hidden="true"><g opacity=".6" style="mix-blend-mode:multiply">'+"".join(f'<rect x="{c["x"]-c["w"]/2:.0f}" y="{c["y"]-c["h"]/2:.0f}" width="{c["w"]+.6:.0f}" height="{c["h"]+.6:.0f}" fill="{col(c["e"])}"></rect>' for c in o['cells'])+'</g>'
    s+="".join(f'<circle cx="{d["x"]:.0f}" cy="{d["y"]:.0f}" r="{5 if d["v"]>=1.25 else 3.2}" fill="{vcol(d["v"])}" stroke="#fff" stroke-width=".9"></circle>' for d in o['dots'])+'</svg>'
    mv=f'<div style="position:relative;height:560px;border-radius:8px;overflow:hidden;background:#ddd"><img src="{IMGS["A"]}" alt="Map of Vilnius" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">{s}{gm("Street map")}</div>'
    leg=f'<div style="margin-top:10px;font-size:12px;color:{MUT}"><b style="color:{FG};margin-right:8px">€/m², standard flat</b>{labels(br,cols)}</div>'
    card=hl("NEW",title.split(" · ")[1]+": the shading in steps instead of a smooth ramp",f'<section class="card" style="border:0">{H2("Map",3)}{mv}{leg}</section>')
    h=frame(title,WF_HEAD+WF_PREFS+card+WF_BEST,H=1300)
    h=h.replace('7d3e24d084ad5dab3c61473180826dc4','38f13c85600c7e1e1984b574f2bcf544').replace('e5c7828ddca0d14446eb34c1b3e7f3a1','3a7bb0935191ece1debf020eff65c926')
    open(OUT+fn,'w').write(h); print(fn)
