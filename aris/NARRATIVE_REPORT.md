# Narrative Report: Unlearn-C

**Run**: unlearning-shift-20261219
**Target**: CVPR 2026 review-format paper, complete real experiments, public code.
**Status**: final three-seed experiments complete; paper compiled (scope limited to one controlled
setting and disclosed).

## Problem and Core Claim

Machine unlearning is audited on clean, in-distribution data. The behavior of the released
unlearned classifier under natural input corruption is unmeasured. Unlearn-C evaluates retained
accuracy (RA), forgotten-class accuracy (FA), and membership-inference AUROC (MIA) on clean
CIFAR-10 and on the 15 corruptions x 5 severities of CIFAR-10-C, with a deletion-consistent
retrained reference. The central claim is that a clean audit can give a misleading picture of
retained utility, and the clean RA ranking can fail to identify the method that is best under
shift.

## Method Summary

- Three seeds, CIFAR-style ResNet-18, class-level unlearning of class 0 ("airplane").
- Shared base checkpoint per seed; six unlearning methods: FT, GA, RL, SalUn, SSD, SAU.
- Deletion-consistent reference: retrain from scratch on the nine retained classes, same
  10-class head, same recipe.
- Corruption arrays generated with the official `imagecorruptions` implementation and fixed
  per-condition seeds; identical arrays for all models.
- MIA: 1,000 class-0 training images (members) vs 1,000 class-0 test images (nonmembers), same
  corruption for both; loss and entropy scores.
- SAU: corruption-augmented retain CE + symmetric clean/corrupted KL consistency + lambda_f
  times forget gradient ascent; 10 epochs, lr 0.001, lambda_c = 0.5, lambda_f = 0.1, gradient
  clip 1.0. The stable learning rate was selected on seed 0; seeds 1 and 2 reuse it.

## Final Evidence (three-seed means; full 15x5 evaluation)

| Method | Clean RA | Clean FA | Clean MIA | All-shift RA | All-shift FA | All-shift MIA |
|---|---:|---:|---:|---:|---:|---:|
| Base | 94.45 | 95.33 | 0.569 | 40.68 | 48.89 | 0.507 |
| Retrain | 94.64 | 0.00 | 0.508 | 42.45 | 0.00 | 0.505 |
| FT | 94.53 | 77.33 | 0.574 | 41.84 | 26.39 | 0.508 |
| GA | 87.25 | 6.57 | 0.534 | 38.57 | 1.24 | 0.509 |
| RL | 93.95 | 0.00 | 0.537 | 41.63 | 0.00 | 0.502 |
| SSD | 94.74 | 0.33 | 0.562 | 41.28 | 0.10 | 0.508 |
| SalUn | 94.53 | 0.00 | 0.542 | 41.89 | 0.00 | 0.503 |
| SAU | 91.98 | 3.30 | 0.539 | 65.83 | 0.70 | 0.514 |

- Clean-to-shift RA drops are 48.7--53.8 points for the base, the retrained reference, and the
  five standard baselines; SAU drops 26.2 points.
- SAU is 23.9 points above the best shifted-RA standard baseline (SalUn, 41.89%) and 23.4 points
  above the retrained reference. Its clean RA is 2.5 points below SalUn, and its clean FA is
  3.3% versus SalUn's 0.0%.
- The clean RA ranking places SAU below RL/SalUn/SSD; the shifted RA ranking places it above all
  of them. SAU is not best on shifted FA or MIA.
- Clean/shift rank correlations (six unlearning methods): per-seed Spearman for RA -0.09, 0.37,
  0.14; pooled 0.08. Excluding SAU: per-seed 0.10, 0.90, 0.50; pooled 0.39. The condition
  bootstrap over 75 conditions gives mean 0.04 (95% CI [-0.09, 0.09]).
- FA ordering: pooled Spearman 0.99; per-seed Spearman 1.0; only RL and SalUn have exactly zero
  mean clean FA (SSD is 0.33%). MIA ordering: per-seed Spearman 0.09, 0.66, -0.09; pooled 0.24.
- Loss-based MIA remains near chance: clean 0.51--0.57 (including Retrain), shifted 0.50--0.51;
  entropy-based variant 0.44--0.57 clean and 0.49--0.51 shifted.

## SAU Component Ablations (seed 0)

| Variant | Clean RA | Clean FA | All-shift RA | All-shift FA |
|---|---:|---:|---:|---:|
| SAU | 92.0 | 4.1 | 65.2 | 0.8 |
| w/o consistency | 92.5 | 1.6 | 62.9 | 0.4 |
| w/o corruption branch (also consistency) | 88.2 | 0.0 | 34.5 | 0.0 |
| w/o forget term | 93.2 | 34.4 | 68.3 | 9.9 |

Removing the corruption branch (which also disables consistency, since consistency needs corrupted
views) is the main driver of the shifted-RA drop. The no-consistency row indicates consistency
alone contributes about 2.3 points. The forget term is needed to suppress residual forgetting.
Consistency contributes a small shifted-RA gain at a higher residual clean FA in this single-seed
ablation; we do not over-interpret that difference.

## Pilot and Stability (historical)

Unclipped GA at lr 0.01 and SAU at lr 0.01 both diverge to NaN by epoch 3. A clipped GA sweep
selects lr 0.0005; SAU lr 0.001 is stable. The main table uses these settings; the pilot
evaluation on five hard corruptions at severity 5 is reported only as a stability record in the
appendix.

## Scope and Limitations

Single dataset/architecture (CIFAR-10, ResNet-18), class-level forgetting of class 0, standard
CIFAR-10-C corruption families, threshold MIA on loss/entropy (weak on this base model), no
adversarial perturbations, no online deletion requests, no ImageNet-scale or LLM unlearning. SAU
is trained on the same 15 corruption types at severities 1--3, its configuration is selected on
seed 0, and its clean FA is 3.3%; it is therefore a same-corruption-family, in-sample-selected
baseline rather than a general distribution-shift method.

## ARIS Workflow Evidence

- `idea-stage/IDEA_REPORT.md`: literature landscape, ranked ideas, novelty verification, evidence
  gate PASS.
- `refine-logs/FINAL_PROPOSAL.md`, `EXPERIMENT_PLAN.md`, `EXPERIMENT_TRACKER.md`.
- `.aris/verify-papers/`: novelty dossier and verification reports.
- `.aris/traces/novelty-check/`: cross-model novelty review.
- `.aris/traces/research-review/20261219_run01/response.md`: pre-pilot external review summary
  (gpt-5.6-terra, thread 01a28d31-41e8-7d51-a136-471dc5e4094e). A fresh post-pilot review was
  blocked by the Codex account usage limit; the user selected same-family internal audits for the
  final claim/citation checks.
- `CLAIM_AUDIT.md`, `CITATION_AUDIT.md`, `AUTO_REVIEW.md`: final same-family internal audit
  artifacts; the fresh citation audit found no fabricated or wrong-context citation and only
  preprint-versus-published venue updates. The final claim audit is recorded in the paper audit
  artifacts.
- `.aris/runs/unlearning-shift-20261219.json`: resumable stage state.

## Figures and Tables

The manuscript uses the framework schematic, corruption grid, severity curves, main and delta
tables, rank-correlation table, seed-0 ablation table, and complete appendix tables. The
repository also contains supplementary `clean_vs_shift`, `heatmap_ra`, `heatmap_mia`, and
`sau_ablation` figures generated from the same three-seed/seed-0 data.
