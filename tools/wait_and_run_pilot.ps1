$ErrorActionPreference = "Continue"
Set-Location "D:\dps Work\aris-unlearning-shift"
$deadline = (Get-Date).AddMinutes(120)
Write-Host "waiting for base checkpoint and complete corruption arrays..."
while ((Get-Date) -lt $deadline) {
    $base = Test-Path "checkpoints\base_seed0.pt"
    $n_test = (Get-ChildItem "data\cifar10c" -Filter "*.npy" -ErrorAction SilentlyContinue | Measure-Object).Count
    $n_forget = (Get-ChildItem "data\cifar10c_forget_train" -Filter "*.npy" -ErrorAction SilentlyContinue | Measure-Object).Count
    if ($base -and $n_test -ge 78 -and $n_forget -ge 77) {
        Write-Host "ready: base=$base test_arrays=$n_test forget_arrays=$n_forget"
        break
    }
    if (((Get-Date).Minute % 2) -eq 0) {
        Write-Host "waiting $(Get-Date -Format o) base=$base test=$n_test forget=$n_forget"
    }
    Start-Sleep -Seconds 15
}
if (-not (Test-Path "checkpoints\base_seed0.pt")) {
    Write-Host "TIMEOUT waiting for base checkpoint"
    exit 1
}
Write-Host "starting pilot baselines"
& "tools\pilot_baselines.ps1"
Write-Host "wait-and-run-pilot completed"
