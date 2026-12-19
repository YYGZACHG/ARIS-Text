"""Print a compact pilot summary table for the research review."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
METHODS = ["base", "retrain", "ft", "ga", "rl", "salun", "ssd", "sau"]


def main():
    print("| Method | clean RA | clean FA | clean MIA | shift5 RA | shift5 FA | shift5 MIA | n_corr |")
    print("|---|---|---|---|---|---|---|---|")
    for m in METHODS:
        p = RES / f"pilot_eval_{m}_seed0.json"
        if not p.exists():
            print(f"| {m} | -- | -- | -- | -- | -- | -- | -- |")
            continue
        d = json.load(open(p, encoding="utf-8"))
        c = d["clean"]; s = d.get("mean_sev5", {})
        n = len(d.get("corruptions", {}))
        print(f"| {m} | {c['retain_acc']*100:.2f} | {c['forget_acc']*100:.2f} | {c['mia_loss']:.3f} | "
              f"{s.get('retain_acc', float('nan'))*100:.2f} | {s.get('forget_acc', float('nan'))*100:.2f} | "
              f"{s.get('mia_loss', float('nan')):.3f} | {n} |")
    # show which corruptions were used
    p = RES / "pilot_eval_base_seed0.json"
    if p.exists():
        d = json.load(open(p, encoding="utf-8"))
        print("\nCorruptions used:", sorted(d.get("corruptions", {})))


if __name__ == "__main__":
    main()
