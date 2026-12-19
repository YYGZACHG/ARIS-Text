$ErrorActionPreference = "Continue"
Set-Location "D:\dps Work\aris-unlearning-shift"
$py = "D:\dps Work\aris-unlearning-shift\.venv\Scripts\python.exe"

# finalized from the seed-0 pilot (update if changed):
$ga_lr = "0.0005"
$sau_forget_weight = "0.1"

function Run-Unlearn($name, $arguments) {
    if (Test-Path "checkpoints\$name.pt") {
        Write-Host "===== skip $name (checkpoint exists) ====="
        return
    }
    Write-Host "===== $name ====="
    & $py -X utf8 @arguments 2>&1 | Tee-Object -FilePath "logs\unlearn_$name.log"
    Write-Host "exit=$LASTEXITCODE"
}

foreach ($s in @(1, 2)) {
    $base = "checkpoints\base_seed${s}.pt"
    if (-not (Test-Path $base)) { Write-Host "skip seed $s (base missing)"; continue }
    Run-Unlearn "ft_seed${s}" @("code\unlearn.py", "--method", "ft", "--seed", "$s", "--epochs", "10", "--lr", "0.01", "--batch_size", "256", "--base_ckpt", $base, "--out", "checkpoints\ft_seed${s}.pt")
    Run-Unlearn "ga_seed${s}" @("code\unlearn.py", "--method", "ga", "--seed", "$s", "--epochs", "10", "--lr", $ga_lr, "--batch_size", "256", "--grad_clip", "1.0", "--base_ckpt", $base, "--out", "checkpoints\ga_seed${s}.pt")
    Run-Unlearn "rl_seed${s}" @("code\unlearn.py", "--method", "rl", "--seed", "$s", "--epochs", "10", "--lr", "0.013", "--batch_size", "256", "--base_ckpt", $base, "--out", "checkpoints\rl_seed${s}.pt")
    Run-Unlearn "salun_seed${s}" @("code\unlearn.py", "--method", "salun", "--seed", "$s", "--epochs", "10", "--lr", "0.013", "--batch_size", "256", "--salun_ratio", "0.5", "--base_ckpt", $base, "--out", "checkpoints\salun_seed${s}.pt")
    Run-Unlearn "ssd_seed${s}" @("code\unlearn.py", "--method", "ssd", "--seed", "$s", "--batch_size", "128", "--base_ckpt", $base, "--out", "checkpoints\ssd_seed${s}.pt")
    Run-Unlearn "sau_seed${s}" @("code\unlearn.py", "--method", "sau", "--seed", "$s", "--epochs", "10", "--lr", "0.001", "--batch_size", "128", "--consistency_weight", "0.5", "--forget_weight", $sau_forget_weight, "--use_corrupt", "1", "--grad_clip", "1.0", "--base_ckpt", $base, "--out", "checkpoints\sau_seed${s}.pt")
}
Write-Host "UNLEARN REMAINING DONE"

