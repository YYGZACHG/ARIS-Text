param([string]$mode = "all")
$ErrorActionPreference = "Continue"
Set-Location "D:\dps Work\aris-unlearning-shift"
$py = "D:\dps Work\aris-unlearning-shift\.venv\Scripts\python.exe"

$methods = @("base", "retrain", "ft", "ga", "rl", "ssd", "salun", "sau")
if ($mode -eq "seed0") { $seeds = @(0); $methods = @("base", "ft", "ga", "rl", "ssd", "salun", "sau") }
elseif ($mode -eq "seed0_all") { $seeds = @(0); $methods = @("base", "retrain", "ft", "ga", "rl", "ssd", "salun", "sau") }
elseif ($mode -eq "seeds12") { $seeds = @(1, 2) }
else { $seeds = @(0, 1, 2) }

foreach ($s in $seeds) {
    foreach ($m in $methods) {
        $ckpt = "checkpoints\${m}_seed${s}.pt"
        $out = "results\eval_${m}_seed${s}.json"
        if (-not (Test-Path $ckpt)) {
            Write-Host "skip $m seed $s (no checkpoint)"
            continue
        }
        if (Test-Path $out) {
            Write-Host "skip $m seed $s (result exists)"
            continue
        }
        Write-Host "===== eval $m seed $s ====="
        & $py -X utf8 code\evaluate.py --ckpt $ckpt --out $out --forget_class 0 2>&1 | Tee-Object -FilePath "logs\eval_${m}_seed${s}.log"
        Write-Host "exit=$LASTEXITCODE"
    }
}
Write-Host "EVAL DONE mode=$mode"
