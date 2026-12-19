"""Generate complete 15x5 result longtables for the appendix (mean over seeds)."""
import json
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
from imagecorruptions import get_corruption_names

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
TAB = ROOT / "paper"
METHODS = ["base", "retrain", "ft", "ga", "rl", "ssd", "salun", "sau"]
LABEL = {"base": "Base", "retrain": "Retrain", "ft": "FT", "ga": "GA", "rl": "RL",
         "ssd": "SSD", "salun": "SalUn", "sau": "SAU"}
MKEY = {"retain_acc": "RA", "forget_acc": "FA", "mia_loss": "MIA"}
TITLE = {"retain_acc": "Retained accuracy (\\%)", "forget_acc": "Forgotten-class accuracy (\\%)",
         "mia_loss": "Membership-inference AUROC (loss)"}


def load():
    data = defaultdict(lambda: defaultdict(dict))
    for p in sorted(RES.glob("eval_*.json")):
        m = re.match(r"(.+)_seed(\d+)$", p.stem[len("eval_"):])
        if not m:
            continue
        method, seed = m.group(1), int(m.group(2))
        data[method][seed] = json.load(open(p, encoding="utf-8"))
    return data


def mean_metric(data, method, corr, sev, key):
    vals = []
    for seed, d in data.get(method, {}).items():
        try:
            vals.append(d["corruptions"][corr][str(sev)][key])
        except KeyError:
            pass
    return float(np.mean(vals)) if vals else float("nan")


def table(key, fname):
    data = load()
    fmt = (lambda v: f"{v:.3f}") if key == "mia_loss" else (lambda v: f"{v*100:.1f}")
    lines = [
        r"\begin{longtable}{lc" + "c" * len(METHODS) + "}",
        rf"\caption{{Complete per-corruption, per-severity {MKEY[key]} results ({TITLE[key]}), mean over three seeds.}}\label{{tab:full_{key}}} \\",
        r"\toprule",
        r"Corruption & Sev & " + " & ".join(LABEL[m] for m in METHODS) + r" \\",
        r"\midrule", r"\endfirsthead",
        r"\multicolumn{" + str(2 + len(METHODS)) + r"}{c}{Table \thetable\ (continued)} \\",
        r"\toprule",
        r"Corruption & Sev & " + " & ".join(LABEL[m] for m in METHODS) + r" \\",
        r"\midrule", r"\endhead",
        r"\bottomrule", r"\endfoot",
    ]
    for corr in get_corruption_names():
        for sev in range(1, 6):
            cells = []
            for m in METHODS:
                v = mean_metric(data, m, corr, sev, key)
                cells.append(fmt(v) if v == v else "--")
            lines.append(corr.replace("_", r"\_") + f" & {sev} & " + " & ".join(cells) + r" \\")
        lines.append(r"\midrule")
    lines[-1] = r"\bottomrule"
    lines.append(r"\end{longtable}")
    (TAB / fname).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", fname)


if __name__ == "__main__":
    for key in ("retain_acc", "forget_acc", "mia_loss"):
        table(key, f"tab_full_{MKEY[key].lower()}.tex")
