import os, json, glob, pathlib, datetime
from PIL import Image
RAW = '/home/user/aruodas/tiles/raw'; OUT = '/home/user/aruodas/tiles/mos'; N = 16
os.makedirs(OUT, exist_ok=True)
rows = []
FILL = {'rc': (245, 240, 230), 'sat': (60, 70, 55)}
for layer in ('rc', 'sat'):
    for zd in sorted(glob.glob(f'{RAW}/{layer}/*')):
        z = int(os.path.basename(zd)); tiles = {}
        for f in os.listdir(zd):
            x, y = map(int, f[:-4].split('_')); tiles[(x, y)] = f'{zd}/{f}'
        chunks = {}
        for (x, y) in tiles: chunks.setdefault((x // N, y // N), []).append((x, y))
        for (cx, cy), ts in chunks.items():
            xs = [x for x, _ in ts]; ys = [y for _, y in ts]
            x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
            im = Image.new('RGB', ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256), FILL[layer])
            for (x, y) in ts:
                try: im.paste(Image.open(tiles[(x, y)]).convert('RGB'), ((x - x0) * 256, (y - y0) * 256))
                except Exception: pass
            name = f'{layer}-{z}-{x0}-{y0}.jpg'
            im.save(f'{OUT}/{name}', quality=72, optimize=True, progressive=True)
            rows.append({'layer': layer, 'z': z, 'x0': x0, 'y0': y0, 'nx': x1 - x0 + 1, 'ny': y1 - y0 + 1, 'file': name})
json.dump(rows, open(f'{OUT}/_index.json', 'w'))
print(len(rows), 'mosaics')
