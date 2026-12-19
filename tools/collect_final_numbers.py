"""Print the final three-seed numbers used in the paper to a Markdown report."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"


def load(name):
    p = RES / name
    if not p.exists():
        return None
    return json.load(open(p, encoding="utf-8"))


def val(s, method, block, key):
    try:
        return s["methods"][method][f"{block}/{key}"]
    except KeyError:
        return None


def main():
    s = load("aggregate.json")
    if not s:
        raise SystemExit("aggregate.json missing")
    lines = ["# Final numbers (three seeds)", ""]
    lines.append("## Main table (mean +/- std over seeds)")
    lines.append("")
    lines.append("| Method | Clean RA | Clean FA | Clean MIA | All-shift RA | All-shift FA | All-shift MIA | Sev5 RA | Sev5 FA | Sev5 MIA |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|")
    for m in ["base", "retrain", "ft", "ga", "rl", "ssd", "salun", "sau"]:
        if m not in s["methods"]:
            continue
        cells = []
        for block in ["clean", "mean_all", "mean_sev5"]:
            for key in ["retain_acc", "forget_acc", "mia_loss"]:
                v = val(s, m, block, key)
                if v is None:
                    cells.append("--")
                elif key == "mia_loss":
                    cells.append(f"{v['mean']:.3f} +/- {v['std']:.3f}")
                else:
                    cells.append(f"{v['mean'] * 100:.2f} +/- {v['std'] * 100:.2f}")
        lines.append(f"| {m} | " + " | ".join(cells) + " |")
    lines.append("")
    lines.append("## MIA ranges, clean-FA ties, and RA drops")
    lines.append("")
    unlearn = ["ft", "ga", "rl", "ssd", "salun", "sau"]
    for block in ["clean", "mean_all"]:
        for key in ["mia_loss", "mia_entropy"]:
            v7 = {m: val(s, m, block, key)["mean"] for m in ["base"] + unlearn if val(s, m, block, key)}
            v8 = {m: val(s, m, block, key)["mean"] for m in ["base", "retrain"] + unlearn if val(s, m, block, key)}
            lines.append(f"- {block}/{key}: base+six-unlearning range {min(v7.values()):.3f}--{max(v7.values()):.3f}; including Retrain {min(v8.values()):.3f}--{max(v8.values()):.3f}")
    clean_fa = {m: val(s, m, "clean", "forget_acc")["mean"] for m in unlearn if val(s, m, "clean", "forget_acc")}
    shift_fa = {m: val(s, m, "mean_all", "forget_acc")["mean"] for m in unlearn if val(s, m, "mean_all", "forget_acc")}
    zero_clean = [m for m, v in clean_fa.items() if abs(v) < 1e-12]
    zero_shift = [m for m, v in shift_fa.items() if abs(v) < 1e-12]
    lines.append(f"- Clean FA exactly zero among six unlearning methods: {zero_clean}; all-shift FA exactly zero: {zero_shift}")
    lines.append("- Clean FA: " + ", ".join(f"{m}={clean_fa[m] * 100:.2f}" for m in unlearn))
    lines.append("- All-shift FA: " + ", ".join(f"{m}={shift_fa[m] * 100:.2f}" for m in unlearn))
    for m in ["base", "retrain"] + unlearn:
        if m not in s["methods"]:
            continue
        dra = (val(s, m, "clean", "retain_acc")["mean"] - val(s, m, "mean_all", "retain_acc")["mean"]) * 100
        lines.append(f"- {m} clean-to-all-shift RA drop: {dra:.2f} points")
    lines.append("")
    lines.append("## Clean-to-all-shift changes (percentage points / AUROC)")
    lines.append("")
    lines.append("| Method | dRA | dFA | dMIA | Clean RA gap to Retrain | Shift RA gap to Retrain |")
    lines.append("|---|---|---|---|---|---|")
    ret = s["methods"].get("retrain")
    for m in ["ft", "ga", "rl", "ssd", "salun", "sau"]:
        if m not in s["methods"]:
            continue
        dra = (val(s, m, "clean", "retain_acc")["mean"] - val(s, m, "mean_all", "retain_acc")["mean"]) * 100
        dfa = (val(s, m, "mean_all", "forget_acc")["mean"] - val(s, m, "clean", "forget_acc")["mean"]) * 100
        dmia = val(s, m, "mean_all", "mia_loss")["mean"] - val(s, m, "clean", "mia_loss")["mean"]
        gap = "--"
        sgap = "--"
        if ret:
            gap = (val(s, m, "clean", "retain_acc")["mean"] - val(s, "retrain", "clean", "retain_acc")["mean"]) * 100
            sgap = (val(s, m, "mean_all", "retain_acc")["mean"] - val(s, "retrain", "mean_all", "retain_acc")["mean"]) * 100
        lines.append(f"| {m} | {dra:.2f} | {dfa:.2f} | {dmia:.3f} | {gap if gap == '--' else f'{gap:.2f}'} | {sgap if sgap == '--' else f'{sgap:.2f}'} |")
    lines.append("")
    lines.append("## Severity curve (all-shift and per severity)")
    for key in ["retain_acc", "forget_acc", "mia_loss"]:
        lines.append("")
        lines.append(f"### {key}")
        lines.append("")
        lines.append("| Method | 1 | 2 | 3 | 4 | 5 |")
        lines.append("|---|---|---|---|---|---|")
        for m in ["base", "retrain", "ft", "ga", "rl", "ssd", "salun", "sau"]:
            if m not in s["methods"]:
                continue
            cells = []
            for sev in ["1", "2", "3", "4", "5"]:
                v = s["severity_curves"][key][sev].get(m)
                if v is None:
                    cells.append("--")
                elif key == "mia_loss":
                    cells.append(f"{v[0]:.3f}")
                else:
                    cells.append(f"{v[0] * 100:.1f}")
            lines.append(f"| {m} | " + " | ".join(cells) + " |")
    lines.append("")
    lines.append("## Rank correlations (clean vs all-shift)")
    lines.append("")
    rc = s["rank_corr"]
    for key in ["retain_acc", "forget_acc", "mia_loss"]:
        r = rc[key]["clean_vs_all"]
        per = {x["seed"]: x for x in r["per_seed"]}
        lines.append(f"- {key}: " + "; ".join(
            f"seed {seed}: Spearman {v['spearman']:.2f}, Kendall {v['kendall']:.2f}" for seed, v in sorted(per.items()))
            + f"; pooled Spearman {r['pooled']['spearman']:.2f} over n={r['pooled']['n']}")
        w = rc[key].get("clean_vs_all_without_sau")
        if w:
            wp = {x["seed"]: x for x in w["per_seed"]}
            lines.append(f"  - without SAU: " + "; ".join(
                f"seed {seed}: Spearman {v['spearman']:.2f}" for seed, v in sorted(wp.items()))
                + f"; pooled Spearman {w['pooled']['spearman']:.2f} over n={w['pooled']['n']}")
    lines.append("")
    lines.append("## SAU margins and reference comparisons")
    lines.append("")
    baselines = ["ft", "ga", "rl", "ssd", "salun"]
    print_methods = ["base", "retrain", "ft", "ga", "rl", "ssd", "salun", "sau"]
    if all(m in s["methods"] for m in print_methods):
        sau_ra = val(s, "sau", "mean_all", "retain_acc")["mean"]
        best_base = max(baselines, key=lambda m: val(s, m, "mean_all", "retain_acc")["mean"])
        best_ra = val(s, best_base, "mean_all", "retain_acc")["mean"]
        lines.append(f"- All-shift RA: SAU {sau_ra * 100:.2f}; best standard baseline {best_base} {best_ra * 100:.2f}; margin {(sau_ra - best_ra) * 100:.2f} points.")
        for sev in ["1", "2", "3", "4", "5"]:
            sa = s["severity_curves"]["retain_acc"][sev]["sau"][0]
            b = max(s["severity_curves"]["retain_acc"][sev][m][0] for m in baselines)
            lines.append(f"  - severity {sev}: SAU {sa * 100:.2f}, best baseline {b * 100:.2f}, margin {(sa - b) * 100:.2f}")
        corr = s["per_corruption_sev5"]["retain_acc"]
        wins = []
        for c, vals in corr.items():
            if all(m in vals for m in baselines + ["sau"]):
                if vals["sau"][0] > max(vals[m][0] for m in baselines):
                    wins.append(c)
        lines.append(f"- Per-corruption severity-5 RA: SAU strictly above every standard baseline in {len(wins)}/{len(corr)} families: {', '.join(sorted(wins))}; not in: {', '.join(sorted(set(corr) - set(wins)))}.")
        for key in ["retain_acc", "forget_acc", "mia_loss"]:
            clean = {m: val(s, m, "clean", key)["mean"] for m in baselines + ["sau"]}
            shift = {m: val(s, m, "mean_all", key)["mean"] for m in baselines + ["sau"]}
            order = sorted(clean, key=lambda m: clean[m], reverse=True)
            sorder = sorted(shift, key=lambda m: shift[m], reverse=True)
            lines.append(f"- {key} clean order: " + " > ".join(f"{m}({clean[m] * (100 if key != 'mia_loss' else 1):.2f})" for m in order))
            lines.append(f"- {key} all-shift order: " + " > ".join(f"{m}({shift[m] * (100 if key != 'mia_loss' else 1):.2f})" for m in sorder))
    ret = s["methods"].get("retrain")
    if ret:
        for key in ["retain_acc", "forget_acc", "mia_loss"]:
            for block in ["clean", "mean_all"]:
                v = val(s, "retrain", block, key)
                lines.append(f"- Retrain {block} {key}: {v['mean']:.3f} +/- {v['std']:.3f}")
        if all(m in s["methods"] for m in ["sau", "retrain"]):
            ret_ra = val(s, "retrain", "mean_all", "retain_acc")["mean"]
            s_ra = val(s, "sau", "mean_all", "retain_acc")["mean"]
            lines.append(f"- SAU minus Retrain all-shift RA: {(s_ra - ret_ra) * 100:.2f} points")
    lines.append("")
    bs = load("rank_bootstrap.json")
    if bs:
        lines.append("## Condition bootstrap (clean vs all-shift, averaged over seeds)")
        lines.append("")
        for key in ["retain_acc", "forget_acc", "mia_loss"]:
            lines.append(f"- {key}: mean {bs[key]['mean']:.3f}, 95% CI [{bs[key]['ci95'][0]:.3f}, {bs[key]['ci95'][1]:.3f}]")
        lines.append("")
    if any(m.startswith("sau_") for m in s["methods"]):
        lines.append("## SAU ablations (seed 0)")
        lines.append("")
        lines.append("| Variant | Clean RA | Clean FA | Clean MIA | All-shift RA | All-shift FA | All-shift MIA |")
        lines.append("|---|---|---|---|---|---|---|")
        for m in ["sau", "sau_nocons", "sau_nocorrupt", "sau_ft"]:
            if m not in s["methods"]:
                continue
            cells = []
            for block in ["clean", "mean_all"]:
                for key in ["retain_acc", "forget_acc", "mia_loss"]:
                    v = val(s, m, block, key)
                    if v is None:
                        cells.append("--")
                    elif key == "mia_loss":
                        cells.append(f"{v['mean']:.3f}")
                    else:
                        cells.append(f"{v['mean'] * 100:.2f}")
            lines.append(f"| {m} | " + " | ".join(cells) + " |")
    (RES / "final_numbers.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
