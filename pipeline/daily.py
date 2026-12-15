"""Daily run: take today's raw snapshot, update the ledger, score what is new or repriced.

  python3 pipeline/daily.py data/raw_2026-12-16.txt 2026-12-16 [--model out/frozen.json] [--full-pass]

Writes state/ledger.json (one record per listing: when seen, every price, status) and
state/digest_DATE.json (the alert). --full-pass means every live search page was read, so
listings missing from the snapshot are marked gone; a newest-first refresh cannot tell.
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import core

ROOT = core.ROOT
STATE = ROOT / "state"


def run(raw, date, model_path=None, full_pass=False, quiet=False):
    m, rules = core.load_model(model_path), core.load_rules()
    deep_f = ROOT / "deep" / "deep.json"
    deep = {r["id"]: r for r in json.loads(deep_f.read_text())["rows"]} if deep_f.exists() else {}
    led_f = STATE / "ledger.json"
    led = json.loads(led_f.read_text()) if led_f.exists() else {}
    L = core.parse_raw(raw)
    first_run = not led
    new, repriced = [], []
    for i, o in L.items():
        rec = led.get(i)
        if rec is None:
            led[i] = {"first_seen": date, "last_seen": date, "prices": [[date, o["price"]]], "status": "live"}
            new.append(i)
        else:
            if full_pass: rec["last_seen"], rec["status"] = date, "live"
            if o["price"] and o["price"] != rec["prices"][-1][1]:
                rec["prices"].append([date, o["price"]]); rec["last_seen"] = date
                repriced.append(i)
    gone = []
    if full_pass:
        for i, rec in led.items():
            if i not in L and rec["status"] == "live":
                rec["status"], rec["gone"] = "gone", date; gone.append(i)
    for i, d in deep.items():                       # detail pages also tell us about reservations
        if i in led and d.get("reserved"): led[i]["status"] = "reserved"
    STATE.mkdir(exist_ok=True)
    led_f.write_text(json.dumps(led, separators=(",", ":")))
    if first_run:
        if not quiet: print(f"{date}: ledger started with {len(led)} listings; no alerts on the first run")
        return None
    rows = []
    for i in new + repriced:
        o = L[i]
        if not core.scorable(o):
            continue
        e = core.evaluate(o, m, rules, deep.get(i))
        e["why"] = "new" if i in new else f"price {led[i]['prices'][-2][1]:.0f} -> {o['price']:.0f}"
        rows.append(e)
    rows.sort(key=lambda e: -e["for_you"])
    cap = rules["alert"]["max_detail_reads_per_day"]
    digest = {"date": date, "model": m["fitted"], "rules": rules["version"], "new": len(new), "repriced": len(repriced),
              "gone": len(gone), "shortlist": [e for e in rows if e["tier"] == "shortlist"],
              "stretch": [e for e in rows if e["tier"] == "stretch"],
              "read_photos": [e for e in rows if e["tier"] == "read photos"][:cap],
              "read_photos_over_cap": max(0, sum(e["tier"] == "read photos" for e in rows) - cap),
              "counts": {t: sum(e["tier"] == t for e in rows) for t in ("shortlist", "stretch", "read photos", "no", "excluded")}}
    (STATE / f"digest_{date}.json").write_text(json.dumps(digest, ensure_ascii=False, indent=1))
    if not quiet:
        print(f"{date}: {len(new)} new, {len(repriced)} repriced, {len(gone)} gone | {digest['counts']}")
        for name in ("shortlist", "stretch", "read_photos"):
            for e in digest[name]:
                print(f"  {name:<11} {e['street']:<22} {e['all_in']:>4} all-in  {e['area']:.0f} m2  {e['floor']:.0f}/{e['floors']:.0f}  "
                      f"{e['km_anchor']:.1f} km  P{e['price']} C{e['cozy']} L{e['location']}  for-you {e['for_you']}  {e['why']}  {e['url']}")
    return digest


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    mp = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else None
    if mp: a.remove(mp)
    run(a[0], a[1], mp, "--full-pass" in sys.argv)
