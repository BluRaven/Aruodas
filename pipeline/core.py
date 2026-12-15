"""One place for every rule: parse a raw snapshot, price a listing with the frozen model,
apply the worth / For-you rules and the 1-10 shortlist rating. No refitting happens here.

The parsing, cleaning and design() mirror scripts/score.py; tests/test_pipeline.py checks that
predict() returns the same expected rent as the fit for every listing.
"""
import json, math, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
COLS = "id lat lng d s rooms area fl fls year reno heat price dep uw uc ui fb pj pet term bt age kw det".split()
FB = ["furnished", "dishwasher", "washer", "aircon", "balcony", "parking", "storage", "high_ceilings",
      "floor_heating", "internet", "fireplace", "bathtub", "closed_yard", "security", "separate_entrance",
      "two_levels", "open_kitchen", "lift", "recuperation"]
KW = ["renovated_txt", "unfinished_txt", "bills_incl_txt", "bills_extra_txt", "agency_fee_txt", "lift_txt",
      "heating_incl_txt", "room_only_txt"]
NUM_FEATS = ["furnished", "dishwasher", "aircon", "balcony", "parking", "storage", "high_ceilings",
             "floor_heating", "fireplace", "security", "two_levels", "lift", "recuperation"]
ERAS = ["pre-1960", "1960-1992", "1993-2009", "2010-2019", "2020+", "unknown"]
HEATS = ["central", "heat pump", "gas", "electric", "other", "unknown"]
CENTRE = (54.6860, 25.2870)  # the model's centre (Cathedral Square); the personal anchor lives in rules.json


def load_rules(path=None):
    return json.loads(pathlib.Path(path or ROOT / "pipeline" / "rules.json").read_text())


def load_model(path=None):
    m = json.loads(pathlib.Path(path or ROOT / "out" / "frozen.json").read_text())
    m["coef"] = dict(zip(m["names"], m["beta"]))
    m["idx"] = {i: n for n, i in enumerate(m["ids"])}
    return m


def _num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def km_between(lat1, lng1, lat2, lng2, lat0=54.69):
    return math.hypot((lat1 - lat2) * 110.57, (lng1 - lng2) * 111.32 * math.cos(math.radians(lat0)))


def _era(y):
    if not y: return "unknown"
    if y < 1960: return "pre-1960"
    if y < 1993: return "1960-1992"
    if y < 2010: return "1993-2009"
    if y < 2020: return "2010-2019"
    return "2020+"


def _heat_group(h):
    if not h: return "unknown"
    if h[0] in "KC": return "central"
    if h[0] in "AG": return "heat pump"
    if h[0] == "D": return "gas"
    if h[0] == "E": return "electric"
    return "other"


def parse_raw(path):
    """Raw snapshot -> {id: listing dict} with cleaning flags, exactly as score.py reads it."""
    lines = pathlib.Path(path).read_text(encoding="utf-8").splitlines()
    dists, streets = lines[0][2:].split("|"), lines[1][2:].split("|")
    out = {}
    for ln in lines[2:]:
        p = ln.split(";")
        if len(p) != len(COLS):
            continue
        r = dict(zip(COLS, p))
        o = {"id": r["id"], "lat": _num(r["lat"]), "lng": _num(r["lng"]),
             "district": dists[int(r["d"])] or "Unknown", "street": streets[int(r["s"])],
             "rooms": _num(r["rooms"]), "area": _num(r["area"]), "floor": _num(r["fl"]), "floors": _num(r["fls"]),
             "year": _num(r["year"]), "reno": _num(r["reno"]), "heat": r["heat"], "price": _num(r["price"]),
             "deposit": _num(r["dep"]), "util_warm": _num(r["uw"]), "util_cold": _num(r["uc"]),
             "bills_incl_portal": r["ui"] == "1", "project": int(r["pj"] or 0), "min_term": _num(r["term"])}
        fb = int(r["fb"] or "0", 36)
        for i, k in enumerate(FB):
            o[k] = bool(fb >> i & 1)
        kw = int(r["kw"] or 0)
        for i, k in enumerate(KW):
            o[k] = bool(kw >> i & 1)
        o["lift"] = o["lift"] or o["lift_txt"]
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
        o["era"], o["heat_group"] = _era(o["year"]), _heat_group(o["heat"])
        o["km"] = km_between(o["lat"], o["lng"], *CENTRE, lat0=CENTRE[0]) if o["lat"] and o["lng"] else 5.0
        o["url"] = f"https://www.aruodas.lt/4-{o['id']}/"
        out[o["id"]] = o
    return out


def scorable(o):
    return "ppm2" in o and (not o["flags"] or o["flags"] == ["may be a room, not a flat"])


def bills_estimate(o, m):
    """(monthly bills the tenant pays, source). Search pages rarely carry Aruodas's own estimate."""
    if o["bills_incl_portal"] or (o["bills_incl_txt"] and not o["bills_extra_txt"]):
        return 0.0, "included"
    if o["util_warm"] and o["util_cold"]:
        return (5 * o["util_warm"] + 7 * o["util_cold"]) / 12, "Aruodas estimate"
    key = f"{o['heat_group']}|{int(o['era'] in ('2010-2019', '2020+'))}"
    return m["rate"].get(key, m["base_rate"]) * o["area"], "model estimate"


def _design(o, bills_included):
    km = o["km"]
    x = {"const": 1.0, "log_area": math.log(o["area"]),
         "km_0_3": min(km, 3.0), "km_3_7": max(0.0, min(km, 7.0) - 3.0), "km_7plus": max(0.0, km - 7.0),
         "rooms": min(max((o["rooms"] or 1), 1), 5) - 2,
         "ground_floor": float(o["floor"] == 1),
         "top_floor": float(bool(o["floor"] and o["floors"] and o["floor"] == o["floors"] and o["floors"] > 2)),
         "high_rise": float((o["floor"] or 0) >= 8),
         "renovated": float(bool(o["reno"]) or o["renovated_txt"]), "unfinished": float(o["unfinished_txt"]),
         "new_project": float(o["project"] == 1), "coliving": float(o["project"] == 2),
         "bills_included": float(bills_included)}
    for f in NUM_FEATS:
        x[f] = float(o[f])
    x["era:" + o["era"]] = 1.0
    x["heat:" + o["heat_group"]] = 1.0
    x["dist:" + o["district"]] = 1.0
    return x


def local_effect(o, m):
    """600 m kernel average of the fit's residuals around this spot; the listing itself is left out."""
    px, py = o["lat"] * 110.57, o["lng"] * 111.32 * math.cos(math.radians(54.69))
    skip = m["idx"].get(o["id"])
    sw = swr = 0.0
    for i, ((x, y), r, k) in enumerate(zip(m["xy"], m["res"], m["keep"])):
        if not k or i == skip:
            continue
        w = math.exp(-((x - px) ** 2 + (y - py) ** 2) / (2 * m["sig"] ** 2))
        sw += w
        swr += w * r
    return swr / (sw + m["ksh"])


def predict(o, m):
    """Expected market rent for a listing under the frozen model."""
    _, src = bills_estimate(o, m)
    x = _design(o, src == "included")
    eta = sum(m["coef"][k] * v for k, v in x.items() if k in m["coef"])
    return math.exp(eta + local_effect(o, m)) * m["smear"]


def for_you(o, expected, rules, deep=None):
    """Worth, value and For-you score. Port of the dashboard's 'For you' calculation."""
    t, w, d = rules["taste"], rules["worth"], deep or {}
    real = o["price"] * (expected / o["price"]) ** (w["trust_pct"] / 100)
    adj = real
    if o["era"] == "1960-1992" and not o["reno"]: adj *= 1 - t["soviet_pct"] / 100
    if o["floor"] == 1: adj *= 1 - t["ground_pct"] / 100
    if o["floor"] == 2: adj *= 1 - t["second_pct"] / 100
    top = bool(o["floor"] and o["floors"] and o["floor"] >= 2 and o["floor"] == o["floors"])
    if top: adj *= 1 + t["top_pct"] / 100
    if o["rooms"] == 1 and o["area"] >= t["studio_min_m2"]: adj *= 1 + t["studio_pct"] / 100
    if d.get("light") or d.get("attic") or d.get("high_ceilings") or o["high_ceilings"]: adj *= 1 + t["light_pct"] / 100
    if d.get("cozy"): adj *= 1 + t["cozy_pct"] / 100 * (d["cozy"] - 3)
    return {"worth": real, "worth_you": adj, "top_floor": top}


def rate(o, bills, km_anchor, rules, deep=None):
    """The 1-10 shortlist rating. cozy is None until photos are rated; cozy_best assumes 5 stars."""
    R, d = rules["rating"], deep or {}
    pr, cz, lc = R["price"], R["cozy"], R["location"]
    all_in = (d.get("price_now") or o["price"]) + bills
    size = max(-pr["size_cap"], min(pr["size_cap"], pr["points_per_m2"] * (o["area"] - pr["size_neutral_m2"])))
    price = max(0.0, min(10.0, 10 - max(0.0, all_in - pr["full_marks_all_in"]) / pr["eur_per_point"] + size))
    if d.get("location_override") is not None:
        loc = float(d["location_override"])
    else:
        loc = max(0.0, min(10.0, 10 - max(0.0, km_anchor - lc["full_marks_km"]) / lc["km_per_point"]))
    top = bool(o["floor"] and o["floors"] and o["floor"] >= 2 and o["floor"] == o["floors"])
    floor_adj = (cz["top_floor"] if top else 0) + (cz["ground_floor"] if o["floor"] == 1 else 0)
    stars = d.get("my_stars") or d.get("cozy")
    cozy = min(10.0, stars * cz["per_star"] + floor_adj) if stars else None
    cozy_best = min(10.0, 5 * cz["per_star"] + floor_adj)
    n = R["near_perfect"]
    known = (price >= n) + (loc >= n)
    return {"all_in": round(all_in), "price": round(price, 1), "location": round(loc, 1),
            "cozy": None if cozy is None else round(cozy, 1),
            "hits": known + (cozy is not None and cozy >= n),
            "hits_possible": known + ((cozy if cozy is not None else cozy_best) >= n)}


def passes_filters(o, rules, deep=None):
    f, d = rules["filters"], deep or {}
    if f["min_m2"] and o["area"] < f["min_m2"]: return "under min m2"
    if f["min_rooms"] and (o["rooms"] or 0) < f["min_rooms"]: return "too few rooms"
    if f["hide_rooms"] and (o["room_risk"] or d.get("room_only")): return "room / shared"
    if f["hide_flagged"] and (o["flags"] or d.get("reserved") or d.get("rejected")): return "flagged / reserved / rejected"
    return None


def evaluate(o, m, rules, deep=None):
    """Everything known about one listing under one model version and one rules version."""
    d = deep or {}
    expected = predict(o, m)
    bills, src = bills_estimate(o, m)
    if d.get("bills_year_avg"):
        bills, src = float(d["bills_year_avg"]), "listing page"
    a = rules["anchor"]
    km = km_between(o["lat"], o["lng"], a["lat"], a["lng"])
    fy = for_you(o, expected, rules, d)
    t = rules["taste"]
    dist_cost = t["eur_km"] * max(0.0, km - t["free_km"])
    r = rate(o, bills, km, rules, d)
    need = rules["rating"]["need"]
    excluded = passes_filters(o, rules, d)
    known = [v for v in (r["price"], r["location"], r["cozy"]) if v is not None]
    fy_score = round((fy["worth_you"] + bills - dist_cost) / (o["price"] + bills), 3)
    over = bool(rules["filters"]["max_rent"] and o["price"] > rules["filters"]["max_rent"])
    S, fl = rules["rating"]["stretch"], rules["rating"].get("floor", 0)
    if excluded: tier = "excluded"
    elif over:
        # over budget: shown only when the value is exceptional and nothing but the price is weak
        rest = [v for v in (r["location"], r["cozy"]) if v is not None]
        ok = fy_score >= S["min_for_you"] and r["price"] >= S["min_price_score"] and min(rest) >= fl
        tier = "stretch" if ok else "excluded"
        if not ok: excluded = "over budget"
    elif min(known) < rules["rating"].get("floor", 0): tier = "no"   # one weak score rules a flat out
    elif r["hits"] >= need: tier = "shortlist"            # near-perfect on enough scores already
    elif r["cozy"] is None and r["hits_possible"] >= need: tier = "read photos"   # coziness decides
    else: tier = "no"
    return {"id": o["id"], "url": o["url"], "street": o["street"], "district": o["district"],
            "price": o["price"], "area": o["area"], "rooms": o["rooms"], "floor": o["floor"], "floors": o["floors"],
            "km_anchor": round(km, 2), "expected": round(expected), "bills": round(bills), "bills_src": src,
            "worth": round(fy["worth"]), "value": round((fy["worth"] + bills) / (o["price"] + bills), 3),
            "for_you": fy_score, "over_budget": over,
            **r, "tier": tier, "excluded": excluded,
            "model": m["fitted"], "rules": rules["version"]}
