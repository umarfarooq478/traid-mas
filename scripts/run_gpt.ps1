# Windows version of run_gpt.sh. Resumable: re-run after any crash.
# usage:  .\scripts\run_gpt.ps1 gpt-5.6-sol            (full run)
#         .\scripts\run_gpt.ps1 gpt-5.6-sol -Limit 5   (first 5 logs of every split, all methods)
param([Parameter(Mandatory=$true)][string]$Model, [int]$Workers = 4, [int]$Limit = 0)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
$M = "openai:$Model"
$L = @(); if ($Limit -gt 0) { $L = @("--limit", "$Limit") }
function Invoke-Run { python -P scripts/run.py --model $M --workers $Workers @L @args; if ($LASTEXITCODE -ne 0) { throw "run failed: $args" } }
foreach ($m in "aao","aao_idx","dcs1","dcs") { Invoke-Run --method $m --subset alg --gt 1 }
foreach ($m in "aao","dcs")                  { Invoke-Run --method $m --subset hand --gt 1 }
foreach ($m in "aao_idx","dcs")              { Invoke-Run --method $m --subset alg --gt 1 --variant cascade --inject_model ministral-8b-latest }
Write-Host "DONE -> results/$Model/"
