"""Compare judges on the same logs (e.g. a 30-log pilot).
usage: python scripts/compare_subset.py                      (DCS, algorithm logs, logs the newest judge has)
       python scripts/compare_subset.py orig_alg_aao_idx     (another method)"""
import json, sys
from math import comb
from pathlib import Path
RES = Path(__file__).resolve().parents[1] / "results"
stem = (sys.argv[1] if len(sys.argv) > 1 else "orig_alg_dcs") + "_gt1_L0.jsonl"
runs = {d.name: {json.loads(l)["tid"]: json.loads(l) for l in (d / stem).read_text(encoding="utf-8").splitlines() if l.strip()}
        for d in sorted(RES.iterdir()) if (d / stem).exists()}
ids = sorted(set.intersection(*map(set, runs.values())), key=lambda t: int(t.split("/")[1]))
print(f"{stem}: {len(ids)} logs that every judge has ({', '.join(runs)})\n")
ok = {m: {i: r[i]["step"] == r[i]["gold_step"] for i in ids} for m, r in runs.items()}
for m in runs:
    late = sum(runs[m][i]["step"] is not None and runs[m][i]["step"] > runs[m][i]["gold_step"] for i in ids)
    print(f"  {m:22s} step acc {sum(ok[m].values()):3d}/{len(ids)} = {100*sum(ok[m].values())/len(ids):5.1f}%   too-late {late}")
p = lambda b, c: min(1.0, 2 * sum(comb(b + c, k) for k in range(min(b, c) + 1)) / 2 ** (b + c)) if b + c else 1.0
names = list(runs)
print("\nPairwise (logs only A right vs only B right, exact McNemar p):")
for i, a in enumerate(names):
    for b in names[i + 1:]:
        x = sum(ok[a][t] and not ok[b][t] for t in ids); y = sum(ok[b][t] and not ok[a][t] for t in ids)
        print(f"  {a} vs {b}: {x} vs {y}, p={p(x, y):.2f}")
print("\nNote: with ~30 logs, differences under ~15 points are not reliable.")
