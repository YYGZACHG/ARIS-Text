$ErrorActionPreference = "Continue"
Set-Location "D:\dps Work\aris-unlearning-shift"
$py = "D:\dps Work\aris-unlearning-shift\.venv\Scripts\python.exe"
$base = "checkpoints\base_seed0.pt"
if (-not (Test-Path $base)) { Write-Host "base missing"; exit 1 }
if (-not (Test-Path "data\sau_retain_corrupt_seed0.npy")) { Write-Host "SAU array missing"; exit 1 }

Write-Host "===== SAU full lr=0.001 lambda_f=0.1 ====="
& $py -X utf8 code\unlearn.py --method sau --seed 0 --epochs 10 --lr 0.001 --batch_size 128 --consistency_weight 0.5 --forget_weight 0.1 --use_corrupt 1 --grad_clip 1.0 --base_ckpt $base --out checkpoints\sau_lr001_seed0.pt 2>&1 | Tee-Object -FilePath logs\pilot_sau_lr001.log
& $py -X utf8 code\evaluate.py --ckpt checkpoints\sau_lr001_seed0.pt --out results\pilot_eval_sau_lr001_seed0.json --forget_class 0 --corruptions gaussian_noise,glass_blur,snow,fog,jpeg_compression --severities 5 2>&1 | Tee-Object -FilePath logs\pilot_sau_lr001_eval.log
Write-Host "PILOT SAU LR001 DONE"
