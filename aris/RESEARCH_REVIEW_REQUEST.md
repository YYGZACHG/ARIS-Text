# Research Review Request: Unlearn-C

**Run**: unlearning-shift-20261219
**Date**: 2026-12-19
**Goal**: CVPR 2026-style English paper, complete real experiments, public code,
deadline 2026-12-20 ~20:43 Asia/Shanghai. Single RTX 3050 Laptop (4 GB), ~18 GPU-hour budget.

## Problem Anchor

Image-classifier machine unlearning is audited almost exclusively on clean, in-distribution test
data (retained accuracy RA, forgotten-class accuracy FA, membership-inference AUROC). The
behavior of released unlearned models under routine natural input corruptions is unmeasured.
Question: do clean-data unlearning audits predict retained utility, residual forgetting, and
membership leakage under natural corruption; and can a simple shift-aware update improve the
shifted trade-off?

## Claims Under Review

- C1 (protocol): a systematic CIFAR-10-C-style natural-corruption evaluation for image unlearning,
  jointly reporting RA, FA, and MIA across 15 corruptions x 5 severities, with a
  deletion-consistent retrained reference and identical corruption pipelines for members and
  nonmembers. To our knowledge, no prior work provides this.
- C2 (diagnostic): clean audits can fail to predict shifted retained utility and method orderings,
  while forgetting accuracy may be more stable; we report paired clean-vs-shift metrics,
  per-corruption/severity profiles, clean--shift rank correlations, and gaps to retraining. We test
  rather than assume rank changes.
- C3 (method): a deliberately simple Shift-Aware Unlearning (SAU) baseline (corruption-augmented
  retain CE + clean/corrupted consistency + gradient-ascent forget term) may improve the shifted
  trade-off at low compute cost. If it does not, the negative result is reported.

## Design

- CIFAR-10, CIFAR-style ResNet-18, base trained for 80 epochs, 3 seeds.
- Class-level unlearning: forget class 0 ("airplane"), retain 9 classes.
- Baselines: FT, GA, RL, SalUn, SSD; gold: Retrain from scratch on the 9 retained classes.
- Evaluation: clean + 15 natural corruptions x 5 severities (CIFAR-10-C semantics, generated with
  the official imagecorruptions implementation, fixed per-condition seeds, same cached arrays for
  all models). MIA uses 1,000 class-0 training images (members) vs 1,000 class-0 test images
  (nonmembers), each corrupted identically.
- Metrics: RA (9 retained classes), FA (fraction of class-0 test predicted as class 0), loss- and
  entropy-based MIA AUROC. Aggregates: severity-5 mean, all-severity mean, per-corruption,
  per-severity, clean-shift rank correlations, gaps to Retrain.
- SAU: retain-clean CE + retain-corrupted CE + symmetric KL consistency + lambda_f * (-forget CE),
  10 epochs, lr 0.001 after a seed-0 stability sweep (lr 0.01 diverged to NaN at epoch 3),
  lambda_f=0.1, lambda_c=0.5, batch 128 pairs, forget batch cycled; three seeds.
- Novelty gate (separate cross-model check): 6.5/10, PROCEED WITH CAUTION, thread
  01a28d31-41e8-7d51-a136-471dc5e4094e. Closest work: Fairness and Robustness in Machine
  Unlearning (2504.13610) evaluates adversarial robustness; distribution-shift unlearning papers
  concern deletion distributions.

## Pilot Evidence (seed 0)

Base clean retain accuracy: 94.4%; base clean forget accuracy: 95.6% (seed 0, 80 epochs).
Pilot evaluation: 5 corruptions at severity 5 (gaussian_noise, glass_blur, snow, fog,
jpeg_compression). The full evaluation will use all 75 conditions.

| Method | clean RA | clean FA | clean MIA | shift5 RA | shift5 FA | shift5 MIA |
|---|---|---|---|---|---|---|
| Base | 94.40 | 95.60 | 0.566 | 23.63 | 43.44 | 0.497 |
| FT | 94.58 | 77.30 | 0.571 | 25.65 | 18.24 | 0.496 |
| GA (lr 5e-4, clip) | 87.28 | 5.90 | 0.538 | 24.69 | 0.48 | 0.512 |
| RL | 93.68 | 0.00 | 0.544 | 27.07 | 0.00 | 0.500 |
| SalUn | 94.30 | 0.00 | 0.528 | 27.03 | 0.00 | 0.495 |
| SSD | 94.70 | 0.00 | 0.559 | 25.54 | 0.00 | 0.502 |
| Retrain | pending | | | | | |
| SAU | 92.01 | 4.10 | 0.543 | 42.83 | 0.18 | 0.497 |

Pilot SAU ablation: planned after the SAU full run.
Initial read (honest, seed 0, 5 hard corruptions at severity 5): RL/SalUn/SSD achieve clean FA = 0
and shift FA = 0 while retaining clean RA around 94%; their severity-5 robust accuracy is only
25--27% (base 23.6%). The clean audit would call these methods successful and would not reveal the
large utility loss under shift. For these five hard corruptions there is no evidence of
forgotten-class resurfacing; the dominant shift effect is retained-utility loss. FT only partially
forgets (clean FA 77.3%, shift 18.2%). Clean MIA (0.53--0.57) and shift MIA (~0.50) are weak
signals; privacy conclusions are limited. Unclipped GA at the SalUn-style lr 0.01 diverges to
NaN by epoch 3; a clipped GA sweep trades RA for forgetting: lr 0.01 -> clean RA 19.2/FA 0,
lr 0.002 -> 65.7/0.9, lr 0.001 -> 81.4/3.0, lr 0.0005 -> 87.3/5.9. The main table will use a
stabilized GA (lr 0.0005) and report the sweep plus the unclipped failure as evidence. SAU at
lr 0.01, lambda_f=0.1, consistency 0.5 also diverged to NaN at epoch 3; the lr 0.001 variant is
stable and its pilot gives clean RA 92.01, clean FA 4.10, clean MIA 0.543, shift5 RA 42.83,
shift5 FA 0.18, shift5 MIA 0.497. The full 15x5 seed-0 evaluation is starting. The SAU result
creates a clean/shift rank reversal: its clean RA is lower and its clean FA is 4.10% vs 0, so a
strict clean audit would reject it, while its severity-5 retained accuracy is ~16 points higher. On the full seed-0 15x5 evaluation, SAU
shift-all RA is 65.25 (FA 0.82) versus 40.32 (base) and 37.86--42.43 (unlearning baselines); its
clean RA 92.01/FA 4.10 remains below RL/SalUn/SSD. The seed-0 clean-vs-shifted RA ranking is
essentially uncorrelated, with the SAU creating a large reversal.

## Planned Full Runs

- Seeds 0-2 for base, Retrain, FT, GA, RL, SalUn, SSD, SAU; full 15x5 evaluation.
- SAU ablations (no corruption augmentation, no consistency, no forget term) on seed 0 (and
  more if cheap).
- Optional confirmatory setting (CIFAR-100 or a second forget class) if time permits.

## Specific Questions for the Reviewer

1. Is the protocol (C1) a defensible contribution, or should the paper be reframed?
2. Given the pilot evidence, what is the strongest honest claim the paper can make?
3. What are the named risks: experiment design, MIA validity, baseline fairness, SAU positioning,
   statistical power, generality?
4. What is the cheapest discriminating experiment that would most increase acceptance odds within
   the remaining ~28 hours and 4 GB GPU budget?
5. What claim is not yet supported and must be dropped or narrowed?
6. Is there a fundamental flaw that argues for abandoning the direction? If not, say so plainly.
7. End with a one-line verdict: PROCEED or ABANDON (caution is not a verdict here; the
   idea-discovery gate treats a non-abandoning stance as positive).

Please be adversarial: start from the assumption that the work is broken somewhere and try to
find where. Report anything actually wrong, not only what would be nice. Keep proposed fixes
within the stated compute and timeline. Do not fabricate results or citations.
