# Paper-to-Evidence Claim Audit

**Auditor**: fresh internal subagent, agent `0da7264e-97f7-4f40-bb6f-33abac68f8b4`
(same DeepSeek family; the user selected same-family internal audits after the cross-family
Codex account reached its usage limit).
**Date**: 2026-12-19.
**Trace**: `.aris/traces/claim-audit/20261219_final/{prompt.md,response.md}`.
**Scope**: final manuscript (all section and table sources), 27 final eval JSONs, aggregate,
CSV exports, rank bootstrap, stability logs, and protocol documentation. The auditor was
instructed not to read prior audits, reviews, summaries, trackers, narratives, or ARIS reports.

## Verdict

**PASS** on paper-to-result/evidence fidelity after the fixes below. The initial audit was WARN
because of one arithmetic error, two untraceable stability rows, and scope/labeling caveats; all
substantive findings were fixed and re-audited.

## Coverage

- 27 eval JSONs: 24 main runs (8 models x seeds 0--2) and 3 seed-0 SAU ablations.
- 3,419 displayed numeric table values recomputed from raw data: **0 mismatches**; the re-audit
  re-ran 2,668 comparison units covering those values and again found 0 mismatches.
- `full_results.csv` (2,025 rows = 27 model-seeds x 75 conditions) and `clean_results.csv`
  (27 rows) match the eval JSONs exactly.
- The 3-seed Retrain is genuine: clean RA 94.38/94.83/94.71, all-shift RA 43.99/42.28/41.07,
  FA 0.0. No best-seed cherry-picking.
- Final PDF: 22 pages; Table 4 on page 6; body ends on page 6; references start page 6;
  appendix starts page 8.

## Headline facts re-verified

- SAU three-seed means: 91.98% clean RA, 3.30% clean FA, 65.83% all-shift RA, 0.70% all-shift FA.
- SAU margins: 23.9 points over SalUn (41.89) and 23.4 over the 3-seed Retrain (42.45).
- Clean-to-shift RA drops: 48.7--53.8 points for base, Retrain, and the five standard baselines;
  SAU drops 26.2.
- Clean FA exactly zero for RL and SalUn; SSD is 0.33% (clean 3-seed mean).
- RA rank correlations: per-seed -0.09/0.37/0.14, pooled 0.08; without SAU pooled 0.39.
- Condition bootstrap: RA 0.04, 95% CI [-0.09,0.09]; FA 1.000, CI [1,1]; MIA 0.01, CI
  [-0.14,0.43].
- Seed-0 ablation values: SAU 92.0/4.1 clean, 65.2/0.8 all-shift; no-consistency 62.9;
  no-corruption branch 34.5; no-forget 68.3/9.9.
- The seed-0 ablation table does not contaminate the three-seed main table.

## Findings and resolutions

| ID | Finding | Resolution |
|---|---|---|
| D1 | "2.6 RA points relative to SalUn" was wrong; exact 2.5444 -> 2.5 | Both experiments and conclusion now say 2.5 |
| D2 | Two "NaN at epoch 3" rows were not in eval/pilot JSONs | Pilot stdout logs added under `results/stability/`; appendix points to them |
| D3 | SAU in-sample caveat only in Limitations | Short same-corruption-family, seed-0 caveats added to abstract, intro, conclusion |
| D4 | No-corruption ablation also disables consistency | Row relabeled "SAU w/o corruption branch"; text calls it a combined ablation |
| D5 | 40--42% did not match cited reference endpoints | Changed to "about 41--42%"; base 40.7 and Retrain 42.4 remain labeled |
| D6 | "no evidence" could be read condition-wise | Changed to "no aggregate evidence" |
| D7 | Brightness margin is a three-seed mean | Text now says "across the three-seed corruption-family means / smallest average margin" |
| D8 | Overbroad "every metric, seed, aggregate" rank sentence | Removed; text points to Section 4.4/Table 3 |
| D9 | Rank caption did not say MIA is loss-based | Caption now says loss-based membership-inference AUROC |
| D10 | Protocol constants absent from eval JSONs | Documented in `results/PROTOCOL.md` with code references |

The two stability NaN rows are supported by the released stdout logs and fail the evaluation with
`ValueError: Input contains NaN`; they are intentionally not represented as eval JSONs.

## Final assessment

The final paper's quantitative claims are supported by the raw per-condition results, the
aggregate, the CSVs, and the condition bootstrap. No fabricated, inflated, best-seed-selected, or
aggregation-mismatched result was found. The remaining protocol constants are documented in the
repository, not in the per-condition JSONs. This is a provisional same-family internal audit, not
a cross-family review.
