# CARMA: Candidate-based Attribution of Root Failures in LLM Multi-Agent Systems

Code for the paper *"CARMA: Candidate-based Attribution of Root Failures in LLM Multi-Agent Systems"* (repository name: traid-mas)
(M. U. Farooq, FAST-NUCES Islamabad, Research Methodology course, 2026).

It contains

1. **A re-implementation of the base paper** — the three LLM-judge attribution methods (All-at-Once, Step-by-Step, Binary Search) of
   Zhang et al., *Which Agent Causes Task Failures and When?* (ICML 2025), with the official prompts, on the Who&When benchmark (`src/traid/baselines.py`).
2. **The proposed component** — Dense Candidate Scoring (DCS) + an Artifact Provenance Graph (APG) + Cascade-Aware Root Resolution (CARR) (`src/traid/carr.py`).
3. **CARMA-Cascade** — a multi-error variant of Who&When built by downstream error injection (`src/traid/cascade.py`).
4. **A controlled evaluation protocol** — strict vs. the original substring scoring, fixed observability levels (L0 outputs only, L1 + agent role specs),
   ground-truth on/off, top-k, distraction rate, rollback-trigger metrics, cost accounting, bootstrap CIs and McNemar tests (`src/traid/metrics.py`, `scripts/evaluate.py`).

## Setup

```bash
pip install -r requirements.txt
git clone https://github.com/mingyin1/Agents_Failure_Attribution.git ../ext/Agents_Failure_Attribution   # Who&When data (MIT)
echo MISTRAL_API_KEY=... > .env        # or GEMINI_API_KEY / GROQ_API_KEY / OPENROUTER_API_KEY
```

Set `WHOWHEN_DIR` if the dataset lives elsewhere.

## Running with GPT (Windows PowerShell)

Run these from the `traid-mas` folder. Replace `<MODEL>` with an exact model name from step 2, e.g. `gpt-4.1-mini`.

**1. One-time setup**
```powershell
git pull origin ccr-3210b5ee-os04am
pip install -r requirements.txt
# .env in the repo root must contain exactly one line:  OPENAI_API_KEY=sk-...
# Who&When data must exist at ..\ext\Agents_Failure_Attribution\Who&When
```

**2. List the GPT models your key can use**
```powershell
$k = (Get-Content .env) -replace 'OPENAI_API_KEY=',''
(Invoke-RestMethod https://api.openai.com/v1/models -Headers @{Authorization="Bearer $k"}).data.id | Sort-Object | Select-String gpt
```

**3. Test on 2 logs.** It should print `finished 2` with no `skipped` lines.
```powershell
python -P scripts\run.py --model openai:<MODEL> --method dcs --subset alg --limit 2
Remove-Item results\<MODEL> -Recurse     # delete the test output before the full run
```

**4. Full run, once per model.** It is resumable: if it stops, run the same command again.
```powershell
Set-ExecutionPolicy -Scope Process Bypass    # only if PowerShell blocks the script
.\scripts\run_gpt.ps1 <MODEL>
```
This runs:
- AAO, numbered AAO, DCS K=1 and DCS K=5 on the 126 algorithm-generated logs
- AAO and DCS on the 57 hand-crafted logs
- numbered AAO and DCS on the 111 CARMA-Cascade logs

**Quick test: 5 logs per split, all methods (about 40 calls per model)**
```powershell
.\scripts\run_gpt.ps1 gpt-5.6-sol -Limit 5
.\scripts\run_gpt.ps1 gpt-5.4-mini -Limit 5
python scripts\quick_acc.py                                   # accuracy + every prediction vs gold
python scripts\cost_report.py --plan gpt-5.6-sol gpt-5.4-mini   # tokens/cost so far + full-run estimate
```
Five logs only check that everything works and give a cost estimate; they cannot show which model is better. Runs resume, so the later full run (`.\scripts\run_gpt.ps1 <MODEL>`, no `-Limit`) only adds the missing logs.

**Pilot: one method, 30 logs, compared with the other judges on the same logs**
```powershell
python -P scripts\run.py --model openai:gpt-5.6-sol --method dcs --subset alg --limit 30
python scripts\compare_subset.py                  # DCS accuracy of every judge on the shared logs
```

**Pilot: distraction test on 30 cascade logs (about $1.50 for gpt-5.6-sol)**

```powershell
python -P scripts\run.py --model openai:gpt-5.6-sol --method aao_idx --subset alg --variant cascade --inject_model ministral-8b-latest --limit 30
python -P scripts\run.py --model openai:gpt-5.6-sol --method dcs --subset alg --variant cascade --inject_model ministral-8b-latest --limit 30
python scripts\compare_subset.py cascade_alg_aao_idx
python scripts\compare_subset.py cascade_alg_dcs
python scripts\quick_acc.py gpt-5.6-sol           # on cascade files, "too-late" is mostly the planted step
```

**5. Check the results**
- Output goes to `results\<MODEL>\*.jsonl`, one line per log.
- Failed logs are listed in `*.skipped` files. Re-running retries them.

```powershell
Get-ChildItem results\<MODEL>
(Get-Content results\<MODEL>\orig_alg_dcs_gt1_L0.jsonl).Count    # expect 126
```

**Cost and usage**

Every result line already stores `calls`, `in_tok`, `out_tok` and `latency_s`, taken from the API's own usage field.

1. Fill the per-1M-token prices in `results\prices.json` from the provider's pricing page.
2. Then run:
   ```powershell
   python scripts\cost_report.py                              # spent so far, per model/file
   python scripts\cost_report.py --plan gpt-5.4-mini gpt-5.6-sol   # + estimate to finish a full run
   ```
3. It writes `results\cost_report.md`, a table ready for the Responsible NLP checklist compute and cost questions.

**6. Push the results**
```powershell
git add results
git commit -m "GPT results: <MODEL>"
git push origin ccr-3210b5ee-os04am
```

Never commit `.env`; it is gitignored. On Linux or Mac, use `bash scripts/run_gpt.sh <MODEL>` instead of the `.ps1` script.

## Reproduce every table

```bash
bash scripts/queue.sh                 # original LLM runs, priority-ordered, resumable (results/<model>/*.jsonl)
bash scripts/queue2.sh 14b & bash scripts/queue2.sh nemo   # revision controls: numbered AAO, DCS K=1, cascade, hand-crafted, BS/SBS
python scripts/extra_analysis.py      # zero-call analyses: offsets, calibration, cascade controls, rollback schedule
python scripts/evaluate.py            # -> results/summary.json, results/summary.csv
python scripts/make_tables.py         # -> paper/tables/*.tex
python scripts/sensitivity.py         # CARR gamma/beta sweep (no LLM calls)
python scripts/make_figures.py        # -> paper/figures/*.pdf
cd paper && latexmk -pdf main.tex    # IEEEtran
python scripts/verify_bib.py          # reference check -> research/reference_check.md
```

Every LLM response is cached under `cache/llm/` keyed by a hash of (model, prompts, generation config); re-running
any script with the cache present makes zero API calls and reproduces the numbers exactly. The cascade set is stored in `data/cascade/`.

Settings were fixed before any result was observed: see `research/preregistration.md`.

## Layout

```
src/traid/   llm.py (clients+cache) data.py baselines.py carr.py cascade.py metrics.py
scripts/     run.py queue.sh build_cascade.py evaluate.py make_tables.py make_figures.py sensitivity.py data_stats.py apg_stats.py
paper/       main.tex refs.bib workflow.tex figures/ tables/
research/    preregistration.md reference_check.md deviation_log.md review.md
results/     raw per-trajectory predictions (jsonl) + summaries
```

Baseline prompts are taken from the official Who&When repository (MIT licence, © the original authors).

## Results (algorithm-generated subset, L0, ground truth given, strict step accuracy)

| Judge | All-at-Once (reproduced) | DCS (ours) | DCS + CARR (ours) |
|---|---|---|---|
| ministral-14b | 14.3 | 40.5 | 40.5 |
| open-mistral-nemo | 13.5 | 41.3 | 39.7 |

CARMA-Cascade (14b): AAO 6.9 (n=58) vs DCS 41.4 on the same logs; DCS over all 111: 45.9, distraction rate 5.4%.
See `paper/main.pdf` and `research/deviation_log.md` for what was and was not run.

## Revision experiments (two-sided CARMA-Cascade, ablation, no-answer, repeats)

```bash
export OPENAI_API_KEY=...  MISTRAL_API_KEY=...
python scripts/build_cascade_pre.py                      # errors planted before t* (ministral-8b) -> data/cascade/alg_pre_seed0.json
for m in aao_idx dcs1 dcs; do
  python scripts/run.py --model openai:gpt-5.4-mini --method $m --subset alg --variant cascade_pre
  python scripts/run.py --model openai:gpt-5.4-mini --method $m --subset alg --gt 0      # no correct answer
done
python scripts/run.py --model openai:gpt-5.4-mini --method dcs1 --subset alg --variant cascade
python scripts/run.py --model openai:gpt-5.4-mini --method aao_def     --subset alg     # ablation: + definition
python scripts/run.py --model openai:gpt-5.4-mini --method aao_defwarn --subset alg     # + propagation warning
LLM_RUN_SALT=run2 python scripts/run.py --model openai:gpt-5.4-mini --method dcs --subset alg --tag _r2   # repeat run
python scripts/make_rev_numbers.py                       # -> paper_acl/rev_numbers.tex
python scripts/budget.py                                 # spend of the current round
```
