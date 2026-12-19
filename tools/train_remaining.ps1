$ErrorActionPreference = "Continue"
Set-Location "D:\dps Work\aris-unlearning-shift"
$py = "D:\dps Work\aris-unlearning-shift\.venv\Scripts\python.exe"

function Run-Train($name, $arguments) {
    if (Test-Path "checkpoints\$name.pt") {
        Write-Host "===== skip $name (checkpoint exists) ====="
        return
    }
    Write-Host "===== train $name ====="
    & $py -X utf8 @arguments 2>&1 | Tee-Object -FilePath "logs\train_$name.log"
    Write-Host "exit=$LASTEXITCODE"
}

Run-Train "base_seed1" @("code\train_base.py", "--seed", "1", "--epochs", "80", "--batch_size", "256", "--lr", "0.2", "--out", "checkpoints\base_seed1.pt", "--forget_class", "0")
Run-Train "base_seed2" @("code\train_base.py", "--seed", "2", "--epochs", "80", "--batch_size", "256", "--lr", "0.2", "--out", "checkpoints\base_seed2.pt", "--forget_class", "0")
Run-Train "retrain_seed0" @("code\train_base.py", "--seed", "0", "--epochs", "80", "--batch_size", "256", "--lr", "0.2", "--exclude_class", "0", "--out", "checkpoints\retrain_seed0.pt", "--forget_class", "0")
Run-Train "retrain_seed1" @("code\train_base.py", "--seed", "1", "--epochs", "80", "--batch_size", "256", "--lr", "0.2", "--exclude_class", "0", "--out", "checkpoints\retrain_seed1.pt", "--forget_class", "0")
Run-Train "retrain_seed2" @("code\train_base.py", "--seed", "2", "--epochs", "80", "--batch_size", "256", "--lr", "0.2", "--exclude_class", "0", "--out", "checkpoints\retrain_seed2.pt", "--forget_class", "0")
Write-Host "TRAIN REMAINING DONE"
