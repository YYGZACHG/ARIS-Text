# Novelty check trace

- Skill: novelty-check
- Date: 2026-12-19
- Reviewer: gpt-5.6-terra (Codex MCP, xhigh)
- Thread: 01a28d31-41e8-7d51-a136-471dc5e4094e
- Dossier: `.aris/verify-papers/NOVELTY_DOSSIER.md`
- Note: an earlier call (thread 01a28d26-7ec3-7001-9eb3-f035c8b3a95d) could not read the dossier
  from the Codex read-only host and returned PROCEED WITH CAUTION based on the inline abstract only.
  The call below received the complete dossier inline and is the accepted evidence.

## Reviewer verdict

PROCEED WITH CAUTION; overall novelty score 6.5/10.

## Key reviewer statements

- "I do not know of a published paper containing 'Unlearn-C' or the full systematic CIFAR-10-C-style
  natural-corruption evaluation described here."
- Closest prior work: *Fairness and Robustness in Machine Unlearning* (2504.13610), which studies
  adversarial L_p robustness, not common-corruption robustness.
- Defensible delta: a standardized natural-corruption test-time evaluation of unlearning, across all
  CIFAR-10-C corruption/severity conditions, jointly measuring retained utility, forgetting, and
  membership leakage against retraining.
- SAU is not known to be published in exactly this form, but "its ingredients are familiar:
  augmentation-based robustness, clean/augmented consistency, and forget-set ascent. Do not sell SAU
  as independently major algorithmic novelty; sell it as a deliberately simple shift-aware baseline
  motivated by the benchmark's failures."
- C4 (SAU) is the most incremental claim; C1 should be phrased narrowly ("to our knowledge").
- MIA control: compare forgotten training examples with truly held-out, same-class nonmembers
  processed by the same corruption pipeline.
- Position as a robustness audit protocol for the released unlearned model; separate it from
  adversarial robustness, deletion-distribution shift, corrective unlearning, and OOD
  retain/forget-relationship studies.
- Report every corruption family separately, paired seeds and uncertainty, rank correlations between
  clean and shifted method rankings, normalized gaps to retraining; one confirming
  architecture/dataset would materially strengthen the paper.

## Full response (abridged but complete in substance)

The reviewer returned a structured report with the proposed method, a C1-C4 assessment table, direct
answers to the five questions, a closest-prior-work table, score 6.5/10, key differentiator, key
risks (MIA design; overgeneralization from one small dataset/architecture), and suggested
positioning. It ended with: `VERDICT: PROCEED WITH CAUTION`.
