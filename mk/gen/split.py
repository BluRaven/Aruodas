import sys; sys.path.insert(0,'.')
exec(open('backfill.py').read().split("order=['Worth'")[0])
rs=top[:9]
def lrow(r,hot=False): return f'<tr style="{"background:rgba(26,115,232,.14)" if hot else ""}"><td style="padding:6px 8px;color:{GOOD};text-align:right">{r["fit"]:.2f}</td><td style="padding:6px 8px">{r["street"]}<span style="display:block;font-size:11px;color:{MUT}">{r["district"]} · {r["rooms"]:.0f} rooms · built {r["year"] or "?"}</span></td><td style="padding:6px 8px;text-align:right">{r["price"]:.0f}</td><td style="padding:6px 8px;text-align:right">{r["area"]:.0f}</td><td style="padding:6px 8px;text-align:right;color:{GOOD}">{sg(r["wy"]-r["price"])}</td></tr>'
lt=f'<table style="width:100%;border-collapse:collapse;font-size:12.5px"><thead><tr>'+''.join(f'<th style="padding:6px 8px;color:{MUT};font-weight:500;text-align:{a};border-bottom:1px solid {LINE}">{t}</th>' for t,a in [("For you","right"),("Street","left"),("Rent €","right"),("m²","right"),("Under worth €","right")])+'</tr></thead><tbody>'+''.join(lrow(r,i==2) for i,r in enumerate(rs))+'</tbody></table>'
hotdot=pop("left:52%;top:44%;width:auto;padding:0;background:transparent;box-shadow:none",'<span style="display:block;width:18px;height:18px;border-radius:50%;background:#1a9850;border:3px solid #1a73e8"></span>')
filt=f'<div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px">'+''.join(pill(t) for t in ["Rent € from 400 – to 900","Rooms from 2 – to any","Size m² from 35 – to any","For you from 1.10","Built any year"])+'</div>'
s1=card("Map",filt+f'<div style="display:grid;grid-template-columns:1fr 390px;gap:12px"><div>{mapbox(560,hotdot+gm("Street map"))}</div><div><div style="display:flex;gap:8px;font-size:12.5px;color:{MUT};margin-bottom:6px"><b style="color:{FG}">Listings</b> best 60 of 214 <span style="flex:1"></span>☑ Only what the map shows</div><div style="border:1px solid {LINE};border-radius:8px;height:520px;overflow:hidden">{lt}</div></div></div>')
cards=''.join(f'<div style="display:flex;gap:10px;border:1px solid {LINE};border-radius:10px;padding:8px;{"outline:2px solid #1a73e8" if i==1 else ""}"><div style="width:96px;height:72px;border-radius:6px;background:repeating-linear-gradient(45deg,#e8eaed 0 6px,#f1f3f4 6px 12px)"></div><div style="flex:1;font-size:12.5px"><b>€{r["price"]:.0f}</b> <span style="color:{MUT}">· {r["area"]:.0f} m² · {r["rooms"]:.0f} r</span><div>{r["street"]}, {r["district"]}</div><div style="color:{GOOD}">For you {r["fit"]:.2f} · {sg(r["wy"]-r["price"])} under worth</div></div></div>' for i,r in enumerate(rs[:6]))
s2=card("Map",filt+f'<div style="display:grid;grid-template-columns:440px 1fr;gap:12px"><div style="display:flex;flex-direction:column;gap:8px">{cards}</div><div>{mapbox(600,hotdot+gm("Street map"))}</div></div>'+S("Property-site style: cards on the left (photo slot ready for when detail pages are read), map on the right."))
s3=card("Map",filt+f'<div style="display:flex;gap:4px;margin-bottom:8px">{btn("Map")}{btn("Split",True)}{btn("List")}</div><div style="position:relative">{mapbox(600,hotdot+gm("Street map"))}<div style="position:absolute;left:0;right:0;bottom:0;height:250px;background:{PANEL};border-top:1px solid {LINE};border-radius:12px 12px 0 0;padding:8px 12px;overflow:hidden"><div style="width:40px;height:4px;border-radius:2px;background:{LINE};margin:0 auto 6px"></div><div style="font-size:12.5px;color:{MUT};margin-bottom:4px">214 listings in this view · drag up for more</div>{lt}</div></div>'+S("A drawer over the bottom of the map; Map / Split / List switches the layout. Works on a phone too."))
made=[]
for i,(t,tg,c) in enumerate([("SL1 · List to the right of the map, linked (built live)","List beside the map: same filters, follows the view, hover links row and dot",s1),("SL2 · Cards on the left, map on the right","Property-site layout with a card per listing",s2),("SL3 · Drawer over the map + Map / Split / List switch","List slides up over the map",s3)]):
    fn=f'BF-Split-{i+1}.dc.html'
    h=frame(t,WF_HEAD+WF_PREFS+hl("CHANGED" if i==0 else "NEW",tg,c)+WF_BEST,H=1400)
    h=h.replace('7d3e24d084ad5dab3c61473180826dc4','38f13c85600c7e1e1984b574f2bcf544').replace('e5c7828ddca0d14446eb34c1b3e7f3a1','3a7bb0935191ece1debf020eff65c926')
    open(OUT+fn,'w').write(h); made.append((fn,t))
import json
c=json.load(open(OUT+'canvas.json'))
y=15400+6*1800
for j,(fn,t) in enumerate(made):
    c['boards'][fn]={"h":1400,"is_interactive":True,"title":t,"w":1440,"x":-7319+j*1520,"y":y}
    if fn not in c['order']: c['order'].append(fn)
c['notes']['bf_Split']={"kind":"title1","maxW":4400,"text":"List beside the map, sharing the same filters (SL1–SL3)","w":240,"x":-7319,"y":y-260}
if 'bf_Split' not in c['noteOrder']: c['noteOrder'].append('bf_Split')
open(OUT+'canvas.json','w').write(json.dumps(c,indent=2,ensure_ascii=False)); print(made)
