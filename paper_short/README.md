# 4-page workshop paper (ICLR 2027 template)

Build: `python3 scripts/make_short.py && cd paper_short && latexmk -pdf main.tex`

Every number comes from `numbers.tex` and `tables/*.tex`, written by `scripts/make_short.py` from `results/`.
Missing results print as a red **[TBD]**.

## To fill
1. **GPT judges.** Put the model ids in `judges.json` (replace `TBD-gpt-a` / `TBD-gpt-b`) and save runs as
   `results/<model>/{orig,cascade}_alg_{aao,aao_idx,dcs,dcs1}_gt1_L0.jsonl` (same format as the Mistral runs).
2. **"Earliest" control.** Save it as method id `aao_idx_early` (numbered AAO + one sentence).
3. **Redesigned re-ranker.** Save it as method id `carr2`, with the `step` field = re-ranked top-1. Describe it in Section 4 and fix its design before scoring.
4. **Text [TBD]s.** Workshop name (header), number of GPT runs, the AI use statement, Tracedown-style walk-back baseline, propagating-injection variant.
5. Re-run the two build commands. The tables and text update automatically; then edit the sentences that describe GPT results.
