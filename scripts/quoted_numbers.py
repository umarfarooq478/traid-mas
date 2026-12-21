"""Every paired statistic quoted in the paper text, recomputed from the result files (zero LLM calls).
Writes results/quoted_numbers.json."""
import json, random, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from traid import metrics as M  # noqa: E402
R = ROOT / "results"; MODELS = {"14B": "ministral-14b-latest", "Nemo": "open-mistral-nemo"}

def L(m, s):
    f = R / m / f"{s}.jsonl"; out = {}
    if f.exists():
        for l in f.read_text().splitlines():
            if l.strip():
                r = json.loads(l); out.setdefault(r["tid"], r)
    return out

def ok(r): return r["step"] is not None and int(r["step"]) == int(r["gold_step"])

def paired(A, B, ids):
    a = [ok(A[i]) for i in ids]; b = [ok(B[i]) for i in ids]
    n01, n10, p = M.mcnemar_exact(a, b); rng = random.Random(0); n = len(ids)
    d = sorted(sum(b[j] - a[j] for j in (rng.randrange(n) for _ in range(n))) / n for _ in range(5000))
    return {"n": n, "a": round(100 * sum(a) / n, 1), "b": round(100 * sum(b) / n, 1), "diff": round(100 * (sum(b) - sum(a)) / n, 1),
            "ci": [round(100 * d[125], 1), round(100 * d[4874], 1)], "b_wins": n01, "a_wins": n10, "p": round(p, 4)}

out = {}
for J, m in MODELS.items():
    o = {k: L(m, f"orig_alg_{k}_gt1_L0") for k in ("aao", "aao_idx", "dcs1", "dcs")}
    ids = sorted(set.intersection(*[set(v) for v in o.values()]))
    o_nz = [i for i in ids if o["dcs"][i]["gold_step"] > 0]
    out[J] = {"aao_vs_dcs": paired(o["aao"], o["dcs"], ids), "idx_vs_dcs": paired(o["aao_idx"], o["dcs"], ids),
              "idx_vs_dcs1": paired(o["aao_idx"], o["dcs1"], ids), "aao_vs_idx": paired(o["aao"], o["aao_idx"], ids),
              "idx_vs_dcs_tstar_gt0": paired(o["aao_idx"], o["dcs"], o_nz)}
    aao = o["aao"]
    out[J]["aao_step1_answers"] = sum(aao[i]["step"] == 1 for i in ids)
    out[J]["aao_step0_answers"] = sum(aao[i]["step"] == 0 for i in ids)
    out[J]["aao_missing"] = sum(aao[i]["step"] is None for i in ids)
    off = [aao[i]["step"] - aao[i]["gold_step"] for i in ids if aao[i]["step"] is not None]
    out[J]["aao_offset_plus1"] = round(100 * sum(x == 1 for x in off) / len(ids), 1)
    out[J]["aao_offset_minus1"] = round(100 * sum(x == -1 for x in off) / len(ids), 1)
    out[J]["aao_shift_minus1_acc"] = round(100 * sum(aao[i]["step"] is not None and aao[i]["step"] - 1 == aao[i]["gold_step"] for i in ids) / len(ids), 1)
    # cascade
    c = {k: L(m, f"cascade_alg_{k}_gt1_L0") for k in ("aao", "aao_idx", "dcs")}
    cid = sorted(set.intersection(*[set(v) for v in c.values()])); oid = lambda i: i.replace("-cas/", "/")
    e = {i: c["dcs"][i]["extra_error_steps"][0] for i in cid}
    cas = {}
    for k in c:
        late = [i for i in cid if c[k][i]["step"] is not None and c[k][i]["step"] > c[k][i]["gold_step"]]
        a = [ok(o[k][oid(i)]) for i in cid]; b = [ok(c[k][i]) for i in cid]
        n01, n10, p = M.mcnemar_exact(a, b)
        cas[k] = {"n": len(cid), "acc_orig": round(100 * sum(a) / len(cid), 1), "acc_cas": round(100 * sum(b) / len(cid), 1),
                  "worse": n10, "better": n01, "p": round(p, 4),
                  "dr_pre": round(100 * sum(o[k][oid(i)]["step"] == e[i] for i in cid) / len(cid), 1),
                  "dr_post": round(100 * sum(c[k][i]["step"] == e[i] for i in cid) / len(cid), 1),
                  "late_orig": sum(o[k][oid(i)]["step"] is not None and o[k][oid(i)]["step"] > o[k][oid(i)]["gold_step"] for i in cid),
                  "late_cas": len(late), "late_on_e": sum(c[k][i]["step"] == e[i] for i in late)}
    x = [c["aao_idx"][i]["step"] == e[i] for i in cid]; y = [c["dcs"][i]["step"] == e[i] for i in cid]
    n01, n10, p = M.mcnemar_exact(x, y)
    cas["dr_idx_vs_dcs"] = {"idx_only": n10, "dcs_only": n01, "p": p}
    out[J]["cascade"] = cas
# Binary Search sample
m = MODELS["14B"]; B = L(m, "orig_alg_bs_gt1_L0"); ids = sorted(B)
out["bs60"] = {k: paired(B, L(m, f"orig_alg_{k}_gt1_L0"), ids) for k in ("aao", "aao_idx", "dcs")}
for J, m in MODELS.items():
    h = L(m, "orig_hand_aao_gt1_L0"); d = L(m, "orig_hand_dcs_gt1_L0"); ids = sorted(set(h) & set(d))
    out[J]["hand"] = {"aao_vs_dcs": paired(h, d, ids), "aao_agent": round(100 * sum(M.agent_correct(h[i]["agent"], h[i]["gold_agent"]) for i in ids) / len(ids), 1)}
(R / "quoted_numbers.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=0)[:6000])
