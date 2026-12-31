"""Summary for CARMA-Cascade-Pre (error planted at e < t*): accuracy and early-distraction rate (pred == e),
on the same logs before (clean) and after planting."""
import json, sys
J = {"gptA": "gpt-5.4-mini", "m14": "ministral-14b-latest", "nemo": "open-mistral-nemo"}
pre = {x["tid"].replace("-pre/", "/"): x["extra_error_steps"][0] for x in json.load(open("data/cascade/alg_pre_seed0.json"))}
def L(f):
    try: return {json.loads(l)["tid"].replace("-pre/", "/"): json.loads(l) for l in open(f)}
    except FileNotFoundError: return None
for k, m in J.items():
    for meth in ["aao_idx", "dcs1", "dcs"]:
        c, p = L(f"results/{m}/orig_alg_{meth}_gt1_L0.jsonl"), L(f"results/{m}/cascade_pre_alg_{meth}_gt1_L0.jsonl")
        if not c or not p: continue
        ids = [t for t in pre if t in c and t in p]; n = len(ids)
        f = lambda R, t, fn: fn(R[t])
        ac = 100 * sum(c[t]["step"] == c[t]["gold_step"] for t in ids) / n
        ap = 100 * sum(p[t]["step"] == p[t]["gold_step"] for t in ids) / n
        dc = 100 * sum(c[t]["step"] == pre[t] for t in ids) / n
        dp = 100 * sum(p[t]["step"] == pre[t] for t in ids) / n
        print(f"{k:5s} {meth:8s} n={n}  acc {ac:5.1f} -> {ap:5.1f}   picks e {dc:5.1f} -> {dp:5.1f}")
