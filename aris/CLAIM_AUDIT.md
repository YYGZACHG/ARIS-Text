# Claim Audit (same-family internal)

**Auditor**: fresh internal subagent (same DeepSeek family), thread `3d798252-66a9-4e58-a5f3-e862acbcdd2d`, 2026-12-19.
**Scope**: seed-0 work-in-progress draft (paper + seed-0 results + citations).
**Verdict at audit time**: `DATA_MISMATCHES_FOUND` -- expected for a work-in-progress: the final
three-seed, Retrain, and SAU-ablation results were not yet present, and one arithmetic claim was
double-rounded.

## P0 blockers at audit time and resolution

| Item | Status at audit | Resolution |
|---|---|---|
| Missing `tab_main_all`, `tab_delta_all`, `tab_per_corruption_ra`, `tab_rank_all`, `tab_sau_ablation`, and `fig:severity_curves` | source could not build | generated from final results; see final build |
| Retrain reference absent | pending | retrain seeds 0-2 trained/evaluated |
| Three-seed claims vs seed-0 data | seed-0 only | final 3-seed evals and regenerate means/std/tables |
| SAU ablations absent | not run | run no-consistency / no-corruption / no-forget variants |
| Appendix `\TODO` and stale PDF | present | full appendix tables and clean rebuild |

## P1/P2 findings and fixes applied

- **65.3% was a double-rounding of 65.2467%**: corrected to 65.2% for seed 0; the final value is
  taken from the three-seed mean.
- **"SAU advantage grows with severity" was false**: changed to a peak at severities 2-3 and a
  narrowing at severity 5 (gaps 20.0, 25.6, 25.0, 20.8, 15.7 points over the best baseline).
- **"SAU is best under shift" was too broad**: specified "best shifted-RA"; SAU is not best on
  shifted FA or MIA.
- **Rank correlation is SAU-driven**: reported that the six-method Spearman is -0.09, without SAU
  +0.10, and the gap is driven by the SAU reversal; no general non-predictiveness claim.
- **FA ordering claim inflated by ties**: reported the three exact-zero ties and the sharp base/FT
  FA drops; this is a low-resolution ordering, not a general predictiveness claim.
- **SAU in-sample/same-corruption-family scope**: added to limitations (trained on the same 15
  corruption types at severities 1-3; configuration selected on seed 0; clean FA 4.1%).
- **"Unlearning methods retain 37.9-42.4%"**: clarified as the five standard baselines; SAU is
  reported separately.
- **"Only method that halves the loss"**: defined the clean-to-shift RA drop (26.8 vs 49.4-54.3
  points).
- **"Roughly 52 points"**: changed to 52-54 points.
- **"Clean audit predicts forgetting quality much better"**: narrowed as above.
- **MIA range is loss-based**: specified loss-based MIA and reported the entropy span.
- **"Slightly worse"/"small cost"**: reported the 4.1% clean FA and the 2.3-point clean-RA cost
  explicitly; a strict clean audit would reject SAU.
- **"Successful clean methods ... SAU 0.8%"**: separated SAU from the clean-successful methods.
- **Release claim**: final release README/paper synced with the actual repository contents.
- **Conditional CIFAR-100 sentence**: final paper reports the single-setting scope explicitly.

## Remaining final checks

- Regenerate the paper from three-seed results, Retrain, and SAU ablations.
- Re-run this claim audit on the final PDF/results.
- Confirm every table/figure/reference resolves and the PDF is a clean build.
