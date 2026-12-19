$ErrorActionPreference = "Continue"
Set-Location "D:\dps Work\aris-unlearning-shift"
$py = "D:\dps Work\aris-unlearning-shift\.venv\Scripts\python.exe"
$base = "checkpoints\base_seed0.pt"

function Run-Ablation($name, $arguments) {
    Write-Host "===== $name ====="
    & $py -X utf8 code\unlearn.py --method sau --seed 0 --epochs 10 --lr 0.001 --batch_size 128 `
        --grad_clip 1.0 --base_ckpt $base --out "checkpoints\${name}_seed0.pt" @arguments 2>&1 | Tee-Object -FilePath "logs\pilot_${name}.log"
    Write-Host "exit=$LASTEXITCODE"
    & $py -X utf8 code\evaluate.py --ckpt "checkpoints\${name}_seed0.pt" --out "results\eval_${name}_seed0.json" --forget_class 0 2>&1 | Tee-Object -FilePath "logs\eval_${name}.log"
}

if (-not (Test-Path $base)) { Write-Host "base missing"; exit 1 }
if (-not (Test-Path "data\sau_retain_corrupt_seed0.npy")) { Write-Host "SAU array missing"; exit 1 }

# no consistency regularization
Run-Ablation "sau_nocons" @("--consistency_weight", "0", "--forget_weight", "0.1", "--use_corrupt", "1")
# no corruption augmentation on retain
Run-Ablation "sau_nocorrupt" @("--consistency_weight", "0", "--forget_weight", "0.1", "--use_corrupt", "0")
# no forget term
Run-Ablation "sau_ft" @("--consistency_weight", "0.5", "--forget_weight", "0", "--use_corrupt", "1")

Write-Host "PILOT SAU ABLATIONS DONE"
