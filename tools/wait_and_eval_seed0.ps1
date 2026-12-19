$ErrorActionPreference = "Continue"
Set-Location "D:\dps Work\aris-unlearning-shift"
$deadline = (Get-Date).AddMinutes(60)
Write-Host "waiting for stable SAU lr 0.001 pilot evaluation result..."
while ((Get-Date) -lt $deadline) {
    if (Test-Path "results\pilot_eval_sau_lr001_seed0.json") { break }
    Start-Sleep -Seconds 15
}
if (-not (Test-Path "results\pilot_eval_sau_lr001_seed0.json")) {
    Write-Host "TIMEOUT waiting for SAU lr 0.001 pilot"
    exit 1
}
Copy-Item "checkpoints\sau_lr001_seed0.pt" "checkpoints\sau_seed0.pt" -Force
Copy-Item "checkpoints\sau_lr001_seed0.json" "checkpoints\sau_seed0.json" -Force
Copy-Item "results\pilot_eval_sau_lr001_seed0.json" "results\pilot_eval_sau_seed0.json" -Force
Write-Host "stable SAU ready; starting full seed-0 evaluation"
& "tools\eval_final.ps1" -mode "seed0"
Write-Host "FULL SEED0 EVAL DONE"
