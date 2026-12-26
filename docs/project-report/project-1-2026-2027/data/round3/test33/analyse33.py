"""Protocol part 13: 3.3 (full) against 3.2 (v32), paired by scene. Written before the run. analyse33.py DIR"""
import json, math, random, sys
from collections import Counter
from pathlib import Path
from statistics import median
D = Path(sys.argv[1])
def load(part, c):
    rows = [json.loads(l) for f in sorted((D / part / "results").glob(f"{c}.w*.jsonl")) for l in f.read_text().splitlines()]
    assert len(rows) == len({r["key"] for r in rows}), "a scene counted twice"
    return {r["key"]: r for r in rows}
good = lambda r: bool(r["success"] and r["let_go"])
def exact(b, c):  # McNemar, two-sided
    n, k = b + c, min(b, c); return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0
def boot(values, f, n=10000):
    rng = random.Random(1); out = sorted(f(rng.choices(values, k=len(values))) for _ in range(n)); return out[int(n * .025)], out[int(n * .975)]
new, old = ({k: r for p in ("soft", "can") for k, r in load(p, c).items()} for c in ("full", "v32"))
print("scenes", len(new), len(old)); keys = sorted(new.keys() & old.keys())
def compare(name, ks):
    a, b = sum(good(new[k]) for k in ks), sum(good(old[k]) for k in ks); x = sum(good(new[k]) and not good(old[k]) for k in ks); y = sum(good(old[k]) and not good(new[k]) for k in ks)
    print(f"{name:9} 3.3 {a}/{len(ks)}  3.2 {b}/{len(ks)}  only 3.3 {x}, only 3.2 {y}, p = {exact(x, y):.2g}"); return x, y
for fam in sorted({r["family"] for r in new.values()}): compare(fam, [k for k in keys if new[k]["family"] == fam])
one = [k for k in keys if new[k]["family"] != "hold"]; x, y = compare("no hold", one); n, d = len(one), (x - y) / len(one)
se = math.sqrt(max(x + y + 1 - (x - y) ** 2 / n, 0)) / n
print(f"P1 difference {100*d:.2f} points, 95 % from {100*(d-1.96*se):.2f} to {100*(d+1.96*se):.2f} (one discordant pair added to the variance)")
for what, ks in (("cubes", [k for k in one if new[k]["family"] != "can"]), ("can", [k for k in one if new[k]["family"] == "can"])):
    for field in ("first_motion_s", "seconds"):
        pairs = [(new[k][field], old[k][field]) for k in ks if new[k][field] is not None and old[k][field] is not None and good(new[k]) and good(old[k])]
        diff = [p - q for p, q in pairs]; lo, hi = boot(diff, median)
        print(f"{what} {field}: median 3.3 {median(p for p, _ in pairs):.2f}, 3.2 {median(q for _, q in pairs):.2f}, paired difference {median(diff):.2f} ({lo:.2f} to {hi:.2f}), 3.3 smaller in {sum(v < 0 for v in diff)}/{len(diff)}")
for name, rows in (("3.3", new), ("3.2", old)):
    r = rows.values(); print(name, "failed", dict(Counter((q["family"], q["code"]) for q in r if not good(q))), "| other objects moved in", sum(bool(q["hit"]) for q in r), "runs | says done but is not", sum(q["claimed"] and not good(q) for q in r))
