"""Bootstrap clean-to-shift rank correlations over corruption conditions."""
import json
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
UNLEARN = ["ft", "ga", "rl", "ssd", "salun", "sau"]


def load():
    data = defaultdict(lambda: defaultdict(dict))
    for p in sorted(RES.glob("eval_*.json")):
        m = re.match(r"(.+)_seed(\d+)$", p.stem[len("eval_"):])
        if m:
            data[m.group(1)][int(m.group(2))] = json.load(open(p, encoding="utf-8"))
    return data


def main():
    data = load()
    methods = [m for m in UNLEARN if m in data]
    if len(methods) < 3:
        raise SystemExit("need at least three unlearning methods")
    # mean over available seeds for every condition
    conds = None
    cond = {}
    for m in methods:
        seeds = list(data[m])
        names = sorted({n for s in seeds for n in data[m][s].get("corruptions", {})})
        sevs = sorted({int(v) for s in seeds for n in data[m][s].get("corruptions", {}) for v in data[m][s]["corruptions"][n]})
        if conds is None:
            conds = [(n, s) for n in names for s in sevs]
        cond[m] = {}
        for n, s in conds:
            vals = []
            for seed in seeds:
                try:
                    vals.append(data[m][seed]["corruptions"][n][str(s)])
                except KeyError:
                    pass
            if vals:
                cond[m][(n, s)] = {k: float(np.mean([v[k] for v in vals]))
                                   for k in ("retain_acc", "forget_acc", "mia_loss", "mia_entropy")}
    # clean means over seeds
    clean = {}
    for m in methods:
        seeds = list(data[m])
        clean[m] = {}
        for k in ("retain_acc", "forget_acc", "mia_loss", "mia_entropy"):
            clean[m][k] = float(np.mean([data[m][s]["clean"][k] for s in seeds]))

    rng = np.random.default_rng(0)
    n_boot = 2000
    out = {}
    for k in ("retain_acc", "forget_acc", "mia_loss"):
        rhos = []
        for _ in range(n_boot):
            idx = rng.integers(0, len(conds), size=len(conds))
            sample = [conds[i] for i in idx]
            x = [clean[m][k] for m in methods]
            y = [float(np.mean([cond[m][c][k] for c in sample])) for m in methods]
            rhos.append(float(spearmanr(x, y).correlation))
        out[k] = {"mean": float(np.mean(rhos)), "ci95": [float(np.percentile(rhos, 2.5)), float(np.percentile(rhos, 97.5))]}
        print(k, out[k])
    (RES / "rank_bootstrap.json").write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
