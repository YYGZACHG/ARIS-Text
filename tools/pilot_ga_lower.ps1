$ErrorActionPreference = "Continue"
Set-Location "D:\dps Work\aris-unlearning-shift"
$py = "D:\dps Work\aris-unlearning-shift\.venv\Scripts\python.exe"
$base = "checkpoints\base_seed0.pt"
if (-not (Test-Path $base)) { Write-Host "base missing"; exit 1 }

foreach ($lr in @("0.001", "0.0005")) {
    Write-Host "===== GA lr $lr clip 1.0 ====="
    & $py -X utf8 code\unlearn.py --method ga --seed 0 --epochs 10 --lr $lr --batch_size 256 --grad_clip 1.0 --base_ckpt $base --out "checkpoints\ga_lr$($lr.Replace('.',''))_seed0.pt" 2>&1 | Tee-Object -FilePath "logs\pilot_ga_stable_lr$($lr.Replace('.','')).log"
    & $py -X utf8 code\evaluate.py --ckpt "checkpoints\ga_lr$($lr.Replace('.',''))_seed0.pt" --out "results\pilot_eval_ga_lr$($lr.Replace('.',''))_seed0.json" --forget_class 0 --corruptions gaussian_noise,glass_blur,snow,fog,jpeg_compression --severities 5 2>&1 | Tee-Object -FilePath "logs\pilot_ga_stable_lr$($lr.Replace('.',''))_eval.log"
}
Write-Host "PILOT GA LOWER DONE"
