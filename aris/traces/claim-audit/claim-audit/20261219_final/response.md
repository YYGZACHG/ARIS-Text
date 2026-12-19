# Claim-to-evidence audit, 2026-12-19 (same-family internal)

**Auditor**: fresh internal subagent, agent `0da7264e-97f7-4f40-bb6f-33abac68f8b4`.
**Prompt**: `prompt.md` in this directory; the auditor was instructed not to read prior audits,
reviews, summaries, trackers, narratives, or ARIS reports.
**Verdict history**: initial `WARN` -> after fixes, `PASS` on paper-to-result/evidence fidelity.
**Residual**: the initial audit noted low-priority protocol constants not present in the eval
JSON/CSV files; they are now documented in `results/PROTOCOL.md` and the released code.

## Initial audit summary

Scope: final manuscript sources, all `paper/tab_*.tex`, 27 final eval JSONs (24 main runs:
8 models x 3 seeds; 3 seed-0 SAU ablations), `aggregate.json`, `full_results.csv`,
`clean_results.csv`, `rank_bootstrap.json`, and (for the stability rows) `pilot_eval_*.json`.

Coverage and agreement:

- `full_results.csv` has 2,025 rows (27 model-seeds x 75 conditions); `clean_results.csv` has 27
  rows; both match the eval JSONs exactly.
- `aggregate.json` has n=3 for all eight main models and n=1 for the three SAU ablations.
- 3,419 displayed numeric table values were recomputed from raw data with zero mismatches:
  main, severity-5, delta, rank, ablation, stability, per-corruption, per-severity, and complete
  appendix longtables.
- Condition-bootstrap values reproduce: RA 0.04314, 95% CI [-0.0857, 0.0857]; FA 0.99988, CI
  [1,1]; MIA 0.01294, CI [-0.1429, 0.4286].

Confirmed headline facts:

- Retrain is genuinely three seeds: clean RA 94.38/94.83/94.71 (mean 94.64), all-shift RA
  43.99/42.28/41.07 (mean 42.45), clean/shift FA 0.0.
- SAU is 91.98/3.30 clean and 65.83/0.70 all-shift (3-seed means); no best-seed choice.
- SAU margins: 23.9 points over SalUn (41.89) and 23.4 over Retrain; clean-to-shift drop 26.2
  versus 48.7--53.8 for the base/reference/five baselines.
- Clean FA exactly zero for RL and SalUn; SSD is 0.33% (clean 3-seed mean); all-shift SSD FA is
  0.1%.
- RA rank correlations: per-seed -0.09/0.37/0.14, pooled 0.08; without SAU pooled 0.39.
- The seed-0 ablation table is uncontaminated by the 3-seed main table.

## Defects found in the initial audit and resolutions

- **D1 (numeric, fixed):** the paper said "2.6 RA points relative to SalUn"; the exact difference
  is 2.5444 -> 2.5. Both experiments and conclusion now say 2.5.
- **D2 (traceability, fixed):** the GA and SAU "NaN at epoch 3" rows were not in the eval/pilot
  JSONs. The pilot stdout logs are now in `results/stability/`:
  `pilot_ga_lr01_no_clip.log` (`epoch 3 loss=nan`), `pilot_sau_lr01.log`
  (`SAU epoch 3 loss=nan`), and `pilot_sau_lr01_eval_fail.log` (`ValueError: Input contains
  NaN`). The appendix points to the released logs.
- **D3 (scope caveat, fixed):** the abstract, intro, and conclusion now carry a short
  "same-corruption-family, seed-0-selected" caveat; the limitations retain the full
  severities-1--3/seed-0/in-sample statement.
- **D4 (ablation labeling, fixed):** the no-corruption run also sets consistency weight to 0.
  The row is now "SAU w/o corruption branch"; the experiments text labels it a combined
  ablation and explains that consistency alone contributes about 2.3 points.
- **D5 (range, fixed):** "40--42%" changed to "about 41--42%" in the abstract, intro, and
  conclusion; base 40.7 and Retrain 42.4 are explicitly labeled as references.
- **D6 (scope, fixed):** "no evidence of resurfacing" became "no aggregate evidence".
- **D7 (scope, fixed):** the brightness margin is now stated "across the three-seed
  corruption-family means" / "smallest average margin".
- **D8 (overbroad rank sentence, fixed):** the "every metric, seed, and aggregate" sentence was
  removed; the main text points to Section 4.4/Table 3 for the all-shift rank correlations.
  The three severity-5 helper tables and four supplementary figures remain in the repository but
  no manuscript claim depends on them.
- **D9 (caption, fixed):** rank-table captions now say MIA is loss-based membership-inference
  AUROC; the bootstrap is described as a condition bootstrap on seed-averaged scores.
- **D10 (protocol traceability, documented):** MIA 1,000 members / 1,000 nonmembers, 4 GB GPU,
  momentum 0.9, weight decay 5e-4, SAU batch semantics, official `imagecorruptions`, fixed
  corruption seeds, and the SAU severity-1--3 training range are now recorded in
  `results/PROTOCOL.md` with code references; they are not in the per-condition eval JSONs by
  design.

## Re-audit after fixes

The auditor re-checked the current manuscript and results:

- All D1--D9 resolutions verified; no new numeric mismatches.
- 3,419 displayed values still match (re-audit comparison covered 2,668 comparison units).
- Final PDF is 22 pages; Table 4 is on page 6; body ends on page 6; references start at the
  bottom of page 6; appendix starts page 8.
- Updated verdict: **PASS** on paper-to-result/evidence fidelity.

## Final note

The final paper's headline claims are supported by the 27 raw eval JSONs and the exported CSVs.
The audit did not find fabricated, inflated, best-seed-selected, or aggregation-mismatched
results. Protocol constants not representable in eval JSONs are documented in
`results/PROTOCOL.md` and the code. This is a same-family internal audit (the user selected this
fallback after the cross-family Codex account reached its usage limit).
