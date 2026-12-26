"""PROTOCOL part 12: version 8 against version 9. The sentence is the unit; its verdict is the worst over the tables."""
import collections, json, math, sys
from pathlib import Path
L = Path(__file__).parent
sys.path.insert(0, str(L / "v9_code/VlaRunner"))
from vlm_study import VERDICTS, sentence_verdicts
def load(p): return [json.loads(x) for x in Path(p).read_text().splitlines()]
def mcnemar(b, c): return min(1.0, 2 * sum(math.comb(b + c, k) for k in range(min(b, c) + 1)) / 2 ** (b + c)) if b + c else 1.0
def wilson(k, n, z=1.96):
    p = k / n; m = (p + z*z/2/n) / (1 + z*z/n); h = z / (1 + z*z/n) * math.sqrt(p*(1-p)/n + z*z/4/n/n); return f"{100*(m-h):.0f}-{100*(m+h):.0f}%"
rows = {v: load(L / f"run/{v}_kin.jsonl") for v in ("v8", "v9")}
by = {v: sentence_verdicts(r) for v, r in rows.items()}
assert by["v8"].keys() == by["v9"].keys()
for v in by:
    print(v, len(rows[v]), "answers; asked the model in", sum(bool(r["answer"]["probs"]) for r in rows[v]))
    for kind in [*dict.fromkeys(k for k, _ in by[v].values()), "total"]:
        got = collections.Counter(w for k, w in by[v].values() if kind in (k, "total")); n = sum(got.values())
        print(f"  {kind:9s} n={n:3d}", *(f"{w} {got[w]}" for w in VERDICTS), "| right", wilson(got["right"], n))
for want in ("right", "wrong_action"):
    for kind in ("total", *dict.fromkeys(k for k, _ in by["v8"].values())):
        pairs = [(by["v8"][t][1] == want, by["v9"][t][1] == want) for t in by["v8"] if kind in ("total", by["v8"][t][0])]
        b, c = sum(x and not y for x, y in pairs), sum(y and not x for x, y in pairs)
        print(f"{want:12s} {kind:9s} only v8 {b}, only v9 {c}, McNemar p = {mcnemar(b, c):.2g}")
for s in "ABC":
    a, z = load(L.parent / f"l1/v8_{s}.jsonl"), load(L / f"run/v9_{s}.jsonl")
    key = lambda r: (r["seed"], r["text"])
    print(s, "same questions:", sorted(map(key, a)) == sorted(map(key, z)))
    for v, r in (("v8", a), ("v9", z)): print(s, v, len(r), dict(collections.Counter(x["hybrid"]["verdict"] for x in r)))
