"""Aggregate evaluation JSONs into paper tables, rank correlations and summary stats."""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import kendalltau, spearmanr

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"

METHOD_ORDER = ["base", "retrain", "ft", "ga", "rl", "ssd", "salun", "sau"]
LABEL = {
    "base": "Base (no unlearning)", "retrain": "Retrain", "ft": "FT", "ga": "GA",
    "rl": "RL", "ssd": "SSD", "salun": "SalUn", "sau": "SAU (ours)",
    "sau_nocons": "SAU w/o consistency", "sau_nocorrupt": "SAU w/o corruption branch",
    "sau_ft": "SAU w/o forget term",
}
METRICS = ["retain_acc", "forget_acc", "mia_loss", "mia_entropy"]
UNLEARN = ["ft", "ga", "rl", "ssd", "salun", "sau"]


def load_all():
    data = defaultdict(dict)
    for p in sorted(RES.glob("eval_*.json")):
        m = re.match(r"(.+)_seed(\d+)$", p.stem[len("eval_"):])
        if not m:
            continue
        method, seed = m.group(1), int(m.group(2))
        data[method][seed] = json.load(open(p, encoding="utf-8"))
    return data


def mean_std(vals):
    vals = [v for v in vals if v is not None and not (isinstance(v, float) and np.isnan(v))]
    if not vals:
        return float("nan"), float("nan")
    return float(np.mean(vals)), float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0


def seed_metric(data, method, seed, block, key):
    try:
        return data[method][seed][block][key]
    except KeyError:
        return None


def aggregate(data):
    out = {}
    for method in sorted(data):
        seeds = sorted(data[method])
        rec = {"seeds": seeds, "n": len(seeds), "per_seed": {}}
        for seed in seeds:
            d = data[method][seed]
            r = {"clean": d.get("clean", {}), "mean_sev5": d.get("mean_sev5", {}),
                 "mean_all": d.get("mean_all", {})}
            rec["per_seed"][str(seed)] = r
        for block in ("clean", "mean_sev5", "mean_all"):
            for key in METRICS + ["acc_all"]:
                vals = [seed_metric(data, method, s, block, key) for s in seeds]
                m, sd = mean_std(vals)
                rec[f"{block}/{key}"] = {"mean": m, "std": sd}
        out[method] = rec
    return out


def per_corruption(data, corruption, severity, key):
    out = {}
    for method in sorted(data):
        vals = []
        for seed in data[method]:
            try:
                vals.append(data[method][seed]["corruptions"][corruption][str(severity)][key])
            except KeyError:
                pass
        out[method] = mean_std(vals)
    return out


def severity_curve(data, severity, key):
    out = {}
    for method in sorted(data):
        per_seed = []
        for seed in data[method]:
            vals = []
            for name in data[method][seed].get("corruptions", {}):
                try:
                    vals.append(data[method][seed]["corruptions"][name][str(severity)][key])
                except KeyError:
                    pass
            if vals:
                per_seed.append(float(np.mean(vals)))
        out[method] = mean_std(per_seed)
    return out


def rank_corr(data, key, shift_block="mean_sev5", method_list=None):
    methods = [m for m in (method_list or UNLEARN) if m in data]
    rows = []
    for seed in sorted({s for m in methods for s in data[m]}):
        clean_vals, shift_vals = [], []
        for m in methods:
            c = seed_metric(data, m, seed, "clean", key)
            s = seed_metric(data, m, seed, shift_block, key)
            if c is not None and s is not None:
                clean_vals.append(c)
                shift_vals.append(s)
        if len(clean_vals) >= 3:
            sp = spearmanr(clean_vals, shift_vals).correlation
            kt = kendalltau(clean_vals, shift_vals).correlation
            rows.append({"seed": seed, "n": len(clean_vals), "spearman": float(sp), "kendall": float(kt),
                         "clean_values": clean_vals, "shift_values": shift_vals, "methods": methods[:len(clean_vals)]})
    pooled_x, pooled_y, pooled_methods = [], [], []
    for m in methods:
        for seed in data[m]:
            c = seed_metric(data, m, seed, "clean", key)
            s = seed_metric(data, m, seed, shift_block, key)
            if c is not None and s is not None:
                pooled_x.append(c); pooled_y.append(s); pooled_methods.append((m, seed))
    pooled = None
    if len(pooled_x) >= 3:
        pooled = {"spearman": float(spearmanr(pooled_x, pooled_y).correlation),
                  "kendall": float(kendalltau(pooled_x, pooled_y).correlation),
                  "n": len(pooled_x)}
    return {"per_seed": rows, "pooled": pooled}


def fmt(v, digits=2):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return "--"
    return f"{v:.{digits}f}"


def main():
    data = load_all()
    if not data:
        print("no eval files in", RES)
        return
    agg = aggregate(data)
    summary = {"methods": agg, "rank_corr": {}, "per_corruption_sev5": {}, "severity_curves": {}}
    for key in ["retain_acc", "forget_acc", "mia_loss"]:
        summary["rank_corr"][key] = {
            "clean_vs_sev5": rank_corr(data, key, "mean_sev5"),
            "clean_vs_all": rank_corr(data, key, "mean_all"),
            "clean_vs_all_without_sau": rank_corr(
                data, key, "mean_all", ["ft", "ga", "rl", "ssd", "salun"]),
        }
    # per-corruption sev5 and severity curves for known corruptions/severities
    names = sorted({n for m in data for s in data[m] for n in data[m][s].get("corruptions", {})})
    sevs = sorted({int(v) for m in data for s in data[m]
                   for n in data[m][s].get("corruptions", {}) for v in data[m][s]["corruptions"][n]})
    for key in ["retain_acc", "forget_acc", "mia_loss", "mia_entropy"]:
        summary["per_corruption_sev5"][key] = {
            name: per_corruption(data, name, 5, key) for name in names
        } if 5 in sevs else {}
        summary["severity_curves"][key] = {str(sev): severity_curve(data, sev, key) for sev in sevs}

    out = RES / "aggregate.json"
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # markdown main tables
    lines = ["| Method | Seeds | RA clean | FA clean | MIA clean | RA sev5 | FA sev5 | MIA sev5 | RA all | FA all | MIA all |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for method in METHOD_ORDER + [m for m in sorted(data) if m not in METHOD_ORDER]:
        if method not in agg:
            continue
        rec = agg[method]
        row = [LABEL.get(method, method), str(rec["n"])]
        for block in ("clean", "mean_sev5", "mean_all"):
            for key in ("retain_acc", "forget_acc", "mia_loss"):
                d = rec[f"{block}/{key}"]
                row.append(f"{d['mean']*100:.2f}±{d['std']*100:.2f}" if d["mean"] == d["mean"] else "--")
        lines.append("| " + " | ".join(row) + " |")
    (RES / "main_table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # deltas clean -> sev5
    lines = ["| Method | ΔRA (clean-sev5) | ΔFA (sev5-clean) | ΔMIA (sev5-clean) | RA gap to retrain clean | RA gap to retrain sev5 |",
             "|---|---|---|---|---|---|"]
    ret = agg.get("retrain", {})
    for method in METHOD_ORDER:
        if method not in agg:
            continue
        r = agg[method]
        dra = r["clean/retain_acc"]["mean"] - r["mean_sev5/retain_acc"]["mean"]
        dfa = r["mean_sev5/forget_acc"]["mean"] - r["clean/forget_acc"]["mean"]
        dmia = r["mean_sev5/mia_loss"]["mean"] - r["clean/mia_loss"]["mean"]
        gapc = (r["clean/retain_acc"]["mean"] - ret.get("clean/retain_acc", {}).get("mean", float("nan")))*100
        gaps = (r["mean_sev5/retain_acc"]["mean"] - ret.get("mean_sev5/retain_acc", {}).get("mean", float("nan")))*100
        lines.append(f"| {LABEL.get(method, method)} | {dra*100:.2f} | {dfa*100:.2f} | {dmia*100:.2f} | {gapc:.2f} | {gaps:.2f} |")
    (RES / "delta_table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # per-corruption severity 5 retain accuracy table
    if summary["per_corruption_sev5"].get("retain_acc"):
        methods = [m for m in METHOD_ORDER if m in data]
        lines = ["| Corruption | " + " | ".join(LABEL.get(m, m) for m in methods) + " |",
                 "|---|" + "---|" * len(methods)]
        for name in names:
            row = [name]
            for m in methods:
                d = summary["per_corruption_sev5"]["retain_acc"][name].get(m, (float("nan"), float("nan")))
                row.append(f"{d[0]*100:.2f}±{d[1]*100:.2f}")
            lines.append("| " + " | ".join(row) + " |")
        (RES / "per_corruption_sev5_ra.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("wrote", out, "methods:", sorted(data))
    print((RES / "main_table.md").read_text())


if __name__ == "__main__":
    main()
