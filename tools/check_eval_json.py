"""Sanity-check every final evaluation JSON for completeness and finite metrics."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
CORRUPTIONS = [
    "gaussian_noise", "shot_noise", "impulse_noise", "defocus_blur", "glass_blur",
    "motion_blur", "zoom_blur", "snow", "frost", "fog", "brightness", "contrast",
    "elastic_transform", "pixelate", "jpeg_compression",
]
METRICS = ["retain_acc", "forget_acc", "mia_loss", "mia_entropy"]
files = sorted(RES.glob("eval_*.json"))
problems = []
for p in files:
    d = json.load(open(p, encoding="utf-8"))
    for key in METRICS + ["acc_all"]:
        v = d.get("clean", {}).get(key)
        if v is None or not math.isfinite(float(v)):
            problems.append(f"{p.name}: bad clean {key}={v}")
    for c in CORRUPTIONS:
        for sev in range(1, 6):
            block = d.get("corruptions", {}).get(c, {}).get(str(sev))
            if block is None:
                problems.append(f"{p.name}: missing {c}/{sev}")
                continue
            for key in METRICS:
                v = block.get(key)
                if v is None or not math.isfinite(float(v)):
                    problems.append(f"{p.name}: bad {c}/{sev}/{key}={v}")
print(f"checked {len(files)} eval files")
if problems:
    print("PROBLEMS:")
    for x in problems:
        print(" -", x)
    raise SystemExit(1)
print("ALL EVAL JSONS COMPLETE")
