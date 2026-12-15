"""Run: python3 tests/test_pipeline.py"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
import core

m, rules = core.load_model(), core.load_rules()
L = core.parse_raw(ROOT / "data" / f"raw_{m['fitted']}.txt")
ref = {r["id"]: r for r in json.loads((ROOT / "out" / "listings.json").read_text())["rows"]}
deep = {r["id"]: r for r in json.loads((ROOT / "deep" / "deep.json").read_text())["rows"]}

# 1. the frozen model prices every fitted listing exactly as the fit did
bad = [(i, round(core.predict(L[i], m)), ref[i]["expected"]) for i in ref if abs(core.predict(L[i], m) - ref[i]["expected"]) > 0.51]
print(f"frozen model vs fit: {len(ref) - len(bad)}/{len(ref)} identical expected rents", bad[:5])

# 2. the coded rating against the hand ratings in the 15 Dec handoff (price, cozy, location)
HAND = {"1515346": (8, 8.5, 10), "1245744": (8, 8.5, 9), "1513136": (9, 7, 9.5), "1334826": (9, 8, 7.5),
        "1334156": (10, 6, 9.5), "1517454": (6, 8.5, 10), "1518166": (5, 10, 9)}
for i, hand in HAND.items():
    e = core.evaluate(L[i], m, rules, deep.get(i))
    got = (e["price"], e["cozy"], e["location"])
    print(i, f"{e['street']:<18}", "all-in", e["all_in"], "hand", hand, "code", got, "tier", e["tier"], "| for-you", e["for_you"])
