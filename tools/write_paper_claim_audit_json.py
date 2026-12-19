"""Write the final paper-to-evidence claim-audit JSON artifact with current file hashes."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper"
RES = ROOT / "results"


def sha(p):
    return "sha256:" + hashlib.sha256(Path(p).read_bytes()).hexdigest()


paper_files = [PAPER / "main.tex", PAPER / "main.bib", PAPER / "main.pdf"]
paper_files += [PAPER / "sec" / name for name in
                ["abstract.tex", "intro.tex", "related.tex", "method.tex",
                 "experiments.tex", "conclusion.tex", "appendix.tex"]]
paper_files += sorted(PAPER.glob("tab_*.tex"))
paper_files += [PAPER / "PAPER_CLAIM_AUDIT.md"]
paper_files += [PAPER / "CITATION_AUDIT.md", PAPER / "CITATION_AUDIT.json"]

eval_files = sorted(RES.glob("eval_*.json"))
key_files = [RES / "aggregate.json", RES / "full_results.csv", RES / "clean_results.csv",
             RES / "rank_bootstrap.json", RES / "final_numbers.md", RES / "PROTOCOL.md"]
key_files += sorted((RES / "stability").glob("*"))

hashes = {}
for p in paper_files + eval_files + key_files:
    if p.exists():
        hashes[p.relative_to(ROOT).as_posix()] = sha(p)

findings = [
    {"id": "D1", "severity": "numeric", "finding": "2.6 RA points relative to SalUn was 2.5",
     "status": "fixed", "evidence": "SAU 91.9815, SalUn 94.5259, difference 2.5444 pp"},
    {"id": "D2", "severity": "traceability", "finding": "NaN-at-epoch-3 rows absent from eval JSONs",
     "status": "fixed", "evidence": "results/stability/*.log (epoch 3 NaN; failed eval)"},
    {"id": "D3", "severity": "scope", "finding": "SAU in-sample caveat only in Limitations",
     "status": "fixed", "evidence": "short caveats in abstract, intro, conclusion"},
    {"id": "D4", "severity": "labeling", "finding": "no-corruption ablation also disables consistency",
     "status": "fixed", "evidence": "row relabeled; combined ablation stated"},
    {"id": "D5", "severity": "rounding", "finding": "40-42% range vs 40.7/42.4 reference endpoints",
     "status": "fixed", "evidence": "about 41-42%"},
    {"id": "D6", "severity": "scope", "finding": "no-evidence claim could be read condition-wise",
     "status": "fixed", "evidence": "no aggregate evidence"},
    {"id": "D7", "severity": "scope", "finding": "brightness margin is a three-seed mean",
     "status": "fixed", "evidence": "text now says three-seed average"},
    {"id": "D8", "severity": "scope", "finding": "overbroad every-metric/seed/aggregate rank claim",
     "status": "fixed", "evidence": "sentence removed; all-shift table reference"},
    {"id": "D9", "severity": "caption", "finding": "rank caption did not say MIA is loss-based",
     "status": "fixed", "evidence": "caption updated"},
    {"id": "D10", "severity": "traceability", "finding": "protocol constants not in eval JSONs",
     "status": "documented", "evidence": "results/PROTOCOL.md and released code"},
]

artifact = {
    "audit_skill": "paper-claim-audit",
    "verdict": "PASS",
    "reason_code": "all_headline_claims_supported_after_fixes",
    "summary": ("Initial audit was WARN: one arithmetic defect (2.6 -> 2.5), two untraceable "
                "stability NaN rows, and scope/labeling caveats. All were fixed; re-audit found "
                "3,419 displayed table values with 0 mismatches and updated the verdict to PASS. "
                "Protocol constants are documented in results/PROTOCOL.md and the code."),
    "audited_input_hashes": hashes,
    "trace_path": ".aris/traces/claim-audit/20261219_final/",
    "thread_id": "0da7264e-97f7-4f40-bb6f-33abac68f8b4",
    "auditor_model": "deepseek-subagent (fresh same-family fallback)",
    "auditor_family": "deepseek",
    "review_independence": "same-family",
    "acceptance_status": "provisional",
    "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    "details": {
        "eval_json_files": len(eval_files),
        "main_runs": 24,
        "ablation_runs": 3,
        "seeds_per_main_model": 3,
        "conditions": 75,
        "table_values_checked": 3419,
        "table_value_mismatches": 0,
        "reaudit_comparison_units": 2668,
        "reaudit_mismatches": 0,
        "findings": findings,
    },
}
out = PAPER / "PAPER_CLAIM_AUDIT.json"
out.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
print("wrote", out)
