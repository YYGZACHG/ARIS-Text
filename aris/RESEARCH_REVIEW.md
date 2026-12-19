# External Critical Review (Unlearn-C)

- **Date**: 2026-12-19
- **Reviewer**: `gpt-5.6-terra` (Codex MCP, `model_reasoning_effort=xhigh`), thread
  `01a28d31-41e8-7d51-a136-471dc5e4094e`; cross-family (OpenAI reviewer vs DeepSeek executor).
- **Scope of this review**: the protocol, claims, and pilot plan in the pre-pilot novelty-check
  brief. The reviewer did not see the seed-0 pilot numbers.
- **Post-pilot review attempt**: on 2026-12-19 the research-review call failed because the Codex
  account reached its usage limit. This document records the review that did occur and appends
  the executor-side pilot evidence and responses; it does not claim a review that did not happen.
- **Verdict**: **PROCEED WITH CAUTION**; overall novelty **6.5/10**.
- **Idea-discovery gate**: PASS (all required stage records, review receipts, artifacts, and
  report sections present).

## Key Reviewer Findings

- No published paper contains Unlearn-C or the full systematic CIFAR-10-C natural-corruption
  evaluation. The closest work (2504.13610) studies adversarial L_p robustness; distribution-shift
  unlearning papers concern deletion distributions.
- The defensible delta is a standardized natural-corruption audit of released unlearned models,
  jointly measuring retained utility, forgetting, and membership leakage against a
  deletion-consistent retrained reference.
- SAU's ingredients are familiar; position it as a minimal actionable baseline, not a new
  optimization primitive. The benchmark/diagnostic is the primary contribution.
- Shifted MIA must compare forgotten training examples with truly held-out same-class nonmembers
  processed by the same corruption pipeline.
- Report every corruption family separately, paired seeds and uncertainty, rank correlations
  between clean and shifted method rankings, and normalized gaps to retraining. One confirming
  architecture/dataset would materially strengthen the paper.

## How the Review Changed the Work

- MIA uses 1,000 class-0 training members vs 1,000 class-0 test nonmembers, both corrupted by the
  same condition.
- Retrain uses the original 10-class head, trained from scratch on the nine retained classes.
- No rank reversal is promised in advance; rank correlations are reported.
- SAU is positioned as a simple baseline; the protocol is the primary contribution.
- All 15 corruptions and 5 severities, per-corruption/per-severity tables, three seeds, rank
  correlations, and gaps to Retrain are run. A confirming setting is planned if time permits.

## Post-Pilot Evidence (executor, not externally reviewed)

Seed 0, five hard corruptions at severity 5:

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

- RL/SalUn/SSD pass a clean audit (FA 0, RA ~94%) while severity-5 robust accuracy is only
  25--27% (base 23.6%). The clean audit would overstate retained utility and would not reveal
  the drop.
- No forgotten-class resurfacing is observed on these five hard corruptions; the dominant shift
  effect is retained-utility loss.
- MIA is weak (clean 0.53--0.57, shift ~0.50), so privacy claims are limited.
- Unclipped GA and SAU lr 0.01 diverge to NaN at epoch 3; stabilized GA (lr 5e-4) and SAU
  (lr 0.001) are used and the stability sweep is reported.
- Full seed-0 15x5: SAU shift-all RA 65.25 (FA 0.82) vs 40.32 (base) and 37.86--42.43 (unlearning
  baselines), while its clean audit (RA 92.01, FA 4.10) ranks below RL/SalUn/SSD. The clean and
  shifted RA rankings are essentially uncorrelated (large SAU reversal).

## Strongest Honest Claim

Clean audits overstate retained utility under natural corruption and cannot be assumed to predict
shifted retained-accuracy rankings; the clean FA ordering is preserved (bootstrap mean near 1.0)
but with three exact-zero ties, so this is a low-resolution ordering rather than a general
predictiveness claim. Forgetting accuracy remains low, and the threshold MIA is weak. The protocol is the contribution; SAU is a baseline.

## Remaining Risks

Single dataset/architecture; class-level forgetting of class 0; five-hard-corruption pilot subset;
weak threshold MIA; ascent-based optimization instability; one confirming setting pending.

## Cheapest Discriminating Next Experiments

The already-planned full 15x5 evaluation, three seeds, Retrain reference, SAU ablations, and one
confirming setting (CIFAR-100 or a second forget class). A stronger MIA attack is the main
alternative if privacy claims are to be emphasized.

## Trace

- `.aris/traces/novelty-check/20261219_run01/response.md`
- `.aris/traces/research-review/20261219_run01/response.md`
- `idea-stage/IDEA_REPORT.md#external-critical-review`

## Final addendum (2026-12-19)

The final three-seed study, deletion-consistent Retrain reference, full 15$\times$5 evaluations,
and SAU component ablations are complete; final numbers are summarized in `FINAL_REPORT.md` and
the paper. The one confirming architecture/dataset recommended above was not run in the remaining
time budget and is reported explicitly as a single-setting limitation. The final claim and
citation audits were performed by fresh same-family internal subagents because the cross-family
Codex reviewer account reached its usage limit; their results are recorded in `CLAIM_AUDIT.md`,
`CITATION_AUDIT.md`, and `AUTO_REVIEW.md`.
