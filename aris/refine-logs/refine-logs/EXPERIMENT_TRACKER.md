# Experiment Tracker

Updated: 2026-12-19 23:35 Asia/Shanghai

## Status

| Run | Status | Results / notes |
|---|---|---|
| CIFAR-10 / CIFAR-100 download | done | CIFAR-10 md5 verified; CIFAR-100 downloaded but not used |
| CIFAR-10-C arrays (test + forget-train) | done | all 75 conditions plus clean/targets/indices; fixed per-condition seeds |
| base_seed0 / 1 / 2 | done | clean RA/FA: 94.40/95.60, 94.28/95.60, 94.68/94.80 |
| pilot baselines (seed 0) | done | five-hard-corruption pilot used only for stability/model selection |
| GA stability sweep | done | lr 0.01 without clipping NaN; clipped sweep selects lr 0.0005, clip 1.0 |
| SAU stability sweep | done | lr 0.01 NaN; lr 0.001 stable, clip 1.0; selected for main runs |
| seed-0 methods | done | FT, GA, RL, SalUn, SSD, SAU checkpoints |
| seed-0 full 15x5 eval | done | main table and per-condition results generated |
| research review | accepted | pre-pilot external review (gpt-5.6-terra, thread 01a28d31-41e8-7d51-a136-471dc5e4094e); fresh post-pilot review blocked by Codex usage limit; idea-discovery gate PASS |
| retrain_seed0 / 1 / 2 | done | clean RA 94.38 / 94.83 / 94.71; clean FA 0.0; 3-seed all-shift RA 42.45 |
| full unlearning seeds 1-2 | done | all six unlearning methods per seed |
| SAU ablations seed 0 | done | no-consistency, no-corruption, no-forget; full 15x5 evaluated |
| full final evaluation | done | 24 main runs + 3 ablation runs; all JSONs complete and finite |
| final aggregation/tables/figures | done | aggregate, tables, longtables, bootstrap, CSV exports, `final_numbers.md` |
| paper build | done | 22 pages, CVPR 2026 review format; final PDF at `paper/main.pdf` |
| release sync and GitHub push | pending at tracker update | final push performed after audits; see `FINAL_REPORT.md` |

## Final checks

- `tools/check_eval_json.py`: all 27 evaluation JSONs complete and finite.
- `tools/final_check.py`: final artifact/paper/release verification.
- `paper/PAPER_CLAIM_AUDIT.md` and `paper/PAPER_CLAIM_AUDIT.json`: final same-family
  claim-to-evidence audit.
- `CLAIM_AUDIT.md` / `CITATION_AUDIT.md`: consolidated same-family audit records.

## Notes / deviations

- Windows sandbox forbids multiprocessing pipes: DataLoader workers are 0; corruption generation
  and SAU augmentation are single-process.
- CIFAR-100 was downloaded early but the final controlled study uses CIFAR-10 only; this is stated
  as a limitation.
- Codex external review account reached its usage limit; the user chose same-family internal audits
  for the final claim/citation checks.
- SAU and GA both require gradient clipping and small learning rates; the stability sweep is
  reported in the appendix.
