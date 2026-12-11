import sys; sys.path.insert(0,'.')
from lib import *
OUTD='/home/user/mk/project/'
BG="#1a1a19";PANEL="#232322";LINE="#3a3a37";FG="#ececea";MUT="#a3a19a"
def chip(t,m): return f'<div style="flex:1 1 0;min-width:0;padding:14px;border-radius:10px;background:{PANEL};border:1px solid {LINE};border-top:3px solid #6fa8dc;display:flex;flex-direction:column;gap:4px"><b style="font-size:14px;color:{FG}">{t}</b><span style="font-size:12px;line-height:17px;color:{MUT}">{m}</span></div>'
def fn(t): return f'<div style="flex:0 0 96px;display:flex;flex-direction:column;align-items:center;gap:4px;font-size:11px;line-height:14px;color:{MUT};text-align:center"><span>{t}</span><span aria-hidden="true" style="font-size:18px;color:{FG}">→</span></div>'
flow="".join([chip("Listing pages","aruodas.lt · HTML · not ours"),fn("fetch + read<br>in your Chrome tab"),chip("Raw snapshot","text, ; separated · 116 KB · work machine"),fn("score.py"),chip("4 datasets","JSON · 1.6 MB · kept with this dashboard"),fn("fit calc<br>+ your settings"),chip("For you rows","in your browser · not stored")])
stages=["aruodas.lt page","Raw snapshot","listings.json","For you row"]
vals=[["Gabijos g., Pašilaičiai","800 €/mėn.","70 m²","2 / 9","2014","—"],["d=0;s=0","800","70","2;9","2014","—"],['"Gabijos g."',"800.0","70.0","2.0, 9.0","2014.0","value 1.155"],["Gabijos g.","800","70","2 / 9","2014","fit 1.058"]]
cols=["address","price","area","floor","built","score"]
th="".join(f'<th style="padding:8px 10px;text-align:left;font-size:12px;color:{MUT};border-bottom:1px solid {LINE}">{c}</th>' for c in cols)
tr="".join(f'<tr><th scope="row" style="padding:8px 10px;text-align:left;font-size:13px;color:{FG};border-bottom:1px solid {LINE};white-space:nowrap">{s}</th>'+"".join(f'<td style="padding:8px 10px;font-family:{MONO};font-size:12px;color:{FG};border-bottom:1px solid {LINE}">{esc(v)}</td>' for v in r)+'</tr>' for s,r in zip(stages,vals))
src=[("Local rent surface","11h ago"),("Vilnius rental listings, scored","11h ago"),("Vilnius districts","11h ago"),("Price model effects","11h ago")]
srcs="".join(f'<div style="display:flex;justify-content:space-between;padding:10px 0;font-size:14px;color:{FG};border-bottom:1px solid {LINE}"><span>{a}</span><span style="color:{MUT}">{b}</span></div>' for a,b in src)
body=f'''<div style="display:flex;flex-direction:column;width:1440px;min-height:1000px;background:{BG};font-family:Inter,system-ui,sans-serif;color:{FG}">
<div style="height:56px;display:flex;align-items:center;gap:20px;padding:0 20px;border-bottom:1px solid {LINE}"><span style="font-size:14px;color:{MUT}">Updated 11 hours ago</span><div style="flex:1"></div>
<button type="button" aria-label="Filters" style="width:36px;height:36px;border:0;border-radius:8px;background:transparent;color:{FG}"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/></svg></button>
<button type="button" aria-label="Sources, 4" style="height:36px;padding:0 8px;border:0;border-radius:8px;background:#34342f;color:{FG};font:500 12px Inter">▤ 4</button>
<button type="button" style="height:36px;padding:0 14px;border:0;border-radius:8px;background:transparent;color:{FG};font:500 14px Inter">Share</button></div>
<div style="display:flex;flex:1">
<div style="flex:1;min-width:0;padding:32px 40px;display:flex;flex-direction:column;gap:24px">
<div style="display:flex;align-items:center;gap:16px"><h1 style="margin:0;font-family:'Source Serif 4',Georgia,serif;font-size:30px;font-weight:600">Vilnius rent value map</h1>
<nav aria-label="Pages" style="display:flex;gap:4px;padding:4px;background:#2c2c2a;border-radius:20px"><a href="Main.dc.html" style="padding:7px 14px;border-radius:16px;font-size:13px;color:{MUT};text-decoration:none">Map</a><a href="Main.dc.html" style="padding:7px 14px;border-radius:16px;font-size:13px;color:{MUT};text-decoration:none">Listings</a><a href="Prov-J-Tab.dc.html" style="padding:7px 14px;border-radius:16px;font-size:13px;background:{FG};color:{BG};text-decoration:none">Provenance</a></nav></div>
<section style="display:flex;flex-direction:column;gap:12px"><h2 style="margin:0;font-size:17px">Where the numbers come from</h2><div style="display:flex;align-items:center;gap:6px">{flow}</div></section>
<section style="display:flex;flex-direction:column;gap:10px"><h2 style="margin:0;font-size:17px">One listing at each step, exactly as stored</h2>
<div style="border:1px solid {LINE};border-radius:10px;overflow:hidden;background:{PANEL}"><table style="border-collapse:collapse;width:100%"><thead><tr><th style="border-bottom:1px solid {LINE}"></th>{th}</tr></thead><tbody>{tr}</tbody></table></div>
<a href="Prov-H-Fields.dc.html" style="font-size:13px;color:#8ab4f8">All 25 fields, step by step</a></section>
<section style="display:flex;flex-direction:column;gap:8px;padding:16px;border-radius:10px;border:1px dashed {LINE}"><b style="font-size:14px">Every number also shows its own source</b><span style="font-size:13px;line-height:19px;color:{MUT}">Click any value on the dashboard to open its formula and file in Sources. This tab explains what happens before those files exist.</span></section>
</div>
<aside aria-label="Sources" style="flex:0 0 340px;border-left:1px solid {LINE};padding:16px 20px;display:flex;flex-direction:column;gap:6px">
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px"><b style="font-size:16px">Sources</b><span style="color:{MUT}">ⓘ ✕</span></div>
<b style="font-size:14px">Files</b>{srcs}
<b style="font-size:14px;margin-top:14px">Calculations</b>
<div style="display:flex;justify-content:space-between;padding:10px 0;font-size:14px"><span>Listings scored for you</span><span style="color:{MUT}">1,309 rows</span></div>
<div style="display:flex;justify-content:space-between;padding:10px 0;font-size:14px"><span>Value score by rent band</span><span style="color:{MUT}">9 rows</span></div>
</aside></div></div>'''
html=page("Provenance tab, dark",1440,1000,"").replace('<div style="position: relative; width: 1440px; height: 1000px; background: #faf9f5; font-family: Inter, system-ui, sans-serif; color: #141413">\n\n</div>',body)
open(OUTD+'Prov-J-Tab.dc.html','w').write(html)
print('J ok')
