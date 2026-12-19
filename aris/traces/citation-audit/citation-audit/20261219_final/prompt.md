You are a zero-context citation auditor for a paper being finalized. Do NOT read or rely on any
existing audit, review, summary, tracker, narrative, or ARIS report file. Audit only the manuscript
and its bibliography.

Read paper/main.tex, paper/main.bib, the seven included paper/sec/*.tex sections, and paper/tab_*.tex.

Audit every cited bibliography entry for:
1. EXISTENCE at the claimed venue/arXiv/DOI, using web lookups where available.
2. METADATA correctness: authors, title, year, venue/arXiv ID, publication status.
3. CONTEXT appropriateness for every \cite occurrence.

Output: overall verdict PASS/WARN/FAIL, counts of cited keys and occurrences, a per-key table with
existence/metadata/context verdicts, and concrete fixes with file/line. Do not edit files, do not
invent evidence, and report UNCERTAIN when online verification is unavailable. This is a final
manuscript bibliography check; no prior context is provided intentionally.
