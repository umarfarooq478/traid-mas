"""API usage and cost for every run in results/<model>/*.jsonl.

Every record already stores calls, in_tok, out_tok and latency_s (logged by run.py from the API's
own usage field), so this needs no API calls. Prices come from results/prices.json (fill it in).

usage:
  python scripts/cost_report.py                 # spent so far, per model and per file
  python scripts/cost_report.py --plan gpt-5.6-sol   # also estimate the cost of a full run for that model
Writes results/cost_report.json and results/cost_report.md (paste-ready for the Responsible NLP checklist).
"""
import argparse, json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
FULL = {"orig_alg": 126, "orig_hand": 57, "cascade_alg": 111}            # logs per split
PLAN = {"orig_alg": ["aao", "aao_idx", "dcs1", "dcs"], "orig_hand": ["aao", "dcs"], "cascade_alg": ["aao_idx", "dcs"]}  # = run_gpt.ps1


def load(f):
    return [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]


def usd(model, tin, tout, prices):
    p = prices.get(model) or {}
    if p.get("input") is None or p.get("output") is None:
        return None
    return tin / 1e6 * p["input"] + tout / 1e6 * p["output"]


def fmt(x):
    return "TBD" if x is None else f"${x:,.2f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", nargs="*", default=[], help="models to estimate a full run for")
    a = ap.parse_args()
    pf = RES / "prices.json"
    prices = json.loads(pf.read_text()) if pf.exists() else {}

    rows, per_model = [], defaultdict(lambda: defaultdict(float))
    avg = defaultdict(list)                     # (split, method) -> per-log (in, out) across all models
    for d in sorted(p for p in RES.iterdir() if p.is_dir()):
        for f in sorted(d.glob("*.jsonl")):
            if f.stem.endswith("_rerun"):
                tag = "rerun"
            else:
                tag = ""
            recs = load(f)
            if not recs:
                continue
            tin = sum(r.get("in_tok", 0) for r in recs)
            tout = sum(r.get("out_tok", 0) for r in recs)
            calls = sum(r.get("calls", 1) for r in recs)
            lat = sum(r.get("latency_s", 0) for r in recs)
            cost = usd(d.name, tin, tout, prices)
            rows.append(dict(model=d.name, file=f.stem, logs=len(recs), calls=calls, in_tok=tin, out_tok=tout,
                             api_hours=round(lat / 3600, 2), usd=cost))
            m = per_model[d.name]
            m["logs"] += len(recs); m["calls"] += calls; m["in_tok"] += tin; m["out_tok"] += tout; m["api_hours"] += lat / 3600
            m["usd"] = None if (cost is None or m.get("usd", 0) is None) else m.get("usd", 0) + cost
            parts = f.stem.split("_")
            split, method = "_".join(parts[:2]), "_".join(parts[2:-2])
            if not tag:
                avg[(split, method)] += [(r.get("in_tok", 0), r.get("out_tok", 0)) for r in recs]

    print(f"{'model':22s} {'file':34s} {'logs':>5s} {'calls':>6s} {'in_tok':>11s} {'out_tok':>10s} {'API h':>6s} {'cost':>9s}")
    for r in rows:
        print(f"{r['model']:22s} {r['file']:34s} {r['logs']:5d} {r['calls']:6d} {r['in_tok']:11,d} {r['out_tok']:10,d} {r['api_hours']:6.2f} {fmt(r['usd']):>9s}")
    print("\nTOTAL per model")
    for k, m in per_model.items():
        print(f"  {k:22s} logs {int(m['logs']):5d}  calls {int(m['calls']):6d}  in {int(m['in_tok']):,}  out {int(m['out_tok']):,}  "
              f"API time {m['api_hours']:.1f} h  cost {fmt(m['usd'])}")

    plans = {}
    for model in a.plan:
        tin = tout = 0
        done = {f.stem: len(load(f)) for f in (RES / model).glob("*.jsonl")} if (RES / model).exists() else {}
        for split, methods in PLAN.items():
            for meth in methods:
                left = FULL[split] - done.get(f"{split}_{meth}_gt1_L0", 0)
                own = [(r.get("in_tok", 0), r.get("out_tok", 0)) for r in load(RES / model / f"{split}_{meth}_gt1_L0.jsonl")] \
                    if (RES / model / f"{split}_{meth}_gt1_L0.jsonl").exists() else []
                ref = own or avg.get((split, meth)) or avg.get((split, "dcs")) or [(0, 0)]
                tin += left * sum(x for x, _ in ref) / len(ref)
                tout += left * sum(y for _, y in ref) / len(ref)
        plans[model] = dict(remaining_in_tok=int(tin), remaining_out_tok=int(tout), usd=usd(model, tin, tout, prices))
        print(f"\nESTIMATE to finish a full run of {model}: ~{int(tin):,} input + ~{int(tout):,} output tokens = {fmt(plans[model]['usd'])}"
              f"  (rough: based on token averages of runs so far; reasoning models may use more output tokens)")

    out = dict(files=rows, per_model=per_model, plans=plans, prices_source=prices.get("_source_and_date"))
    (RES / "cost_report.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    md = ["| Judge | Logs | API calls | Input tokens | Output tokens | API time (h) | Cost (USD) |", "|---|---|---|---|---|---|---|"]
    for k, m in per_model.items():
        md.append(f"| {k} | {int(m['logs'])} | {int(m['calls'])} | {int(m['in_tok']):,} | {int(m['out_tok']):,} | {m['api_hours']:.1f} | {fmt(m['usd'])} |")
    md.append("\nAll models were used through hosted APIs (no local GPUs). Token counts are the providers' own usage fields. "
              "Not included: CARMA-Cascade construction calls (ministral-8b-latest, made once and cached) and failed calls.")
    (RES / "cost_report.md").write_text("\n".join(md), encoding="utf-8")
    print("\nwrote results/cost_report.json and results/cost_report.md")


if __name__ == "__main__":
    main()
