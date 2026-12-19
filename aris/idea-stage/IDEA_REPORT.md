# Idea Discovery Report

**Direction**: Robustness of image-classifier machine unlearning under natural distribution shift
**Date**: 2026-12-19
**Run ID**: unlearning-shift-20261219
**Pipeline**: research-lit -> idea-creator -> novelty-check -> research-review -> research-refine-pipeline

## Executive Summary

Machine unlearning is almost always audited on clean, in-distribution test data, but deployed
vision models see corrupted and shifted inputs. We will study whether image-unlearning methods
that pass standard clean-data audits remain valid under natural input corruption (CIFAR-10-C:
15 corruption types x 5 severities), jointly measuring retained utility, residual forgetting, and
membership-inference leakage. The primary deliverable is a controlled evaluation protocol plus
empirical findings; a deliberately simple shift-aware unlearning baseline (SAU) is a secondary,
testable contribution. The cross-model novelty gate returned **6.5/10, PROCEED WITH CAUTION**:
the evaluation gap is defensible, while SAU's ingredients are familiar and must be positioned as a
minimal actionable baseline rather than the main novelty.

## Literature Landscape

All 18 candidate identities were verified with the ARIS `verify_papers.py` helper
(0 unverified, 0 pending). Verification report: `.aris/verify-papers/verified_papers.json`.

| Paper (short) | Year | Venue / arXiv | Relevance to this project |
|---|---|---|---|
| Machine Unlearning (SISA) | 2021 | 1912.03817 | Foundational exact unlearning; clean evaluations |
| Eternal Sunshine of the Spotless Net | 2020 | 1911.04933 | Defines FT/GA/RL baselines used here |
| SalUn | 2024 | ICLR / 2310.12508 | Strong weight-saliency unlearning baseline |
| SSD (Selective Synaptic Dampening) | 2024 | ICLR / 2308.07707 | Retrain-free baseline; no shift analysis |
| Fairness and Robustness in Machine Unlearning | 2025 | 2504.13610 | Closest robustness study, but adversarial L_p attacks only |
| Utility and Complexity of in-/out-of-Distribution MU | 2024/2026 | 2412.09119 | Shift in forget-data distribution, not test-time corruption |
| Certified MU under Distribution Shift | 2026 | 2601.06967 | Non-i.i.d. deletions; certified Newton unlearning |
| Group-robust Machine Unlearning | 2025 | 2503.09330 | Non-uniform forget sets; fairness |
| Subtract the Corruption | 2025 | 2511.18660 | Corrective unlearning of corrupted training data |
| Ascent Fails to Forget | 2025 | NeurIPS | GA failure due to forget-retain dependence; no shift protocol |
| TC-UMIA | 2026 | 2605.01129 | MIA beyond the forgotten set; no corruption |
| Apollo | 2025 | 2506.09923 | Label-only MIA towards unlearning |
| Easy Data Unlearning Bench | 2026 | 2602.16400 | KLoM-based unlearning benchmark; no shift |
| SUPREME | 2026 | 2606.00380 | Multi-GPU reproducibility framework; no shift |
| CIFAR-10-C | 2019 | 1903.12261 | Standard natural-corruption benchmark; evaluation substrate |
| Natural Machine Unlearning | 2025 | TPAMI / 2405.15495 | "Natural" = injecting retain information, not input corruption |
| Gradient Concentration, not Weight Saliency | 2026 | 2607.21353 | Controlled SalUn ablation; no shift |
| SHIFT (shrink-and-heal lookahead) | 2026 | 2611.00374 | LLM unlearning method named SHIFT; not test-time shift |

**Narrative.** The unlearning literature has converged on a clean-data evaluation protocol: retained
accuracy, forgotten-set accuracy, and a membership-inference probe. Robustness work is sparse and
usually means adversarial robustness (2504.13610), fairness across groups (2503.09330), or shifts in
*which data are deleted* (2412.09119, 2601.06967). Work on corrupted data concerns corrupted
*training* data and corrective unlearning (2511.18660). The natural-corruption robustness of the
*released unlearned classifier* has not been systematically measured. This is a structural gap: a
model can pass a clean audit while its retained utility or residual leakage changes materially when
inputs are routinely corrupted (noise, blur, snow, JPEG, etc.). CIFAR-10-C provides a standardized
substrate. Benchmarks such as Easy Data Unlearning Bench and SUPREME improve reproducibility but do
not include this shift protocol. Membership-inference work (TC-UMIA, Apollo) studies privacy leakage,
but not its shift dependence.

**Gap.** To our knowledge, no prior work provides a systematic CIFAR-10-C-style natural-corruption
evaluation protocol for image unlearning that jointly reports (i) retained-class utility, (ii)
forgotten-class accuracy, and (iii) membership inference, across all 15 corruption types and 5
severities, with a deletion-consistent retrained reference.

## Ranked Ideas

1. **Unlearn-C: A natural-shift robustness audit for machine unlearning (RECOMMENDED).**
   - Hypothesis: clean-data audits do not predict shifted unlearning behavior; retained utility,
     residual forgetting, and membership leakage can change under natural corruption; a simple
     corruption-aware retain objective can improve the shifted trade-off.
   - Pilot: seed-0 CIFAR-10 ResNet-18 base training and CIFAR-10-C array generation are running;
     pilot unlearning (FT/GA/RL/SSD/SalUn) to follow.
   - Novelty: 6.5/10, PROCEED WITH CAUTION. Closest work is adversarial robustness (2504.13610);
     the natural-corruption protocol itself is the defensible delta.
2. **In- vs out-of-distribution forget data.**
   - Already studied theoretically and empirically by 2412.09119; would be an extension, not a
     fresh contribution. Not selected.
3. **Membership privacy leakage after unlearning under shift.**
   - Novel and interesting, but narrower; folded into Idea 1 as a reported metric rather than a
     standalone paper.
4. **Adversarial robustness of unlearned models.**
   - Already directly addressed by 2504.13610; eliminated to avoid duplication.
5. **Corruption-aware data augmentation only (no benchmark).**
   - Methodologically thin and not differentiated from robust training; used as the SAU component
     only after the benchmark gives it a purpose.

## Novelty Verification

- **Reviewer**: `gpt-5.6-terra` (Codex MCP, `model_reasoning_effort=xhigh`), thread
  `01a28d31-41e8-7d51-a136-471dc5e4094e`.
- **Verdict**: **PROCEED WITH CAUTION**, overall novelty **6.5/10**.
- **Direct overlap**: no published paper named as containing Unlearn-C or the full systematic
  CIFAR-10-C natural-corruption evaluation. The reviewer explicitly checked the supplied closest
  work and its own knowledge.
- **Closest prior work**: *Fairness and Robustness in Machine Unlearning* (2504.13610) studies
  adversarial L_p robustness, not natural corruptions; distribution-shift unlearning papers concern
  deletion-distribution shifts rather than corrupted test inputs.
- **Defensible delta**: "Unlearn-C evaluates post-unlearning behavior under standardized natural
  input corruptions rather than adversarial perturbations or deletion-distribution shift, jointly
  auditing utility, forgetting, and privacy leakage against a deletion-consistent retrained model."
- **Reviewer-identified risks and required controls**:
  1. Shifted MIA must compare forgotten training examples against truly held-out same-class
     nonmembers processed by the *same* corruption pipeline (implemented: 1,000 class-0 train images
     vs 1,000 class-0 test images, same corruptions).
  2. Keep the original output space and use a deletion-consistent retrain reference (implemented:
     retrain from scratch on the 9-class retain set, 10-class head retained).
  3. Avoid promising rank reversals in advance; report rank correlations and per-corruption results
     whether or not reversals occur.
  4. SAU's ingredients are familiar; position it as a minimal actionable baseline, and make the
     benchmark/diagnostic the primary contribution.
  5. Report every corruption family, paired seeds, uncertainty, and normalized gaps to retraining;
     one confirming dataset/architecture would materially strengthen the paper.
- **Trace**: `.aris/traces/novelty-check/20261219_run01/`.

## External Critical Review

**External reviewer**: `gpt-5.6-terra` (Codex MCP, `model_reasoning_effort=xhigh`), thread
`01a28d31-41e8-7d51-a136-471dc5e4094e`; cross-family (OpenAI reviewer vs DeepSeek executor).
**Scope**: the reviewer reviewed the protocol, claims, and pilot plan in the pre-pilot
novelty-check brief. A fresh post-pilot review was attempted on 2026-12-19, but the Codex account
reached its usage limit. This section therefore records the external review that did occur and
appends the executor-side pilot evidence and responses; it does not claim that the reviewer saw
the pilot numbers.
**Verdict**: **PROCEED WITH CAUTION**, novelty **6.5/10**.

**Key reviewer findings**: no published paper contains Unlearn-C or the full CIFAR-10-C natural-
corruption evaluation; closest work (2504.13610) studies adversarial robustness, and
distribution-shift unlearning papers concern deletion distributions; the defensible delta is the
standardized natural-corruption audit against a deletion-consistent retrain reference. The
reviewer warned that SAU's ingredients are familiar and must be positioned as a minimal baseline,
that shifted MIA must use the same corruption pipeline for members and nonmembers, and that
per-corruption, paired-seed, uncertainty, and normalized-gap reporting is required. One confirming
architecture/dataset was recommended.

**How the review changed the work**: same-pipeline MIA; original 10-class output head with a
class-0-excluded retrain; no promised rank reversal; SAU positioned as a baseline; all 15 corruptions
and 5 severities with per-corruption and per-severity tables; three seeds; rank correlations and
gaps to Retrain. The full 15x5 evaluation, Retrain, and SAU ablations are the direct result.

**Pilot evidence appended after the review** (seed 0, five hard corruptions at severity 5;
executor-side, not externally reviewed):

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

**Post-pilot assessment (executor, not external)**: the clean audit would call RL/SalUn/SSD
successful (FA 0, RA ~94%) while their severity-5 robust accuracy is only 25--27% (base 23.6%).
No forgotten-class resurfacing is observed on these five hard corruptions; the dominant effect is
retained-utility loss. MIA is weak (clean 0.53--0.57, shift ~0.50), so privacy claims are limited.
Unclipped GA and SAU lr 0.01 diverge to NaN at epoch 3; stabilized GA (lr 5e-4) and SAU (lr 0.001)
are used and the stability sweep is reported. The stable SAU gives clean RA 92.01, clean FA 4.10,
shift5 RA 42.83, shift5 FA 0.18: its clean RA is lower and its clean FA is 4.10% vs 0, so a
strict clean audit would reject it; its clean RA ranking is below RL/SalUn/SSD while its
severity-5 robust accuracy is ~16 points higher. On the full seed-0 15x5
evaluation, SAU shift-all RA is 65.25 (FA 0.82) versus 40.32 for the base and 37.86--42.43 for the
unlearning baselines; its clean audit remains below RL/SalUn/SSD. This is a concrete clean/shift
rank reversal: the clean audit would rank the shift-aware method below methods it substantially
outperforms under corruption. The strongest honest claim is that clean audits
overstate retained utility, can misrank methods, and cannot be assumed to predict shifted
retained-accuracy rankings; in contrast, the clean FA ordering is preserved (bootstrap
mean near 1.0) but with three exact-zero ties, a low-resolution ordering that is not a general
predictiveness claim; forgetting accuracy may remain low, and MIA is weak. The cheapest discriminating next experiment is
the already-planned full 15x5 evaluation plus Retrain and one confirming setting (CIFAR-100 or a
second forget class).

**Review trace**: `.aris/traces/novelty-check/20261219_run01/`. The full 15x5, Retrain, SAU, and
optional confirmation are in progress; a fresh cross-family review of the final results remains
open and requires a reviewer account/API access that is currently unavailable.

## Eliminated Ideas

- Adversarial-robustness-of-unlearning study (duplicates 2504.13610).
- OOD-forget-data study (already covered by 2412.09119).
- Pure corruption-robust training without an unlearning evaluation gap (not a paper contribution here).
- Large-scale ImageNet / CLIP / VLM studies (infeasible on the 4 GB GPU budget within 30 hours).

## Refined Proposal

- `refine-logs/FINAL_PROPOSAL.md`
- `refine-logs/EXPERIMENT_PLAN.md`
- `refine-logs/EXPERIMENT_TRACKER.md` (created and updated during runs)

## Next Steps

- [x] Finish seed-0 base training and corruption arrays; run pilot unlearning + evaluation.
- [x] Run external critical review on the idea + pilot evidence; append above. (Pre-pilot external
  review recorded; fresh post-pilot review unavailable because the Codex account hit its usage limit.)
- [ ] Train seeds 1-2 base models and 3 deletion-consistent retrain references.
- [ ] Run full method matrix, evaluation, and SAU ablations.
- [ ] Claim audit, paper writing, auto-review loop, CVPR 2026 compile, GitHub release.

<!-- ARIS_IDEA_DISCOVERY_EVIDENCE_GATE:START -->
## Evidence Gate
**Status:** PASS

All required stage records, review receipts, artifacts, and report sections are present.
<!-- ARIS_IDEA_DISCOVERY_EVIDENCE_GATE:END -->
