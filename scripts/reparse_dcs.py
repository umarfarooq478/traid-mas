"""Re-parse logged DCS / DCS-K1 replies with the current parser (zero LLM calls).
Rewrites candidates, step and agent from the saved 'raw' reply; prints what changed.
usage: python scripts/reparse_dcs.py"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
from traid import carr, data  # noqa: E402
from run import load_cascade  # noqa: E402

trajs = {t.tid: t for sub in ("alg", "hand") for t in data.load(sub)}
trajs.update({t.tid: t for t in load_cascade("alg", None, 0)})
for f in sorted((ROOT / "results").glob("*/*_dcs*_L0*.jsonl")):
    rows = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
    changed = []
    for r in rows:
        if not r.get("raw") or len(r["raw"]) >= 3000:   # truncated raw -> keep the original parse
            continue
        c = carr.parse_dcs(r["raw"], trajs[r["tid"]])
        top = c[0] if c else None
        new = (top["step"] if top else None, top["agent"] if top else None)
        if new != (r["step"], r["agent"]) or len(c) != len(r.get("candidates") or []):
            changed.append(f"{r['tid']}: {r['step']}->{new[0]} (cands {len(r.get('candidates') or [])}->{len(c)})")
        r["candidates"], r["step"], r["agent"] = c, new[0], new[1]
    f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"{f.relative_to(ROOT)}: n={len(rows)} no-step={sum(r['step'] is None for r in rows)} changed={len(changed)} {changed[:5]}")
