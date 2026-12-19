"""Flatten final eval JSONs into CSV files (complete per-condition results)."""
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
METHODS = ["base", "retrain", "ft", "ga", "rl", "ssd", "salun", "sau"]
METRICS = ["retain_acc", "forget_acc", "mia_loss", "mia_entropy", "mia_msp"]


def main():
    rows = []
    clean = []
    for p in sorted(RES.glob("eval_*.json")):
        m = re.match(r"(.+)_seed(\d+)$", p.stem[len("eval_"):])
        if not m:
            continue
        method, seed = m.group(1), int(m.group(2))
        d = json.load(open(p, encoding="utf-8"))
        c = d.get("clean", {})
        clean.append({"method": method, "seed": seed,
                      **{k: c.get(k) for k in ["acc_all"] + METRICS}})
        for corr, sevs in d.get("corruptions", {}).items():
            for sev, met in sevs.items():
                rows.append({"method": method, "seed": seed, "corruption": corr,
                             "severity": int(sev),
                             **{k: met.get(k) for k in METRICS}})
    with open(RES / "full_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["method", "seed", "corruption", "severity"] + METRICS)
        w.writeheader(); w.writerows(rows)
    with open(RES / "clean_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["method", "seed", "acc_all"] + METRICS)
        w.writeheader(); w.writerows(clean)

    # mean over seeds
    grouped = defaultdict(lambda: defaultdict(list))
    for r in rows:
        key = (r["method"], r["corruption"], r["severity"])
        for k in METRICS:
            grouped[key][k].append(r[k])
    mean_rows = []
    for (method, corr, sev), vals in sorted(grouped.items()):
        mean_rows.append({"method": method, "corruption": corr, "severity": sev,
                          "n_seeds": len(vals["retain_acc"]),
                          **{k: sum(vals[k]) / len(vals[k]) for k in METRICS}})
    with open(RES / "full_results_mean.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["method", "corruption", "severity", "n_seeds"] + METRICS)
        w.writeheader(); w.writerows(mean_rows)
    print("wrote", len(rows), "rows,", len(mean_rows), "mean rows")


if __name__ == "__main__":
    main()
