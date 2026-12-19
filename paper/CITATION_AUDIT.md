# Citation Audit (final, same-family internal fallback)

**Auditor**: fresh internal subagent (same DeepSeek family), agent id
`02b68b5d-ceb0-41ec-a777-479336e7286a`, 2026-12-19. The subagent was given only the manuscript and
bibliography and was instructed not to read prior audits or executor summaries.
**Scope**: all 25 cited keys in `paper/main.bib`, all `\cite` occurrences in the seven included
`paper/sec/*.tex` sections, and the bibliography. `paper/tab_*.tex` files contained no citations.
**Reason for same-family audit**: the cross-family Codex reviewer account remains at its usage
limit; the user selected same-family internal audits. This verdict is recorded as provisional.

## Overall verdict: WARN

All 25 cited works exist. All 25 `main.bib` entries are cited, and all cited keys are defined.
No fabricated reference and **no wrong-context citation** was found. All reviewed citation uses
support the surrounding claims.

The WARN is due only to five entries where a published version now exists while the manuscript
cites the earlier arXiv record:

- `allouah2024utility`: now ICLR 2025 (arXiv 2412.09119).
- `tran2025fairness`: now WWW '25 Companion (DOI 10.1145/3701716.3715598).
- `sula2024silver`: an IEEE CNS 2025 version now exists; its title/author ordering differs from
  the arXiv record.
- `mozafari2025subtract`: now ECML PKDD 2026 (arXiv 2511.18660).
- `yu2025impossibility`: now COLM 2026 (arXiv 2510.16629).

The submitted manuscript intentionally retains the arXiv records for these entries so that the
bibliography matches the versions whose metadata and contexts were verified. No claim in the
paper depends on the publication venue. The published records are listed in the fresh audit trace
at `.aris/traces/citation-audit/20261219_final/response.md` for optional camera-ready updates.

## Counts

- Unique cited keys: 25
- `\cite` commands: 41
- Expanded key-occurrences: 52
- Missing keys: 0
- Uncited bib entries: 0

## Context and wording fixes applied

- `related.tex` now describes SHIFT as an unlearning "method or procedure", not an "unlearning
  objective".
- `related.tex` now names the **Easy Data Unlearning Bench** rather than "EasyData".
- Krizhevsky's CIFAR technical report is a real University of Toronto technical report. The
  earlier ledger entry was informational, not a hallucination.

## Verdict

The bibliography contains no fabricated references and no wrong-context citations. The
remaining WARN is metadata-only (published versions newer than the cited arXiv records) and does
not affect the paper's claims.
