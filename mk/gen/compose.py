import math, os, json, urllib.request
from PIL import Image
RAW='/home/user/aruodas/tiles/raw'
SRC={'rc':lambda z,x,y:f'https://www.geoportal.lt/mapproxy/gisc_pagrindinis_wm/MapServer/tile/{z-6}/{y}/{x}',
     'sat':lambda z,x,y:f'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'}
def wx(lng,z): return (lng+180)/360*256*2**z
def wy(lat,z): r=math.radians(lat); return (1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*256*2**z
def tile(layer,z,x,y):
    p=f'{RAW}/{layer}/{z}/{x}_{y}.jpg'
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p),exist_ok=True)
        b=urllib.request.urlopen(urllib.request.Request(SRC[layer](z,x,y),headers={'User-Agent':'Vilnius-rent-dashboard/1.0 (personal, low volume, one-time cache)'}),timeout=30).read()
        open(p,'wb').write(b)
    return Image.open(p).convert('RGB')
def view(layer,z,clat,clng,W,H,out):
    cx,cy=wx(clng,z),wy(clat,z); x0,y0=cx-W/2,cy-H/2
    im=Image.new('RGB',(W,H))
    for tx in range(int(x0//256),int((x0+W)//256)+1):
        for ty in range(int(y0//256),int((y0+H)//256)+1):
            im.paste(tile(layer,z,tx,ty),(int(tx*256-x0),int(ty*256-y0)))
    im.save(out,quality=82)
    return lambda lat,lng:(round(wx(lng,z)-x0,1),round(wy(lat,z)-y0,1))
