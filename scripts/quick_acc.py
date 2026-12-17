"""Quick look at GPT test runs: step/agent accuracy per results file.
usage: python scripts/quick_acc.py              (all results/gpt-*/ folders)
       python scripts/quick_acc.py gpt-5.4-mini (one model)"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1] / "results"
dirs = [ROOT / a for a in sys.argv[1:]] or sorted(ROOT.glob("gpt-*"))
for d in dirs:
    for f in sorted(d.glob("*.jsonl")):
        rows = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
        if not rows:
            continue
        step = sum(r["step"] == r["gold_step"] for r in rows)
        agent = sum(r["agent"] == r["gold_agent"] for r in rows)
        late = sum(r["step"] is not None and r["step"] > r["gold_step"] for r in rows)
        none = sum(r["step"] is None for r in rows)
        tok = sum(r.get("in_tok", 0) + r.get("out_tok", 0) for r in rows)
        print(f"{d.name:22s} {f.stem:32s} n={len(rows):3d}  step {step}/{len(rows)}  agent {agent}/{len(rows)}  "
              f"too-late {late}  no-answer {none}  tokens {tok}")
        for r in rows if len(rows) <= 10 else []:
            mark = "OK " if r["step"] == r["gold_step"] else "X  "
            print(f"    {mark}{r['tid']:8s} predicted step {str(r['step']):>4} ({r['agent']})  gold step {r['gold_step']:>3} ({r['gold_agent']})")
