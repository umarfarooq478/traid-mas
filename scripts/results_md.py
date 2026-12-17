"""Readable summary of every number the paper uses (from paper_short/numbers.tex).
usage: python scripts/make_short.py && python scripts/results_md.py   -> results/RESULTS.md"""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
N = dict(re.findall(r'num@([^\\]+)\\endcsname\{([^}]*)\}', (ROOT / "paper_short/numbers.tex").read_text()))
J = [j for j in json.loads((ROOT / "paper_short/judges.json").read_text()) if not j["model"].startswith("TBD")]
M = ["aao", "aao_idx", "dcs1", "dcs", "dcs_earliest", "carr_v0", "carma"]
out = ["# Results (generated, do not edit)\n", "Source of truth: `results/<model>/*.jsonl`. "
       "Regenerate: `python scripts/make_short.py` then `python scripts/results_md.py`.\n"]
for part, title in (("alg", "Algorithm-generated logs"), ("hand", "Hand-crafted logs")):
    out += [f"\n## {title}: step accuracy (%)\n", "| Judge | " + " | ".join(M) + " | step-0 rule | random |", "|---" * (len(M) + 3) + "|"]
    for j in J:
        k = j["key"]
        out.append(f"| {j['short']} | " + " | ".join(N.get(f"{k}-{part}-{m}", "-") for m in M + ["step0", "random"]) + " |")
    out += ["\nPaired differences (b minus a): diff [95% CI], logs only b right vs only a right, exact McNemar p\n"]
    for j in J:
        for key in sorted(x[:-5] for x in N if x.startswith(f"{j['key']}-{part}-") and x.endswith("-diff")):
            out.append(f"- {j['short']} {key.split('-', 2)[2].replace('-', ' -> ')}: {N[key+'-diff']} "
                       f"[{N[key+'-lo']}, {N[key+'-hi']}], {N[key+'-b_only']} vs {N[key+'-a_only']}, p{N[key+'-p']}")
out += ["\n## CARMA-Cascade (111 logs, one planted later error)\n",
        "| Judge | Method | Acc. clean | Acc. cascaded | Drop | Distraction clean | Distraction cascaded |", "|---|---|---|---|---|---|---|"]
for j in J:
    for m in M:
        if f"{j['key']}-cas-{m}-acc_cas" in N:
            out.append(f"| {j['short']} | {m} | " + " | ".join(N.get(f"{j['key']}-cas-{m}-{x}", "-") for x in ("acc_orig", "acc_cas", "drop", "dr_pre", "dr_cas")) + " |")
out.append(f"\nChance distraction rate: {N.get('cas-chance')}%")
(ROOT / "results/RESULTS.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("wrote results/RESULTS.md")
