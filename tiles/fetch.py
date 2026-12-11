import math, os, sys, time, urllib.request, concurrent.futures as cf
OUT = '/home/user/aruodas/tiles/raw'
UA = 'Vilnius-rent-dashboard/1.0 (personal, low volume, one-time cache)'
def t(lat, lng, z):
    n = 2 ** z; x = int((lng + 180) / 360 * n)
    y = int((1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n); return x, y
def rng(z, box):
    (la1, ln1, la2, ln2) = box; x0, y0 = t(la1, ln1, z); x1, y1 = t(la2, ln2, z)
    return [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
CITY = (54.83, 25.02, 54.56, 25.48); CORE = (54.722, 25.225, 54.650, 25.350)
SRC = {
 'rc': lambda z, x, y: f'https://www.geoportal.lt/mapproxy/gisc_pagrindinis_wm/MapServer/tile/{z-6}/{y}/{x}',
 'sat': lambda z, x, y: f'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
}
jobs = []
for layer in SRC:
    for z in range(11, 16): jobs += [(layer, z, x, y) for x, y in rng(z, CITY)]
    jobs += [(layer, 16, x, y) for x, y in rng(16, CORE)]
def get(j):
    layer, z, x, y = j; p = f'{OUT}/{layer}/{z}/{x}_{y}.jpg'
    if os.path.exists(p) and os.path.getsize(p) > 0: return 'skip'
    os.makedirs(os.path.dirname(p), exist_ok=True)
    for a in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request(SRC[layer](z, x, y), headers={'User-Agent': UA}), timeout=30)
            b = r.read(); open(p, 'wb').write(b); time.sleep(0.15); return 'ok'
        except urllib.error.HTTPError as e:
            if e.code == 404: return '404'
            time.sleep(2 + a * 3)
        except Exception:
            time.sleep(2 + a * 3)
    return 'fail'
from collections import Counter
c = Counter()
with cf.ThreadPoolExecutor(4) as ex:
    for i, s in enumerate(ex.map(get, jobs)):
        c[s] += 1
        if i % 250 == 0: print(i, len(jobs), dict(c), flush=True)
print('done', dict(c), flush=True)
