"""Verify that the final experimental, paper, and release artifacts are present and consistent."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
PAPER = ROOT / "paper"
RELEASE = ROOT / "release" / "unlearn-c"

METHODS = ["base", "retrain", "ft", "ga", "rl", "ssd", "salun", "sau"]
ABLATIONS = ["sau_nocons", "sau_nocorrupt", "sau_ft"]
REQUIRED_TABLES = [
    "tab_main_all", "tab_main_sev5", "tab_delta_all", "tab_delta_sev5",
    "tab_rank_all", "tab_rank_sev5", "tab_sau_ablation",
    "tab_per_corruption_ra", "tab_per_corruption_fa", "tab_per_corruption_mia",
    "tab_per_corruption_mia_entropy",
    "tab_severity_ra", "tab_severity_fa", "tab_severity_mia",
    "tab_severity_mia_entropy",
    "tab_full_ra", "tab_full_fa", "tab_full_mia",
]
REQUIRED_FIGURES = ["framework", "corruption_grid", "severity_curves", "clean_vs_shift",
                    "heatmap_ra", "heatmap_mia", "sau_ablation"]

problems = []
notes = []


def need(cond, message):
    if not cond:
        problems.append(message)


for method in METHODS:
    for seed in (0, 1, 2):
        need((RES / f"eval_{method}_seed{seed}.json").exists(),
             f"missing results/eval_{method}_seed{seed}.json")
for method in ABLATIONS:
    need((RES / f"eval_{method}_seed0.json").exists(),
         f"missing results/eval_{method}_seed0.json")

agg_path = RES / "aggregate.json"
if agg_path.exists():
    agg = json.load(open(agg_path, encoding="utf-8"))
    for method in METHODS + ABLATIONS:
        need(method in agg.get("methods", {}), f"aggregate.json missing method {method}")
    for method in METHODS:
        seeds = agg["methods"].get(method, {}).get("seeds", [])
        need(seeds == [0, 1, 2], f"{method} does not have three final seeds: {seeds}")
    for key in ("retain_acc", "forget_acc", "mia_loss"):
        rc = agg.get("rank_corr", {}).get(key, {}).get("clean_vs_all", {})
        need(bool(rc.get("pooled")), f"missing pooled rank correlation for {key}")
        for row in rc.get("per_seed", []):
            need(row.get("n") == 6, f"rank_corr {key} seed {row.get('seed')} has n={row.get('n')}, expected 6")
        need((rc.get("pooled") or {}).get("n") == 18,
             f"pooled rank_corr {key} has n={(rc.get('pooled') or {}).get('n')}, expected 18")
        wr = agg["rank_corr"][key].get("clean_vs_all_without_sau", {})
        for row in wr.get("per_seed", []):
            need(row.get("n") == 5, f"without-SAU rank_corr {key} seed {row.get('seed')} has n={row.get('n')}, expected 5")
        need((wr.get("pooled") or {}).get("n") == 15,
             f"without-SAU pooled rank_corr {key} has n={(wr.get('pooled') or {}).get('n')}, expected 15")
else:
    problems.append("missing results/aggregate.json")

for stem in REQUIRED_TABLES:
    need((PAPER / f"{stem}.tex").exists(), f"missing paper/{stem}.tex")
for stem in REQUIRED_FIGURES:
    need((PAPER / "figures" / f"{stem}.pdf").exists(), f"missing paper/figures/{stem}.pdf")

main_tex = (PAPER / "main.tex").read_text(encoding="utf-8") if (PAPER / "main.tex").exists() else ""
need("Anonymous Authors" in main_tex, "main.tex is not anonymous")
need("cvpr" in main_tex.lower(), "main.tex does not use the CVPR style")
need((PAPER / "main.pdf").exists(), "missing compiled paper/main.pdf")
claim_tex = [PAPER / "main.tex"]
claim_tex += [PAPER / "sec" / name for name in
              ["abstract.tex", "intro.tex", "related.tex", "method.tex",
               "experiments.tex", "conclusion.tex", "appendix.tex"]]
claim_tex += sorted(PAPER.glob("tab_*.tex"))
for p in claim_tex:
    text = p.read_text(encoding="utf-8", errors="replace")
    need("\\TODO" not in text, f"unresolved TODO in {p.relative_to(ROOT)}")

if (PAPER / "main.log").exists():
    log = (PAPER / "main.log").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"Output written on main\.pdf \((\d+) pages", log)
    if m:
        notes.append(f"compiled paper has {m.group(1)} pages")
        need(int(m.group(1)) >= 8, "compiled paper is suspiciously short (< 8 pages)")

readme = RELEASE / "README.md"
need(readme.exists(), "missing release README.md")
if readme.exists():
    text = readme.read_text(encoding="utf-8", errors="replace")
    for phrase in ("three seeds", "Spearman", "SAU"):
        need(phrase.lower() in text.lower(), f"release README missing '{phrase}'")
need((PAPER / "main_submission.pdf").exists(), "missing paper/main_submission.pdf")
need((PAPER / "supplementary.pdf").exists(), "missing paper/supplementary.pdf")
need((RELEASE / "paper" / "main.pdf").exists(), "release copy of paper/main.pdf missing")
need((RELEASE / "paper" / "main_submission.pdf").exists(),
     "release copy of paper/main_submission.pdf missing")
need((RELEASE / "paper" / "supplementary.pdf").exists(),
     "release copy of paper/supplementary.pdf missing")
need((RELEASE / "results" / "aggregate.json").exists(), "release copy of aggregate.json missing")
need((RELEASE / "code" / "analyze.py").exists(), "release copy of code missing")

claim_audit = PAPER / "PAPER_CLAIM_AUDIT.json"
if claim_audit.exists():
    ca = json.load(open(claim_audit, encoding="utf-8"))
    need(ca.get("verdict") == "PASS", f"PAPER_CLAIM_AUDIT.json verdict is {ca.get('verdict')}")
    need(bool(ca.get("audited_input_hashes")), "PAPER_CLAIM_AUDIT.json has no hashes")
else:
    problems.append("missing paper/PAPER_CLAIM_AUDIT.json")
citation_audit = PAPER / "CITATION_AUDIT.json"
if citation_audit.exists():
    ci = json.load(open(citation_audit, encoding="utf-8"))
    need(ci.get("verdict") in ("PASS", "WARN"), f"CITATION_AUDIT.json verdict is {ci.get('verdict')}")
    need(bool(ci.get("audited_input_hashes")), "CITATION_AUDIT.json has no hashes")
else:
    problems.append("missing paper/CITATION_AUDIT.json")
for p in ("PAPER_CLAIM_AUDIT.md", "CITATION_AUDIT.md"):
    need((PAPER / p).exists(), f"missing paper/{p}")
need((ROOT / "results" / "PROTOCOL.md").exists(), "missing results/PROTOCOL.md")
need((ROOT / "results" / "stability" / "README.md").exists(),
     "missing results/stability/README.md")
need((ROOT / "results" / "stability" / "pilot_ga_lr01_no_clip.log").exists(),
     "missing GA NaN stability log")
need((ROOT / "results" / "stability" / "pilot_sau_lr01.log").exists(),
     "missing SAU NaN stability log")
need((RELEASE / "paper" / "PAPER_CLAIM_AUDIT.json").exists(),
     "release copy of PAPER_CLAIM_AUDIT.json missing")
need((RELEASE / "paper" / "CITATION_AUDIT.json").exists(),
     "release copy of CITATION_AUDIT.json missing")
need((RELEASE / "results" / "PROTOCOL.md").exists(),
     "release copy of results/PROTOCOL.md missing")
need((RELEASE / "results" / "stability" / "README.md").exists(),
     "release copy of results/stability missing")
need((RELEASE / "aris" / "traces" / "claim-audit" / "20261219_final" / "response.md").exists(),
     "release copy of claim-audit trace missing")
need((RELEASE / "aris" / "traces" / "citation-audit" / "20261219_final" / "response.md").exists(),
     "release copy of citation-audit trace missing")

for f in ("CLAIM_AUDIT.md", "CITATION_AUDIT.md", "AUTO_REVIEW.md", "RESEARCH_REVIEW.md"):
    need((ROOT / f).exists(), f"missing ARIS artifact {f}")
need((ROOT / ".aris" / "runs" / "unlearning-shift-20261219.json").exists(),
     "missing ARIS run record")

print("notes:")
for n in notes:
    print(" -", n)
if problems:
    print("PROBLEMS:")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("FINAL CHECK PASSED")
