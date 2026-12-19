# Novelty Dossier: Unlearning under Natural Distribution Shift

## Proposed research

**Working title.** *Unlearn-C: Rethinking Machine Unlearning Evaluation under Natural
Distribution Shift.*

**Setting.** Image classification with CIFAR-10 and a CIFAR-style ResNet-18. Strict
class-level unlearning: forget one class (e.g., "airplane"), keep the other nine classes.
All methods use the same base model, training recipe, and data budget. Evaluation is
performed both clean and under the 15 natural corruptions x 5 severities of CIFAR-10-C
(noise, blur, weather, digital). Baselines: fine-tuning on retain (FT), gradient ascent
on forget (GA), random labeling (RL), SalUn, SSD, and Retrain-from-scratch as the gold
reference. Metrics: retained-class accuracy, forgotten-class accuracy, and loss/entropy
membership-inference AUROC on the forget set (both clean and corrupted).

**Candidate contributions.**

1. **Problem + benchmark.** We introduce *Unlearn-C*, what we believe is the first
   systematic evaluation of image-classification unlearning under natural input
   distribution shift. It couples standard unlearning metrics with a corruption-shift
   protocol (15 corruptions x 5 severities) and reports retained utility, residual
   forgetting, and membership leakage under shift.
2. **Diagnostic findings.** We test whether unlearning success on clean inputs predicts
   success under shift, whether method rankings change, and whether the robustness of
   retained accuracy differs between unlearned models and retrained models.
3. **A simple mitigation.** We propose *Shift-Aware Unlearning (SAU)*: during the
   unlearning update, the retain objective is evaluated on corruption-augmented inputs,
   with a clean-corrupted consistency loss and a gradient-ascent forget term. We will
   ablate (a) corruption augmentation on retain, (b) consistency regularization, and
   (c) the forget term.

**Core technical claims to be checked.**

- C1: No existing published work has systematically evaluated image-unlearning methods
  under natural test-time distribution shift (CIFAR-10-C style corruptions) across
  retained accuracy, forgotten accuracy, and membership inference.
- C2: Clean-data unlearning audits do not predict forgetting quality or retained utility
  under shift; method rankings can reverse between clean and shifted inputs.
- C3: Standard unlearning objectives that succeed on clean data can produce models whose
  retained accuracy degrades more under shift than a retrained model, and whose residual
  membership leakage behaves differently under shift.
- C4: A simple corruption-aware retain objective with consistency regularization improves
  the shifted utility/forgetting trade-off at low compute cost (to be tested; the idea
  is a candidate, not a result).

## Closest prior work (all identities verified via arXiv/CrossRef)

| # | Paper | arXiv | Overlap | Key difference |
|---|-------|-------|---------|----------------|
| 1 | Fairness and Robustness in Machine Unlearning (Tran & Woo, 2025) | 2504.13610 | Studies robustness of unlearned models; ResNet and ViT experiments | Evaluates **adversarial** (L_p) attacks, not natural corruptions; 5-page workshop paper; no shift benchmark and no corruption-aware mitigation |
| 2 | A Robust Certified Machine Unlearning Method Under Distribution Shift (Guo & Cao, 2026) | 2601.06967 | Title mentions distribution shift | Shift is in the **deletion distribution** (non-i.i.d. forget sets) and the retained-data distribution for certified Newton unlearning, not test-time input corruption |
| 3 | The Utility and Complexity of in- and out-of-Distribution Machine Unlearning (Allouah et al., 2024/2026) | 2412.09119 | Considers distribution shift in unlearning | Concerned with whether **forget data** are in- or out-of-distribution relative to the retain set; theoretical utility/complexity, not robustness of deployed models to corrupted test inputs |
| 4 | Group-robust Machine Unlearning (2025) | 2503.09330 | Robustness/fairness of unlearning | Non-uniform forget sets across demographic groups; no corruption or shift evaluation |
| 5 | Subtract the Corruption: Training-Data-Free Corrective Machine Unlearning (2025) | 2511.18660 | Corruption and unlearning | Unlearns influence of **corrupted training data** (corrective unlearning); not test-time corruption robustness |
| 6 | Ascent Fails to Forget (NeurIPS 2025) | NeurIPS 2025 | Failure of gradient-ascent unlearning | Failure attributed to statistical dependence between forget and retain sets; random forget sets, no distribution-shift protocol |
| 7 | Revisiting Privacy Leakage in Machine Unlearning: MIA Beyond the Forgotten Set (2026) | 2605.01129 | Membership inference after unlearning | Tri-class attack on forget/retain/unseen; privacy analysis of retain set, not corruption shift |
| 8 | Silver Linings in the Shadows: Harnessing Membership Inference for Machine Unlearning (2024) | 2407.00866 | MIA as an unlearning signal | Proposes an unlearning mechanism with membership inference; no corruption/shift evaluation |
| 9 | Easy Data Unlearning Bench (2026) | 2602.16400 | Unlearning benchmark | KLoM-based benchmark with precomputed ensembles; no distribution-shift protocol |
| 10 | SUPREME: Multi-GPU Framework for Reproducible Image Unlearning Evaluation (2026) | 2606.00380 | Reproducible image unlearning benchmark | Focuses on multi-GPU seeds/framework; evaluates Pins FaceRecognition and standard metrics, not corruption shift |
| 11 | SalUn: Gradient-based Weight Saliency (ICLR 2024) | 2310.12508 | Strong unlearning baseline | Method; clean-test evaluations |
| 12 | Fast Machine Unlearning Without Retraining Through SSD (ICLR 2024) | 2308.07707 | Strong unlearning baseline; includes privacy metrics | Method; no distribution-shift evaluation |
| 13 | Machine Unlearning (SISA) (2021) | 1912.03817 | Foundational exact unlearning | Architectures for exact deletion; clean evaluations |
| 14 | Eternal Sunshine of the Spotless Net (2020) | 1911.04933 | FT/GA/RL baselines | Defines basic selective forgetting objectives; no shift study |
| 15 | Benchmarking Neural Network Robustness to Common Corruptions (2019) | 1903.12261 | CIFAR-10-C protocol | Robustness benchmark, not unlearning |
| 16 | Gradient Concentration, Not Weight Saliency, Explains Representation-Level Class Unlearning (2026) | 2607.21353 | SalUn ablation; class unlearning on CIFAR-10/100 | Controlled study of saliency masking; no shift |
| 17 | Towards Natural Machine Unlearning (TPAMI 2025) | 2405.15495 | Better unlearning objective; robustness to hyperparameters | "Natural" means injecting remaining data information, not natural input corruptions |
| 18 | Adaptive Selective Synaptic Dampening (2024) | 2402.10098 | SSD variant | Label noise correction; no test-time shift |
| 19 | Unlearning by Extrapolating a Shrink-and-Heal Lookahead (SHIFT) (2026) | 2611.00374 | LLM unlearning method | "SHIFT" is the method's name, not test-time distribution shift; LLM setting; no corruption protocol |
| 20 | Machine Unlearning for Streaming Forgetting (2025) | 2507.15280 | Sequential/deletion-distribution shift | Shift refers to streaming deletion requests; not input corruption |
| 21 | Reversibility and representation-level evaluation of LLM unlearning (2025) | 2505.16831 | Unlearning evaluation | LLM unlearning; no natural-corruption benchmark |

**Search coverage (as of 2026-12-19).** arXiv full-text/abstract queries included
`machine unlearning + distribution shift`, `machine unlearning + corruption`,
`machine unlearning + robustness`, `unlearning + natural corruption`, `unlearning +
out-of-distribution`, `unlearning + test-time`, `unlearning + worst-case`, and
`unlearning + evaluation`; web searches used the same phrases plus `CIFAR-10-C` and
`natural corruptions`. Candidate identities were verified with the ARIS
`verify_papers.py` helper (18/18 verified, 0 pending). The search is systematic but not
exhaustive; the reviewer's broader knowledge of the 2025-2026 literature is explicitly
requested.

## Questions for the reviewer

1. Does any published paper already contain the Unlearn-C benchmark or the systematic
   test-time natural-corruption evaluation of image unlearning? If yes, name the paper
   and the exact overlap.
2. What is the closest prior work, and what is the defensible delta in one sentence?
3. Is the SAU mitigation (corruption-augmented retain + consistency + gradient ascent)
   already published in essentially this form for unlearning?
4. Which of the claims C1-C4 is most at risk of being considered incremental, and how
   should the paper be positioned to be honest but still compelling?
5. Verdict: **PROCEED**, **PROCEED WITH CAUTION**, or **ABANDON** under the limits below.

=== NOVELTY VERDICT LIMITS (these bound how you judge, never how widely you search) ===
Search exhaustively; judge calibrated. Two failures waste months equally:
passing an idea a published paper already contains, and killing a viable idea
because the territory has neighbors.
1. Proximity is information, not a verdict. Someone working nearby goes in the
   report; it is not by itself a reason to reject.
2. ABANDON has exactly one qualification: a specific published paper already
   contains this result — name that paper. No named paper, no ABANDON.
3. Crowded-but-deltaed is PROCEED: state the delta in one sentence a reviewer
   could verify. Thin or contested delta is PROCEED WITH CAUTION — say what
   would make it carry, not why it should die. CAUTION is not a safe middle:
   if you cannot name the specific thing that makes the delta thin, the
   verdict is PROCEED.
4. Concurrent or competing work is not a veto. That is a race — report it and
   let the user decide whether to run it.
5. A direct attack on a central problem is legitimate novelty when nobody has
   executed it well. "This area is hot" does not mean "this area is taken."
6. This check is an early gate, never the last one — more triage, pilots, or
   external review still stand between any idea and a paper, whatever order
   this run uses. A wrongly passed idea dies cheaply at one of them; a wrongly
   killed idea is never seen again. When torn between two verdicts, choose the
   more permissive one.
Say plainly when an idea clears the check. Do not manufacture overlap.
