# 4-page workshop paper (ICLR 2027 template): CARMA = DCS + CARR

Build: `python3 scripts/make_short.py && cd paper_short && latexmk -pdf main.tex`

Every number comes from `numbers.tex` and `tables/*.tex`, written by `scripts/make_short.py` from `results/`.
- Missing results print as a red **[TBD]**.
- Blue **[check: ...]** notes mark claims that must be confirmed against the final numbers. Delete them before submission.

## To fill
1. **GPT judges (main text).** Put the model ids in `judges.json` (replace `TBD-gpt-a` / `TBD-gpt-b`). Save runs as
   `results/<model>/{orig,cascade}_{alg,hand}_<stem>_gt1_L0.jsonl`, same format as the Mistral runs (cascade: alg only).
   Stems: `aao`, `aao_idx`, `aao_idx_early`, `dcs1`, `dcs` (with `candidates`), `carma` (final CARR top-1 in `step`).
2. **Final CARR design.** Fill in Section 3 (`\tilde p` calibration, gamma/beta). Fix the design before scoring.
3. **Text.** Fill in the workshop name (header), the number of GPT runs, and the AI use statement. Rewrite the blue [check] sentences.
4. Published comparison numbers live in `published.json`, each with its source.
5. The Mistral judges are reported in Appendix A, including the null result for the initial CARR weights.
