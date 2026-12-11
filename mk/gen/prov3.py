import sys, json; sys.path.insert(0,'.')
from lib import *
OUTD='/home/user/mk/project/'
# ---------------- H: field lineage table (fields as columns, stages as rows)
cols=["id","address","coordinates","rooms","area","floor","built","heating","price","deposit","bills","expected","value","For you"]
rows=[
("aruodas.lt page","as the row shows it",["link 4-654011","Gabijos g., Pašilaičiai","map pin","3 kamb.","70 m²","2 / 9","2014","centrinis kolektorinis","800 €/mėn.","800 €","not on list page","—","—","—"]),
("Raw snapshot","raw_2026-12-10.txt, ; separated",["654011","d=0 · s=0","54.73624;25.22560","3","70","2;9","2014","K","800","800","uw= uc= ui=0","—","—","—"]),
("listings.json","dataset row, JSON",['"654011"','"Pašilaičiai", "Gabijos g."',"54.73624, 25.2256","3.0","70.0","2.0, 9.0","2014.0",'"central (collector)"',"800.0","800.0",'"unknown", util_est 175',"952","1.155","—"]),
("Your For-you row","in the browser, defaults",['"654011"',"Pašilaičiai","6.8 km from ★","3","70","2 / 9","2014","central","800","—","175","952","1.155","1.058"]),
]
th="".join(f'<th style="padding:10px 12px;text-align:left;font-size:12px;font-weight:600;color:#5e5d59;border-bottom:1px solid #d6d2c4;white-space:nowrap">{esc(c)}</th>' for c in cols)
trs=""
for s,sub,vals in rows:
    tds="".join(f'<td style="padding:10px 12px;font-family:{MONO};font-size:12px;line-height:17px;color:#141413;border-bottom:1px solid #ece9e1;vertical-align:top">{esc(v)}</td>' for v in vals)
    trs+=f'<tr><th scope="row" style="padding:10px 12px;text-align:left;vertical-align:top;border-bottom:1px solid #ece9e1;min-width:150px"><b style="display:block;font-size:14px">{esc(s)}</b><span style="font-size:12px;font-weight:400;color:#5e5d59">{esc(sub)}</span></th>{tds}</tr>'
body=f'''<div style="position:absolute;left:64px;top:56px;right:64px;display:flex;flex-direction:column;gap:20px">
<h1 style="margin:0;font-family:'Source Serif 4',Georgia,serif;font-size:34px;line-height:42px;font-weight:600">Every field, exactly as it is at each step</h1>
<p style="margin:0;font-size:15px;line-height:22px;color:#5e5d59;max-width:900px">Fields are columns, steps are rows. One real listing, 654011 on Gabijos g. Read down a column to see how a value changes. Read across a row to see the data as it is stored at that step.</p>
<div style="overflow-x:auto;background:#fff;border:1px solid #e5e2da;border-radius:10px"><table style="border-collapse:collapse;width:100%"><thead><tr><th style="padding:10px 12px;border-bottom:1px solid #d6d2c4"></th>{th}</tr></thead><tbody>{trs}</tbody></table></div>
<p style="margin:0;font-size:13px;line-height:20px;color:#5e5d59">Also taken per listing, not shown: renovation year, project type, pets, minimum term, building type, days listed, 19 feature flags (furnished, dishwasher, washer, aircon, balcony, parking, storage, high ceilings, floor heating, internet, fireplace, bathtub, closed yard, security, separate entrance, two levels, open kitchen, lift, recuperation) and 8 description keywords. <b style="color:#141413">Not taken:</b> photos, description text, the advertiser's name or phone.</p>
</div>'''
open(OUTD+'Prov-H-Fields.dc.html','w').write(page("Field lineage",1760,640,body))
# ---------------- I: one to many, datasets catalogue
W,H=1760,1120
A=[];T=[];L=[]
T.append(thing(704,200,352,150,"Raw snapshot","raw_2026-12-10.txt · 1,456 rows × 25 fields · 116 KB"))
A.append(arrow(880,350,880,430,None,head=False))
L.append(label(892,370,220,"<b>score.py</b> · one run writes four files").replace("text-align: center","text-align: left"))
cx=[96+176,512+176,928+176,1344+176]
A.append(arrow(cx[0],430,cx[3],430,None,head=False))
names=["the listings","the districts","the rent grid","the model effects"]
for i,x in enumerate(cx): A.append(arrow(x,430,x,509,f"From score.py to {names[i]} file"))
DS=[("listings.json","1,456 rows × 45 columns · 1.27 MB","id, district, street, lat, lng, rooms, area, floor, floors, year, reno, price, ppm2, deposit, bills, util_est, util_src, tenant_util, expected, value, value_lo, value_hi, drivers, km, room_risk, heat_group, era, build, project, 7 feature flags, pet, min_term, age_days, flags, total, heat, url, first_seen, value_rank",'{"id": "654011", "district": "Pašilaičiai", "price": 800.0, "area": 70.0, "expected": 952, "value": 1.155, …}'),
("districts.json","48 rows × 8 columns · 53 KB","district, listings, median_eur_m2, adj_eur_m2, median_rent, district_premium_pct, median_value, geometry",'{"district": "Antakalnis", "listings": 109, "median_eur_m2": 14.81, "adj_eur_m2": 14.87, "median_rent": 670, "district_premium_pct": 0.5, "median_value": 0.991, "geometry": "{MultiPolygon…}"}'),
("grid.json","757 rows × 7 columns · 115 KB","lat, lng, eur_m2, spot_pct, support, district, km",'{"lat": 54.66601, "lng": 25.0892, "eur_m2": 11.34, "spot_pct": 1.5, "support": 2.9, "district": "Grigiškės", "km": 12.9}'),
("model.json","25 rows × 2 columns · 23 KB","feature, effect_pct",'{"feature": "log_area", "effect_pct": 0.515}')]
for i,(n,m,colsS,ex) in enumerate(DS):
    T.append(thing(96+i*416,510,352,520,n,m+"<br><br><b style=\"color:#141413\">columns</b><br>"+esc(colsS),"first row:\n"+ex,11))
L.append(head("What score.py makes","Data is boxes, the function is the line. Each file keeps score.py's own code in its meta, so the dashboard's Sources panel shows it too.",W))
open(OUTD+'Prov-I-Datasets.dc.html','w').write(page("Datasets made by score.py",W,H,"\n".join(A+T+L)))
print('HI ok')
