# Optimization Stability of Ascent-Based Unlearning

This note records an observed failure mode of gradient-ascent unlearning on our CIFAR-10 base
models, and the stabilization used for the main comparison. All values are seed 0, clean +
five hard corruptions at severity 5 (gaussian_noise, glass_blur, snow, fog,
jpeg_compression); the final paper uses the full 15 x 5 evaluation.

## GA

The SalUn-style recipe (SGD, 10 epochs, lr 0.01, no clipping) diverges to NaN by epoch 3
(`results/stability/pilot_ga_lr01_no_clip.log`). With gradient clipping (max norm 1.0) the same
run is finite but destroys retained utility; a lower
learning rate trades retained accuracy for forgetting. The sweep below was used to choose the
stable GA row of the main table (lr 5e-4, clip 1.0).

| GA setting | clean RA | clean FA | shift5 RA | shift5 FA | status |
|---|---:|---:|---:|---:|---|
| lr 0.01, no clip | -- | -- | -- | -- | NaN at epoch 3 |
| lr 0.01, clip 1.0 | 19.17 | 0.00 | 13.13 | 0.00 | finite, utility collapse |
| lr 0.002, clip 1.0 | 65.74 | 0.90 | 20.08 | 0.14 | finite, large utility loss |
| lr 0.001, clip 1.0 | 81.44 | 3.00 | 22.82 | 0.16 | finite, moderate utility loss |
| lr 0.0005, clip 1.0 | 87.28 | 5.90 | 24.69 | 0.48 | selected main GA row |

We do not claim that lr 5e-4 is the best possible GA; we report it as a finite, seed-0-selected
stability point. The pure ascent objective remains destructive even with clipping, consistent
with the known fragility of gradient-ascent unlearning.

## SAU

SAU at lr 0.01, lambda_f 0.1, lambda_c 0.5, clip 1.0 diverged to NaN at epoch 3
(`results/stability/pilot_sau_lr01.log`; the checkpoint contains NaN weights in 102/122 tensors and
the evaluation fails, see `results/stability/pilot_sau_lr01_eval_fail.log`). The lr 0.001 variant is stable;
its seed-0 pilot gives clean RA 92.01, clean FA 4.10, shift5 RA 42.83, shift5 FA 0.18. The
early-NaN guard stops the training if a non-finite loss appears. The paper reports this stability
sweep and the stable SAU setting.

## Implications

- An ascent term with an unbounded cross-entropy loss can drive the class-0 logit to extreme
  values; gradient clipping bounds the update norm but does not by itself prevent a
  representation collapse when the rise is sustained.
- Both an unstable and a stable-but-destructive ascent baseline are possible on the same base
  model; the protocol should report the optimization setting, not only the method name.
- The audit findings about clean versus shifted retained utility do not depend on the unstable
  GA/SAU settings: the clean/shift gap is already present for the finite FT/RL/SalUn/SSD
  methods.
