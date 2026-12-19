# Stability pilot evidence

These are the seed-0 pilot stdout logs behind the optimization-stability claims in the paper and
`OPTIMIZATION_STABILITY.md`. They are not final 15x5 evaluations; they document why the main
experiments use clipped updates and small learning rates.

- `pilot_ga_lr01_no_clip.log`: GA, lr 0.01, no gradient clipping. The first non-finite loss is at
  epoch 3 (`epoch 3 loss=nan`); the checkpoint is saved but unusable.
- `pilot_sau_lr01.log`: SAU, lr 0.01, clip 1.0. The first non-finite loss is at epoch 3
  (`SAU epoch 3 loss=nan`).
- `pilot_sau_lr01_eval_fail.log`: evaluating the NaN SAU checkpoint fails with
  `ValueError: Input contains NaN`.

The traceable stable runs are in `results/eval_sau_*`, `results/pilot_eval_*`, and the stability
table of the paper appendix. The two NaN rows of that table are supported by the logs here, not by
an eval JSON (NaN models cannot produce finite evaluation JSONs).
