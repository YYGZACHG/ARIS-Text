"""Static paper figures: framework schematic and corruption example grid."""
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "paper" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 8, "pdf.fonttype": 42, "ps.fonttype": 42,
})


def framework():
    fig, ax = plt.subplots(figsize=(7.0, 2.3))
    ax.set_xlim(0, 10); ax.set_ylim(0, 3.3); ax.axis("off")

    def box(x, y, w, h, text, fc, ec="#333333", ls="-"):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03,rounding_size=0.08",
                           linewidth=0.8, edgecolor=ec, facecolor=fc, linestyle=ls)
        ax.add_patch(p)
        ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=7.6)

    box(0.1, 1.75, 2.1, 0.85, "Base model $\\theta^*$\n(CIFAR-10 ResNet-18)", "#EAF1FB")
    box(2.9, 1.75, 2.5, 0.85, "Unlearning\nFT, GA, RL, SalUn, SSD, SAU", "#E8F3E8")
    box(6.1, 2.35, 3.6, 0.75, "Clean audit: RA, FA, MIA", "#FDF1E3")
    box(6.1, 1.15, 3.6, 0.95, "Shift audit: 15 corruptions $\\times$ 5 severities\nRA, FA, MIA", "#FDF1E3")
    box(2.9, 0.15, 2.5, 0.75, "Retrain $\\theta_R$ (reference)\nretain classes only; same audits", "#F2F2F2", ls="--")

    def arrow(x1, y1, x2, y2, ls="-"):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=8,
                                     linewidth=0.8, color="#555555", linestyle=ls,
                                     connectionstyle="arc3,rad=0.0"))
    arrow(2.2, 2.17, 2.9, 2.17)
    arrow(5.4, 2.3, 6.1, 2.7)
    arrow(5.4, 2.05, 6.1, 1.62)
    ax.text(7.9, 0.68, "3 seeds; shared base checkpoint; identical corruption arrays",
            fontsize=6.3, ha="center", color="#444444")
    fig.tight_layout(pad=0.1)
    fig.savefig(FIG / "framework.pdf", bbox_inches="tight")
    fig.savefig(FIG / "framework.png", dpi=200, bbox_inches="tight")
    print("wrote framework")


def corruption_grid():
    from torchvision import datasets
    from imagecorruptions import corrupt, get_corruption_names
    import ssl  # unchanged arrays are read from disk
    test_dir = ROOT / "data" / "cifar10c"
    data = np.load(test_dir / "clean.npy")
    labels = np.load(test_dir / "targets.npy")
    idx = int(np.where(labels == 0)[0][0])
    img = data[idx]
    names = get_corruption_names()
    fig, axes = plt.subplots(3, 5, figsize=(7.0, 4.5))
    for k, name in enumerate(names):
        ax = axes[k // 5, k % 5]
        arr = np.load(test_dir / f"{name}_5.npy")[idx]
        ax.imshow(arr); ax.axis("off")
        ax.set_title(name.replace("_", " "), fontsize=6.5, pad=1.5)
    fig.tight_layout(pad=0.2)
    fig.savefig(FIG / "corruption_grid.pdf", bbox_inches="tight")
    fig.savefig(FIG / "corruption_grid.png", dpi=200, bbox_inches="tight")
    print("wrote corruption grid")


if __name__ == "__main__":
    framework()
    if "--grid" in sys.argv:
        corruption_grid()
