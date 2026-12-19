"""Generate LaTeX result tables from results/aggregate.json."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
TAB = ROOT / "paper"
LABEL = {
    "base": "Base", "retrain": "Retrain", "ft": "FT", "ga": "GA", "rl": "RL",
    "ssd": "SSD", "salun": "SalUn", "sau": "SAU (ours)",
    "sau_nocons": "SAU w/o consistency", "sau_nocorrupt": "SAU w/o corruption branch",
    "sau_ft": "SAU w/o forget",
}
ORDER = ["base", "retrain", "ft", "ga", "rl", "ssd", "salun", "sau"]
KEY_NAME = {
    "retain_acc": "retained accuracy (RA)",
    "forget_acc": "forgotten-class accuracy (FA)",
    "mia_loss": "loss-based MIA AUROC",
    "mia_entropy": "entropy-based MIA AUROC",
}
UNLEARN = ["ft", "ga", "rl", "ssd", "salun", "sau"]


def pct(v, digits=1):
    mean, std = v
    return f"{mean*100:.{digits}f}$\\pm${std*100:.{digits}f}"


def auroc(v, digits=3):
    mean, std = v
    return f"{mean:.{digits}f}$\\pm${std:.{digits}f}"


def get(s, m, block, key):
    try:
        return s["methods"][m][f"{block}/{key}"]["mean"], s["methods"][m][f"{block}/{key}"]["std"]
    except KeyError:
        return None


def main_table(s, shift_block, fname, title, label):
    lines = [
        r"\begin{table*}[t]",
        r"\centering",
        rf"\caption{{{title}}}",
        rf"\label{{{label}}}",
        r"\small",
        r"\setlength{\tabcolsep}{3.5pt}",
        r"\begin{tabular}{lcccccc}",
        r"\toprule",
        rf" & \multicolumn{{3}}{{c}}{{Clean}} & \multicolumn{{3}}{{c}}{{{'Shift (all 75 conditions)' if shift_block == 'mean_all' else 'Shift (severity 5)'}}} \\",
        r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
        r"Method & RA$\uparrow$ & FA$\downarrow$ & MIA$\downarrow$ & RA$\uparrow$ & FA$\downarrow$ & MIA$\downarrow$ \\",
        r"\midrule",
    ]
    for m in ORDER:
        if m not in s["methods"]:
            continue
        cells = []
        for block in ("clean", shift_block):
            cells.append(pct(get(s, m, block, "retain_acc")))
            cells.append(pct(get(s, m, block, "forget_acc")))
            cells.append(auroc(get(s, m, block, "mia_loss")))
        lines.append(f"{LABEL[m]} & " + " & ".join(cells) + r" \\")
        if m == "retrain":
            lines.append(r"\midrule")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table*}", ""]
    (TAB / fname).write_text("\n".join(lines), encoding="utf-8")


def delta_table(s, shift_block, fname, label):
    lines = [
        r"\begin{table}[t]", r"\centering",
        r"\caption{Clean-to-shift changes and RA gaps to the retrained reference. RA/FA in percentage points; MIA in AUROC. Negative $\Delta$RA means a loss under shift; positive $\Delta$FA/$\Delta$MIA means more residual leakage. The last two columns are RA gaps (method minus Retrain); a positive RA gap means higher retained accuracy than Retrain.}",
        rf"\label{{{label}}}", r"\small", r"\setlength{\tabcolsep}{2.2pt}",
        r"\begin{tabular}{lccccc}", r"\toprule",
        r"Method & $\Delta$RA & $\Delta$FA & $\Delta$MIA & Clean RA gap & Shift RA gap \\",
        r"\midrule",
    ]
    ret = s["methods"].get("retrain", None)
    for m in UNLEARN:
        if m not in s["methods"]:
            continue
        r = s["methods"][m]
        dra = (get(s, m, "clean", "retain_acc")[0] - get(s, m, shift_block, "retain_acc")[0]) * 100
        dfa = (get(s, m, shift_block, "forget_acc")[0] - get(s, m, "clean", "forget_acc")[0]) * 100
        dmia = (get(s, m, shift_block, "mia_loss")[0] - get(s, m, "clean", "mia_loss")[0])
        if ret is not None:
            gap = (get(s, m, "clean", "retain_acc")[0] - get(s, "retrain", "clean", "retain_acc")[0]) * 100
            sgap = (get(s, m, shift_block, "retain_acc")[0] - get(s, "retrain", shift_block, "retain_acc")[0]) * 100
            gap_txt, sgap_txt = f"{gap:.1f}", f"{sgap:.1f}"
        else:
            gap_txt = sgap_txt = "--"
        lines.append(f"{LABEL[m]} & {dra:.1f} & {dfa:.1f} & {dmia:.1f} & {gap_txt} & {sgap_txt} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    (TAB / fname).write_text("\n".join(lines), encoding="utf-8")


def rank_table(s, shift_key, fname, label):
    lines = [
        r"\begin{table}[t]", r"\centering",
        r"\caption{Spearman and Kendall rank correlations between clean and shifted method orderings (six unlearning methods; per-seed and pooled over method--seed pairs). MIA is loss-based membership-inference AUROC.}",
        rf"\label{{{label}}}", r"\small",
        r"\begin{tabular}{lcccc}", r"\toprule",
        r"Metric & Seed 0 & Seed 1 & Seed 2 & Pooled \\", r"\midrule",
    ]
    for key, name in [("retain_acc", "RA"), ("forget_acc", "FA"), ("mia_loss", "MIA")]:
        rc = s["rank_corr"][key][shift_key]
        for stat in ("spearman", "kendall"):
            per = {r["seed"]: r[stat] for r in rc["per_seed"]}
            vals = " & ".join(f"{per.get(i, float('nan')):.2f}" for i in range(3))
            pooled = rc.get("pooled") or {}
            label_stat = "Spearman" if stat == "spearman" else "Kendall"
            lines.append(f"{name} {label_stat} & {vals} & {pooled.get(stat, float('nan')):.2f} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    (TAB / fname).write_text("\n".join(lines), encoding="utf-8")


def sau_table(s, fname):
    candidates = [m for m in ["sau", "sau_nocons", "sau_nocorrupt", "sau_ft"] if m in s["methods"]]
    if len(candidates) < 2:
        return
    lines = [
        r"\begin{table*}[t]", r"\centering",
        r"\caption{SAU component ablations (seed 0; single-seed values). Shift averages all 75 corruption/severity conditions. MIA is loss-based membership-inference AUROC.}",
        r"\label{tab:sau_ablation}", r"\small", r"\setlength{\tabcolsep}{2.5pt}",
        r"\begin{tabular}{lcccccc}", r"\toprule",
        r"Variant & \multicolumn{3}{c}{Clean} & \multicolumn{3}{c}{Shift (all 75 conditions)} \\",
        r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
        r" & RA & FA & MIA & RA & FA & MIA \\", r"\midrule",
    ]
    for m in candidates:
        cells = []
        per_seed = s["methods"][m]["per_seed"]["0"]
        for block in ("clean", "mean_all"):
            for key in ("retain_acc", "forget_acc", "mia_loss"):
                v = per_seed[block][key]
                cells.append(f"{v:.3f}" if key == "mia_loss" else f"{v * 100:.1f}")
        lines.append(f"{LABEL[m]} & " + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table*}", ""]
    (TAB / fname).write_text("\n".join(lines), encoding="utf-8")


def per_corruption_table(s, key, fname):
    if not s["per_corruption_sev5"].get(key):
        return
    methods = [m for m in ORDER if m in s["methods"]]
    corruptions = sorted(s["per_corruption_sev5"][key])
    fmt = auroc if key.startswith("mia") else (lambda v: pct(v, 1))
    lines = [
        r"\begin{table*}[t]", r"\centering",
        rf"\caption{{Per-corruption {KEY_NAME.get(key, key)} at severity 5. Mean$\pm$std over three seeds.}}",
        r"\small", r"\setlength{\tabcolsep}{2pt}",
        r"\begin{tabular}{l" + "c" * len(methods) + "}", r"\toprule",
        "Corruption & " + " & ".join(LABEL[m] for m in methods) + r" \\", r"\midrule",
    ]
    for c in corruptions:
        cells = [fmt(s["per_corruption_sev5"][key][c][m]) if m in s["per_corruption_sev5"][key][c] else "--" for m in methods]
        lines.append(c.replace("_", r"\_") + " & " + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table*}", ""]
    (TAB / fname).write_text("\n".join(lines), encoding="utf-8")


def severity_table(s, key, fname):
    curves = s["severity_curves"].get(key)
    if not curves:
        return
    methods = [m for m in ORDER if m in s["methods"]]
    fmt = auroc if key.startswith("mia") else (lambda v: pct(v, 1))
    lines = [
        r"\begin{table}[t]", r"\centering",
        rf"\caption{{Mean {KEY_NAME.get(key, key)} over 15 corruptions at each severity.}}",
        r"\small", r"\setlength{\tabcolsep}{1.5pt}",
        r"\begin{tabular}{l" + "c" * len(methods) + "}", r"\toprule",
        "Severity & " + " & ".join(LABEL[m] for m in methods) + r" \\", r"\midrule",
    ]
    for sev in sorted(curves, key=int):
        cells = [fmt(curves[sev][m]) if m in curves[sev] else "--" for m in methods]
        lines.append(str(sev) + " & " + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    (TAB / fname).write_text("\n".join(lines), encoding="utf-8")


def main():
    s = json.load(open(RES / "aggregate.json", encoding="utf-8"))
    main_table(s, "mean_all", "tab_main_all.tex",
               r"Main clean and shifted results. RA: retained accuracy; FA: forgotten-class accuracy; MIA: membership-inference AUROC (loss). Shift averages all 75 corruption/severity conditions. Mean$\pm$std over three seeds.", "tab:main_all")
    main_table(s, "mean_sev5", "tab_main_sev5.tex",
               r"Clean and severity-5 shifted results. RA: retained accuracy; FA: forgotten-class accuracy; MIA: membership-inference AUROC (loss). Shift averages the 15 corruptions at severity 5. Mean$\pm$std over three seeds.", "tab:main_sev5")
    delta_table(s, "mean_all", "tab_delta_all.tex", "tab:delta_all")
    delta_table(s, "mean_sev5", "tab_delta_sev5.tex", "tab:delta_sev5")
    rank_table(s, "clean_vs_all", "tab_rank_all.tex", "tab:rank_all")
    rank_table(s, "clean_vs_sev5", "tab_rank_sev5.tex", "tab:rank_sev5")
    sau_table(s, "tab_sau_ablation.tex")
    for key, name in [("retain_acc", "ra"), ("forget_acc", "fa"), ("mia_loss", "mia"),
                      ("mia_entropy", "mia_entropy")]:
        per_corruption_table(s, key, f"tab_per_corruption_{name}.tex")
        severity_table(s, key, f"tab_severity_{name}.tex")
    print("wrote tables")


if __name__ == "__main__":
    main()
