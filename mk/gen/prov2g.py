import sys; sys.path.insert(0,'.')
from lib import *
OUTD='/home/user/mk/project/'
# ---------------- G: where it lives (swimlanes)
W,H=1760,1060
A=[];T=[];L=[]
lanes=[(200,"Aruodas.lt · their website","not ours"),(460,"Your browser","the Chrome tab used for scraping, and this dashboard page"),(720,"This artifact · files stored with it","kept with the dashboard, listed under Sources")]
for y,n,s in lanes:
    a,l=area(64,y,W-128,230,n,s,fill="#f0ede6"); A.append(a); L.append(l)
cw,ch=240,150
c=[160,464,768,1072,1376]
def ty_(lane): return lanes[lane][0]+60
def box(col,lane,t,m): T.append(thing(c[col],ty_(lane),cw,ch,t,m))
box(0,0,"Aruodas search results: Vilnius flats for rent","59 result pages")
box(1,1,"Scrape in progress","kept in the Chrome tab until the last page is read")
box(2,2,"Aruodas scrape, as saved","one line per listing")
box(3,2,"Scored listings, districts, rent surface, model","four tables made by score.py")
box(4,1,"Your for-you list","rebuilt on every change")
box(4,2,"Your preferences","pin, € per km, penalties, filters")
yb=lambda lane: ty_(lane)+ch; ym=lambda lane: ty_(lane)+ch//2
# a1 listing -> tab storage
x=c[0]+cw//2; A.append(arrow(x,yb(0),x,ym(1),None,head=False)); A.append(arrow(x,ym(1),c[1]-1,ym(1),"From Aruodas to the scrape in progress, read in your Chrome tab"))
L.append(label(x+12,yb(0)+20,150,"read page<br>by page").replace("text-align: center","text-align: left"))
x=c[1]+cw//2; A.append(arrow(x,yb(1),x,ym(2),None,head=False)); A.append(arrow(x,ym(2),c[2]-1,ym(2),"From the scrape in progress to the saved scrape"))
L.append(label(x+12,yb(1)+20,150,"copied into<br>this artifact").replace("text-align: center","text-align: left"))
A.append(arrow(c[2]+cw,ym(2),c[3]-1,ym(2),"From the saved scrape to the four tables, by score.py"))
L.append(label(c[2]+cw+2,ym(2)-44,60,"<b>score<br>.py</b>"))
x=c[3]+2*cw//3; A.append(arrow(x,ty_(2),x,ym(1),None,head=False)); A.append(arrow(x,ym(1),c[4]-1,ym(1),"From the scored listings to your for-you list"))
L.append(label(x+10,ym(1)-28,100,"your preferences<br>applied").replace("text-align: center","text-align: left"))
x=c[4]+cw//2; A.append(arrow(x,ty_(2),x,yb(1)+1,"From your settings into the fit calc"))
L.append(head("Where each piece of data lives","Rows are places. Boxes are data. Arrows are the steps that move or change them.",W))
open(OUTD+'Prov-G-Where.dc.html','w').write(page("Where data lives",W,H,"\n".join(A+T+L)))
print('FG ok')
