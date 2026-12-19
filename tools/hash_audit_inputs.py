"""Compute SHA256 hashes for the paper-claim audit input set."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper"
OUT = PAPER / "audited_input_hashes.json"

files = []
for p in [PAPER / "main.tex", PAPER / "preamble.tex"]:
    if p.exists():
        files.append(p)
for name in ["abstract.tex", "intro.tex", "related.tex", "method.tex",
             "experiments.tex", "conclusion.tex", "appendix.tex"]:
    p = PAPER / "sec" / name
    if p.exists():
        files.append(p)
files += sorted(PAPER.glob("tab_*.tex"))
# The claim audit consumes the complete final evaluation files and the aggregate.
files += sorted((ROOT / "results").glob("eval_*.json"))
if (ROOT / "results" / "aggregate.json").exists():
    files.append(ROOT / "results" / "aggregate.json")

out = {}
for p in files:
    rel = p.relative_to(PAPER) if p.is_relative_to(PAPER) else p
    key = rel.as_posix() if p.is_relative_to(PAPER) else str(p.resolve())
    out[key] = "sha256:" + hashlib.sha256(p.read_bytes()).hexdigest()

OUT.write_text(json.dumps(out, indent=2, sort_keys=True), encoding="utf-8")
print(f"wrote {OUT} with {len(out)} entries")
