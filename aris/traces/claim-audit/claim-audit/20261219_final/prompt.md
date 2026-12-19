You are a zero-context paper-to-evidence auditor. Do NOT read or rely on any existing audit,
review, summary, tracker, narrative, or ARIS report file (for example, do not open CLAIM_AUDIT.md,
CITATION_AUDIT.md, AUTO_REVIEW.md, RESEARCH_REVIEW.md, NARRATIVE_REPORT.md, IDEA_REPORT.md,
FINAL_REPORT.md, or any file under idea-stage/, refine-logs/, or .aris/). Audit only the
manuscript and the raw result files.

Paper root: D:\dps Work\aris-unlearning-shift
Read these claim sources:
- paper/main.tex
- paper/sec/abstract.tex, intro.tex, related.tex, method.tex, experiments.tex, conclusion.tex, appendix.tex
- paper/tab_*.tex

Read these evidence sources:
- results/eval_*.json (all final main and ablation evaluations)
- results/aggregate.json
- results/full_results.csv and results/clean_results.csv
- results/rank_bootstrap.json

Task: extract every quantitative claim in the paper (numbers, ranges, comparisons, aggregation
scope, seed count, method ordering, tie statements, ablation attributions, and any "only" or
"no evidence" claims tied to numbers). Trace each one to the raw evidence. Check:
- number inflation / rounding drift beyond displayed precision;
- best-seed cherry-picking vs the stated three-seed mean;
- aggregation mismatch (seed counts, 15x5 vs severity-5, clean vs shift, ablation seed-0);
- arithmetic/delta errors;
- caption-table-figure mismatches;
- scope overclaims (single seed, single setting, in-sample corruption types, threshold MIA).
For every claim report: location, exact paper text, paper value, evidence file/value, and status
(exact_match / rounding_ok / mismatch / unsupported_claim / scope_overclaim).
Give an overall verdict PASS / WARN / FAIL and a prioritized list of concrete fixes.

Do not edit any file. Do not invent evidence. If a value cannot be traced, say so. The paper is
anonymous and uses the CVPR 2026 review format. No prior context is provided intentionally.
