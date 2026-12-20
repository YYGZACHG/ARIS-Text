# Final Report — Unlearn-C

**Run**: `unlearning-shift-20261219`
**Status**: final three-seed experiments complete; final paper compiled; release published.
**Paper**: *Unlearn-C: Auditing Machine Unlearning under Natural Distribution Shift* (CVPR 2026
review format, anonymous authors).

## Deliverables

- Full 22-page report (complete results in appendix): `paper/main.pdf`
- Strict CVPR 2026 main paper (pages 1--7, no appendix): `paper/main_submission.pdf`
- Supplementary material (pages 8--22, appendix): `paper/supplementary.pdf`
- Public code, results, and paper source: <https://github.com/YYGZACHG/ARIS-Text>
- Complete raw evaluation results: `results/eval_*.json` (27 files: 24 main runs and 3 seed-0
  SAU ablations)
- Aggregates and exports: `results/aggregate.json`, `results/full_results.csv`,
  `results/clean_results.csv`, `results/rank_bootstrap.json`, `results/final_numbers.md`
- Stability pilot logs (including the two NaN runs): `results/stability/`
- ARIS workflow evidence: `aris/` (idea report, refinement plan/tracker, validation traces,
  research review, and audits)

## Final three-seed results (full 15x5 evaluation)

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

The deletion-consistent retrained reference reaches 94.64% clean retained accuracy with 0.00%
clean forgotten-class accuracy, but only 42.45% all-shift retained accuracy. SAU is 23.9 points
above the best shifted-RA standard baseline (SalUn, 41.89%) and 23.4 points above Retrain. Its
clean RA is 2.5 points below SalUn, and its clean FA is 3.3% versus SalUn's 0.0%; a strict clean
audit would reject it.

Clean-to-shift RA drops are 48.7--53.8 points for the base, the retrained reference, and the five
standard baselines. SAU drops 26.2 points.

### Clean--shift consistency

- Clean/shift RA rank correlation (six unlearning methods): per-seed Spearman -0.09, 0.37, 0.14;
  pooled 0.08. Excluding SAU: per-seed 0.10, 0.90, 0.50; pooled 0.39.
- Condition bootstrap over the 75 conditions (seed-averaged): mean 0.04 (95% CI [-0.09, 0.09]).
- Clean FA ordering: per-seed Spearman 1.0, pooled 0.99; only RL and SalUn have exactly zero mean
  clean FA (SSD is 0.33%).
- MIA ordering: per-seed Spearman 0.09, 0.66, -0.09; pooled 0.24; condition-bootstrap mean 0.01
  (95% CI [-0.14, 0.43]).
- Loss-based MIA remains near chance: clean 0.51--0.57 (including Retrain), shifted 0.50--0.51;
  entropy-based MIA 0.44--0.57 clean and 0.49--0.51 shifted.

### SAU component ablations (seed 0)

| Variant | Clean RA | Clean FA | All-shift RA | All-shift FA |
|---|---:|---:|---:|---:|
| SAU | 92.0 | 4.1 | 65.2 | 0.8 |
| w/o consistency | 92.5 | 1.6 | 62.9 | 0.4 |
| w/o corruption branch (also consistency) | 88.2 | 0.0 | 34.5 | 0.0 |
| w/o forget term | 93.2 | 34.4 | 68.3 | 9.9 |

Removing the corruption branch (which also disables consistency, since consistency needs corrupted
views) is the main driver of the shifted-RA loss. The no-consistency row indicates consistency
alone contributes about 2.3 points. The forget term is needed to suppress residual forgetting.
Consistency contributes a small shifted-RA gain at higher residual clean FA in this single-seed
ablation.

## ARIS workflow

- Idea discovery, novelty verification, and the evidence gate passed (`aris/idea-stage/IDEA_REPORT.md`;
  gate output: `PASS: idea-discovery evidence gate`).
- Cross-family research review (gpt-5.6-terra, thread `01a28d31-41e8-7d51-a136-471dc5e4094e`)
  was accepted before the pilot. A fresh post-pilot cross-family review was blocked by the Codex
  account usage limit; the user selected same-family internal audits for the final claim and
  citation checks.
- Experiments: three seeds, base + Retrain + six unlearning methods, all 15 corruptions and 5
  severities, plus SAU component ablations. All evaluation JSONs pass the completeness/finiteness
  check.
- Final paper: CVPR 2026 review template, anonymous authors, compiled to `paper/main.pdf`.
- Same-family final citation audit: all 25 cited works exist, all are cited, and no wrong-context
  citation was found; WARN only because five cited arXiv records have newer published versions,
  which were intentionally retained. See `CLAIM_AUDIT.md` and `CITATION_AUDIT.md`.
- Final claim-to-evidence audit: **PASS** on paper-to-result/evidence fidelity after fixes. The
  first pass checked 3,419 displayed table values from the 27 eval JSONs with zero mismatches
  and found one numeric defect (2.6 -> 2.5) plus traceability/labeling issues; after fixes the
  re-audit re-checked 2,668 comparison units covering those values and again found zero
  mismatches. See `paper/PAPER_CLAIM_AUDIT.md` and `paper/PAPER_CLAIM_AUDIT.json`.
- Auto-review fallback: `AUTO_REVIEW.md` records the Codex usage-limit limitation and the
  same-family audit policy chosen by the user.

## Scope and limitations

The study is intentionally a controlled single-dataset, single-architecture setting: CIFAR-10,
CIFAR-style ResNet-18, class-level forgetting of class 0, standard CIFAR-10-C corruptions, and
threshold MIA on negative cross-entropy and predictive entropy. SAU is trained on the same 15
corruption types at severities 1--3, its configuration is selected on seed 0, and its clean FA is
3.3%; it is a same-corruption-family, in-sample-selected baseline rather than a general
distribution-shift method. We do not claim robustness to adversarial perturbations, corrupted
training data, or online deletion requests. CIFAR-100, a second architecture, and stronger
privacy attacks remain future work.

## Reproducibility

The repository contains all code, the exact configuration used for every run, raw result JSONs,
and the scripts that generated every table and figure. Base, retrain, unlearning, evaluation,
analysis, and table-generation commands are documented in `README.md`; the final result pipeline
is `tools/wait_and_finalize_results.ps1`. The final audit is reproducible with
`tools/final_check.py` and `tools/check_eval_json.py`.

## Public repository

<https://github.com/YYGZACHG/ARIS-Text>
