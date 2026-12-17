"""Does provenance help where provenance exists? Split logs by whether the gold error step has any
downstream artifact link in the APG, and compare methods on each group (zero LLM calls).
usage: python scripts/apg_split.py   -> prints table, writes results/apg_split.json"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
from traid import carr, data  # noqa: E402
from evaluate import derive  # noqa: E402

trajs = {t.tid: t for s in ("alg", "hand") for t in data.load(s)}
linked = {}
for tid, tr in trajs.items():
    W = carr.provenance_graph(tr)
    linked[tid] = any(W[tr.mistake_step][i] > 0 for i in range(tr.T))
judges = [j["model"] for j in json.loads((ROOT / "paper_short/judges.json").read_text()) if not j["model"].startswith("TBD")]


def load(m, stem):
    f = ROOT / "results" / m / f"{stem}_gt1_L0.jsonl"
    return {json.loads(l)["tid"]: json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()} if f.exists() else {}


out = {}
for m in judges:
    for part in ("alg", "hand"):
        dcs = load(m, f"orig_{part}_dcs")
        if not dcs:
            continue
        preds = {"aao_idx": {k: r["step"] for k, r in load(m, f"orig_{part}_aao_idx").items()},
                 "dcs": {k: r["step"] for k, r in dcs.items()},
                 "carr_v0": {k: derive(r)["carr"][1] for k, r in dcs.items()},
                 "carr_temporal": {k: derive(r)["carr_temporal"][1] for k, r in dcs.items()}}
        for grp, flag in (("linked", True), ("unlinked", False)):
            ids = [k for k in dcs if linked[k] == flag]
            gold = {k: dcs[k]["gold_step"] for k in ids}
            row = {"n": len(ids)}
            for name, p in preds.items():
                if p:
                    row[name] = round(100 * sum(p.get(k) == gold[k] for k in ids) / max(1, len(ids)), 1)
            row["carr_changed"] = sum(preds["carr_v0"][k] != preds["dcs"][k] for k in ids)
            row["carr_fixed"] = sum(preds["carr_v0"][k] == gold[k] != preds["dcs"][k] for k in ids)
            row["carr_broke"] = sum(preds["dcs"][k] == gold[k] != preds["carr_v0"][k] for k in ids)
            row["gold_in_dcs_list"] = round(100 * sum(any(c["step"] == gold[k] for c in dcs[k]["candidates"] or []) for k in ids) / max(1, len(ids)), 1)
            out[f"{m}|{part}|{grp}"] = row
            print(f"{m:22s} {part:4s} {grp:8s} " + "  ".join(f"{k}={v}" for k, v in row.items()))
(ROOT / "results/apg_split.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
