"""Macros for the revision experiments (GPT-5.4-mini unless noted) -> paper_acl/rev_numbers.tex.
pre-*: CARMA-Cascade-Pre (error planted at 1 <= e < t*), same logs clean vs planted.
Also DCS-1 on CARMA-Cascade, runs without the correct answer (gt0), prompt ablation, repeat runs."""
import json
from math import comb
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT / "results" / "gpt-5.4-mini"
M = {}
def L(name, key=lambda t: t):
    p = G / name
    return {key(json.loads(l)["tid"]): json.loads(l) for l in p.read_text().splitlines()} if p.exists() else None
def pct(x, n): return f"{100 * x / n:.1f}"
def mcnemar(a, b):  # a, b: dict id -> bool ; returns (a_only, b_only, exact two-sided p)
    x = sum(a[i] and not b[i] for i in a); y = sum(b[i] and not a[i] for i in a); n = x + y
    p = 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(min(x, y) + 1)) / 2 ** n)
    return x, y, p
def fp(p): return "<0.001" if p < 0.001 else f"={p:.3f}" if p < 0.1 else f"={p:.2f}"

# --- errors planted before t*
pre = {x["tid"].replace("-pre/", "/"): (x["extra_error_steps"][0], len(x["steps"]))
       for x in json.loads((ROOT / "data/cascade/alg_pre_seed0.json").read_text())}
M["pre-n"] = str(len(pre))
M["pre-chance"] = f"{100 * sum(1 / T for _, T in pre.values()) / len(pre):.1f}"
import random, sys; sys.path.insert(0, str(ROOT / "src"))
from traid import cascade, data
M["pre-elig"] = str(sum(cascade.choose_step(t, random.Random(f"0-{t.tid}"), "pre") is not None for t in data.load("alg")))
acc, dr = {}, {}
for m in ["aao_idx", "dcs1", "dcs"]:
    c = L(f"orig_alg_{m}_gt1_L0.jsonl"); p = L(f"cascade_pre_alg_{m}_gt1_L0.jsonl", lambda t: t.replace("-pre/", "/"))
    ids = [t for t in pre if t in c and t in p]; n = len(ids)
    acc[m] = {t: p[t]["step"] == p[t]["gold_step"] for t in ids}
    dr[m] = {t: p[t]["step"] == pre[t][0] for t in ids}
    M[f"pre-{m}-acc_orig"] = pct(sum(c[t]["step"] == c[t]["gold_step"] for t in ids), n)
    M[f"pre-{m}-acc_pre"] = pct(sum(acc[m].values()), n)
    M[f"pre-{m}-dr_orig"] = pct(sum(c[t]["step"] == pre[t][0] for t in ids), n)
    M[f"pre-{m}-dr_pre"] = pct(sum(dr[m].values()), n)
    M[f"pre-{m}-drop"] = f"{float(M[f'pre-{m}-acc_orig']) - float(M[f'pre-{m}-acc_pre']):.1f}"
for a, b, k in [("aao_idx", "dcs", "aaoidx-dcs"), ("aao_idx", "dcs1", "aaoidx-dcs1"), ("dcs1", "dcs", "dcs1-dcs")]:
    x, y, p = mcnemar(dr[a], dr[b]); M[f"pre-dr-{k}-p"] = fp(p); M[f"pre-dr-{k}-aonly"] = str(x); M[f"pre-dr-{k}-bonly"] = str(y)
    x, y, p = mcnemar(acc[a], acc[b]); M[f"pre-acc-{k}-p"] = fp(p); M[f"pre-acc-{k}-aonly"] = str(x); M[f"pre-acc-{k}-bonly"] = str(y)

# --- errors planted before t*, Mistral judges (AAO# and DCS, one run each)
for j, model in [("m14", "ministral-14b-latest"), ("nemo", "open-mistral-nemo")]:
    Gj = ROOT / "results" / model
    Lj = lambda name, key=lambda t: t: {key(json.loads(l)["tid"]): json.loads(l) for l in (Gj / name).read_text().splitlines()}
    ja, jd = {}, {}
    for m in ["aao_idx", "dcs"]:
        c = Lj(f"orig_alg_{m}_gt1_L0.jsonl"); p = Lj(f"cascade_pre_alg_{m}_gt1_L0.jsonl", lambda t: t.replace("-pre/", "/"))
        ids = [t for t in pre if t in c and t in p]; n = len(ids)
        ja[m] = {t: p[t]["step"] == p[t]["gold_step"] for t in ids}
        jd[m] = {t: p[t]["step"] == pre[t][0] for t in ids}
        M[f"pre-{j}-{m}-n"] = str(n)
        M[f"pre-{j}-{m}-acc_orig"] = pct(sum(c[t]["step"] == c[t]["gold_step"] for t in ids), n)
        M[f"pre-{j}-{m}-acc_pre"] = pct(sum(ja[m].values()), n)
        M[f"pre-{j}-{m}-dr_pre"] = pct(sum(jd[m].values()), n)
    x, y, pv = mcnemar(jd["aao_idx"], jd["dcs"]); M[f"pre-{j}-dr-aaoidx-dcs-p"] = fp(pv)
    x, y, pv = mcnemar(ja["aao_idx"], ja["dcs"]); M[f"pre-{j}-acc-aaoidx-dcs-p"] = fp(pv)

# --- DCS-1 on CARMA-Cascade (errors after t*)
cas = {x["tid"]: x["extra_error_steps"][0] for x in json.loads((ROOT / "data/cascade/alg_seed0.json").read_text())}
cd = {}
for m in ["aao_idx", "dcs1", "dcs"]:
    R = L(f"cascade_alg_{m}_gt1_L0.jsonl"); n = len(R)
    cd[m] = {t: R[t]["step"] == cas[t] for t in R}
    C = L(f"orig_alg_{m}_gt1_L0.jsonl"); ids = [t for t in R if t.replace("-cas/", "/") in C]
    M[f"cas-{m}-acc_orig"] = pct(sum(C[t.replace("-cas/", "/")]["step"] == C[t.replace("-cas/", "/")]["gold_step"] for t in ids), len(ids))
    M[f"cas-{m}-acc"] = pct(sum(r["step"] == r["gold_step"] for r in R.values()), n)
    M[f"cas-{m}-dr"] = pct(sum(cd[m].values()), n)
for a, b, k in [("aao_idx", "dcs1", "aaoidx-dcs1"), ("dcs1", "dcs", "dcs1-dcs")]:
    x, y, p = mcnemar(cd[a], cd[b]); M[f"cas-dr-{k}-p"] = fp(p)

# --- no correct answer given, and prompt ablation (clean algorithm-generated logs)
res = {}
for m, tag in [("aao_idx", "gt1"), ("aao_def", "gt1"), ("aao_defwarn", "gt1"), ("dcs1", "gt1"), ("dcs", "gt1"),
               ("aao_idx", "gt0"), ("dcs1", "gt0"), ("dcs", "gt0")]:
    R = L(f"orig_alg_{m}_{tag}_L0.jsonl")
    res[(m, tag)] = {t: r["step"] == r["gold_step"] for t, r in R.items()}
    M[f"alg-{m}-{tag}"] = pct(sum(res[(m, tag)].values()), 126)
for a, b in [("aao_idx", "aao_def"), ("aao_def", "dcs1"), ("aao_idx", "dcs")]:
    ids = set(res[(a, "gt1")]) & set(res[(b, "gt1")])
    M[f"abl-{a}-{b}-p"] = fp(mcnemar({i: res[(a, 'gt1')][i] for i in ids}, {i: res[(b, 'gt1')][i] for i in ids})[2])
M["gt0-aaoidx-dcs-p"] = fp(mcnemar(res[("aao_idx", "gt0")], res[("dcs", "gt0")])[2])

# --- three runs (original run + two salted re-runs)
for v, n in [("orig", 126), ("cascade", 111)]:
    for m in ["aao_idx", "dcs"]:
        a, d = [], []
        for t in ["", "_r2", "_r3"]:
            R = L(f"{v}_alg_{m}_gt1_L0{t}.jsonl")
            a.append(100 * sum(r["step"] == r["gold_step"] for r in R.values()) / n)
            if v == "cascade": d.append(100 * sum(r["step"] in r["extra_error_steps"] for r in R.values()) / n)
        M[f"rep-{v}-{m}-acc-lo"], M[f"rep-{v}-{m}-acc-hi"] = f"{min(a):.1f}", f"{max(a):.1f}"
        if d: M[f"rep-{v}-{m}-dr-lo"], M[f"rep-{v}-{m}-dr-hi"] = f"{min(d):.1f}", f"{max(d):.1f}"

out = ["% generated by scripts/make_rev_numbers.py -- do not edit"]
out += [f"\\expandafter\\def\\csname num@{k}\\endcsname{{{v}}}" for k, v in sorted(M.items())]
(ROOT / "paper_acl" / "rev_numbers.tex").write_text("\n".join(out) + "\n")
for k, v in sorted(M.items()): print(k, v)
