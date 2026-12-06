"""Re-parse logged All-at-Once answers with the robust parser (zero LLM calls).

The official Who&When regexes reject answers such as '**Step Number:** **6**' or 'Step Number: Step 4',
which judges often produce, especially on numbered logs. The official parse is kept in
'step_official' / 'agent_official'; 'step' / 'agent' are replaced by the robust parse.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from traid.baselines import parse_agent_step, parse_agent_step_official  # noqa: E402

for f in sorted((ROOT / "results").glob("*/*_aao*_L0*.jsonl")):
    rows = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
    changed = 0
    for r in rows:
        if "raw" not in r:
            continue
        oa, os_ = parse_agent_step_official(r["raw"])
        a, s = parse_agent_step(r["raw"])
        r.setdefault("step_official", os_); r.setdefault("agent_official", oa)
        if (a, s) != (r["agent"], r["step"]):
            changed += 1
        r["agent"], r["step"] = a, s
    f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    none_o = sum(r["step_official"] is None for r in rows); none_n = sum(r["step"] is None for r in rows)
    print(f"{f.relative_to(ROOT)}: n={len(rows)} missing step official={none_o} robust={none_n} changed={changed}")
