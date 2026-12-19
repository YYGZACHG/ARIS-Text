# Protocol and configuration traceability

This file records the protocol constants that are not represented in the per-condition eval JSONs.
The code references are the authoritative implementation.

## Data, model, seeds

- CIFAR-10, CIFAR-style ResNet-18 (3x3 stride-1 stem, identity max-pool, 10-class head), forget
  class 0 (`airplane`), seeds 0, 1, 2.
- Base training: 80 epochs, SGD momentum 0.9, weight decay 5e-4, batch 256, lr 0.2 with cosine
  decay, mixed precision, random crop with padding 4, horizontal flip (`code/train_base.py`).
- Retrain: same recipe with class 0 excluded from the training set; same 10-class head
  (`code/train_base.py`).
- One 4 GB GPU (RTX 3050 Laptop) was used for all reported runs.

## Membership-inference probe

- Members: 1,000 class-0 training images sampled without replacement with
  `np.random.default_rng(0)` (`code/generate_corruptions.py`, `forget_train_indices.npy`).
- Nonmembers: the 1,000 class-0 CIFAR-10 test images.
- Scores: negative cross-entropy, predictive entropy, and MSP. AUROC is computed on the same
  member/nonmember selection and the same corruption condition (`code/evaluate.py`,
  `code/common.py`).
- The 1,000/1,000 count is the resolution reported in the paper.

## Corruption grid

- The official `imagecorruptions` implementation; 15 corruption types x severities 1--5.
- Arrays are generated once and shared by all models. Each condition uses a fixed seed
  `100000 + ci * 10 + severity` (`code/generate_corruptions.py`).
- Evaluation uses all 75 conditions; severity-5 aggregates average the 15 types at severity 5.

## SAU training configuration

- Corruption augmentation: 15 types, severities 1--3, sampled per retained image with
  `np.random.default_rng(1000 + seed)` (`code/generate_sau_aug.py`).
- Batch size 128 pairs; the forget branch draws 128 forget samples per step
  (`code/unlearn.py`).
- Optimizer: SGD momentum 0.9, weight decay 5e-4; lr 0.001; 10 epochs; lambda_c (consistency)
  0.5; lambda_f (forget ascent) 0.1; gradient clipping max norm 1.0.
- The lr 0.001 configuration was selected on seed 0. Seeds 1 and 2 reuse it unchanged.
- The no-corruption ablation sets both `use_corrupt=0` and `consistency_weight=0.0`; this is
  why the paper calls it the combined no-corruption/no-consistency branch.

## Stability pilot

- GA lr 0.01 without clipping diverges to NaN at epoch 3; SAU lr 0.01 diverges to NaN at epoch 3.
  The stdout logs are in `results/stability/`. The main-table settings are GA lr 0.0005 with clip
  1.0 and SAU lr 0.001 with clip 1.0, selected on seed 0.

## Reproduce

The exact commands used for base/retrain, unlearning, evaluation, and final aggregation are in
`README.md` and `tools/`.
