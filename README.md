# Unlearn-C: Auditing Machine Unlearning under Natural Distribution Shift

This repository accompanies the paper **Unlearn-C: Auditing Machine Unlearning under Natural
Distribution Shift** (CVPR 2026 author-kit format). It contains the protocol, code, evaluation
results, and the ARIS research-workflow artifacts used to build the paper.

- Paper PDF: [`paper/main.pdf`](paper/main.pdf)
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

> These are filled in from the final evaluation runs. See `paper/main.pdf` and
> `results/aggregate.json` for the authoritative numbers.

- **Clean audits overstate retained utility.** In seed 0, RL/SalUn/SSD reach about 94% clean
  retained accuracy and 0% clean forgotten-class accuracy, but only 40--42% retained accuracy on
  average over all 75 corruption/severity conditions (base: 40.3%). In the six-method panel the
  clean and shifted retained-accuracy orderings are essentially uncorrelated (Spearman -0.09,
  driven by the SAU reversal; without SAU +0.10; bootstrap mean -0.06, 95% CI [-0.14, 0.03]).
- **Clean FA ordering is much more stable.** A condition bootstrap gives a clean-vs-shift FA rank
  correlation near 1.0; the dominant shift failure is retained-utility loss, not forgotten-class
  resurfacing. The threshold MIA is weak (clean 0.53--0.57, shifted ~0.50).
- **A shift-aware baseline is the only method that halves the loss.** SAU (corruption-augmented
  retain + consistency + forget ascent) has clean RA 92.0%/FA 4.1% and all-condition shifted RA
  65.2%/FA 0.8% in seed 0 -- about 23 points above the best shifted-RA baseline -- while a clean
  audit would rank it below RL/SalUn/SSD. The final three-seed means and complete per-condition
  tables are in `paper/main.pdf` and `results/`.

## Quick start

Environment used: Python 3.11, PyTorch 2.5.1+cu118, torchvision 0.20.1+cu118, one RTX 3050
Laptop GPU (4 GB), Windows 11. A CUDA GPU with ~4 GB is sufficient.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe tools\patch_imagecorruptions.py
```

(CIFAR-10 and CIFAR-100 Python tarballs must be placed under `data/` and extracted; see the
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

# 5. Analysis, tables, figures
.\.venv\Scripts\python.exe code\analyze.py
.\.venv\Scripts\python.exe code\make_tables.py
.\.venv\Scripts\python.exe code\make_figures_static.py --grid
.\.venv\Scripts\python.exe code\make_figures_results.py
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
