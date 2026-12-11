from dash import *
bands=[(f"€{b['band']} ({b['n']})",round(b['v'],2)) for b in BANDS]
nice=lambda f:{'km_0_3':'per km, 0–3 km out','km_3_7':'per km, 3–7 km out','km_7plus':'per km, beyond 7 km'}.get(f,f.replace('era:','built ').replace('heat:','heating: ').replace('_',' '))
eff=[(nice(m['feature']),m['effect_pct']) for m in sorted([m for m in MOD if m['feature']!='log_area'],key=lambda m:-m['effect_pct'])]
take="A standard flat rents for about €19.7/m² at the dearest spot (Senamiestis) and €9.8/m² at the cheapest spot within 6 km. 262 listings score 1.20 or better for you with the current settings."
prefs=f'''<section class="card" id="prefs">{H2("Your preferences",2)}
<div style="display:flex;flex-wrap:wrap;gap:12px;align-items:flex-end">
<div class="lbl">My spot<span style="display:flex;gap:6px"><button type="button" class="btn">Set on map</button><button type="button" class="btn">Use city centre</button></span></div>
<label class="lbl">Free distance, km<input class="in" value="3"></label><label class="lbl">€ a month per extra km<input class="in" value="25"></label>
<label class="lbl">Soviet-era block penalty %<input class="in" value="15"></label><label class="lbl">Ground floor penalty %<input class="in" value="5"></label></div>
<div style="display:flex;flex-wrap:wrap;gap:12px;align-items:flex-end;margin-top:12px">
<label class="lbl">Max rent €<input class="in" placeholder="any"></label><label class="lbl">Min m²<input class="in" value="25"></label><label class="lbl">Min rooms<input class="in" placeholder="any"></label>
<label class="lbl">District<select class="in" style="width:160px"><option>All districts</option></select></label>
<label style="display:flex;gap:6px;align-items:center;font-size:13px"><input type="checkbox" checked>Hide likely rooms, co-living and hostels</label>
<label style="display:flex;gap:6px;align-items:center;font-size:13px"><input type="checkbox" checked>Hide flagged</label></div></section>'''
def maprow(extra=""):
    return f'''<div style="display:flex;flex-wrap:wrap;gap:12px;align-items:flex-end;margin-bottom:10px">
<label class="lbl">Shade by<select class="in" style="width:250px"><option>Local rent per m² (standard flat)</option></select></label>
{"".join(f'<label style="display:flex;gap:6px;align-items:center;font-size:13px"><input type="checkbox"{" checked" if c else ""}>{t}</label>' for t,c in [("Listings",1),("District outlines",1),("District names",1),("Rings from centre",1),("Rings around my spot",0),("Shading",1)])}
<span style="display:flex;gap:4px"><button type="button" class="btn" aria-label="Zoom in">+</button><button type="button" class="btn" aria-label="Zoom out">−</button><button type="button" class="btn">Reset view</button></span>{extra}</div>'''
asis=header()+f'''<div style="padding:28px 32px;display:flex;flex-direction:column;gap:20px">
<header><h1 style="margin:0;font-family:'Source Serif 4',Georgia,serif;font-weight:500;font-size:30px;display:flex;align-items:center;gap:10px">Vilnius rent value map <button type="button" class="btn" style="height:26px;font-size:12px">Take the tour</button></h1>
<p style="margin:6px 0 0;max-width:70ch;color:{MUT};font-size:14px;line-height:21px">{take}</p></header>
{prefs}
<section class="card" id="map-card">{H2("Map",3)}{maprow()}
<div style="position:relative;height:560px;border-radius:8px;overflow:hidden;background:{BG}">{mapsvg(1310,560)}</div>
<div style="display:flex;gap:8px;align-items:center;font-size:12px;color:{MUT};margin-top:8px"><span>€8.9/m²</span><span style="width:160px;height:10px;border-radius:3px;background:linear-gradient(90deg,#ffeda0,#fd8d3c,#bd0026)"></span><span>€19.7/m²</span><span>Dots: red = poor for you, green = good for you. ★ = your spot</span></div></section>
<section class="card" id="outliers">{H2("Best for you right now",4)}<div style="overflow-x:auto">{best_table(14)}</div>
<p style="margin:10px 0 0;font-size:12px;color:{MUT}">1,309 listings match your filters; showing 80. Click a column heading to sort. <b style="color:{BAD}">(66 more rows continue below in the real page)</b></p></section>
<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px">
<section class="card">{H2("Does value rise with price?",5)}{hbars(bands,1,150,600)}</section>
<section class="card">{H2("What each feature is worth",5)}{hbars(eff,0,170,600)}</section></div>
<section class="card" id="district-card">{H2("Districts",6)}{dist_table(12)}<p style="margin:10px 0 0;font-size:12px;color:{BAD}">(36 more rows continue below in the real page)</p></section>
</div>'''
open(OUT+'Main.dc.html','w').write(doc("Dashboard as it is today",1440,3300,asis))
print('main ok')
