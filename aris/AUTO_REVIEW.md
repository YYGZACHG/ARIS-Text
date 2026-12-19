# Internal Auto-Review and Audit (same-family fallback)

The cross-family Codex reviewer account reached its usage limit during this run. The user chose
same-family internal audits for the post-pilot/final work. The pre-pilot cross-family research
review was accepted (`RESEARCH_REVIEW.md`), and the idea-discovery evidence gate passed.

## Final claim audit

- Auditor: fresh internal subagent, agent `0da7264e-97f7-4f40-bb6f-33abac68f8b4`; prompt and
  response are in `.aris/traces/claim-audit/20261219_final/`.
- Initial verdict: `WARN`. Coverage: 27 eval JSONs, 3,419 displayed table values, aggregate,
  CSV exports, rank bootstrap, and stability pilot JSONs. One arithmetic defect (2.6 vs 2.5),
  two untraceable NaN stability rows, and scope/labeling caveats were found.
- All substantive findings were fixed: 2.5; stability stdout logs added; abstract/intro/
  conclusion caveats; ablation branch relabeled and combined-consistency explained; 41--42%
  range; aggregate/no-average wording; rank-caption and overbroad rank-sentence fixes.
- Re-audit verdict: **PASS** on paper-to-result/evidence fidelity. Re-audit found 0 mismatches
  across 2,668 comparison units covering the 3,419 displayed values. Final PDF: 22 pages, body
  ends on page 6, Table 4 on page 6, appendix starts page 8.
- Residual low-priority note: protocol constants not present in eval JSONs are documented in
  `results/PROTOCOL.md` and the code; this is now recorded in the audit report.

## Final citation audit

- Auditor: fresh internal subagent, agent `02b68b5d-ceb0-41ec-a777-479336e7286a`; trace in
  `.aris/traces/citation-audit/20261219_final/`.
- Verdict: `WARN` (metadata-only). All 25 cited works exist, all 25 bib entries are cited, and
  no wrong-context citation was found.
- Five cited arXiv records have newer published versions (`allouah2024utility`,
  `tran2025fairness`, `sula2024silver`, `mozafari2025subtract`, `yu2025impossibility`). The
  manuscript intentionally retains the arXiv records for consistency with the verified metadata;
  the published records are listed in the audit trace. See `CITATION_AUDIT.md` and
  `paper/CITATION_AUDIT.json`.

## Final paper and scope

- The final paper is a controlling three-seed study on CIFAR-10 with a CIFAR-style ResNet-18,
  class-level forgetting of class 0, standard CIFAR-10-C corruptions, and a threshold MIA probe.
- It reports Base, the deletion-consistent Retrain reference, FT, GA, RL, SSD, SalUn, and SAU,
  plus SAU component ablations. The four SAU variants are SAU, no-consistency, no-corruption
  branch, and no-forget.
- The paper discloses the single-setting scope and the same-corruption-family/seed-0-selected
  SAU setting. It does not claim generality to CIFAR-100, other architectures, adaptive privacy
  attacks, or adversarial perturbations.
- The final release contains the paper, code, raw results, stability logs, protocol document,
  audits, and ARIS traces.

## Remaining review actions

- Optional only: if the cross-family Codex account becomes available again, run a fresh external
  post-pilot review. The final claim and citation audits above are same-family and are recorded
  as provisional.
