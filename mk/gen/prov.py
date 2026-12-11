W,H=1760,1000
CW,CH=220,150
R1=240; R2=520
xs=[64,344,624,904,1184,1464]
n=[0]
def arrow(x1,y1,x2,y2,label,dashed=False,color="#8a8378",head=True):
    # x1,y1 tail; x2,y2 tip ; straight
    n[0]+=1; i=n[0]
    dash="; stroke-dasharray: 6 6" if dashed else ""
    h=4 if head else 0
    if y1==y2:
        L=abs(x2-x1); left=min(x1,x2); top=y1-4
        d=f"M 0 4 L {L-h} 4" if x2>x1 else f"M {L} 4 L {h} 4"
        w,hh=L,8
    else:
        L=abs(y2-y1); left=x1-4; top=min(y1,y2)
        d=f"M 4 0 L 4 {L-h}" if y2>y1 else f"M 4 {L} L 4 {h}"
        w,hh=8,L
    aria=f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    defs=f'<defs><marker id="dc-arrow-head-filled-{i}" orient="auto" markerWidth="5" markerHeight="5" refX="2" refY="2" overflow="visible"><path d="M0 0 L4 2 L0 4 Z" fill="{color}" stroke="none" style="stroke: none; fill: {color}; fill: context-stroke"/></marker></defs>' if head else ''
    me=f' marker-end="url(#dc-arrow-head-filled-{i})"' if head else ''
    return f'<svg {aria} width="{w}" height="{hh}" viewBox="0 0 {w} {hh}" preserveAspectRatio="none" style="position: absolute; left: {left}px; top: {top}px; width: {w}px; height: {hh}px; overflow: visible; fill: none; stroke: {color}; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round{dash}">{defs}<path d="{d}"{me}></path></svg>'
def card(x,y,title,body,kind="live"):
    st={"live":"background: #ffffff; border: 1px solid #d6d2c4","planned":"background: #faf9f5; border: 1.5px dashed #8a877e","blocked":"background: #fbefe9; border: 1.5px dashed #b4501f","you":"background: #141413; border: 1px solid #141413; color: #ffffff"}[kind]
    sub="#d9d6cf" if kind=="you" else "#5e5d59"
    return f'<div style="position: absolute; left: {x}px; top: {y}px; width: {CW}px; height: {CH}px; box-sizing: border-box; padding: 14px; display: flex; align-items: center; justify-content: center; text-align: center; border-radius: 10px; font-size: 13px; line-height: 18px; {st}"><span><b style="font-size: 15px; line-height: 22px">{title}</b><br><span style="color: {sub}">{body}</span></span></div>'
A=[]; C=[]
cy=R1+CH//2
names=["aruodas.lt","Chrome tab","raw snapshot","score.py","datasets","dashboard"]
for k in range(5):
    A.append(arrow(xs[k]+CW,cy,xs[k+1]-1,cy,f"From {names[k]} to {names[k+1]}"))
b1=R1+CH
# blocked: aruodas down to blocked card
A.append(arrow(xs[0]+CW//2,b1,xs[0]+CW//2,R2-1,"From aruodas.lt to direct cloud fetch, refused",dashed=True,color="#b4501f"))
# detail pages up into score.py
A.append(arrow(xs[3]+CW//2,R2,xs[3]+CW//2,b1+1,"From listing detail pages into score.py, planned",dashed=True))
# tiles: up, right, up
tx=xs[4]+CW//2; ly=b1+70; dx=xs[5]+CW//3
A.append(arrow(tx,ly,tx,R2,None,dashed=True,head=False))
A.append(arrow(tx,ly,dx,ly,None,dashed=True,head=False))
A.append(arrow(dx,R2-1,dx,b1+1,None,dashed=True,head=False) if False else arrow(dx,ly,dx,b1+1,"From map tiles into the dashboard, planned",dashed=True))
# prefs up into dashboard
px=xs[5]+2*CW//3
A.append(arrow(px,R2,px,b1+1,"From your preferences into the dashboard"))
C.append(card(xs[0],R1,"aruodas.lt","Search result pages<br>/butu-nuoma/vilniuje/<br>59 pages, ~25 listings each"))
C.append(card(xs[1],R1,"Your Chrome tab","Claude in Chrome reads the pages you can see, paced, and keeps them in the tab"))
C.append(card(xs[2],R1,"Raw snapshot","raw_2026-12-10.txt<br>1,456 rows × 25 fields, one per listing"))
C.append(card(xs[3],R1,"score.py","Clean and flag → ridge model on log(rent) → value, spot effect, 400 m grid"))
C.append(card(xs[4],R1,"Datasets","listings · districts · model · grid<br>JSON files stored with the page"))
C.append(card(xs[5],R1,"Dashboard","Recomputes For you in your browser from the datasets and your settings","you"))
C.append(card(xs[0],R2,"Direct cloud fetch","Claude's server → 403 bot challenge. Not used, not bypassed","blocked"))
C.append(card(xs[3],R2,"Listing detail pages","Shortlist only, slowly: bills estimate, photos, description","planned"))
C.append(card(xs[4],R2,"Map tiles","REGIA topo · Esri imagery · OSM streets, downloaded once, z12–16","planned"))
C.append(card(xs[5],R2,"Your preferences","★ pin, € per km, era and floor penalties, filters. Saved for you"))
T=['<div style="position: absolute; left: 64px; top: 64px; font-family: \'Source Serif 4\', Georgia, serif; font-size: 34px; font-weight: 600; color: #141413">Where the data comes from</div>',
'<div style="position: absolute; left: 64px; top: 116px; width: 900px; font-size: 15px; line-height: 22px; color: #5e5d59">From the Aruodas search pages to the score you see. Weekly refresh repeats the top row; nothing is sent back to Aruodas.</div>',
'<div style="position: absolute; left: 64px; top: 760px; display: flex; gap: 28px; font-size: 13px; color: #3d3d3a"><span style="display: flex; align-items: center; gap: 8px"><span style="width: 28px; height: 0; border-top: 2px solid #8a8378"></span>live today</span><span style="display: flex; align-items: center; gap: 8px"><span style="width: 28px; height: 0; border-top: 2px dashed #8a8378"></span>planned</span><span style="display: flex; align-items: center; gap: 8px"><span style="width: 28px; height: 0; border-top: 2px dashed #b4501f"></span>blocked, not used</span></div>']
html=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Data provenance flow</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;family=Source+Serif+4:opsz,wght@8..60,600&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0}}
a{{color:#141413}}a:hover{{color:#000}}
</style>
</helmet>
<div style="position: relative; width: {W}px; height: 840px; background: #f6f4ee; font-family: Inter, system-ui, sans-serif; color: #141413">
{chr(10).join(A)}
{chr(10).join(C)}
{chr(10).join(T)}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":840}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
open('/home/user/mk/project/Provenance-Flow.dc.html','w').write(html)
