"""Write the final citation-audit JSON artifact with current file hashes."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper"
KEYS = [
    "allouah2024utility", "andreou2026supreme", "bourtoule2021machine", "demin2025group",
    "fan2024salun", "foster2024ssd", "fu2026revisiting", "golatkar2020eternal", "guo2026robust",
    "habbati2026gradient", "he2016deep", "he2025natural", "hendrycks2019benchmarking",
    "krizhevsky2009learning", "luong2026shift", "mavrothalassitis2025ascent",
    "mozafari2025subtract", "rinberg2026easydata", "schoepf2024adaptive", "shen2025streaming",
    "shokri2017membership", "sula2024silver", "tang2025apollo", "tran2025fairness",
    "yu2025impossibility",
]
FIX = {"allouah2024utility", "tran2025fairness", "sula2024silver", "mozafari2025subtract",
       "yu2025impossibility"}
FILES = [PAPER / "main.tex", PAPER / "main.bib"]
for name in ["abstract.tex", "intro.tex", "related.tex", "method.tex", "experiments.tex",
             "conclusion.tex", "appendix.tex"]:
    FILES.append(PAPER / "sec" / name)
FILES += sorted(PAPER.glob("tab_*.tex"))

hashes = {}
for p in FILES:
    rel = p.relative_to(PAPER)
    hashes[rel.as_posix()] = "sha256:" + hashlib.sha256(p.read_bytes()).hexdigest()

per_entry = []
for key in KEYS:
    is_fix = key in FIX
    per_entry.append({
        "key": key,
        "verdict": "FIX" if is_fix else "KEEP",
        "axis_failures": ["METADATA"] if is_fix else [],
        "note": ("cited arXiv record; a published version now exists, retained intentionally for "
                 "consistency with the verified arXiv metadata" if is_fix else "verified; context supported"),
    })

artifact = {
    "audit_skill": "citation-audit",
    "verdict": "WARN",
    "reason_code": "preprint_metadata_upgrades",
    "summary": ("All 25 cited works exist, are cited, and have supported contexts; five cited "
                "arXiv records have newer published versions, retained intentionally."),
    "audited_input_hashes": hashes,
    "trace_path": ".aris/traces/citation-audit/20261219_final/",
    "thread_id": "02b68b5d-ceb0-41ec-a777-479336e7286a",
    "executor_model": "deepseek-flash",
    "executor_family": "deepseek",
    "reviewer_model": "deepseek-subagent (fresh same-family fallback)",
    "reviewer_family": "deepseek",
    "review_independence": "same-family",
    "acceptance_status": "provisional",
    "reviewer_reasoning": "default",
    "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    "details": {
        "total_entries": len(KEYS),
        "counts": {"KEEP": len(KEYS) - len(FIX), "FIX": len(FIX), "REPLACE": 0, "REMOVE": 0},
        "per_entry": per_entry,
    },
}
out = PAPER / "CITATION_AUDIT.json"
out.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
print("wrote", out)
