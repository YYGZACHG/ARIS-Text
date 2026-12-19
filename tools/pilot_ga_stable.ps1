$ErrorActionPreference = "Continue"
Set-Location "D:\dps Work\aris-unlearning-shift"
$py = "D:\dps Work\aris-unlearning-shift\.venv\Scripts\python.exe"
$base = "checkpoints\base_seed0.pt"
if (-not (Test-Path $base)) { Write-Host "base missing"; exit 1 }

Write-Host "===== GA lr 0.01 clip 1.0 ====="
& $py -X utf8 code\unlearn.py --method ga --seed 0 --epochs 10 --lr 0.01 --batch_size 256 --grad_clip 1.0 --base_ckpt $base --out checkpoints\ga_seed0.pt 2>&1 | Tee-Object -FilePath logs\pilot_ga_stable_lr01.log
& $py -X utf8 code\evaluate.py --ckpt checkpoints\ga_seed0.pt --out results\pilot_eval_ga_seed0.json --forget_class 0 --corruptions gaussian_noise,glass_blur,snow,fog,jpeg_compression --severities 5 2>&1 | Tee-Object -FilePath logs\pilot_ga_stable_lr01_eval.log

Write-Host "===== GA lr 0.002 clip 1.0 ====="
& $py -X utf8 code\unlearn.py --method ga --seed 0 --epochs 10 --lr 0.002 --batch_size 256 --grad_clip 1.0 --base_ckpt $base --out checkpoints\ga_lr002_seed0.pt 2>&1 | Tee-Object -FilePath logs\pilot_ga_stable_lr002.log
& $py -X utf8 code\evaluate.py --ckpt checkpoints\ga_lr002_seed0.pt --out results\pilot_eval_ga_lr002_seed0.json --forget_class 0 --corruptions gaussian_noise,glass_blur,snow,fog,jpeg_compression --severities 5 2>&1 | Tee-Object -FilePath logs\pilot_ga_stable_lr002_eval.log
Write-Host "PILOT GA STABLE DONE"
