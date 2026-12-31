"""Build CARMA-Cascade-Pre: one independent error planted at a step 1 <= e < t* (label stays t*)."""
import dataclasses, json, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from traid import cascade, data
from traid.llm import make_llm
llm = make_llm("ministral-8b-latest", max_tokens=4096, temperature=0.7)
out = []
for tr in data.load("alg"):
    for attempt in range(8):
        try:
            t2, _ = cascade.make_cascade(llm, tr, 0, position="pre"); break
        except RuntimeError as e:
            print(tr.tid, "retry", attempt, str(e)[:120], flush=True); time.sleep(5 * (attempt + 1))
    else:
        raise SystemExit(f"failed {tr.tid}")
    if t2 is not None: out.append(t2)
p = ROOT / "data" / "cascade" / "alg_pre_seed0.json"
p.write_text(json.dumps([dataclasses.asdict(t) for t in out]), encoding="utf-8")
print(len(out), "pre logs written")
