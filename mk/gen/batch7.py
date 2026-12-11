import sys,math; sys.path.insert(0,'.')
exec(open('batch6.py').read().split("V={}")[0])
PJ=json.load(open('/home/user/mk/maps/projA.json'))
TR=json.load(open('/home/user/aruodas/transit/transit.json'))['rows']
ST=json.load(open('/home/user/aruodas/transit/stops.json'))
def XY(lat,lng): return PJ['ax']*lng+PJ['bx'], PJ['ay']*math.log(math.tan(math.pi/4+math.radians(lat)/2))+PJ['by']
def tpath(line): return 'M'+' L'.join('%.1f %.1f'%XY(a,b) for a,b in line)
TCOL={'trol':'#d93025','bus':'#1a73e8','expressbus':'#188038','nightbus':'#5f6368'}
def tsvg(inner): return f'<svg viewBox="0 0 1280 800" preserveAspectRatio="xMidYMid slice" style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none">{inner}</svg>'
def lines_svg(mode='two',hi=None,minor=True):
    s=''
    rows=sorted(TR,key=lambda o:o['day_hr'])
    for o in rows:
        if o['cls']=='night': continue
        if o['cls']=='minor' and not minor: continue
        op=1
        if hi: op=1 if o['name'] in hi else .15
        if mode=='two':
            if o['cls']=='main': st=f'stroke="{TCOL[o["kind"]]}" stroke-width="3.2" opacity="{.85*op}"'
            else: st=f'stroke="#5f6368" stroke-width="1.3" stroke-dasharray="4 3" opacity="{.6*op}"'
        else:
            t=min(1,o['day_hr']/20); w=1+t*4.5
            c='#%02x%02x%02x'%(round(189-t*163),round(189-t*74),round(189+t*43))
            st=f'stroke="{c}" stroke-width="{w:.1f}" opacity="{.85*op}"'
        s+=''.join(f'<path d="{tpath(L)}" fill="none" {st} stroke-linecap="round" stroke-linejoin="round"/>' for L in o['lines'][:1])
    return tsvg(s)
def stops_svg():
    s=''
    for p in sorted(ST,key=lambda p:p['per_hr']):
        if p['per_hr']<3: continue
        x,y=XY(p['lat'],p['lng']); r=1.5+math.sqrt(p['per_hr'])*0.9
        s+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#1a73e8" fill-opacity=".55" stroke="#fff" stroke-width=".8"/>'
    return tsvg(s)
def tmap(over,h=600,shade=False,dots=True,menu=False):
    m=mapview("A",h=h,shade=shade,dots=dots,popup=over+gm("Street map",menu,lay=(0,1,0,0,0,0)))
    return m
LEG2=f'<div style="display:flex;gap:16px;font-size:12px;color:{MUT};margin-top:8px;align-items:center"><span style="display:inline-flex;gap:6px;align-items:center"><span style="width:26px;height:4px;background:#d93025"></span>Trolleybus, main</span><span style="display:inline-flex;gap:6px;align-items:center"><span style="width:26px;height:4px;background:#1a73e8"></span>Bus, main</span><span style="display:inline-flex;gap:6px;align-items:center"><span style="width:26px;height:4px;background:#188038"></span>Express bus</span><span style="display:inline-flex;gap:6px;align-items:center"><span style="width:26px;border-top:2px dashed #5f6368"></span>Minor line (every 20+ min)</span></div>'
main=[o for o in TR if o['cls']=='main']; minor=[o for o in TR if o['cls']=='minor']
def menu_card(extra_rows):
    return pop("top:12px;right:66px;width:300px",f'<b>Show on map</b><div style="margin-top:8px;display:flex;flex-direction:column;gap:7px">'+''.join(f'<label style="display:flex;gap:8px;align-items:center"><input type="checkbox"{" checked" if c else ""}>{t}</label>' for t,c in extra_rows)+'</div>')
listing=pop("left:47%;top:30%;width:250px",'<b>Tauro g.</b> · €799 · 45 m²<div style="color:#5f6368;margin-top:4px">For you 1.13 · worth €920</div><div style="margin-top:6px;border-top:1px solid #eee;padding-top:6px">🚌 Main stop 180 m · <b>Tauro st.</b><br>Lines 2, 3, 4, 17 · a bus every 2 min</div>')
T=[]
T.append(("TR1 · Main lines bold, minor lines thin dashed (recommended)","Layer menu gets ‘Bus & trolleybus lines’; colour = vehicle, style = main vs minor",
  card("Map",filt2+tmap(lines_svg()+menu_card([("Listings",1),("Bus & trolleybus lines",1),("  …include minor lines",1),("Grocery stores",0)]))+LEG2+S(f"{len(main)} main lines (a bus at least every 20 min each way, 07–19 on a weekday), {len(minor)} minor lines. From the city's timetable, 1 Dec 2026."))))
T.append(("TR2 · Main lines only, plus nearest-stop line in each listing card","Minor lines hidden by default; listing popup tells how close the nearest main stop is",
  card("Map",filt2+tmap(lines_svg(minor=False)+listing)+LEG2)))
T.append(("TR3 · One scale: line width and colour by how often it runs","No two classes: thick dark = every few minutes, thin pale = rare",
  card("Map",filt2+tmap(lines_svg('freq'))+f'<div style="display:flex;gap:10px;align-items:center;font-size:12px;color:{MUT};margin-top:8px">Every 60 min<span style="width:200px;height:8px;border-radius:4px;background:linear-gradient(90deg,#bdbdbd,#1a73e8)"></span>every 3 min</div>')))
T.append(("TR4 · Stops instead of lines, sized by buses per hour","Shows where transit is actually good; lines stay off",
  card("Map",filt2+tmap(stops_svg())+S("Each dot is a stop; bigger = more departures per hour on a weekday daytime. Stops with fewer than 3 an hour are hidden."))))
hl_set={'2','17'}
side=f'<div style="border:1px solid {LINE};border-radius:10px;padding:10px;font-size:12.5px"><b style="font-size:15px;color:#d93025">Trolleybus 2</b><div style="color:{MUT}">Saulėtekis – Žygimantų g. – Stotis</div><div style="margin-top:6px">Every 6 min each way · 9.9 km · main line</div><div style="margin-top:10px"><b style="font-size:15px;color:#d93025">Trolleybus 17</b><div style="color:{MUT}">Žirmūnai – Naujininkai</div><div style="margin-top:6px">Every 9 min each way · 10.4 km · main line</div></div><div style="margin-top:10px;color:{MUT}">Listings within 400 m of these lines: 212</div></div>'
T.append(("TR5 · Click a line or listing to highlight its lines","Everything else dims; a side card gives the route, how often and its length",
  card("Map",filt2+f'<div style="display:grid;grid-template-columns:1fr 300px;gap:12px">{tmap(lines_svg(hi=hl_set))}{side}</div>')))
made=[]
c=json.load(open(OUT+'canvas.json'))
y=35700+400
for i,(t,tg,cc) in enumerate(T):
    fn=f'BF-Transit-{i+1}.dc.html'
    h=frame(t,WF_HEAD+WF_PREFS+hl("NEW",tg,cc)+WF_BEST,H=1400)
    h=h.replace('7d3e24d084ad5dab3c61473180826dc4','38f13c85600c7e1e1984b574f2bcf544').replace('e5c7828ddca0d14446eb34c1b3e7f3a1','3a7bb0935191ece1debf020eff65c926')
    open(OUT+fn,'w').write(h); made.append(fn)
    c['boards'][fn]={"h":1400,"is_interactive":True,"title":t,"w":1440,"x":-7319+i*1520,"y":y}
    if fn not in c['order']: c['order'].append(fn)
c['notes']['bf_Transit']={"kind":"title1","maxW":7000,"text":"Bus & trolleybus lines: main vs minor (TR1–TR5)","w":240,"x":-7319,"y":y-260}
if 'bf_Transit' not in c['noteOrder']: c['noteOrder'].append('bf_Transit')
open(OUT+'canvas.json','w').write(json.dumps(c,indent=2,ensure_ascii=False)); print(made)
