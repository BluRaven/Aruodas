import sys; sys.path.insert(0,'.')
from lib import *
OUTD='/home/user/mk/project/'
# ---------------- F: things across places
W,H=2240,1000
A=[];T=[];L=[]
xs=[96,656,1216,1776]; tw,th=420,620; ty=280
areas=[("aruodas.lt","their servers · not ours"),("Claude's work machine","temporary disk, ~30 days, until the GitHub repo"),("Dashboard storage on Claude's servers","files attached to the dashboard, kept"),("Your browser","the open dashboard page")]
for i,(n,s) in enumerate(areas):
    a,l=area(xs[i]-32,200,tw+64,740,n,s); A.append(a); L.append(l)
T.append(thing(xs[0],ty,tw,th,"Listing on the search page","HTML page aruodas.lt/butu-nuoma/vilniuje/?page=N · 59 pages · ~25 listings each · 1,456 listings on 10 Dec 2026",
 "What one listing row says (summary of the rendered row):\n\nGabijos g., Pašilaičiai\n800 €/mėn. · 3 kamb. · 70 m²\n2 aukštas iš 9 · statyba 2014\nšildymas: centrinis kolektorinis\nlink: aruodas.lt/4-654011/\n\n[exact HTML of one row: captured at the next refresh]",12))
T.append(thing(xs[1],ty,tw,th,"Raw snapshot","raw_2026-12-10.txt · plain text, UTF-8 · 116 KB · line 1 = district list, line 2 = street list, then 1 line per listing, 25 fields split by ;",
 "D:Pašilaičiai|Lazdynai|Baltupiai|…\nS:Gabijos g.|Architektų g.|…\n\nfields:\n"+RAW_HDR+"\n\nlisting 654011, exactly:\n"+RAW_ROW+"\n\nd=0 → Pašilaičiai, s=0 → Gabijos g., heat K = central (collector)",11))
T.append(thing(xs[2],ty,tw,th,"Dataset: listings.json","JSON {rows, meta} · 1.27 MB · 1,456 rows × 45 columns · meta holds score.py's code, the input and the model fit. Three more files: districts, grid, model.",JSON_ROW,10))
T.append(thing(xs[3],ty,tw,th,"Your “For you” row","Not stored. Worked out in your browser each time the page opens or a setting changes, from listings.json + your settings (saved in the dashboard's database).",
 FIT_ROW+"\n\nyour settings:\n{\"pin_lat\": 54.686, \"pin_lng\": 25.287, \"free_km\": 3, \"eur_km\": 25, \"soviet_pct\": 15, \"ground_pct\": 5, \"min_m2\": 25, \"hide_rooms\": true}\n\n(800 → 0.85× if Soviet-era; 6.8 km − 3 free = 3.8 km × €25 = €95)",11))
fn=[("fetch + read","in your Chrome tab (Claude in Chrome), then copied out"),("score.py","clean, model, score · Python on the work machine"),("fit calc","+ your settings · runs in your browser")]
ay=590
for i,(a,b) in enumerate(fn):
    x1=xs[i]+tw; x2=xs[i+1]-1
    A.append(arrow(x1,ay,x2,ay,f"From {['the listing','the raw snapshot','listings.json'][i]} to {['the raw snapshot','listings.json','your For you row'][i]}, by {a}"))
    L.append(label((x1+x2)//2-62,ay-104,124,f"<b>{a}</b><br>{b}"))
L.append(head("One listing's journey: data, and what changes it","Boxes are data, exactly as stored. Arrows are functions. Shaded areas are where the data lives.",W))
open(OUTD+'Prov-F-Journey.dc.html','w').write(page("One listing's journey",W,H,"\n".join(A+T+L)))
# ---------------- G: where it lives (swimlanes)
W,H=1760,1060
A=[];T=[];L=[]
lanes=[(200,"Outside · not ours","aruodas.lt, geoportal.lt, Esri"),(460,"Your browser","Chrome tab and the open dashboard"),(720,"Claude's cloud","work machine (temporary) and dashboard storage (kept)")]
for y,n,s in lanes:
    a,l=area(64,y,W-128,230,n,s,fill="#f0ede6"); A.append(a); L.append(l)
cw,ch=240,150
c=[160,464,768,1072,1376]
def ty_(lane): return lanes[lane][0]+60
def box(col,lane,t,m): T.append(thing(c[col],ty_(lane),cw,ch,t,m))
box(0,0,"Listing pages","HTML · 59 pages · Aruodas's servers")
box(1,1,"Tab storage","aru_all in your tab · ~1,456 rows · until you clear it")
box(2,2,"Raw snapshot","raw_2026-12-10.txt · 116 KB · work machine, ~30 days")
box(3,2,"Datasets","4 JSON files + map tiles · 1.6 MB data · kept with the dashboard")
box(3,0,"Map tiles","geoportal.lt state map, Esri imagery · JPEG")
box(4,1,"For you rows","in the page's memory · rebuilt on every change")
box(4,2,"Your settings","pin, € per km, penalties, filters · dashboard database")
yb=lambda lane: ty_(lane)+ch; ym=lambda lane: ty_(lane)+ch//2
# a1 listing -> tab storage
x=c[0]+cw//2; A.append(arrow(x,yb(0),x,ym(1),None,head=False)); A.append(arrow(x,ym(1),c[1]-1,ym(1),"From listing pages to tab storage: fetch and read in your Chrome tab"))
L.append(label(x+12,yb(0)+20,150,"fetch + read<br>(tab script)").replace("text-align: center","text-align: left"))
x=c[1]+cw//2; A.append(arrow(x,yb(1),x,ym(2),None,head=False)); A.append(arrow(x,ym(2),c[2]-1,ym(2),"From tab storage to the raw snapshot: copied out in 5 chunks"))
L.append(label(x+12,yb(1)+20,150,"copy out<br>(5 chunks)").replace("text-align: center","text-align: left"))
A.append(arrow(c[2]+cw,ym(2),c[3]-1,ym(2),"From the raw snapshot to the datasets, by score.py"))
L.append(label(c[2]+cw+2,ym(2)-44,60,"<b>score<br>.py</b>"))
x=c[3]+cw//3; A.append(arrow(x,yb(0),x,ty_(2)-1,"From map tiles to the datasets, by fetch.py and stitching",dashed=True))
L.append(label(x+12,yb(0)+20,110,"fetch.py<br>+ stitch").replace("text-align: center","text-align: left"))
x=c[3]+2*cw//3; A.append(arrow(x,ty_(2),x,ym(1),None,head=False)); A.append(arrow(x,ym(1),c[4]-1,ym(1),"From the datasets to your For you rows, by the fit calc"))
L.append(label(x+10,ym(1)-28,100,"fit calc").replace("text-align: center","text-align: left"))
x=c[4]+cw//2; A.append(arrow(x,ty_(2),x,yb(1)+1,"From your settings into the fit calc"))
L.append(head("Where each piece of data lives","Rows are places. Boxes are data with their format, size and how long they last. Arrows are the functions that move or change them. Dashed: planned.",W))
open(OUTD+'Prov-G-Where.dc.html','w').write(page("Where data lives",W,H,"\n".join(A+T+L)))
print('FG ok')
