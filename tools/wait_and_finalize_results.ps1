# Wait for the final checkpoints/ablations, then run every final evaluation and
# regenerate all aggregates, tables, figures, and bootstrap statistics.
$ErrorActionPreference = "Continue"
Set-Location "D:\dps Work\aris-unlearning-shift"
$py = "D:\dps Work\aris-unlearning-shift\.venv\Scripts\python.exe"

$required = @(
    "checkpoints\retrain_seed2.pt",
    "checkpoints\sau_seed1.pt",
    "checkpoints\sau_seed2.pt",
    "results\eval_sau_ft_seed0.json"
)
while ($true) {
    $missing = @($required | Where-Object { -not (Test-Path $_) })
    if ($missing.Count -eq 0) { break }
    Write-Host ("waiting for: " + ($missing -join ", "))
    Start-Sleep -Seconds 60
}
Write-Host "ALL REQUIRED FINAL CHECKPOINTS/ABLATIONS PRESENT $(Get-Date -Format o)"

powershell.exe -NoProfile -ExecutionPolicy Bypass -File "D:\dps Work\aris-unlearning-shift\tools\eval_final.ps1" -mode all

# In case the ablation batch's own evaluations were interrupted, fill any gaps.
foreach ($name in @("sau_nocons", "sau_nocorrupt", "sau_ft")) {
    $ckpt = "checkpoints\${name}_seed0.pt"
    $out = "results\eval_${name}_seed0.json"
    if ((Test-Path $ckpt) -and -not (Test-Path $out)) {
        & $py -X utf8 code\evaluate.py --ckpt $ckpt --out $out --forget_class 0 2>&1 |
            Tee-Object -FilePath "logs\eval_${name}.log"
    }
}

foreach ($script in @(
    "code\analyze.py",
    "code\make_tables.py",
    "code\make_figures_results.py",
    "code\make_full_tables.py",
    "code\bootstrap_rank.py",
    "code\export_full.py",
    "tools\collect_final_numbers.py",
    "tools\check_eval_json.py"
)) {
    Write-Host "===== $script ====="
    & $py -X utf8 $script 2>&1 | Tee-Object -FilePath "logs\finalize_$([IO.Path]::GetFileNameWithoutExtension($script)).log"
    Write-Host "exit=$LASTEXITCODE"
}

"FINAL RESULTS READY $(Get-Date -Format o)" | Set-Content "logs\final_results_ready.txt" -Encoding ASCII
Write-Host "FINAL RESULTS PIPELINE DONE $(Get-Date -Format o)"
