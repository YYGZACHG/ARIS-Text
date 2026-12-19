# Fresh citation audit response (same-family internal fallback)

Reviewer subagent: 02b68b5d-ceb0-41ec-a777-479336e7286a (fresh, no prior conversation context).
Audit date: 2026-12-19. The reviewer was given only the manuscript, bibliography, and table files,
and was instructed not to read prior audits or executor summaries.

## Overall verdict: WARN

All 25 cited works exist. All 25 `main.bib` entries are cited, and all cited keys are defined.
No fabricated reference and no wrong-context citation were found. The only defects are five
entries where a published version now exists and the manuscript cites the earlier arXiv record:

- `allouah2024utility`: ICLR 2025 (arXiv 2412.09119). Verified at
  https://proceedings.iclr.cc/paper_files/paper/2025/hash/07bc722f08f096e6ea7ee99349ff0a86-Abstract-Conference.html
- `tran2025fairness`: Companion Proceedings of the ACM on Web Conference 2025 (WWW '25
  Companion), DOI 10.1145/3701716.3715598.
- `sula2024silver`: IEEE CNS 2025 title/authors differ slightly from the arXiv record.
- `mozafari2025subtract`: ECML PKDD 2026 (arXiv 2511.18660).
- `yu2025impossibility`: COLM 2026 (arXiv 2510.16629). Verified at
  https://proceedings.colm.cc/paper_files/paper/2026/hash/af31604708f3e44b4de9fdfa6dcaa9d1-Abstract-Conference.html

The current manuscript uses the arXiv records consistently; those entries are internally
consistent and are acceptable for an anonymous review submission. No bibliography mutation was
made as a result of this audit.

## Counts

- Unique cited keys: 25
- `\cite` commands: 41
- Expanded key-occurrences: 52
- Missing keys: 0
- Uncited bib entries: 0

## Context audit

All 52 key-occurrences support the surrounding claims at the level of the cited work. No
`WRONG` context was found. Two wording precision fixes were applied after the audit:

- `related.tex` now says SHIFT refers to an unlearning "method or procedure", not an "unlearning
  objective".
- `related.tex` now names the Easy Data Unlearning Bench rather than "EasyData".

Krizhevsky's CIFAR technical report is a real University of Toronto technical report; it is a
legacy ledger item, not a hallucination.

## Reviewer notes

- The audit was performed by a fresh same-family subagent because the cross-family Codex reviewer
  account is still at its usage limit. This is the fallback chosen by the user. The verdict is
  therefore recorded as provisional.
- The published versions listed above can be used in a camera-ready; the arXiv records are kept
  in this submission for consistency with the records verified by the earlier citation audit.
