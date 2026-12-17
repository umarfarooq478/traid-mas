# Windows version of run_gpt.sh. Resumable: re-run after any crash.
# usage:  .\scripts\run_gpt.ps1 gpt-5-mini
param([Parameter(Mandatory=$true)][string]$Model, [int]$Workers = 4)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
$M = "openai:$Model"
function R { python -P scripts/run.py --model $M --workers $Workers @args; if ($LASTEXITCODE -ne 0) { throw "run failed: $args" } }
foreach ($m in "aao","aao_idx","dcs1","dcs") { R --method $m --subset alg --gt 1 }
foreach ($m in "aao","dcs")                  { R --method $m --subset hand --gt 1 }
foreach ($m in "aao_idx","dcs")              { R --method $m --subset alg --gt 1 --variant cascade --inject_model ministral-8b-latest }
Write-Host "DONE -> results/$Model/"
