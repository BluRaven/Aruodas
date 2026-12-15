"""Score Vilnius rental listings scraped from Aruodas.

Input : data/raw_YYYY-MM-DD.txt  (compact export: D: districts, S: streets, then ;-separated rows)
Output: data/listings.json  {rows, meta}   one row per listing with expected rent and value score
        data/districts.json {rows, meta}   one row per district with median EUR/m2 and polygon
"""
import json, math, sys, datetime, pathlib
import numpy as np

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
SCRAPED = sys.argv[3] if len(sys.argv) > 3 else datetime.date.today().isoformat()
# optional: ids first seen in a later newest-first pass, and the date of that pass
_ns = json.loads(pathlib.Path(sys.argv[4]).read_text()) if len(sys.argv) > 4 else {}
NEW_SEEN = _ns if isinstance(_ns, dict) else {i: sys.argv[5] for i in _ns}  # {id: date first seen} or a list of ids + date

COLS = "id lat lng d s rooms area fl fls year reno heat price dep uw uc ui fb pj pet term bt age kw det".split()
FB = ["furnished", "dishwasher", "washer", "aircon", "balcony", "parking", "storage", "high_ceilings",
      "floor_heating", "internet", "fireplace", "bathtub", "closed_yard", "security", "separate_entrance",
      "two_levels", "open_kitchen", "lift", "recuperation"]
KW = ["renovated_txt", "unfinished_txt", "bills_incl_txt", "bills_extra_txt", "agency_fee_txt", "lift_txt",
      "heating_incl_txt", "room_only_txt"]
HEAT = {"K": "central (collector)", "C": "central", "D": "gas", "E": "electric", "A": "heat pump (air)",
        "G": "geothermal", "S": "solid fuel", "P": "solar", "O": "other"}
BT = {"M": "brick", "B": "block", "O": "monolith", "W": "wood", "K": "frame", "X": "other"}


def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


lines = SRC.read_text(encoding="utf-8").splitlines()
dists = lines[0][2:].split("|")
streets = lines[1][2:].split("|")
rows = []
for ln in lines[2:]:
    p = ln.split(";")
    if len(p) != len(COLS):
        continue
    r = dict(zip(COLS, p))
    o = {"id": r["id"], "lat": num(r["lat"]), "lng": num(r["lng"]), "district": dists[int(r["d"])] or "Unknown",
         "street": streets[int(r["s"])], "rooms": num(r["rooms"]), "area": num(r["area"]),
         "floor": num(r["fl"]), "floors": num(r["fls"]), "year": num(r["year"]), "reno": num(r["reno"]),
         "heat": r["heat"], "price": num(r["price"]), "deposit": num(r["dep"]), "util_warm": num(r["uw"]),
         "util_cold": num(r["uc"]), "bills_incl_portal": r["ui"] == "1", "project": int(r["pj"] or 0),
         "pet": r["pet"], "min_term": num(r["term"]), "build": r["bt"], "age_days": num(r["age"]),
         "detail": r["det"] == "1"}
    fb = int(r["fb"] or "0", 36)
    for i, k in enumerate(FB):
        o[k] = bool(fb >> i & 1)
    kw = int(r["kw"] or 0)
    for i, k in enumerate(KW):
        o[k] = bool(kw >> i & 1)
    o["lift"] = o["lift"] or o["lift_txt"]
    rows.append(o)

# ---- cleaning and flags -------------------------------------------------------------------
for o in rows:
    f = []
    if not o["price"] or not o["area"]:
        f.append("missing price/area")
    else:
        o["ppm2"] = o["price"] / o["area"]
        if o["price"] < 150: f.append("price looks wrong")
        if o["ppm2"] < 5 or o["ppm2"] > 60: f.append("EUR/m2 implausible")
        if o["area"] < 12: f.append("tiny / room")
    if o["room_only_txt"]: f.append("may be a room, not a flat")
    if o["area"] and o["rooms"] and o["area"] / o["rooms"] < 8: f.append("rooms vs area implausible")
    o["room_risk"] = bool(o["project"] == 2 or (o["area"] and o["price"] and o["area"] <= 22 and o["price"] <= 380))
    o["flags"] = f
ok = [o for o in rows if not o["flags"] or o["flags"] == ["may be a room, not a flat"]]
ok = [o for o in ok if "ppm2" in o]

# ---- bills: included / extra / unknown + monthly utilities estimate ------------------------
# Aruodas shows its own estimate (warm season, cold season) on many listings. Year average = 5 warm + 7 cold months.
def heat_group(h):
    if not h: return "unknown"
    if h[0] in "KC": return "central"
    if h[0] in "AG": return "heat pump"
    if h[0] == "D": return "gas"
    if h[0] == "E": return "electric"
    return "other"

for o in rows:
    o["heat_group"] = heat_group(o["heat"])
    if o["util_warm"] and o["util_cold"]:
        o["util_portal"] = (5 * o["util_warm"] + 7 * o["util_cold"]) / 12

# fit util per m2 by heating group and building era from listings that carry the portal estimate
def era(y):
    if not y: return "unknown"
    if y < 1960: return "pre-1960"
    if y < 1993: return "1960-1992"
    if y < 2010: return "1993-2009"
    if y < 2020: return "2010-2019"
    return "2020+"

for o in rows:
    o["era"] = era(o["year"])
cal = [o for o in ok if o.get("util_portal") and o["area"]]
base_rate = np.median([o["util_portal"] / o["area"] for o in cal]) if cal else 2.5
rate = {}
for key in {(o["heat_group"], o["era"] in ("2010-2019", "2020+")) for o in rows}:
    g = [o["util_portal"] / o["area"] for o in cal if (o["heat_group"], o["era"] in ("2010-2019", "2020+")) == key]
    # shrink small groups toward the overall rate
    n = len(g)
    rate[key] = (n * float(np.median(g)) + 5 * base_rate) / (n + 5) if n else base_rate

for o in rows:
    if o["bills_incl_portal"] or (o["bills_incl_txt"] and not o["bills_extra_txt"]):
        o["bills"] = "included"
    elif o.get("util_portal") or o["bills_extra_txt"]:
        o["bills"] = "extra"
    else:
        o["bills"] = "unknown"
    if o.get("util_portal"):
        o["util_est"], o["util_src"] = o["util_portal"], "Aruodas estimate"
    elif o["area"]:
        r_ = rate[(o["heat_group"], o["era"] in ("2010-2019", "2020+"))]
        o["util_est"], o["util_src"] = r_ * o["area"], "model estimate"
    else:
        o["util_est"], o["util_src"] = None, None
    o["tenant_util"] = 0.0 if o["bills"] == "included" else (o["util_est"] or 0.0)

# ---- hedonic model: log(rent) ~ features, ridge on district effects -------------------------
dist_list = sorted({o["district"] for o in ok})
era_list = ["pre-1960", "1960-1992", "1993-2009", "2010-2019", "2020+", "unknown"]
hg_list = ["central", "heat pump", "gas", "electric", "other", "unknown"]
num_feats = ["furnished", "dishwasher", "aircon", "balcony", "parking", "storage", "high_ceilings",
             "floor_heating", "fireplace", "security", "two_levels", "lift", "recuperation"]


CENTRE = (54.6860, 25.2870)  # Cathedral Square / Gediminas Ave


def km_from(lat, lng, c=CENTRE):
    return math.hypot((lat - c[0]) * 110.57, (lng - c[1]) * 111.32 * math.cos(math.radians(c[0])))


for o in rows:
    o["km"] = km_from(o["lat"], o["lng"]) if o["lat"] and o["lng"] else 5.0


def design(o):
    km = o["km"]
    x = {"const": 1.0, "log_area": math.log(o["area"]),
         "km_0_3": min(km, 3.0), "km_3_7": max(0.0, min(km, 7.0) - 3.0), "km_7plus": max(0.0, km - 7.0),
         "rooms": min(max((o["rooms"] or 1), 1), 5) - 2,
         "ground_floor": float(o["floor"] == 1),
         "top_floor": float(bool(o["floor"] and o["floors"] and o["floor"] == o["floors"] and o["floors"] > 2)),
         "high_rise": float((o["floor"] or 0) >= 8),
         "renovated": float(bool(o["reno"]) or o["renovated_txt"]),
         "unfinished": float(o["unfinished_txt"]),
         "new_project": float(o["project"] == 1), "coliving": float(o["project"] == 2),
         "bills_included": float(o["bills"] == "included")}
    for f in num_feats:
        x[f] = float(o[f])
    for e in era_list[1:]:
        x["era:" + e] = float(o["era"] == e)
    for h in hg_list[1:]:
        x["heat:" + h] = float(o["heat_group"] == h)
    for d in dist_list:
        x["dist:" + d] = float(o["district"] == d)
    return x


names = list(design(ok[0]).keys())
X = np.array([[design(o)[k] for k in names] for o in ok])
# drop features that never vary in this scrape (e.g. text flags when detail pages were not read)
live = [j for j, k in enumerate(names) if k == "const" or X[:, j].std() > 0]
names = [names[j] for j in live]
X = X[:, live]
y = np.array([math.log(o["price"]) for o in ok])
# ridge penalty: districts are shrunk toward the city average (sum-to-zero not needed with penalty)
lam = np.array([0.0 if not k.startswith("dist:") else 2.0 for k in names])
lam += 1e-6
lam += np.array([0.5 if k.split(":")[0] in ("era", "heat") or k in num_feats else 0 for k in names])
beta = np.linalg.solve(X.T @ X + np.diag(lam), X.T @ y)
# robust refit: drop big residuals once (data errors) and refit
res = y - X @ beta
mad = np.median(np.abs(res - np.median(res))) * 1.4826
keep = np.abs(res) < 3.5 * mad
beta = np.linalg.solve(X[keep].T @ X[keep] + np.diag(lam), X[keep].T @ y[keep])
res = y - X @ beta
smear = float(np.mean(np.exp(res[keep])))
r2 = 1 - np.var(res[keep]) / np.var(y[keep])
coef = dict(zip(names, beta))

# ---- local premium: what this exact spot adds beyond district + distance ----------------------
SIG, KSH = 0.6, 3.0  # km bandwidth, shrinkage (in effective listings)
P_ = np.array([[o["lat"] * 110.57, o["lng"] * 111.32 * math.cos(math.radians(54.69))] for o in ok])
def local_at(xy, exclude=None):
    d2 = ((P_ - xy) ** 2).sum(1)
    w = np.exp(-d2 / (2 * SIG ** 2)) * keep
    if exclude is not None:
        w[exclude] = 0
    sw = w.sum()
    return float((w * res).sum() / (sw + KSH)), float(sw)
for i, o in enumerate(ok):
    o["local"], o["local_n"] = local_at(P_[i], exclude=i)
loc = np.array([o["local"] for o in ok])
res_l = y - X @ beta - loc
smear = float(np.mean(np.exp(res_l[keep])))
r2_local = 1 - np.var(res_l[keep]) / np.var(y[keep])

for o in ok:
    x = design(o)
    o["expected"] = math.exp(sum(coef[k] * x[k] for k in names) + o["local"]) * smear
    exp_total = o["expected"] + o["tenant_util"]
    ask_total = o["price"] + o["tenant_util"]
    o["value"] = exp_total / ask_total
    # range for unknown bills: value if bills turn out included vs extra
    if o["bills"] == "unknown":
        x2 = dict(x); x2["bills_included"] = 1.0
        if "bills_included" in coef:
            e_incl = math.exp(sum(coef[k] * x2.get(k, 0) for k in names) + o["local"]) * smear
        else:  # no listing states bills are included: assume the rent would then be worth rent + bills
            e_incl = o["expected"] + (o["util_est"] or 0)
        o["value_lo"] = min(o["value"], e_incl / o["price"])
        o["value_hi"] = max(o["value"], e_incl / o["price"])
    # what moved the price: top contributions vs a plain flat of same size
    contrib = []
    for k in names:
        if k in ("const", "log_area") or x[k] == 0: continue
        pct = (math.exp(coef[k] * x[k]) - 1) * 100
        if abs(pct) >= 3:
            contrib.append((k, round(pct)))
    kmc = sum(coef[k] * x[k] for k in names if k.startswith("km_"))
    contrib = [c for c in contrib if not c[0].startswith("km_")]
    if abs(kmc) >= 0.03:
        contrib.append((f"{o['km']:.1f} km from centre", round((math.exp(kmc) - 1) * 100)))
    if abs(o["local"]) >= 0.03:
        contrib.append(("this spot", round((math.exp(o["local"]) - 1) * 100)))
    contrib.sort(key=lambda t: -abs(t[1]))
    o["drivers"] = ", ".join(f"{k.replace('dist:', '').replace('era:', 'built ').replace('heat:', '')} {p:+d}%"
                             for k, p in contrib[:5]).replace("_", " ")

# ---- outlier sanity flags ------------------------------------------------------------------
med_ppm = {}
for d in dist_list:
    v = sorted(o["ppm2"] for o in ok if o["district"] == d)
    med_ppm[d] = v[len(v) // 2]
for o in ok:
    if o["ppm2"] < 0.5 * med_ppm[o["district"]]:
        o["flags"].append("far below district EUR/m2: check")

# ---- district table + approximate polygons --------------------------------------------------
from shapely.geometry import Point, MultiPoint, mapping
from shapely.ops import unary_union, voronoi_diagram
from shapely import set_precision

city_ppm = float(np.median([o["ppm2"] for o in ok]))
K = 6
lat0 = 54.69
kx = math.cos(math.radians(lat0)) * 111.32  # km per degree lng
ky = 110.57
pts = [(o["lng"] * kx, o["lat"] * ky, o["district"]) for o in ok if o["lat"] and o["lng"]
       and 54.55 < o["lat"] < 54.85 and 25.0 < o["lng"] < 25.5]
# dedupe identical points
seen = {}
for x, y_, d in pts:
    seen.setdefault((round(x, 3), round(y_, 3)), d)
mp = MultiPoint([Point(k) for k in seen])
footprint = unary_union([Point(k).buffer(0.9, 12) for k in seen]).buffer(-0.35)
vor = voronoi_diagram(mp, envelope=footprint.envelope.buffer(2))
cells = {}
for cell in vor.geoms:
    for k, d in seen.items():
        if cell.contains(Point(k)):
            cells.setdefault(d, []).append(cell)
            break

drows = []
for d in dist_list:
    L = [o for o in ok if o["district"] == d]
    n = len(L)
    med = med_ppm[d]
    shr = (n * med + K * city_ppm) / (n + K)
    vals = sorted(o["value"] for o in L)
    poly = None
    if d in cells:
        g = unary_union(cells[d]).intersection(footprint).simplify(0.08)
        if not g.is_empty:
            g = set_precision(g, 0.001)
            gj = mapping(g)
            # back to lng/lat
            def conv(c):
                return [round(c[0] / kx, 5), round(c[1] / ky, 5)]
            def walk(cs):
                return [walk(c) for c in cs] if isinstance(cs[0][0], (list, tuple)) else [conv(c) for c in cs]
            poly = {"type": gj["type"], "coordinates": walk(json.loads(json.dumps(gj["coordinates"])))}
    drows.append({"district": d, "listings": n, "median_eur_m2": round(med, 2),
                  "adj_eur_m2": round(shr, 2), "median_rent": round(float(np.median([o["price"] for o in L]))),
                  "district_premium_pct": round((math.exp(coef["dist:" + d]) - 1) * 100, 1),
                  "median_value": round(vals[len(vals) // 2], 3),
                  "geometry": json.dumps(poly) if poly else None})

# ---- local price surface: EUR/m2 of a standard flat at each point of a ~400 m grid ------------
STEP = 0.4
base = coef["const"] + coef["log_area"] * math.log(50) + coef.get("era:1993-2009", 0)
okxy = [(o["lng"] * kx, o["lat"] * ky, o["district"]) for o in ok]
grows = []
minx, miny, maxx, maxy = footprint.bounds
gx = minx
from shapely.prepared import prep
fp = prep(footprint.buffer(-0.1))
while gx <= maxx:
    gy = miny
    while gy <= maxy:
        if fp.contains(Point(gx, gy)):
            lat, lng = gy / ky, gx / kx
            l, n = local_at(np.array([lat * 110.57, lng * 111.32 * math.cos(math.radians(54.69))]))
            if n >= 1.5:
                near = min(okxy, key=lambda t: (t[0] - gx) ** 2 + (t[1] - gy) ** 2)[2]
                km = km_from(lat, lng)
                eta = base + coef.get("dist:" + near, 0) + l + coef["km_0_3"] * min(km, 3) \
                    + coef["km_3_7"] * max(0, min(km, 7) - 3) + coef["km_7plus"] * max(0, km - 7)
                grows.append({"lat": round(lat, 5), "lng": round(lng, 5), "eur_m2": round(math.exp(eta) * smear / 50, 2),
                              "spot_pct": round((math.exp(l) - 1) * 100, 1), "support": round(n, 1),
                              "district": near, "km": round(km, 1)})
        gy += STEP
    gx += STEP
(OUT / "grid.json").parent.mkdir(parents=True, exist_ok=True)

# ---- output ----------------------------------------------------------------------------------
keep_cols = ["id", "district", "street", "lat", "lng", "rooms", "area", "floor", "floors", "year", "reno", "price",
             "ppm2", "deposit", "bills", "util_est", "util_src", "tenant_util", "expected", "value", "value_lo",
             "value_hi", "drivers", "km", "room_risk", "heat_group", "era", "build", "project", "furnished", "dishwasher", "aircon",
             "balcony", "parking", "high_ceilings", "lift", "pet", "min_term", "age_days", "flags"]
out = []
for o in ok:
    r = {}
    for k in keep_cols:
        v = o.get(k)
        if isinstance(v, float): v = round(v, 3)
        if isinstance(v, bool): v = int(v)
        r[k] = v
    r["lat"], r["lng"] = o["lat"], o["lng"]
    r["ppm2"] = round(o["ppm2"], 2); r["expected"] = round(o["expected"]); r["util_est"] = round(o["util_est"]) if o["util_est"] else None
    r["tenant_util"] = round(o["tenant_util"]); r["total"] = round(o["price"] + o["tenant_util"])
    r["value"] = round(o["value"], 3)
    r["value_lo"] = round(o["value_lo"], 3) if "value_lo" in o else None
    r["value_hi"] = round(o["value_hi"], 3) if "value_hi" in o else None
    r["heat"] = HEAT.get((o["heat"] or "-")[0], "unknown") if o["heat"] else "unknown"
    r["build"] = BT.get(o["build"], "")
    r["project"] = ["", "new project", "co-living"][o["project"]]
    r["flags"] = "; ".join(o["flags"])
    r["url"] = f"https://www.aruodas.lt/4-{o['id']}/"
    r["first_seen"] = NEW_SEEN.get(str(o["id"]), SCRAPED)
    out.append(r)
out.sort(key=lambda r: -r["value"])
for i, r in enumerate(out):
    r["value_rank"] = i + 1

code = pathlib.Path(__file__).read_text()
meta = [{"label": "score.py", "value": code, "type": "code", "lang": "python"},
        {"label": "Input", "value": f"{SRC.name}: Aruodas list pages (detail pages not read in v1), Vilnius rentals, scraped {SCRAPED}"},
        {"label": "Model", "value": f"ridge OLS of log(rent), n={int(keep.sum())}, R²={r2:.2f}"},
        {"label": "Collected by", "value": "Claude in Chrome in the owner's own browser tab: same-origin fetch of the aruodas.lt/butu-nuoma/vilniuje/ result pages, paced, 59 pages. Direct server requests get a bot challenge and are not used or bypassed. Detail pages, photos, description text and contact details are not taken."},
        {"label": "Fields taken", "value": "id, lat, lng, district, street, rooms, area, floor, floors, year built, renovation year, heating, price, deposit, Aruodas bills estimate (warm / cold season) and bills-included mark, project type, pets, minimum term, building type, days listed; feature flags: " + ", ".join(FB) + "; description keywords: " + ", ".join(KW)}]
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "listings.json").write_text(json.dumps({"rows": out, "meta": meta}, ensure_ascii=False))
(OUT / "districts.json").write_text(json.dumps({"rows": drows, "meta": meta[:2]}, ensure_ascii=False))
# per feature: its coefficient, how many listings in the fit have it, and what it is compared with
def _base(k):
    if k == "log_area": return "elasticity: % rent change per 1% more m²"
    if k.startswith("km_"): return "per extra km in that ring, vs. staying put"
    if k == "rooms": return "per extra room, same m²"
    if k.startswith("era:"): return "vs. built before 1960"
    if k.startswith("heat:"): return "vs. central heating"
    return "vs. listings without it"
_Xk = X[keep]
coefs = [{"feature": k, "effect_pct": round((math.exp(v) - 1) * 100, 1), "coef": round(float(v), 5),
          "listings_with": int((_Xk[:, names.index(k)] != 0).sum()), "compared_with": _base(k)}
         for k, v in coef.items() if not k.startswith("dist:") and k not in ("const",)]
coefs[0]["effect_pct"] = round(coef["log_area"], 3)  # elasticity
(OUT / "grid.json").write_text(json.dumps({"rows": grows, "meta": meta[:2] + [{"label": "Grid", "value": f"{STEP} km cells; standard flat = 50 m2, 2 rooms, built 1993-2009, central heating, mid floor"}]}, ensure_ascii=False))
# per listing: the expected rent split into groups of features (log-share attribution, sums to expected)
GROUPS = [("rooms", lambda k: k == "rooms"),
          ("location", lambda k: k.startswith("dist:") or k.startswith("km_")),
          ("building", lambda k: k.startswith("era:") or k.startswith("heat:") or k in (
              "renovated", "unfinished", "new_project", "coliving", "ground_floor", "top_floor", "high_rise")),
          ("features", lambda k: k in num_feats or k == "bills_included")]
crows = []
for o in ok:
    x = design(o)
    base = math.exp(coef["const"] + coef["log_area"] * x["log_area"]) * smear
    lg = {g: sum(coef[k] * x[k] for k in names if f(k)) for g, f in GROUPS}
    lg["location"] += o["local"]
    L = sum(lg.values())
    diff = o["expected"] - base
    eur = {g: (v / L * diff if abs(L) > 1e-9 else 0.0) for g, v in lg.items()}
    row = {"id": o["id"], "base": round(base)}
    row.update({g: round(v) for g, v in eur.items()})
    row["expected"] = round(o["expected"])
    row["x"] = {k: round(float(x[k]), 3) for k in names if x[k] != 0 and k not in ("const", "log_area") and not k.startswith("dist:")}
    row["features"] += row["expected"] - sum(row[g] for g in ["base", "rooms", "location", "building", "features"])
    crows.append(row)
(OUT / "contrib.json").write_text(json.dumps({"rows": crows, "meta": meta[:3] + [{"label": "Split", "value": "base = rent for a plain flat of this size (built before 1960, central heating, no extras, city-average spot). Each group's share of the gap between base and expected rent = its part of log(expected / base)."}]}, ensure_ascii=False))
(OUT / "model.json").write_text(json.dumps({"rows": coefs, "meta": meta}, ensure_ascii=False))
print(f"R2 with local spot effect (out-of-sample per listing)={r2_local:.3f}")
print(f"rows={len(rows)} scored={len(out)} districts={len(drows)} R2={r2:.3f} city_ppm={city_ppm:.2f} "
      f"util_rate={base_rate:.2f} bills: " + str({b: sum(o['bills'] == b for o in ok) for b in ('included', 'extra', 'unknown')}))

# ---- frozen model: everything pipeline/core.py needs to price a listing it has never seen ------
(OUT / "frozen.json").write_text(json.dumps({
    "fitted": SCRAPED, "source": SRC.name, "n": int(keep.sum()), "r2": round(float(r2_local), 4),
    "names": names, "beta": [float(b) for b in beta], "smear": smear, "sig": SIG, "ksh": KSH,
    "base_rate": float(base_rate), "rate": {f"{k[0]}|{int(k[1])}": v for k, v in rate.items()},
    "med_ppm": med_ppm, "ids": [o["id"] for o in ok],
    "xy": [[round(float(a), 4), round(float(b), 4)] for a, b in P_],
    "res": [round(float(v), 5) for v in res], "keep": [int(k) for k in keep]}))
