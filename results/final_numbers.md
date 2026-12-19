# Final numbers (three seeds)

## Main table (mean +/- std over seeds)

| Method | Clean RA | Clean FA | Clean MIA | All-shift RA | All-shift FA | All-shift MIA | Sev5 RA | Sev5 FA | Sev5 MIA |
|---|---|---|---|---|---|---|---|---|---|
| base | 94.45 +/- 0.20 | 95.33 +/- 0.46 | 0.569 +/- 0.004 | 40.68 +/- 0.64 | 48.89 +/- 3.68 | 0.507 +/- 0.003 | 27.60 +/- 0.64 | 37.24 +/- 7.53 | 0.498 +/- 0.001 |
| retrain | 94.64 +/- 0.24 | 0.00 +/- 0.00 | 0.508 +/- 0.001 | 42.45 +/- 1.47 | 0.00 +/- 0.00 | 0.505 +/- 0.001 | 29.86 +/- 1.01 | 0.00 +/- 0.00 | 0.504 +/- 0.001 |
| ft | 94.53 +/- 0.04 | 77.33 +/- 0.65 | 0.574 +/- 0.003 | 41.84 +/- 0.60 | 26.39 +/- 1.49 | 0.508 +/- 0.002 | 29.09 +/- 0.40 | 16.98 +/- 0.76 | 0.499 +/- 0.002 |
| ga | 87.25 +/- 0.21 | 6.57 +/- 0.83 | 0.534 +/- 0.004 | 38.57 +/- 0.67 | 1.24 +/- 0.10 | 0.509 +/- 0.002 | 28.37 +/- 0.54 | 0.96 +/- 0.20 | 0.509 +/- 0.003 |
| rl | 93.95 +/- 0.24 | 0.00 +/- 0.00 | 0.537 +/- 0.006 | 41.63 +/- 0.46 | 0.00 +/- 0.00 | 0.502 +/- 0.004 | 29.07 +/- 0.56 | 0.00 +/- 0.00 | 0.496 +/- 0.006 |
| ssd | 94.74 +/- 0.06 | 0.33 +/- 0.58 | 0.562 +/- 0.004 | 41.28 +/- 0.74 | 0.10 +/- 0.17 | 0.508 +/- 0.002 | 28.55 +/- 0.73 | 0.05 +/- 0.09 | 0.501 +/- 0.002 |
| salun | 94.53 +/- 0.20 | 0.00 +/- 0.00 | 0.542 +/- 0.016 | 41.89 +/- 0.60 | 0.00 +/- 0.00 | 0.503 +/- 0.004 | 28.64 +/- 0.57 | 0.00 +/- 0.00 | 0.497 +/- 0.003 |
| sau | 91.98 +/- 0.11 | 3.30 +/- 1.39 | 0.539 +/- 0.004 | 65.83 +/- 0.51 | 0.70 +/- 0.35 | 0.514 +/- 0.002 | 47.08 +/- 0.50 | 0.34 +/- 0.20 | 0.502 +/- 0.002 |

## MIA ranges, clean-FA ties, and RA drops

- clean/mia_loss: base+six-unlearning range 0.534--0.574; including Retrain 0.508--0.574
- clean/mia_entropy: base+six-unlearning range 0.442--0.568; including Retrain 0.442--0.568
- mean_all/mia_loss: base+six-unlearning range 0.502--0.514; including Retrain 0.502--0.514
- mean_all/mia_entropy: base+six-unlearning range 0.491--0.506; including Retrain 0.491--0.506
- Clean FA exactly zero among six unlearning methods: ['rl', 'salun']; all-shift FA exactly zero: ['rl', 'salun']
- Clean FA: ft=77.33, ga=6.57, rl=0.00, ssd=0.33, salun=0.00, sau=3.30
- All-shift FA: ft=26.39, ga=1.24, rl=0.00, ssd=0.10, salun=0.00, sau=0.70
- base clean-to-all-shift RA drop: 53.77 points
- retrain clean-to-all-shift RA drop: 52.19 points
- ft clean-to-all-shift RA drop: 52.69 points
- ga clean-to-all-shift RA drop: 48.68 points
- rl clean-to-all-shift RA drop: 52.32 points
- ssd clean-to-all-shift RA drop: 53.46 points
- salun clean-to-all-shift RA drop: 52.64 points
- sau clean-to-all-shift RA drop: 26.15 points

## Clean-to-all-shift changes (percentage points / AUROC)

| Method | dRA | dFA | dMIA | Clean RA gap to Retrain | Shift RA gap to Retrain |
|---|---|---|---|---|---|
| ft | 52.69 | -50.94 | -0.066 | -0.11 | -0.61 |
| ga | 48.68 | -5.33 | -0.025 | -7.39 | -3.88 |
| rl | 52.32 | 0.00 | -0.035 | -0.69 | -0.82 |
| ssd | 53.46 | -0.24 | -0.054 | 0.10 | -1.17 |
| salun | 52.64 | 0.00 | -0.039 | -0.11 | -0.56 |
| sau | 26.15 | -2.60 | -0.026 | -2.66 | 23.38 |

## Severity curve (all-shift and per severity)

### retain_acc

| Method | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| base | 59.1 | 46.5 | 38.5 | 31.7 | 27.6 |
| retrain | 60.8 | 48.0 | 40.0 | 33.6 | 29.9 |
| ft | 60.4 | 47.5 | 39.3 | 32.9 | 29.1 |
| ga | 53.0 | 42.9 | 37.1 | 31.5 | 28.4 |
| rl | 59.7 | 47.4 | 39.2 | 32.8 | 29.1 |
| ssd | 59.6 | 46.9 | 38.9 | 32.4 | 28.6 |
| salun | 60.3 | 48.0 | 39.7 | 32.8 | 28.6 |
| sau | 82.2 | 76.0 | 67.5 | 56.3 | 47.1 |

### forget_acc

| Method | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| base | 68.1 | 55.6 | 44.9 | 38.6 | 37.2 |
| retrain | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| ft | 41.2 | 29.9 | 24.1 | 19.7 | 17.0 |
| ga | 1.7 | 1.2 | 1.3 | 1.0 | 1.0 |
| rl | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| ssd | 0.1 | 0.1 | 0.1 | 0.1 | 0.1 |
| salun | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| sau | 1.2 | 0.8 | 0.7 | 0.4 | 0.3 |

### mia_loss

| Method | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| base | 0.522 | 0.511 | 0.504 | 0.500 | 0.498 |
| retrain | 0.508 | 0.509 | 0.502 | 0.502 | 0.504 |
| ft | 0.522 | 0.514 | 0.504 | 0.501 | 0.499 |
| ga | 0.514 | 0.511 | 0.506 | 0.506 | 0.509 |
| rl | 0.509 | 0.505 | 0.498 | 0.500 | 0.496 |
| ssd | 0.521 | 0.513 | 0.506 | 0.501 | 0.501 |
| salun | 0.514 | 0.507 | 0.500 | 0.498 | 0.497 |
| sau | 0.526 | 0.521 | 0.512 | 0.508 | 0.502 |

## Rank correlations (clean vs all-shift)

- retain_acc: seed 0: Spearman -0.09, Kendall -0.20; seed 1: Spearman 0.37, Kendall 0.33; seed 2: Spearman 0.14, Kendall 0.07; pooled Spearman 0.08 over n=18
  - without SAU: seed 0: Spearman 0.10; seed 1: Spearman 0.90; seed 2: Spearman 0.50; pooled Spearman 0.39 over n=15
- forget_acc: seed 0: Spearman 1.00, Kendall 1.00; seed 1: Spearman 1.00, Kendall 1.00; seed 2: Spearman 1.00, Kendall 1.00; pooled Spearman 0.99 over n=18
  - without SAU: seed 0: Spearman 1.00; seed 1: Spearman 1.00; seed 2: Spearman 1.00; pooled Spearman 0.97 over n=15
- mia_loss: seed 0: Spearman 0.09, Kendall 0.07; seed 1: Spearman 0.66, Kendall 0.60; seed 2: Spearman -0.09, Kendall 0.07; pooled Spearman 0.24 over n=18
  - without SAU: seed 0: Spearman 0.30; seed 1: Spearman 1.00; seed 2: Spearman 0.00; pooled Spearman 0.41 over n=15

## SAU margins and reference comparisons

- All-shift RA: SAU 65.83; best standard baseline salun 41.89; margin 23.95 points.
  - severity 1: SAU 82.18, best baseline 60.36, margin 21.82
  - severity 2: SAU 76.05, best baseline 47.97, margin 28.07
  - severity 3: SAU 67.51, best baseline 39.71, margin 27.81
  - severity 4: SAU 56.34, best baseline 32.88, margin 23.46
  - severity 5: SAU 47.08, best baseline 29.09, margin 17.99
- Per-corruption severity-5 RA: SAU strictly above every standard baseline in 15/15 families: brightness, contrast, defocus_blur, elastic_transform, fog, frost, gaussian_noise, glass_blur, impulse_noise, jpeg_compression, motion_blur, pixelate, shot_noise, snow, zoom_blur; not in: .
- retain_acc clean order: ssd(94.74) > ft(94.53) > salun(94.53) > rl(93.95) > sau(91.98) > ga(87.25)
- retain_acc all-shift order: sau(65.83) > salun(41.89) > ft(41.84) > rl(41.63) > ssd(41.28) > ga(38.57)
- forget_acc clean order: ft(77.33) > ga(6.57) > sau(3.30) > ssd(0.33) > rl(0.00) > salun(0.00)
- forget_acc all-shift order: ft(26.39) > ga(1.24) > sau(0.70) > ssd(0.10) > rl(0.00) > salun(0.00)
- mia_loss clean order: ft(0.57) > ssd(0.56) > salun(0.54) > sau(0.54) > rl(0.54) > ga(0.53)
- mia_loss all-shift order: sau(0.51) > ga(0.51) > ssd(0.51) > ft(0.51) > salun(0.50) > rl(0.50)
- Retrain clean retain_acc: 0.946 +/- 0.002
- Retrain mean_all retain_acc: 0.424 +/- 0.015
- Retrain clean forget_acc: 0.000 +/- 0.000
- Retrain mean_all forget_acc: 0.000 +/- 0.000
- Retrain clean mia_loss: 0.508 +/- 0.001
- Retrain mean_all mia_loss: 0.505 +/- 0.001
- SAU minus Retrain all-shift RA: 23.38 points

## Condition bootstrap (clean vs all-shift, averaged over seeds)

- retain_acc: mean 0.043, 95% CI [-0.086, 0.086]
- forget_acc: mean 1.000, 95% CI [1.000, 1.000]
- mia_loss: mean 0.013, 95% CI [-0.143, 0.429]

## SAU ablations (seed 0)

| Variant | Clean RA | Clean FA | Clean MIA | All-shift RA | All-shift FA | All-shift MIA |
|---|---|---|---|---|---|---|
| sau | 91.98 | 3.30 | 0.539 | 65.83 | 0.70 | 0.514 |
| sau_nocons | 92.49 | 1.60 | 0.543 | 62.90 | 0.42 | 0.512 |
| sau_nocorrupt | 88.17 | 0.00 | 0.508 | 34.49 | 0.00 | 0.501 |
| sau_ft | 93.21 | 34.40 | 0.562 | 68.28 | 9.93 | 0.512 |
