"""Result figures from results/aggregate.json."""
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
FIG = ROOT / "paper" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 8, "axes.titlesize": 9, "axes.labelsize": 8,
    "legend.fontsize": 7, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "pdf.fonttype": 42, "ps.fonttype": 42, "axes.spines.top": False,
    "axes.spines.right": False,
})

COLORS = {
    "base": "#7f7f7f", "retrain": "#000000", "ft": "#1f77b4", "ga": "#d62728",
    "rl": "#2ca02c", "ssd": "#ff7f0e", "salun": "#9467bd", "sau": "#8c564b",
    "sau_nocons": "#bcbd22", "sau_nocorrupt": "#17becf", "sau_ft": "#e377c2",
}
LABEL = {
    "base": "Base", "retrain": "Retrain", "ft": "FT", "ga": "GA", "rl": "RL",
    "ssd": "SSD", "salun": "SalUn", "sau": "SAU",
    "sau_nocons": "SAU w/o consistency", "sau_nocorrupt": "SAU w/o corruption branch",
    "sau_ft": "SAU w/o forget",
}
METHODS = ["base", "retrain", "ft", "ga", "rl", "ssd", "salun", "sau"]


def load():
    p = RES / "aggregate.json"
    if not p.exists():
        raise SystemExit("run analyze.py first")
    return json.load(open(p, encoding="utf-8"))


def severity_curves(summary):
    metrics = [("retain_acc", "Retain accuracy"), ("forget_acc", "Forget accuracy"), ("mia_loss", "MIA AUROC (loss)")]
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.1))
    for ax, (key, ylabel) in zip(axes, metrics):
        curves = summary["severity_curves"][key]
        for m in METHODS:
            if m not in summary["methods"]:
                continue
            xs, ys, es = [], [], []
            for sev in sorted(curves, key=int):
                if m in curves[sev]:
                    xs.append(int(sev)); ys.append(curves[sev][m][0]); es.append(curves[sev][m][1])
            if not xs:
                continue
            scale = 100.0 if key != "mia_loss" else 1.0
            ax.errorbar(xs, np.array(ys) * scale, yerr=np.array(es) * scale, marker="o",
                        markersize=2.5, linewidth=0.9, capsize=1.5,
                        color=COLORS.get(m, None), label=LABEL.get(m, m),
                        linestyle="--" if m in ("base", "retrain") else "-")
        ax.set_xlabel("Corruption severity")
        ax.set_ylabel(ylabel + (" (%)" if key != "mia_loss" else ""))
        ax.set_xticks([1, 2, 3, 4, 5])
        if key == "mia_loss":
            ax.axhline(0.5, color="#888888", linewidth=0.5, linestyle=":")
            ax.set_ylim(0.45, 1.0)
        else:
            ax.set_ylim(0, 100)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=8, frameon=False, bbox_to_anchor=(0.5, -0.08))
    fig.tight_layout()
    fig.savefig(FIG / "severity_curves.pdf", bbox_inches="tight")
    fig.savefig(FIG / "severity_curves.png", dpi=200, bbox_inches="tight")
    print("wrote severity_curves")


def dumbbell(summary, shift_block="mean_all"):
    methods = [m for m in ["retrain", "ft", "ga", "rl", "ssd", "salun", "sau"] if m in summary["methods"]]
    fig, axes = plt.subplots(1, 2, figsize=(6.8, 2.4))
    for ax, (key, title) in zip(axes, [("retain_acc", "Retained accuracy"), ("mia_loss", "MIA AUROC (loss)")]):
        y = np.arange(len(methods))
        scale = 100.0 if key != "mia_loss" else 1.0
        clean = [summary["methods"][m][f"clean/{key}"]["mean"] * scale for m in methods]
        shift = [summary["methods"][m][f"{shift_block}/{key}"]["mean"] * scale for m in methods]
        ax.scatter(clean, y, color="#1f77b4", s=18, zorder=3, label="Clean")
        ax.scatter(shift, y, color="#d62728", s=18, marker="s", zorder=3, label="Shift")
        for yi, c, s in zip(y, clean, shift):
            ax.plot([c, s], [yi, yi], color="#999999", linewidth=0.8, zorder=1)
        ax.set_yticks(y); ax.set_yticklabels([LABEL.get(m, m) for m in methods])
        ax.invert_yaxis(); ax.set_xlabel(title + (" (%)" if key != "mia_loss" else ""))
        if key == "mia_loss":
            ax.axvline(0.5, color="#888888", linewidth=0.5, linestyle=":")
            ax.set_xlim(0.45, 1.0)
        else:
            ax.set_xlim(35, 100)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False,
               bbox_to_anchor=(0.5, -0.06))
    fig.tight_layout()
    fig.savefig(FIG / "clean_vs_shift.pdf", bbox_inches="tight")
    fig.savefig(FIG / "clean_vs_shift.png", dpi=200, bbox_inches="tight")
    print("wrote clean_vs_shift")


def heatmaps(summary):
    methods = [m for m in ["base", "retrain", "ft", "ga", "rl", "ssd", "salun", "sau"] if m in summary["methods"]]
    corruptions = sorted(summary["per_corruption_sev5"]["retain_acc"].keys())
    for key, title, fname in [("retain_acc", "Retained accuracy (%)", "heatmap_ra"),
                              ("mia_loss", "MIA AUROC (loss)", "heatmap_mia")]:
        mat = np.array([[summary["per_corruption_sev5"][key][c][m][0] * (100.0 if key != "mia_loss" else 1.0)
                         for c in corruptions] for m in methods])
        fig, ax = plt.subplots(figsize=(7.0, max(1.7, 0.28 * len(methods) + 0.9)))
        im = ax.imshow(mat, aspect="auto", cmap="viridis", vmin=mat.min(), vmax=mat.max())
        ax.set_xticks(range(len(corruptions))); ax.set_xticklabels(corruptions, rotation=45, ha="right", fontsize=6)
        ax.set_yticks(range(len(methods))); ax.set_yticklabels([LABEL.get(m, m) for m in methods])
        ax.set_title(title, pad=4)
        for i in range(mat.shape[0]):
            for j in range(mat.shape[1]):
                ax.text(j, i, f"{mat[i,j]:.1f}" if key != "mia_loss" else f"{mat[i,j]:.2f}",
                        ha="center", va="center", fontsize=5.2,
                        color="white" if mat[i, j] < (mat.min() + mat.max()) / 2 else "black")
        fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
        fig.tight_layout()
        fig.savefig(FIG / f"{fname}.pdf", bbox_inches="tight")
        fig.savefig(FIG / f"{fname}.png", dpi=200, bbox_inches="tight")
        print("wrote", fname)


def sau_ablation(summary):
    candidates = [m for m in ["sau", "sau_nocons", "sau_nocorrupt", "sau_ft"] if m in summary["methods"]]
    if len(candidates) < 2:
        return
    fig, axes = plt.subplots(1, 2, figsize=(5.6, 2.1))
    for ax, (key, title) in zip(axes, [("retain_acc", "Retain accuracy"), ("forget_acc", "Forget accuracy")]):
        vals = [summary["methods"][m]["mean_all/" + key]["mean"] * 100 for m in candidates]
        errs = [summary["methods"][m]["mean_all/" + key]["std"] * 100 for m in candidates]
        ax.bar(range(len(candidates)), vals, yerr=errs, capsize=2, color=[COLORS.get(m, "#888888") for m in candidates])
        ax.set_xticks(range(len(candidates))); ax.set_xticklabels([LABEL.get(m, m) for m in candidates], rotation=20, ha="right", fontsize=6.5)
        ax.set_ylabel(title + " (%)"); ax.set_ylim(0, 100)
    fig.tight_layout()
    fig.savefig(FIG / "sau_ablation.pdf", bbox_inches="tight")
    fig.savefig(FIG / "sau_ablation.png", dpi=200, bbox_inches="tight")
    print("wrote sau_ablation")


if __name__ == "__main__":
    s = load()
    severity_curves(s)
    dumbbell(s)
    heatmaps(s)
    sau_ablation(s)
