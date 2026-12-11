import html
N=[0]
MONO="'JetBrains Mono', ui-monospace, Menlo, monospace"
def esc(s): return html.escape(s, quote=False)
def arrow(x1,y1,x2,y2,label,color="#6b6a65",head=True,dashed=False):
    N[0]+=1; i=N[0]; h=4 if head else 0
    dash="; stroke-dasharray: 6 6" if dashed else ""
    if y1==y2:
        L=abs(x2-x1); left=min(x1,x2); top=y1-4; w,hh=L,8
        d=f"M 0 4 L {L-h} 4" if x2>x1 else f"M {L} 4 L {h} 4"
    else:
        L=abs(y2-y1); left=x1-4; top=min(y1,y2); w,hh=8,L
        d=f"M 4 0 L 4 {L-h}" if y2>y1 else f"M 4 {L} L 4 {h}"
    aria=f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    defs=(f'<defs><marker id="dc-arrow-head-filled-{i}" orient="auto" markerWidth="5" markerHeight="5" refX="2" refY="2" overflow="visible"><path d="M0 0 L4 2 L0 4 Z" fill="{color}" stroke="none" style="stroke: none; fill: {color}; fill: context-stroke"/></marker></defs>') if head else ''
    me=f' marker-end="url(#dc-arrow-head-filled-{i})"' if head else ''
    return f'<svg {aria} width="{w}" height="{hh}" viewBox="0 0 {w} {hh}" preserveAspectRatio="none" style="position: absolute; left: {left}px; top: {top}px; width: {w}px; height: {hh}px; overflow: visible; fill: none; stroke: {color}; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round{dash}">{defs}<path d="{d}"{me}></path></svg>'
def area(x,y,w,h,label,sub="",fill="#efece4",border="#d6d2c4"):
    a=f'<div style="position: absolute; left: {x}px; top: {y}px; width: {w}px; height: {h}px; box-sizing: border-box; border-radius: 16px; background: {fill}; border: 1px solid {border}"></div>'
    l=f'<div style="position: absolute; left: {x+16}px; top: {y+12}px; width: {w-32}px; font-size: 12px; line-height: 16px; letter-spacing: .04em; text-transform: uppercase; font-weight: 600; color: #5e5d59">{esc(label)}{"<br><span style=\"text-transform: none; letter-spacing: 0; font-weight: 400\">"+esc(sub)+"</span>" if sub else ""}</div>'
    return a,l
def thing(x,y,w,h,title,meta,code=None,codesize=11,accent="#141413"):
    c=f'<span style="display: block; margin-top: 10px; padding: 10px; border-radius: 8px; background: #f6f4ee; font-family: {MONO}; font-size: {codesize}px; line-height: {codesize+5}px; white-space: pre-wrap; word-break: break-all; color: #141413">{esc(code)}</span>' if code else ''
    return f'<div style="position: absolute; left: {x}px; top: {y}px; width: {w}px; height: {h}px; box-sizing: border-box; padding: 16px; display: flex; align-items: flex-start; background: #ffffff; border: 1px solid #d6d2c4; border-top: 4px solid {accent}; border-radius: 10px; overflow: hidden"><span style="display: block; width: 100%"><b style="display: block; font-size: 16px; line-height: 22px; color: #141413">{esc(title)}</b><span style="display: block; margin-top: 4px; font-size: 12px; line-height: 17px; color: #5e5d59">{meta}</span>{c}</span></div>'
def label(x,y,w,text,lines=1,color="#3d3d3a",italic=False):
    st=" font-style: italic;" if italic else ""
    return f'<div style="position: absolute; left: {x}px; top: {y}px; width: {w}px; text-align: center; font-size: 13px; line-height: 16px; color: {color};{st}">{text}</div>'
def page(title,W,H,body,lang="en"):
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<title>{esc(title)}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;family=Source+Serif+4:opsz,wght@8..60,600&amp;family=JetBrains+Mono:wght@400&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0}}
a{{color:#141413}}a:hover{{color:#000}}
</style>
</helmet>
<div style="position: relative; width: {W}px; height: {H}px; background: #faf9f5; font-family: Inter, system-ui, sans-serif; color: #141413">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":{H}}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
def head(t,s,W):
    return (f'<div style="position: absolute; left: 64px; top: 56px; font-family: \'Source Serif 4\', Georgia, serif; font-size: 34px; line-height: 42px; font-weight: 600">{esc(t)}</div>'
            f'<div style="position: absolute; left: 64px; top: 106px; width: {W-128}px; font-size: 15px; line-height: 22px; color: #5e5d59">{s}</div>')
# shared real examples
RAW_HDR="id;lat;lng;d;s;rooms;area;fl;fls;year;reno;heat;price;dep;uw;uc;ui;fb;pj;pet;term;bt;age;kw;det"
RAW_ROW="654011;54.73624;25.22560;0;0;3;70;2;9;2014;;K;800;800;;;0;0;0;;;;15;0;0"
JSON_ROW='{"id": "654011", "district": "Pašilaičiai", "street": "Gabijos g.", "lat": 54.73624, "lng": 25.2256, "rooms": 3.0, "area": 70.0, "floor": 2.0, "floors": 9.0, "year": 2014.0, "reno": null, "price": 800.0, "ppm2": 11.43, "deposit": 800.0, "bills": "unknown", "util_est": 175, "tenant_util": 175, "expected": 952, "value": 1.155, "value_lo": 1.155, "value_hi": 1.408, "drivers": "6.8 km from centre -31%, built 2010-2019 +21%, rooms +12%", "km": 6.817, "era": "2010-2019", "heat": "central (collector)", "url": "https://www.aruodas.lt/4-654011/", "first_seen": "2026-12-10", …}'
FIT_ROW='{"id": "654011", "fit": 1.058, "fit_rank": …, "km_spot": 6.8, "price": 800, "tenant_util": 175, "expected": 952, "value": 1.155, …}'
