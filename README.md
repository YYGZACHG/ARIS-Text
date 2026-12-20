# Unlearn-C: Auditing Machine Unlearning under Natural Distribution Shift

This repository accompanies the paper **Unlearn-C: Auditing Machine Unlearning under Natural
Distribution Shift** (CVPR 2026 author-kit format). It contains the protocol, code, evaluation
results, and the ARIS research-workflow artifacts used to build the paper.

- Paper PDF (full 22-page report with appendix): [`paper/main.pdf`](paper/main.pdf)
- Strict CVPR 2026 main paper (7 pages, no appendix): [`paper/main_submission.pdf`](paper/main_submission.pdf)
- Supplementary material (15 pages, appendix): [`paper/supplementary.pdf`](paper/supplementary.pdf)
- Full per-model results: [`results/eval_*.json`](results/)
- Aggregated tables: [`results/`](results/) and the LaTeX tables in [`paper/`](paper/)
- ARIS workflow evidence: [`aris/`](aris/)

## What is Unlearn-C?

Unlearn-C audits image-classifier machine unlearning under natural input corruption. It reports
retained-class accuracy (RA), forgotten-class accuracy (FA), and membership-inference AUROC (MIA)
on clean CIFAR-10 and on the 15 natural corruptions x 5 severities of CIFAR-10-C, with a
deletion-consistent retrained model as the reference. The repository also contains the simple
Shift-Aware Unlearning (SAU) baseline and its ablations.

## Headline results

> Three-seed means; see `paper/main.pdf` and `results/aggregate.json` for the authoritative
> numbers and `results/final_numbers.md` for a compact report.

- **Clean audits overstate retained utility.** Across three seeds, RL/SalUn/SSD have 93.9--94.7%
  clean retained accuracy and 0.0--0.3% clean forgotten-class accuracy, but only 41.3--41.9%
  retained accuracy averaged over all 75 corruption/severity conditions (base: 40.7%). The
  clean-to-shift drop is 48.7--53.8 points for the base and the five standard baselines. The
  clean and shifted retained-accuracy orderings are only weakly related and seed-dependent
  (per-seed Spearman -0.09, 0.37, and 0.14; pooled 0.08; excluding SAU 0.39).
- **Clean FA ordering is much more stable.** The per-seed clean-vs-shift FA rank correlation is
  1.0 (pooled 0.99); the dominant shift failure is retained-utility loss, not forgotten-class
  resurfacing. The threshold MIA remains near chance (clean 0.51--0.57, shifted 0.50--0.51).
- **A shift-aware baseline is the only method that halves the loss.** SAU (corruption-augmented
  retain + consistency + forget ascent) has clean RA 92.0%/FA 3.3% and all-condition shifted RA
  65.8%/FA 0.7% (three seeds) -- 23.9 points above the best shifted-RA baseline -- while a clean
  audit would rank it below RL/SalUn/SSD. In the seed-0 component ablation, removing the
  corruption branch (which also disables consistency) lowers all-shift RA to 34.5%, removing the
  forget term raises clean FA to 34.4%, and removing consistency lowers all-shift RA to 62.9%.
- **Retraining alone is not shift-robust.** The deletion-consistent retrained reference reaches
  94.6% clean RA and 0.0% clean FA but only 42.4% all-shift RA (0.0% shifted FA), despite never
  observing the forget class.

## Quick start

Environment used: Python 3.11, PyTorch 2.5.1+cu118, torchvision 0.20.1+cu118, one RTX 3050
Laptop GPU (4 GB), Windows 11. A CUDA GPU with ~4 GB is sufficient.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe tools\patch_imagecorruptions.py
```

(The CIFAR-10 Python tarball must be placed under `data/` and extracted; see the
original CIFAR page. Corruption arrays are regenerated deterministically with the fixed seeds in
`code/generate_corruptions.py`.)

```powershell
# 1. Corruptions and SAU augmentation arrays
.\.venv\Scripts\python.exe code\generate_corruptions.py
.\.venv\Scripts\python.exe code\generate_sau_aug.py --seeds 0,1,2

# 2. Base and retrain models (three seeds)
.\.venv\Scripts\python.exe code\train_base.py --seed 0 --epochs 80 --batch_size 256 --lr 0.2 `
    --out checkpoints\base_seed0.pt --forget_class 0
.\.venv\Scripts\python.exe code\train_base.py --seed 0 --epochs 80 --batch_size 256 --lr 0.2 `
    --exclude_class 0 --out checkpoints\retrain_seed0.pt --forget_class 0
# repeat for seeds 1 and 2

# 3. Unlearning (example: stable SAU, seed 0)
.\.venv\Scripts\python.exe code\unlearn.py --method sau --seed 0 --epochs 10 --lr 0.001 `
    --batch_size 128 --consistency_weight 0.5 --forget_weight 0.1 --use_corrupt 1 `
    --grad_clip 1.0 --base_ckpt checkpoints\base_seed0.pt --out checkpoints\sau_seed0.pt

# GA example (seed-0-selected stable setting; the unclipped lr-0.01 run diverges)
.\.venv\Scripts\python.exe code\unlearn.py --method ga --seed 0 --epochs 10 --lr 0.0005 `
    --batch_size 256 --grad_clip 1.0 --base_ckpt checkpoints\base_seed0.pt `
    --out checkpoints\ga_seed0.pt

# 4. Full clean + 15x5 evaluation
.\.venv\Scripts\python.exe code\evaluate.py --ckpt checkpoints\sau_seed0.pt `
    --out results\eval_sau_seed0.json --forget_class 0

# 5. Analysis, tables, figures, and complete per-condition exports
.\.venv\Scripts\python.exe code\analyze.py
.\.venv\Scripts\python.exe code\make_tables.py
.\.venv\Scripts\python.exe code\make_figures_static.py --grid
.\.venv\Scripts\python.exe code\make_figures_results.py
.\.venv\Scripts\python.exe code\make_full_tables.py
.\.venv\Scripts\python.exe code\export_full.py
.\.venv\Scripts\python.exe code\bootstrap_rank.py
```

The full paper is compiled with the CVPR 2026 author kit (see `paper/README.md`); the extracted
TinyTeX distribution is not included.

## Repository layout

- `code/` — data/model utilities, base/retrain training, unlearning methods, evaluation,
  corruption generation, SAU augmentation, analysis, tables, and figures.
- `scripts/` / `tools/` — PowerShell orchestration scripts and the `imagecorruptions` patch.
- `results/` — one JSON per model/seed with clean, per-corruption, and per-severity metrics;
  aggregated JSON/Markdown and LaTeX tables.
- `paper/` — LaTeX source, bibliography, figures, and compiled `main.pdf`.
- `aris/` — idea report, novelty and research-review traces, experiment plan/tracker, auto-review
  and audit artifacts produced by the ARIS workflow.

## Notes on reproducibility and scope

- Fixed seeds: base/retrain seeds 0,1,2; corruption generation uses per-condition seeds; SAU
  augmentation uses seeds 0,1,2.
- The study is a controlled single-dataset/single-architecture study (CIFAR-10, ResNet-18,
  class-level forgetting of class 0). See the paper for limitations and optional confirming
  settings.
- Checkpoints, corruption arrays, and SAU augmentation arrays are not committed to Git because of
  size; the scripts above regenerate them deterministically, and the raw result JSONs are included.
- `imagecorruptions==1.1.2` requires the scikit-image compatibility patch in
  `tools/patch_imagecorruptions.py` when used with `scikit-image==0.26.0`.

## License

MIT License (see `LICENSE`).
