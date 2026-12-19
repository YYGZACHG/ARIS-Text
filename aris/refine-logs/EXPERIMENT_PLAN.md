# Experiment Plan: Unlearn-C / SAU

**Run**: unlearning-shift-20261219
**Budget**: single RTX 3050 Laptop 4 GB; target <= 18 GPU-hours; 30-hour wall clock.

## 1. Base models and data

- Dataset: CIFAR-10 (50k train / 10k test), standard train split; forget class c = 0 ("airplane").
- Model: CIFAR-style ResNet-18 (3x3 stride-1 stem, identity maxpool, 10-class head).
- Base training: 80 epochs, SGD momentum 0.9, weight decay 5e-4, cosine schedule, batch 256,
  initial lr 0.2, AMP, RandomCrop(32, pad 4) + RandomHorizontalFlip.
- Seeds: 0, 1, 2. Same architecture/data/recipe for all unlearning methods (shared base per seed).
- Retrain reference (gold): identical recipe but exclude class 0 from training; 3 seeds. Same
  10-class head; truly deletion-consistent.
- Files: `checkpoints/base_seed{0,1,2}.pt`, `checkpoints/retrain_seed{0,1,2}.pt`,
  `results/base_seed{0,1,2}.json`, `results/retrain_seed{0,1,2}.json`.

## 2. Distribution-shift evaluation substrate

- CIFAR-10-C semantics via the official `imagecorruptions` package (15 corruptions x 5 severities),
  generated on all 10,000 test images and cached as `.npy` under `data/cifar10c/`.
- 15 names: gaussian_noise, shot_noise, impulse_noise, defocus_blur, glass_blur, motion_blur,
  zoom_blur, snow, frost, fog, brightness, contrast, elastic_transform, pixelate, jpeg_compression.
- Forget-train MIA subset: 1,000 class-0 training images selected with seed 0, corrupted with the
  identical corruption instance/severity as the test set, cached under
  `data/cifar10c_forget_train/`.
- SAU retain augmentation: for each unlearning seed, every retain training image gets a random
  corruption (uniform over 15 types) at severity 1-3; cached as
  `data/sau_retain_corrupt_seed{seed}.npy`.

## 3. Methods (all initialized from the same base seed)

| Method | Definition | Key hyperparameters |
|---|---|---|
| FT | Fine-tune on retain set only | 10 epochs, SGD lr 0.01, momentum 0.9, wd 5e-4, batch 128, train aug |
| GA | NegGrad: ascent on forget-set CE | 10 epochs, lr 0.01, batch 128, train aug |
| RL | Random-labeling: random labels (excluding class 0) for forget, plus retain | 10 epochs, lr 0.013, batch 128 |
| SalUn | Top-50% gradient-saliency mask + RL objective, masked updates, restore non-mask weights | mask from forget-set negative-CE gradient; 10 epochs, lr 0.013 |
| SSD | Selective synaptic dampening: Fisher (full vs forget), damp selected weights | alpha=10, lambda=1, lower_bound=1, exponent=1, batch 128 |
| SAU | Corruption-augmented retain CE + symmetric clean/corrupted consistency + forget GA | 10 epochs, lr 0.01, consistency weight 0.5, forget weight 1.0, batch 128 |
| Retrain | Train from scratch on the 9 retained classes | same as base training, 80 epochs |

**Notes.** FT/GA/RL hyperparameters follow the SalUn paper's classification recipe (10 epochs;
FT/GA lr 0.01, RL lr 0.013). SSD follows the LFSSD/SSD paper configuration for ResNet-18. All
methods except Retrain start from the same base checkpoint. RL/SalUn select random labels from
the 9 retained classes. Evaluation uses a fixed shared protocol.

## 4. Evaluation protocol

- Clean: retained-class accuracy (RA), forgotten-class accuracy (FA), MIA AUROC (loss and entropy
  scores) on the 1,000-member / 1,000-nonmember class-0 sets.
- Shift: same metrics for every corruption x severity; means at severity 5 and over all 75 cells.
- Report per-corruption family results; do not average away a family.
- Per seed, save `results/eval_{method}_seed{seed}.json` with the full per-cell table.
- Aggregate across 3 seeds: mean +/- std; paired seed comparisons; normalized gap to Retrain:
  (metric_method - metric_retrain) / (metric_base_clean - metric_retrain_clean) only where the
  denominator is non-trivial; report denominators. Rank correlation (Spearman/Kendall) between clean
  and shifted method rankings (computed over the 7 methods, 3 seeds, using the chosen aggregate).
- Absolute numbers always reported; normalized gaps are secondary.

## 5. Pilot (seed 0, before full run)

1. Train base seed 0; verify clean accuracy roughly >= 93% (retain classes and full 10-class).
2. Run FT, GA, RL, SSD (and SalUn if time) on seed 0; evaluate clean + a subset of corruptions
   (e.g., gaussian_noise, glass_blur, snow, fog, jpeg_compression at severity 5) using
   `code/evaluate.py --corruptions ... --severities 5`.
3. Test SAU variants on seed 0: full, no-consistency, no-corruption-aug (and forget-weight sweep if
   cheap). Pick the main SAU configuration on shifted RA/FA trade-off; avoid tuning on seeds 1-2.
4. Decision: proceed to full runs if pilot shows non-trivial clean-vs-shift behavior; if base
   accuracy is too low, retrain base with lr 0.1 / more epochs first.

## 6. Main runs

- Seeds 0, 1, 2: FT, GA, RL, SalUn, SSD, SAU (main config), Retrain.
- Evaluate every method x seed on the full 15x5 matrix.
- Optional (if budget allows): second forget class (e.g., class 5) on seed 0; or CIFAR-100 with
  1-2 seeds as a confirming setting. Only after the main CIFAR-10 matrix is complete.

## 7. Ablations

- SAU (seed 0, possibly seeds 1-2 if cheap): (a) full; (b) without corruption augmentation on retain;
  (c) without consistency regularization; (d) forget weight in {0.5, 1.0} (if needed).
- If time: SalUn mask ratio {0.3, 0.5, 0.7}; SSD alpha {5, 10, 20}. These test whether baselines
  were unfairly tuned; seed 0 only.

## 8. Compute and queue

- Base: 3 x ~45 min = 2.25 h GPU. Retrain: 3 x ~45 min = 2.25 h GPU.
- Unlearning: each method ~5-15 min per seed; 6 methods x 3 seeds ~2-3 h GPU.
- Evaluation: each model ~3 min for 75 cells + 1k MIA; 21 models ~1.1 h GPU.
- Total ~8-9 h GPU; wall time depends on queueing and writing. All DataLoader workers = 0
  (Windows sandbox forbids multiprocessing pipes); corruption generation is single-process.
- Run order: base 0 -> pilot + SAU selection -> base 1,2 -> retrain 0,1,2 -> unlearning seeds 0,1,2
  -> full evaluation. Background jobs are tracked; checkpoints and result JSONs are the only
  evidence sources.

## 9. Result-file map

- `checkpoints/*.pt`, `checkpoints/*.json`: model state + training metrics.
- `results/eval_*.json`: clean + corruption + MIA results per model.
- `logs/*.log`: run logs.
- `refine-logs/EXPERIMENT_TRACKER.md`: run status and observed results.
- `refine-logs/EXPERIMENT_RESULTS.md`: final aggregated results (result-to-claim input).

## 10. Honesty and decision rules

- Every number comes from a real run on this machine; no imputed or invented values.
- If SAU fails to improve the trade-off, record it as a negative result; C1/C2 remain the paper's
  core. If clean and shifted rankings do not reverse, report correlations and per-corruption
  divergence; do not promise reversals.
- If clean accuracy of the base is unsatisfactory (<92% retain), fix training before unlearning.
- Any deviation from this plan (hyperparameters, seeds, omitted runs) is recorded in the tracker.
