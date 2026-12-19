$ErrorActionPreference = "Continue"
Set-Location "D:\dps Work\aris-unlearning-shift"
$py = "D:\dps Work\aris-unlearning-shift\.venv\Scripts\python.exe"
$base = "checkpoints\base_seed0.pt"

function Run-Step($name, $arguments) {
    Write-Host "===== $name ====="
    & $py -X utf8 @arguments 2>&1 | Tee-Object -FilePath "logs\pilot_$name.log"
    Write-Host "exit=$LASTEXITCODE"
}

if (-not (Test-Path $base)) {
    Write-Host "base checkpoint not found: $base"
    exit 1
}

Run-Step "base_eval" @("code\evaluate.py", "--ckpt", $base, "--out", "results\pilot_eval_base_seed0.json", "--forget_class", "0", "--corruptions", "gaussian_noise,glass_blur,snow,fog,jpeg_compression", "--severities", "5")

Run-Step "ft" @("code\unlearn.py", "--method", "ft", "--seed", "0", "--epochs", "10", "--lr", "0.01", "--batch_size", "256", "--base_ckpt", $base, "--out", "checkpoints\ft_seed0.pt")
Run-Step "ga" @("code\unlearn.py", "--method", "ga", "--seed", "0", "--epochs", "10", "--lr", "0.01", "--batch_size", "256", "--base_ckpt", $base, "--out", "checkpoints\ga_seed0.pt")
Run-Step "rl" @("code\unlearn.py", "--method", "rl", "--seed", "0", "--epochs", "10", "--lr", "0.013", "--batch_size", "256", "--base_ckpt", $base, "--out", "checkpoints\rl_seed0.pt")
Run-Step "salun" @("code\unlearn.py", "--method", "salun", "--seed", "0", "--epochs", "10", "--lr", "0.013", "--batch_size", "256", "--salun_ratio", "0.5", "--base_ckpt", $base, "--out", "checkpoints\salun_seed0.pt")
Run-Step "ssd" @("code\unlearn.py", "--method", "ssd", "--seed", "0", "--base_ckpt", $base, "--out", "checkpoints\ssd_seed0.pt", "--batch_size", "128")

foreach ($m in @("ft", "ga", "rl", "salun", "ssd")) {
    Run-Step "${m}_eval" @("code\evaluate.py", "--ckpt", "checkpoints\${m}_seed0.pt", "--out", "results\pilot_eval_${m}_seed0.json", "--forget_class", "0", "--corruptions", "gaussian_noise,glass_blur,snow,fog,jpeg_compression", "--severities", "5")
}
Write-Host "PILOT BASELINES DONE"
