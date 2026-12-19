# Final Proposal

**Date**: 2026-12-19
**Run**: unlearning-shift-20261219
**Target venue**: CVPR 2026 author-kit template (English, 8 pages main + references/appendix)
**Deadline**: 2026-12-20 ~20:43 Asia/Shanghai

## Problem Anchor (frozen)

Machine-unlearning methods for image classifiers are audited almost exclusively on clean,
in-distribution test data: they report retained-class accuracy, forgotten-class accuracy, and
membership inference. The robustness of these three properties to *natural input corruption*
(noise, blur, weather, digital transformations) is unknown. A model that passes a clean audit may
still (i) leak forgotten-class information under corrupted inputs, (ii) lose retained utility under
shift, or (iii) rank differently against other methods than a clean audit suggests. This matters
both for privacy claims and for deployment.

**Research question.** Do clean-data machine-unlearning audits predict retained utility, residual
forgetting, and membership leakage under natural distribution shift? And can a minimal shift-aware
unlearning update improve the shifted trade-off?

## Method Thesis

We introduce **Unlearn-C**, a standardized natural-corruption evaluation protocol for class-level
image unlearning, plus **Unlearn-C Bench**, a controlled empirical study on CIFAR-10 with a shared
ResNet-18, shared data budget, three seeds, deletion-consistent retraining, and the CIFAR-10-C
15-corruption x 5-severity matrix. We additionally test **SAU (Shift-Aware Unlearning)**, a simple
update that augments the retain objective with corruptions, adds a clean/corrupted consistency loss,
and retains a gradient-ascent forget term. SAU is intentionally minimal and will be reported as an
actionable baseline, not as a fundamentally new optimization primitive.

## Contributions (as claims to be verified)

- **C1 (evaluation gap / protocol).** To our knowledge, no prior work provides a systematic
  CIFAR-10-C-style natural-corruption evaluation of image unlearning that jointly audits retained
  utility, forgotten-class accuracy, and membership inference across all 15 corruptions and 5
  severities, using a deletion-consistent retrained reference. *Evidence*: verified literature
  landscape + novelty review; the protocol itself.
- **C2 (diagnostic findings).** Clean-data audits do not predict shifted behavior in general; we
  will report paired comparisons, per-corruption profiles, rank correlations between clean and
  shifted method orderings, and normalized gaps to retraining. *Evidence*: main results across 3
  seeds and 6 methods. We will not promise a rank reversal; we test for one and report either way.
- **C3 (simple mitigation, conditional).** If the diagnosis holds, a simple corruption-aware retain
  objective with consistency regularization improves the shifted retained-utility / forgetting
  trade-off at low compute cost. *Evidence*: SAU vs baselines and component ablations (only if the
  results support it).

## Why This Is Novel (positioned per the novelty reviewer)

- Closest work *Fairness and Robustness in Machine Unlearning* (2504.13610) studies **adversarial**
  robustness, not common natural corruptions.
- Papers with "distribution shift" in the title (2601.06967, 2412.09119, 2507.15280) concern
  deletion-distribution or forget-set distribution shift, not corrupted test inputs.
- *Subtract the Corruption* (2511.18660) corrects corrupted **training** data.
- CIFAR-10-C (1903.12261) supplies the robustness protocol, not unlearning evaluation.
- Novelty gate: 6.5/10, PROCEED WITH CAUTION (thread 01a28d31-41e8-7d51-a136-471dc5e4094e). The
  evaluation gap is the primary novelty; SAU's ingredients are familiar.

## Scope and Constraints

- One RTX 3050 Laptop GPU, 4 GB VRAM; ~10-18 GPU-hours total; 30-hour wall clock.
- CIFAR-10 / CIFAR-100, CIFAR-style ResNet-18; strict class-level unlearning (forget class 0;
  optionally a second class/setting).
- 3 seeds (0, 1, 2) for main results; deletion-consistent retrain references for all 3 seeds.
- Baselines: FT, GA (gradient ascent / NegGrad), RL (random labeling), SalUn, SSD; gold: Retrain.
- Evaluation: clean + 15 corruptions x 5 severities (CIFAR-10-C, official `imagecorruptions`
  semantics); retained accuracy, forgotten-class accuracy, loss- and entropy-based MIA AUROC.
- MIA controls: 1,000 class-0 training images (members) vs 1,000 class-0 test images (nonmembers),
  both processed through the identical corruption instance.
- All numbers traced to JSON result files; no fabricated values. Negative results reported.

## Evaluation Design (summary; details in EXPERIMENT_PLAN.md)

- Clean audit: retained accuracy, forgotten accuracy, MIA AUROC.
- Shift audit: per-corruption and mean severity-5 / all-severity results; 15 corruption families
  reported separately.
- Statistical reporting: mean +/- std over seeds (paired seeds across methods); per-corruption
  profiles; Spearman/Kendall rank correlation between clean and shifted method rankings; normalized
  gap to the retrained reference.
- Ablations (if supported): SAU without corruption augmentation; without consistency; forget-term
  weight; augmentation severity. One confirming setting (CIFAR-100 or second forget class) if time
  permits.

## Deliverables and Evidence Chain

- `paper/main.pdf` (CVPR 2026 template, full results and appendix).
- Public GitHub repository with code, configs, seeds, raw logs, result JSONs, paper source, and
  ARIS workflow artifacts (idea report, proposal, plan, review traces, audit reports).
- ARIS stages: idea-discovery evidence gate, experiment results, result-to-claim, auto-review-loop,
  claim/citation audits, paper compile.
- Honesty rule: the paper's claims are narrowed to what the runs support; no "SOTA" claims beyond
  our controlled comparisons.

## Risks and Mitigation

| Risk | Mitigation |
|---|---|
| Base accuracy too low without warm-up / with lr 0.2 | Check validation accuracy at 80 epochs; if <92%, retrain with lr 0.1 and/or 120 epochs; document |
| Clean and shifted rankings do not reverse | Report correlation and divergence honestly; the protocol and per-corruption findings remain the contribution |
| SAU not better than baselines | Report it as a negative result; keep C1/C2 as the paper’s core; do not overclaim C3 |
| MIA confounded by corruption | Identical corruption pipeline for members/nonmembers; report clean vs shifted and compare to Retrain gold |
| Compute overrun | Prioritize: base seeds 0-2, retrain 0-2, FT/GA/RL/SSD/SalUn, SAU, main evaluation; defer CIFAR-100/extra ablations |
| Windows sandbox blocks multiprocessing | All DataLoaders/workers set to 0; corruption generation single-process |
| GitHub account not yet available | Prepare local repository and files; once the user provides access, publish immediately |

## Timeline (Asia/Shanghai)

- 2026-12-19 15:00-16:00: seed-0 base training, corruption arrays.
- 16:00-17:00: pilot unlearning + clean/subset-shift evaluation; external critical review.
- 17:00-21:00: base seeds 1-2, retrain seeds 0-2, remaining unlearning runs (queue).
- 21:00-23:00: full evaluation and analysis.
- 23:00-2026-12-20 02:00: paper writing, figures, tables.
- 02:00-05:00: auto-review-loop, fixes, claim/citation audits, compile.
- 05:00-12:00: GitHub publication, final checks, buffer.
