# Internal Auto-Review and Audit (same-family)

The external Codex reviewer account reached its usage limit during this run. The user chose
same-family internal audits for the post-pilot/final work. The pre-pilot cross-family review is
recorded in `RESEARCH_REVIEW.md` and the idea-discovery gate passed.

## Internal claim/citation audit (seed-0 work-in-progress)

- Auditor: fresh internal subagent, thread `3d798252-66a9-4e58-a5f3-e862acbcdd2d`.
- Verdict at audit time: `DATA_MISMATCHES_FOUND` because the final three-seed, Retrain, and SAU
  ablation results were still running; one arithmetic claim was double-rounded (65.3% vs 65.2%).
- All identified claim/citation issues are recorded and fixed in `CLAIM_AUDIT.md` and
  `CITATION_AUDIT.md`.
- The main scientific claims supported by the seed-0 data: clean audits overstate retained
  utility; the clean/shift RA ordering is not predictive in the six-method panel (driven by the
  SAU reversal); forgetting remains low for the clean-successful methods; the loss-based MIA is
  weak; SAU improves shifted RA at a nonzero clean-FA cost.

## Remaining review actions

- Re-run the claim audit on the final three-seed paper/PDF after the remaining runs and the final
  table/figure build.
- The final paper's claims are limited to the controlled single-setting scope (CIFAR-10,
  ResNet-18, class-level forgetting, standard CIFAR-10-C corruptions, threshold MIA).
- The external cross-family post-pilot review remains open because the reviewer account is at its
  usage limit; this is stated in `RESEARCH_REVIEW.md` and the run-state record.
