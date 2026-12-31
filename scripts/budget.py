"""Spend of the current experiment round: sums tokens in result rows written after results/_budget/start_epoch.
GPT cost uses results/prices.json; Mistral is reported as tokens plus an estimate at MISTRAL_USD_PER_M (assumed, not official)."""
import json, os, glob, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
start = float(open(os.path.join(ROOT, "results/_budget/start_epoch")).read())
P = json.load(open(os.path.join(ROOT, "results/prices.json")))
ASSUMED = float(os.environ.get("MISTRAL_USD_PER_M", "0.3"))   # conservative guess for in+out, USD per 1M tokens
seen = json.load(open(os.path.join(ROOT, "results/_budget/baseline_lines.json"))) if os.path.exists(os.path.join(ROOT, "results/_budget/baseline_lines.json")) else {}
tot = {}
for f in glob.glob(os.path.join(ROOT, "results/*/*.jsonl")):
    model = os.path.basename(os.path.dirname(f)); rel = os.path.relpath(f, ROOT)
    lines = open(f).read().splitlines()[seen.get(rel, 0):]
    if not lines: continue
    t = tot.setdefault(model, [0, 0, 0])
    for l in lines:
        r = json.loads(l); t[0] += r.get("in_tok", 0) or 0; t[1] += r.get("out_tok", 0) or 0; t[2] += 1
usd = 0.0
for m, (i, o, n) in sorted(tot.items()):
    p = P.get(m) or {}
    if p.get("input") is not None:
        c = (i * p["input"] + o * p["output"]) / 1e6; usd += c; tag = f"${c:.2f}"
    else:
        c = (i + o) * ASSUMED / 1e6; usd += c; tag = f"~${c:.2f} (assumed {ASSUMED}/M)"
    print(f"{m:24s} rows {n:5d}  in {i:>10,}  out {o:>8,}  {tag}")
print(f"ROUND TOTAL ~${usd:.2f} of $10 budget")
