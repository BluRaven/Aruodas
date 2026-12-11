from ctx import *
import pickle, sys
sys.path.insert(0,'.')
from lib import RAW_HDR, RAW_ROW
B=pickle.load(open('/tmp/ctxB.pkl','rb'))
MONO="ui-monospace,Menlo,monospace"
def place(name,sub,thing_title,meta,code):
    return f'''<div style="flex:1 1 0;min-width:0;padding:12px;border-radius:14px;background:#202a24;border:1px solid #34463a;display:flex;flex-direction:column;gap:8px">
<span style="font-size:11px;letter-spacing:.05em;text-transform:uppercase;font-weight:600;color:#9cc7aa">{name}<br><span style="text-transform:none;letter-spacing:0;font-weight:400;color:{MUT}">{sub}</span></span>
<div style="padding:12px;border-radius:10px;background:{PANEL};border:1px solid {LINE};display:flex;flex-direction:column;gap:6px"><b style="font-size:14px">{thing_title}</b><span style="font-size:12px;line-height:17px;color:{MUT}">{meta}</span>
<pre style="margin:0;padding:8px;border-radius:6px;background:#141413;font:11px/1.5 {MONO};white-space:pre-wrap;word-break:break-all;color:{FG}">{E(code)}</pre></div></div>'''
def fn(name,where): return f'<div style="flex:0 0 92px;display:flex;flex-direction:column;align-items:center;gap:4px;text-align:center;font-size:11px;line-height:14px;color:{MUT}"><b style="color:{FG};font-size:12px">{name}</b><span>{where}</span><span aria-hidden="true" style="font-size:22px;color:{FG}">⟶</span></div>'
flow=f'''<div style="display:flex;align-items:center;gap:6px">
{place("aruodas.lt","their servers, not ours","Listing pages","HTML · 59 pages · ~25 listings each","Gabijos g., Pašilaičiai\n800 €/mėn. · 3 kamb. · 70 m²\n2/9 a. · 2014\naruodas.lt/4-654011/")}
{fn("fetch + read","in your Chrome tab")}
{place("Claude's work machine","temporary, until GitHub","Raw snapshot","raw_2026-12-10.txt · text, ; separated · 116 KB",RAW_ROW)}
{fn("score.py","Python, once per refresh")}
{place("This dashboard's files","kept on Claude's servers","listings.json + 3 more","JSON {{rows, meta}} · 1.27 MB · 45 columns",'{"id": "654011", "price": 800.0, "area": 70.0, "expected": 952, "value": 1.155, …}')}
{fn("fit calc","in your browser, + your settings")}
{place("Your browser","not stored","For you row","rebuilt on every change",'{"id": "654011", "fit": 1.058, "km_spot": 6.8, …}')}
</div>'''
cols=["id","address","price","area","floor","built","heating","bills","score"]
rows=[("aruodas.lt page",["4-654011","Gabijos g., Pašilaičiai","800 €/mėn.","70 m²","2/9","2014","centrinis kolektorinis","—","—"]),
("Raw snapshot",["654011","d=0;s=0","800","70","2;9","2014","K","uw= uc= ui=0","—"]),
("listings.json",['"654011"','"Gabijos g."',"800.0","70.0","2.0, 9.0","2014.0",'"central (collector)"','175 (estimate)',"value 1.155"]),
("For you row",['"654011"',"Gabijos g.","800","70","2/9","2014","central","175","fit 1.058"])]
th='<th scope="col" style="width:13%"><br></th>'+"".join(f'<th scope="col">{c}</th>' for c in cols)
tr="".join(f'<tr><th scope="row" style="color:{FG};font-weight:500">{s}</th>'+"".join(f'<td style="font-family:{MONO};font-size:12px">{E(v)}</td>' for v in r)+'</tr>' for s,r in rows)
tbl=f'<table class="t"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'
prov=f'''<section class="card" style="border:0;display:flex;flex-direction:column;gap:14px"><h2 style="margin:0;font-size:17px;font-weight:500">Where the numbers come from</h2>
<span style="font-size:13px;color:{MUT}">Green areas are places. White boxes are data, exactly as stored there. Arrows are the functions that change them.</span>{flow}</section>
<section class="card" style="border:0;display:flex;flex-direction:column;gap:10px"><h2 style="margin:0;font-size:17px;font-weight:500">One listing, field by field</h2>{tbl}
<span style="font-size:12px;color:{MUT}">Also taken: renovation year, project type, pets, minimum term, building type, days listed, 19 feature flags, 8 description keywords. Not taken: photos, description text, contact details.</span></section>'''
B.append(("Ctx-Provenance-tab.dc.html","Provenance tab",frame("Provenance tab in context",f'<div style="padding:8px">{title_row(True,"Provenance")}</div>'+hl("NEW","Provenance tab: data as things, functions as arrows, places as areas",prov),H=1150,src="files")))
import json
order=["Main.dc.html"]; boards={"Main.dc.html":{"x":0,"y":0,"w":1440,"h":3000,"title":"0 · As it is today (reference)"}}
pos=[(1520,0),(3040,0),(4560,0),(1520,1720),(3040,1720),(4560,1720),(6080,0),(6080,1720)]
letters="ABCDEFGH"
for i,(f,t,h) in enumerate(B):
    open('/home/user/dash/project/'+f,'w').write(h)
    import re
    H=int(re.search(r'"height":(\d+)',h).group(1))
    boards[f]={"x":pos[i][0],"y":pos[i][1],"w":1440,"h":H,"title":f"{letters[i]} · {t}"}; order.append(f)
c={"v":3,"createdOnFiles":{"v":1,"at":"2026-12-11T08:40:00Z"},"title":"Vilnius rent value map: full dashboard design","launch":{"view":"canvas"},"pages":[],"boards":boards,"order":order,
 "notes":{"k":{"x":0,"y":-420,"text":"Grey hatched = unchanged · blue CHANGED · orange NEW · grey SAME = existing Data feature kept","w":900,"fill":"gray","size":"l"}},"designSystems":[]}
json.dump(c,open('/home/user/dash/project/canvas.json','w'),ensure_ascii=False)
print([ (f,b['h']) for f,b in boards.items()])
