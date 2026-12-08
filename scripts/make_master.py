"""Collect every stored run into one file: results/master_runs.json.

Per run: judge, subset, method, file, number of logs and all metrics from
results/summary.json. Also includes the paired statistics from
results/quoted_numbers.json and the offline analyses. Only runs whose
prediction files are in results/ are listed; nothing is added by hand.
"""
import json, hashlib, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"

METHOD = {"aao": "All-at-Once (official prompt, unnumbered log)",
          "aao_idx": "All-at-Once + step numbers",
          "bs": "Binary Search",
          "dcs": "DCS (K=5)",
          "dcs1": "DCS (K=1)"}
SUBSET = {"orig_alg": "Who&When algorithm-generated",
          "orig_hand": "Who&When hand-crafted",
          "cascade_alg": "CARMA-Cascade"}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    summary = {r["run"]: r for r in json.loads((RES / "summary.json").read_text())}
    runs = []
    for f in sorted(RES.glob("*/*.jsonl")):
        judge = f.parent.name
        m = re.match(r"(orig_alg|orig_hand|cascade_alg)_(.+?)_gt(\d)_(L\d)(_rerun)?$", f.stem)
        if not m:
            continue
        subset, method, gt, obs, rerun = m.groups()
        rows = [json.loads(l) for l in f.open(encoding="utf-8") if l.strip()]
        key = f"{judge}/{f.stem}"
        runs.append({
            "run_id": key,
            "judge": judge,
            "subset": SUBSET.get(subset, subset),
            "method": METHOD.get(method, method),
            "method_id": method,
            "ground_truth_shown": gt == "1",
            "observability": obs,
            "repeat": "re-run (20-log check)" if rerun else "main run",
            "file": str(f.relative_to(ROOT)),
            "sha256": sha(f),
            "n_logs": len(rows),
            "metrics": summary.get(key),
        })
        if method == "dcs":   # one DCS file is scored as several predictors
            pre, post = f"{judge}/{subset}_", f"_gt{gt}_{obs}"
            runs[-1]["metrics"] = {
                d: summary.get(pre + d + post)
                for d in ["dcs_top1", "carr", "carr_temporal", "dcs_earliest", "dcs_origin"]}
    out = {
        "description": "All attribution runs stored in this repository, with metrics and paired statistics.",
        "judges": sorted({r["judge"] for r in runs}),
        "n_runs": len(runs),
        "dcs_predictors": {"dcs_top1": "DCS top-1 (the method)", "carr": "DCS + CARR re-ranking", "carr_temporal": "CARR, temporal-only ablation", "dcs_earliest": "earliest candidate in the list", "dcs_origin": "earliest candidate tagged origin"},
        "metric_keys": {
            "agent_s": "strict agent accuracy (%)", "step_s": "strict step accuracy (%)",
            "step_l": "lenient step accuracy, official substring scoring (%)",
            "top3": "gold step in top-3 (%)", "rtr": "rollback-trigger rate (%)",
            "late": "predictions after t* (%)", "distract": "distraction rate (%)",
            "reexec": "re-executed share of the log (%)",
            "step_s_ci": "95% bootstrap CI of step_s", "calls": "LLM calls per log",
            "in_tok": "mean input tokens", "out_tok": "mean output tokens", "latency_s": "mean latency (s)"},
        "runs": runs,
        "paired_statistics": json.loads((RES / "quoted_numbers.json").read_text()),
        "offline_analyses": {p.stem: json.loads(p.read_text())
                             for p in [RES / "extra_analysis.json", RES / "flatten_carr.json",
                                       RES / "sensitivity.json", RES / "analysis.json"] if p.exists()},
    }
    (RES / "master_runs.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("runs:", len(runs), "judges:", out["judges"])


if __name__ == "__main__":
    main()
