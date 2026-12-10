"""Numbers and tables for the 4-page workshop paper (paper_short/), recomputed from result files (zero LLM calls).

Judges are listed in paper_short/judges.json ("main": true -> main-text tables, else appendix).
Published comparison numbers are in paper_short/published.json (each with its source).
A judge or method without a result file is printed as [TBD], so new runs drop in by re-running this script.

Method ids and result files (results/<model>/<subset>_<part>_<stem>_gt1_L0.jsonl, subset orig|cascade, part alg|hand):
  aao            official All-at-Once (unnumbered log)                     stem aao
  aao_idx        All-at-Once on the numbered log                            stem aao_idx
  aao_idx_early  numbered All-at-Once + one "earliest error" sentence      stem aao_idx_early
  dcs1           DCS asked for a single step                                stem dcs1
  dcs            DCS top-1 (K=5)                                            stem dcs   (field candidates)
  dcs_earliest   earliest DCS candidate (ablation, derived)                 stem dcs
  carr_v0        original CARR weights (derived from the DCS run)           stem dcs
  carma          final CARMA = DCS + CARR (redesigned), top-1 in "step"     stem carma

Writes paper_short/numbers.tex (macros \\num{key}) and paper_short/tables/*.tex.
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
MAIN = [J for J in JUDGES if J.get("main")]
APPX = [J for J in JUDGES if not J.get("main")]
TBD = r"\tbd"

METHODS = {
    "aao": ("aao", "step"),
    "aao_idx": ("aao_idx", "step"),
    "aao_idx_early": ("aao_idx_early", "step"),
    "dcs1": ("dcs1", "step"),
    "dcs": ("dcs", "dcs_top1"),
    "dcs_earliest": ("dcs", "dcs_earliest"),
    "carr_v0": ("dcs", "carr"),
    "carma": ("carma", "step"),
}
PAIRS = [("aao", "aao_idx"), ("aao", "dcs"), ("aao_idx", "dcs"), ("aao_idx", "dcs1"), ("aao_idx", "aao_idx_early"),
         ("dcs", "carr_v0"), ("aao", "carma"), ("aao_idx", "carma"), ("dcs", "carma"), ("dcs_earliest", "carma")]
_CACHE = {}


def load(model, stem):
    f = R / model / f"{stem}.jsonl"
    out = {}
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                out.setdefault(r["tid"], r)
    return out


def preds(model, subset, part, method):
    stem_part, how = METHODS[method]
    rows = load(model, f"{subset}_{part}_{stem_part}_gt1_L0")
    if not rows:
        return None
    if how == "step":
        return {t: r["step"] for t, r in rows.items()}, rows
    key = (model, subset, part)
    if key not in _CACHE:
        _CACHE[key] = {t: EV.derive(r) for t, r in rows.items()}
    return {t: d[how][1] for t, d in _CACHE[key].items()}, rows


def acc(p, gold, ids):
    return 100 * sum(p.get(i) is not None and int(p[i]) == int(gold[i]) for i in ids) / len(ids)


def paired(pa, pb, gold, ids, hit=None):
    hit = hit or (lambda p, i: p.get(i) is not None and int(p[i]) == int(gold[i]))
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


def put(prefix, s):
    for k, v in s.items():
        N[f"{prefix}-{k}"] = fp(v) if k == "p" else (str(v) if isinstance(v, int) else f1(v))


N = {}
ACC = {}    # (judge, part) -> {method: acc string}
CAS = {}    # judge -> {method: {acc_orig, acc_cas, dr_pre, dr_cas}}


def main():
    (OUT / "tables").mkdir(parents=True, exist_ok=True)
    tests = []
    for J in JUDGES:
        key, model = J["key"], J["model"]
        N[f"name-{key}"] = J["short"]
        for part in ("alg", "hand"):
            P = {m: preds(model, "orig", part, m) for m in METHODS}
            have = {m: v for m, v in P.items() if v}
            if not have:
                continue
            rows = next(iter(have.values()))[1]
            ids = sorted(set.intersection(*[set(v[0]) for v in have.values()]))
            gold = {i: rows[i]["gold_step"] for i in ids}
            T = {i: rows[i]["T"] for i in ids}
            res = {m: f1(acc(v[0], gold, ids)) for m, v in have.items()}
            res["step0"] = f1(100 * sum(gold[i] == 0 for i in ids) / len(ids))
            res["random"] = f1(100 * sum(1 / T[i] for i in ids) / len(ids))
            ACC[(key, part)] = res
            N[f"n-{part}"] = str(len(ids))
            N[f"mean-T-{part}"] = f1(sum(T.values()) / len(ids))
            if part == "alg":
                N["n-step0-logs"] = str(sum(gold[i] == 0 for i in ids))
            for m, v in res.items():
                N[f"{key}-{part}-{m}"] = v
            for a, b in PAIRS:
                if a in have and b in have:
                    put(f"{key}-{part}-{a}-{b}", paired(have[a][0], have[b][0], gold, ids))
            if part == "alg" and "dcs" in have and "carr_v0" in have:
                N[f"{key}-carrv0-changed"] = str(sum(have["dcs"][0][i] != have["carr_v0"][0][i] for i in ids))
        # ---------- cascaded logs ----------
        C = {m: preds(model, "cascade", "alg", m) for m in ("aao", "aao_idx", "aao_idx_early", "dcs", "carma")}
        haveC = {m: v for m, v in C.items() if v}
        if not haveC:
            continue
        rows = next(iter(haveC.values()))[1]
        ids = sorted(set.intersection(*[set(v[0]) for v in haveC.values()]))
        gold = {i: rows[i]["gold_step"] for i in ids}
        inj = {i: set(rows[i]["extra_error_steps"]) for i in ids}
        oid = {i: i.replace("-cas/", "/") for i in ids}
        CAS[key] = {}
        for m, v in haveC.items():
            p = v[0]
            d = {"acc_cas": f1(acc(p, gold, ids)), "dr_cas": f1(100 * sum(p.get(i) in inj[i] for i in ids) / len(ids))}
            po = preds(model, "orig", "alg", m)
            if po:
                po = po[0]
                d["acc_orig"] = f1(100 * sum(po.get(oid[i]) is not None and int(po[oid[i]]) == int(gold[i]) for i in ids) / len(ids))
                d["dr_pre"] = f1(100 * sum(po.get(oid[i]) in inj[i] for i in ids) / len(ids))
                d["drop"] = f1(float(d["acc_orig"]) - float(d["acc_cas"]))
            CAS[key][m] = d
            for k, x in d.items():
                N[f"{key}-cas-{m}-{k}"] = x
        N["n-cas"] = str(len(ids))
        N["cas-chance"] = f1(100 * sum(len(inj[i]) / rows[i]["T"] for i in ids) / len(ids))
        for b in ("dcs", "carma"):
            if "aao_idx" in haveC and b in haveC:
                pa, pb = haveC["aao_idx"][0], haveC[b][0]
                s_acc = paired(pa, pb, gold, ids)
                s_dr = paired(pa, pb, gold, ids, hit=lambda p, i: p.get(i) not in inj[i])  # b_only: distracted only under aao_idx
                put(f"{key}-cas-{b}-acc", s_acc)
                put(f"{key}-cas-{b}-dr", s_dr)
                tests += [(f"{key}-cas-{b}-acc", s_acc["p"]), (f"{key}-cas-{b}-dr", s_dr["p"])]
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
        k = J["key"]
        N[f"{k}-meanp"], N[f"{k}-top1acc"], N[f"{k}-ece"] = f"{c['mean_top_p']:.2f}", f1(100 * c["top1_acc"]), f"{c['ECE']:.2f}"
        N[f"{k}-dcs-early3"] = f1(e["offsets_dcs"]["-3"])
        N[f"{k}-aao-early3"] = f1(e["offsets_aao"]["-3"])
        if "ceiling_dcs" in e:
            N[f"{k}-inlist"] = f1(e["ceiling_dcs"]["top5"])
            N[f"{k}-top3"] = f1(e["ceiling_dcs"]["top3"])
    if "dcs14b_median_top1_over_top2_prob" in ex:
        N["m14-ratio"] = f1(ex["dcs14b_median_top1_over_top2_prob"])

    # trivial baselines depend only on the data
    for part in ("alg", "hand"):
        common = next((v for (k, p), v in ACC.items() if p == part), {})
        for t in ("step0", "random"):
            N[f"{t}-{part}"] = common.get(t, TBD)
            for J in JUDGES:
                ACC.setdefault((J["key"], part), {}).setdefault(t, common.get(t, TBD))

    lines = ["% generated by scripts/make_short.py -- do not edit",
             r"\providecommand{\tbd}{\textbf{[TBD]}}",
             r"\makeatletter\newcommand{\num}[1]{\ifcsname num@#1\endcsname\csname num@#1\endcsname\else\tbd\fi}\makeatother"]
    for k, v in sorted(N.items()):
        lines.append(r"\expandafter\def\csname num@" + k + r"\endcsname{" + v + "}")
    (OUT / "numbers.tex").write_text("\n".join(lines) + "\n")

    write_main_table(MAIN, "main.tex", with_v0=False)
    write_main_table(APPX, "appendix_open.tex", with_v0=True)
    write_cascade(MAIN, "cascade.tex")
    write_cascade(APPX, "appendix_cascade.tex")
    write_sota()
    print(f"{len(N)} macros; main judges: {[J['short'] for J in MAIN]}")


def g(key, part, m):
    return ACC.get((key, part), {}).get(m, TBD)


def write_main_table(judges, name, with_v0):
    rows = [("Always step 0", "step0"), ("Random step (expected)", "random"), None,
            ("AAO (official)", "aao"), ("AAO, numbered log", "aao_idx"),
            ("\\quad + ``earliest error'' sentence", "aao_idx_early"), None,
            ("DCS, single step ($K{=}1$)", "dcs1"), ("DCS (top-1 of $K{=}5$)", "dcs"),
            ("DCS, earliest candidate", "dcs_earliest")]
    if with_v0:
        rows.append(("DCS + CARR (initial weights)", "carr_v0"))
    rows += [None, ("\\textbf{CARMA} (DCS + CARR)", "carma")]
    t = [r"\begin{tabular}{l" + "cc" * len(judges) + "}", r"\toprule",
         " & " + " & ".join(r"\multicolumn{2}{c}{" + J["short"] + "}" for J in judges) + r" \\",
         " ".join(r"\cmidrule(lr){%d-%d}" % (2 + 2 * k, 3 + 2 * k) for k in range(len(judges))),
         "Method & " + " & ".join(["Alg.", "Hand"] * len(judges)) + r" \\", r"\midrule"]
    for r in rows:
        if r is None:
            t.append(r"\midrule")
            continue
        label, m = r
        cells = [g(J["key"], p, m) for J in judges for p in ("alg", "hand")]
        if m == "carma":
            cells = [r"\textbf{" + c + "}" if c != TBD else c for c in cells]
        t.append(label + " & " + " & ".join(cells) + r" \\")
    t += [r"\bottomrule", r"\end{tabular}"]
    (OUT / "tables" / name).write_text("\n".join(t) + "\n")


def write_cascade(judges, name):
    t = [r"\begin{tabular}{l" + "cccc" * len(judges) + "}", r"\toprule",
         " & " + " & ".join(r"\multicolumn{4}{c}{" + J["short"] + "}" for J in judges) + r" \\",
         " ".join(r"\cmidrule(lr){%d-%d}" % (2 + 4 * k, 5 + 4 * k) for k in range(len(judges))),
         " & " + " & ".join([r"\multicolumn{2}{c}{Acc.}", r"\multicolumn{2}{c}{DR}"] * len(judges)) + r" \\",
         "Method & " + " & ".join(["orig.", "casc.", "pre", "casc."] * len(judges)) + r" \\", r"\midrule"]
    for label, m in (("AAO (official)", "aao"), ("AAO, numbered", "aao_idx"),
                     ("\\quad + ``earliest'' sentence", "aao_idx_early"), ("DCS (top-1)", "dcs"),
                     ("\\textbf{CARMA}", "carma")):
        cells = []
        for J in judges:
            d = CAS.get(J["key"], {}).get(m, {})
            cells += [d.get(k, TBD) for k in ("acc_orig", "acc_cas", "dr_pre", "dr_cas")]
        t.append(label + " & " + " & ".join(cells) + r" \\")
    t += [r"\bottomrule", r"\end{tabular}"]
    (OUT / "tables" / name).write_text("\n".join(t) + "\n")


def write_sota():
    pub = json.loads((OUT / "published.json").read_text())
    t = [r"\begin{tabular}{llccccc}", r"\toprule",
         r"Method & Judge & Train-free & LLM calls/log & GT & Alg. & Hand \\", r"\midrule"]
    for p in pub:
        t.append(" & ".join([p["method"] + r"~\citep{" + p["cite"] + "}", p["judge"], p["train_free"], p["calls"],
                             p["gt"], p["alg"], p["hand"]]) + r" \\")
    t.append(r"\midrule")
    for J in MAIN:
        t.append(" & ".join([r"\textbf{CARMA} (ours)", J["short"], "yes", "1", "yes",
                             g(J["key"], "alg", "carma"), g(J["key"], "hand", "carma")]) + r" \\")
    t += [r"\bottomrule", r"\end{tabular}"]
    (OUT / "tables" / "sota.tex").write_text("\n".join(t) + "\n")


if __name__ == "__main__":
    main()
