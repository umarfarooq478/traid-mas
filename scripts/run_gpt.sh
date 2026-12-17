#!/usr/bin/env bash
# Run every method for one OpenAI judge. Resumable: re-run the same command after any crash.
# usage: bash scripts/run_gpt.sh gpt-5-mini        (needs OPENAI_API_KEY in .env or the environment)
set -e
cd "$(dirname "$0")/.."
M="openai:$1"
R="python3 -P scripts/run.py --model $M --workers ${WORKERS:-4}"
for meth in aao aao_idx dcs1 dcs; do $R --method $meth --subset alg --gt 1; done
for meth in aao dcs;              do $R --method $meth --subset hand --gt 1; done
for meth in aao_idx dcs;          do $R --method $meth --subset alg --gt 1 --variant cascade --inject_model ministral-8b-latest; done
echo "DONE -> results/$1/"
