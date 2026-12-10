"""Numbers and tables for the 4-page workshop paper (paper_short/), recomputed from result files (zero LLM calls).

Judges are listed in paper_short/judges.json. A judge or method without a result file is printed as [TBD],
so new runs (e.g. GPT judges, the one-line control, the redesigned re-ranker) drop in by re-running this script.

Writes paper_short/numbers.tex (macros \\num{key}) and paper_short/tables/{clean,cascade}.tex.
"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from traid import metrics as M  # noqa: E402
import evaluate as EV  # noqa: E402

R = ROOT / "results"
OUT = ROOT / "paper_short"
JUDGES = json.loads((OUT / "judges.json").read_text())
TBD = r"\tbd"

# method id -> (file stem part, how to read the prediction)
METHODS = {
    "aao": ("aao", "step"),
    "aao_idx": ("aao_idx", "step"),
    "aao_idx_early": ("aao_idx_early", "step"),   # planned control: numbered AAO + one "earliest error" sentence
    "dcs1": ("dcs1", "step"),
    "dcs": ("dcs", "dcs_top1"),
    "dcs_earliest": ("dcs", "dcs_earliest"),
    "carr": ("dcs", "carr"),
    "carr2": ("carr2", "step"),                   # planned: redesigned post-judge provenance re-ranker
}


def load(model, stem):
    f = R / model / f"{stem}.jsonl"
    out = {}
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                out.setdefault(r["tid"], r)
    return out


def preds(model, subset, method):
    stem_part, how = METHODS[method]
    rows = load(model, f"{subset}_alg_{stem_part}_gt1_L0")
    if not rows:
        return None
    if how == "step":
        return {t: r["step"] for t, r in rows.items()}, rows
    return {t: EV.derive(r)[how][1] for t, r in rows.items()}, rows


def acc(p, gold, ids):
    return 100 * sum(p[i] is not None and int(p[i]) == int(gold[i]) for i in ids) / len(ids)


def paired(pa, pb, gold, ids, hit=None):
    hit = hit or (lambda p, i: p[i] is not None and int(p[i]) == int(gold[i]))
    a = [hit(pa, i) for i in ids]
    b = [hit(pb, i) for i in ids]
    n01, n10, p = M.mcnemar_exact(a, b)
    rng = random.Random(0)
    n = len(ids)
    d = sorted(sum(b[j] - a[j] for j in (rng.randrange(n) for _ in range(n))) / n for _ in range(5000))
    return {"diff": 100 * (sum(b) - sum(a)) / n, "lo": 100 * d[125], "hi": 100 * d[4874],
            "b_only": n01, "a_only": n10, "p": p}


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


def f1(x):
    return f"{x:.1f}"


def fp(p):
    if p < 0.001:
        return "<0.001"
    return "=1.00" if p >= 0.995 else "=" + f"{p:.2g}"


N = {}  # macro key -> value string


def main():
    (OUT / "tables").mkdir(parents=True, exist_ok=True)
    clean, casc, tests = {}, {}, []
    for J in JUDGES:
        key, model = J["key"], J["model"]
        # ---------- clean logs ----------
        P = {m: preds(model, "orig", m) for m in METHODS}
        have = {m: v for m, v in P.items() if v}
        if have:
            rows = next(iter(have.values()))[1]
            ids = sorted(set.intersection(*[set(v[0]) for v in have.values()]))
            gold = {i: rows[i]["gold_step"] for i in ids}
            T = {i: rows[i]["T"] for i in ids}
            clean[key] = {m: f1(acc(v[0], gold, ids)) for m, v in have.items()}
            clean[key]["step0"] = f1(100 * sum(gold[i] == 0 for i in ids) / len(ids))
            N["n-step0-logs"] = str(sum(gold[i] == 0 for i in ids))
            N["mean-T"] = f1(sum(T.values()) / len(ids))
            clean[key]["random"] = f1(100 * sum(1 / T[i] for i in ids) / len(ids))
            N[f"{key}-n-clean"] = str(len(ids))
            for m, v in clean[key].items():
                N[f"{key}-clean-{m}"] = v
            for a, b in (("aao", "aao_idx"), ("aao_idx", "dcs"), ("aao", "dcs"), ("aao_idx", "dcs1"),
                         ("dcs", "carr"), ("dcs", "carr2"), ("aao_idx", "aao_idx_early")):
                if a in have and b in have:
                    s = paired(have[a][0], have[b][0], gold, ids)
                    for k, v in s.items():
                        N[f"{key}-clean-{a}-{b}-{k}"] = fp(v) if k == "p" else (str(v) if isinstance(v, int) else f1(v))
            if "dcs" in have and "carr" in have:
                N[f"{key}-carr-changed"] = str(sum(have["dcs"][0][i] != have["carr"][0][i] for i in ids))
        # ---------- cascaded logs ----------
        C = {m: preds(model, "cascade", m) for m in ("aao", "aao_idx", "aao_idx_early", "dcs", "carr", "carr2")}
        haveC = {m: v for m, v in C.items() if v}
        if haveC:
            rows = next(iter(haveC.values()))[1]
            ids = sorted(set.intersection(*[set(v[0]) for v in haveC.values()]))
            gold = {i: rows[i]["gold_step"] for i in ids}
            inj = {i: set(rows[i]["extra_error_steps"]) for i in ids}
            oid = {i: i.replace("-cas/", "/") for i in ids}
            casc[key] = {}
            for m, v in haveC.items():
                p = v[0]
                d = {"acc_cas": f1(acc(p, gold, ids)),
                     "dr_cas": f1(100 * sum(p[i] in inj[i] for i in ids) / len(ids))}
                po = P.get(m)
                if po:
                    po = po[0]
                    d["acc_orig"] = f1(100 * sum(po.get(oid[i]) is not None and int(po[oid[i]]) == int(gold[i]) for i in ids) / len(ids))
                    d["dr_pre"] = f1(100 * sum(po.get(oid[i]) in inj[i] for i in ids) / len(ids))
                if "acc_orig" in d:
                    d["drop"] = f1(float(d["acc_orig"]) - float(d["acc_cas"]))
                casc[key][m] = d
                for k, x in d.items():
                    N[f"{key}-cas-{m}-{k}"] = x
            N[f"{key}-n-cas"] = str(len(ids))
            N[f"{key}-cas-chance"] = f1(100 * sum(len(inj[i]) / rows[i]["T"] for i in ids) / len(ids))
            if "aao_idx" in haveC and "dcs" in haveC:
                pa, pb = haveC["aao_idx"][0], haveC["dcs"][0]
                s_acc = paired(pa, pb, gold, ids)
                # distraction: "success" = NOT on the injected step, so b_only counts logs distracted only under aao_idx
                s_dr = paired(pa, pb, gold, ids, hit=lambda p, i: p[i] not in inj[i])
                for name, s in (("acc", s_acc), ("dr", s_dr)):
                    for k, v in s.items():
                        N[f"{key}-cas-{name}-{k}"] = fp(v) if k == "p" else (str(v) if isinstance(v, int) else f1(v))
                    tests.append((f"{key}-cas-{name}", s["p"]))
    if tests:
        for (name, _), a in zip(tests, holm([p for _, p in tests])):
            N[f"{name}-holm"] = fp(a)
        N["holm-family"] = str(len(tests))

    # calibration / earliness of DCS, from results/extra_analysis.json (scripts/extra_analysis.py)
    ex = json.loads((R / "extra_analysis.json").read_text())
    for J in JUDGES:
        e = ex.get(J["model"])
        if not e:
            continue
        c = e["calibration_dcs"]
        N[f"{J['key']}-meanp"], N[f"{J['key']}-top1acc"], N[f"{J['key']}-ece"] = f"{c['mean_top_p']:.2f}", f1(100 * c["top1_acc"]), f"{c['ECE']:.2f}"
        N[f"{J['key']}-dcs-early3"] = f1(e["offsets_dcs"]["-3"])
        N[f"{J['key']}-aao-early3"] = f1(e["offsets_aao"]["-3"])
        if "ceiling_dcs" in e:
            N[f"{J['key']}-inlist"] = f1(e["ceiling_dcs"]["top5"])
    if "dcs14b_median_top1_over_top2_prob" in ex:
        N["m14-ratio"] = f1(ex["dcs14b_median_top1_over_top2_prob"])

    # trivial baselines depend only on the data, not on the judge: copy them to judges without runs
    common = next((v for v in clean.values() if "step0" in v), {})
    for J in JUDGES:
        clean.setdefault(J["key"], {}).setdefault("step0", common.get("step0", TBD))
        clean[J["key"]].setdefault("random", common.get("random", TBD))
    N["step0"], N["random"] = common.get("step0", TBD), common.get("random", TBD)

    # ---------- macros ----------
    lines = ["% generated by scripts/make_short.py -- do not edit",
             r"\providecommand{\tbd}{\textbf{[TBD]}}",
             r"\makeatletter\newcommand{\num}[1]{\ifcsname num@#1\endcsname\csname num@#1\endcsname\else\tbd\fi}\makeatother"]
    for k, v in sorted(N.items()):
        lines.append(r"\expandafter\def\csname num@" + k + r"\endcsname{" + v + "}")
    (OUT / "numbers.tex").write_text("\n".join(lines) + "\n")

    # ---------- table 1: clean logs ----------
    cols = [J["key"] for J in JUDGES]
    head = " & ".join(J["short"] for J in JUDGES)
    rows_t1 = [("Always step 0", "step0"), ("Random step (expected)", "random"),
               ("AAO (official, unnumbered)", "aao"), ("AAO, numbered log", "aao_idx"),
               ("\\quad + ``earliest error'' sentence", "aao_idx_early"),
               ("DCS ($K{=}1$)", "dcs1"), ("DCS ($K{=}5$, top-1)", "dcs"),
               ("DCS + CARR (lexical APG, original)", "carr"), ("DCS + re-ranker (redesigned)", "carr2")]
    t = [r"\begin{tabular}{l" + "c" * len(cols) + "}", r"\toprule", r"Method & " + head + r" \\", r"\midrule"]
    for label, m in rows_t1:
        t.append(label + " & " + " & ".join(clean.get(c, {}).get(m, TBD) for c in cols) + r" \\")
        if m in ("random", "aao_idx_early"):
            t.append(r"\midrule")
    t += [r"\bottomrule", r"\end{tabular}"]
    (OUT / "tables" / "clean.tex").write_text("\n".join(t) + "\n")

    # ---------- table 2: cascaded logs ----------
    t = [r"\begin{tabular}{ll" + "cc" * len(cols) + "}", r"\toprule",
         r" & & " + " & ".join(r"\multicolumn{2}{c}{" + J["short"] + "}" for J in JUDGES) + r" \\",
         " ".join(r"\cmidrule(lr){%d-%d}" % (3 + 2 * k, 4 + 2 * k) for k in range(len(cols))),
         r"Method & & " + " & ".join(["Acc.", "DR"] * len(cols)) + r" \\", r"\midrule"]
    for label, m in (("AAO (official)", "aao"), ("AAO, numbered", "aao_idx"),
                     ("\\quad + ``earliest'' sentence", "aao_idx_early"), ("DCS (top-1)", "dcs"),
                     ("DCS + re-ranker (redesigned)", "carr2")):
        for phase, ka, kd in (("orig.", "acc_orig", "dr_pre"), ("casc.", "acc_cas", "dr_cas")):
            cells = []
            for c in cols:
                d = casc.get(c, {}).get(m, {})
                cells += [d.get(ka, TBD), d.get(kd, TBD)]
            t.append((label if phase == "orig." else "") + " & " + phase + " & " + " & ".join(cells) + r" \\")
        t.append(r"\addlinespace[2pt]")
    t[-1] = r"\bottomrule"
    t.append(r"\end{tabular}")
    (OUT / "tables" / "cascade.tex").write_text("\n".join(t) + "\n")
    print(json.dumps(N, indent=0)[:4000])


if __name__ == "__main__":
    main()
