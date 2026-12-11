import re, json, pickle, sys, os, shutil
sys.path.insert(0,'.')
from ctx4 import *   # light theme via THEME env; gives frame helpers
OLD='/home/user/mk/project/'; NEW='/home/user/dash/project/'
def body_of(f):
    s=open(OLD+f).read()
    m=re.search(r'<div style="position: relative; width: (\d+)px; height: (\d+)px;[^"]*">',s)
    W,H=int(m.group(1)),int(m.group(2))
    inner=s[m.end():s.rindex('</div>\n</x-dc>')]
    return W,H,inner
def framew(title,inner,W,H,active=None):
    body=header(True)+f'<div style="display:flex;flex:1;min-height:0"><div style="flex:1;min-width:0;padding:28px 32px;display:flex;flex-direction:column;gap:22px">{inner}</div>{files_side(active)}</div>'
    return doc(title,W,H,body)
FONT='<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400&amp;display=swap" rel="stylesheet">'
out={}
wrap={"Provenance-Flow.dc.html":"D · technical data flow","Prov-F-Journey.dc.html":"F · one listing's journey","Prov-G-Where.dc.html":"G · where each piece of data lives","Prov-H-Fields.dc.html":"H · every field at each step","Prov-I-Datasets.dc.html":"I · what score.py makes"}
for f,lab in wrap.items():
    W,H,inner=body_of(f)
    BW=W+64+340+40; BH=H+460
    blk=f'<div style="position:relative;width:{W}px;height:{H}px;background:#faf9f5;font-family:Inter,system-ui,sans-serif;color:#141413;border-radius:10px">{inner}</div>'
    html=framew(lab,TABS("Where the data comes from")+hl("NEW",f"proposal {lab}: the diagram as it would sit in the new tab",blk)+wf(110,"Rest of the tab"),BW,BH)
    html=html.replace('<helmet>','<helmet>'+FONT,1)
    out[f]=(html,BW,BH)
# full-page ones: replace with their in-context equivalents
same={"Main.dc.html":"Ctx-Map-Streets.dc.html","Map-Streets.dc.html":"Ctx-Map-Streets.dc.html","Satellite.dc.html":"Ctx-Map-Satellite.dc.html","Map-Satellite.dc.html":"Ctx-Map-Satellite.dc.html","Regia.dc.html":"Ctx-Map-Street-level.dc.html","Map-Street-level.dc.html":"Ctx-Map-Street-level.dc.html","Provenance-Page.dc.html":"Ctx-Prov-2-Tables.dc.html","Prov-J-Tab.dc.html":"Ctx-Prov-1-Flow.dc.html"}
for f,src in same.items():
    s=open(NEW+src).read(); H=int(re.search(r'"height":(\d+)',s).group(1)); out[f]=(s,1440,H)
for f,(h,W,H) in out.items(): open(OLD+f,'w').write(h)
json.dump({f:[W,H] for f,(h,W,H) in out.items()},open('/tmp/oldsizes.json','w'))
print({f:(W,H) for f,(h,W,H) in out.items()})
