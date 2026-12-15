"""Turn the collector's rows (JSON list from pipeline/collect.js) into the next raw snapshot.

  python3 pipeline/ingest.py collected.json data/raw_PREVIOUS.txt data/raw_NEW.txt

The new snapshot is the previous one plus the unseen listings; a listing seen again gets its
current price, so daily.py can record the change. Prints the most recent ids for the next run.
"""
import json, re, sys, pathlib

HEAT = [("kolektorinis", "K"), ("centrinis", "C"), ("dujinis", "D"), ("elektra", "E"), ("aeroterminis", "A"),
        ("geoterminis", "G"), ("kietu kuru", "S"), ("saulės", "P"), ("kita", "O")]


def n(s):
    m = re.search(r"\d+(?:[.,]\d+)?", (s or "").replace(" ", "").replace("\xa0", ""))
    return m.group(0).replace(",", ".") if m else ""


def heat_code(s):
    out = ""
    for part in (s or "").lower().split(","):
        part = part.strip()
        for key, c in HEAT:
            if key in part:
                if c not in out: out += c
                break
        else:
            if part and "O" not in out: out += "O"
    return out


def age_days(s):
    m = re.search(r"(\d+)\s*(d|sav|mėn)", s or "")
    return str(int(m.group(1)) * {"d": 1, "sav": 7, "mėn": 30}[m.group(2)]) if m else "0"


def main(collected, prev, new):
    rows = json.loads(pathlib.Path(collected).read_text(encoding="utf-8"))
    lines = pathlib.Path(prev).read_text(encoding="utf-8").splitlines()
    dists, streets = lines[0][2:].split("|"), lines[1][2:].split("|")
    old = {ln.split(";")[0]: ln.split(";") for ln in lines[2:]}
    added = repriced = 0
    def idx(lst, v):
        if v not in lst: lst.append(v)
        return str(lst.index(v))
    for r in rows:
        p = r["p"]
        fl, _, fls = (p.get("Aukštų sk.", "").split(" ")[0]).partition("/")
        if r["id"] in old:
            if r["price"] and old[r["id"]][12] != str(r["price"]):
                old[r["id"]][12] = str(r["price"]); repriced += 1
            continue
        pj = "2" if "coliving" in r.get("cls", "") else "0"
        old[r["id"]] = [r["id"], f"{r['lat']:.5f}", f"{r['lng']:.5f}", idx(dists, r["d"]), idx(streets, r["s"]),
                        n(p.get("Kambariai")), n(p.get("Plotas")), n(fl), n(fls), n(p.get("Metai")),
                        n(p.get("Renovacijos metai")), heat_code(p.get("Šildymas")), str(r["price"] or ""),
                        n(r.get("dep")), "", "", "0", "0", pj, "", "", "", age_days(r.get("added")), "0", "0"]
        added += 1
    out = ["D:" + "|".join(dists), "S:" + "|".join(streets)] + [";".join(v) for v in old.values()]
    pathlib.Path(new).write_text("\n".join(out) + "\n", encoding="utf-8")
    recent = sorted(old, key=int)[-45:]
    print(f"seen {len(rows)}, new {added}, repriced {repriced}, snapshot {len(old)} listings")
    print("known ids for the next collector run:", ",".join(recent))


if __name__ == "__main__":
    main(*sys.argv[1:4])
