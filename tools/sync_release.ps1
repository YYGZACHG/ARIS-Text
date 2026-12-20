$ErrorActionPreference = "Stop"
Set-Location "D:\dps Work\aris-unlearning-shift"
$dst = "release\unlearn-c"

# code and tools
Copy-Item "code\*.py" "$dst\code\" -Force
Copy-Item "tools\*.py","tools\*.ps1" "$dst\tools\" -Force

# paper source and compiled PDF
$paper = "$dst\paper"
if (-not (Test-Path $paper)) { New-Item -ItemType Directory -Path $paper | Out-Null }
foreach ($f in @("main.tex", "preamble.tex", "cvpr.sty", "main.bib", "ieeenat_fullname.bst", "main.pdf",
                 "main_submission.pdf", "supplementary.pdf", "README.md",
                 "PAPER_CLAIM_AUDIT.md", "PAPER_CLAIM_AUDIT.json", "CITATION_AUDIT.json",
                 "CITATION_AUDIT.md")) {
    if (Test-Path "paper\$f") { Copy-Item "paper\$f" "$paper\$f" -Force }
}
foreach ($d in @("sec", "figures")) {
    if (Test-Path "paper\$d") {
        if (-not (Test-Path "$paper\$d")) { New-Item -ItemType Directory -Path "$paper\$d" | Out-Null }
        Copy-Item "paper\$d\*" "$paper\$d\" -Recurse -Force
    }
}
Copy-Item "paper\tab_*.tex" "$paper\" -Force -ErrorAction SilentlyContinue

# results and ARIS artifacts
if (-not (Test-Path "$dst\results")) { New-Item -ItemType Directory -Path "$dst\results" | Out-Null }
Copy-Item "results\eval_*.json" "$dst\results\" -Force -ErrorAction SilentlyContinue
Copy-Item "results\pilot_eval_*.json" "$dst\results\" -Force -ErrorAction SilentlyContinue
foreach ($f in @("aggregate.json", "full_results.csv", "full_results_mean.csv", "clean_results.csv",
                 "rank_bootstrap.json", "main_table.md", "delta_table.md", "final_numbers.md", "README.md",
                 "PROTOCOL.md")) {
    if (Test-Path "results\$f") { Copy-Item "results\$f" "$dst\results\$f" -Force }
}
Copy-Item "results\per_corruption_*.md" "$dst\results\" -Force -ErrorAction SilentlyContinue
if (Test-Path "results\stability") {
    if (-not (Test-Path "$dst\results\stability")) { New-Item -ItemType Directory -Path "$dst\results\stability" | Out-Null }
    Copy-Item "results\stability\*" "$dst\results\stability\" -Recurse -Force
}

if (-not (Test-Path "$dst\aris")) { New-Item -ItemType Directory -Path "$dst\aris" | Out-Null }
foreach ($f in @("RESEARCH_REVIEW_REQUEST.md", "RESEARCH_REVIEW.md", "OPTIMIZATION_STABILITY.md",
                 "NARRATIVE_REPORT.md", "AUTO_REVIEW.md", "CLAIM_AUDIT.md", "CITATION_AUDIT.md",
                 "FINAL_REPORT.md")) {
    if (Test-Path $f) { Copy-Item $f "$dst\aris\$f" -Force }
}
if (Test-Path "idea-stage") { Copy-Item "idea-stage" "$dst\aris\idea-stage" -Recurse -Force }
if (Test-Path "refine-logs") { Copy-Item "refine-logs" "$dst\aris\refine-logs" -Recurse -Force }
if (Test-Path ".aris\traces\novelty-check") { Copy-Item ".aris\traces\novelty-check" "$dst\aris\traces\novelty-check" -Recurse -Force }
if (Test-Path ".aris\traces\research-review") { Copy-Item ".aris\traces\research-review" "$dst\aris\traces\research-review" -Recurse -Force }
if (Test-Path ".aris\traces\claim-audit") { Copy-Item ".aris\traces\claim-audit" "$dst\aris\traces\claim-audit" -Recurse -Force }
if (Test-Path ".aris\traces\citation-audit") { Copy-Item ".aris\traces\citation-audit" "$dst\aris\traces\citation-audit" -Recurse -Force }
if (Test-Path ".aris\verify-papers") { Copy-Item ".aris\verify-papers" "$dst\aris\verify-papers" -Recurse -Force }
if (Test-Path ".aris\runs") { Copy-Item ".aris\runs" "$dst\aris\runs" -Recurse -Force }

$gitignore = @"
.venv/
data/
checkpoints/
logs/
TinyTeX/
tools/MinGit/
refs/
.cache/
*.pyc
__pycache__/
"@
$gitignore | Set-Content "$dst\.gitignore" -Encoding ASCII
Write-Host "release synced to $dst"
