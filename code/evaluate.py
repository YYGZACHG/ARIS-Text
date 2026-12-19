"""Evaluate a checkpoint on clean CIFAR-10 and CIFAR-10-C, including MIA."""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (DATA, auroc, classification_metrics, load_checkpoint, mia_scores,
                    predict_logits, save_json)
from imagecorruptions import get_corruption_names  # noqa: E402

TEST_DIR = DATA / "cifar10c"
FORGET_DIR = DATA / "cifar10c_forget_train"


def _mia(member_logits, nonmember_logits, forget_class):
    out = {}
    for st in ("loss", "entropy", "msp"):
        ms = mia_scores(member_logits, forget_class, st).numpy()
        ns = mia_scores(nonmember_logits, forget_class, st).numpy()
        out[f"mia_{st}"] = auroc(ms, ns)
    return out


def evaluate(model, forget_class, corruptions, severities, test_idx):
    targets = np.load(TEST_DIR / "targets.npy")
    clean_x = torch.from_numpy(np.load(TEST_DIR / "clean.npy"))
    clean_logits = predict_logits(model, clean_x)
    clean_m = classification_metrics(clean_logits, targets, forget_class)
    clean_m.pop("loss")
    clean_m.pop("entropy")

    forget_x = torch.from_numpy(np.load(FORGET_DIR / "clean.npy"))
    forget_logits = predict_logits(model, forget_x)
    test_c_mask = torch.as_tensor(targets == forget_class)
    clean_m.update(_mia(forget_logits, clean_logits[test_c_mask], forget_class))

    result = {"clean": clean_m, "corruptions": {}}
    t0 = time.time()
    for ci, name in enumerate(corruptions):
        result["corruptions"][name] = {}
        for sev in severities:
            x = torch.from_numpy(np.load(TEST_DIR / f"{name}_{sev}.npy"))
            logits = predict_logits(model, x)
            m = classification_metrics(logits, targets, forget_class)
            m.pop("loss")
            m.pop("entropy")
            fx = torch.from_numpy(np.load(FORGET_DIR / f"{name}_{sev}.npy"))
            flogits = predict_logits(model, fx)
            m.update(_mia(flogits, logits[test_c_mask], forget_class))
            result["corruptions"][name][str(sev)] = m
        print(f"  [{ci+1}/{len(corruptions)}] {name} done ({time.time()-t0:.0f}s)", flush=True)

    # aggregate means
    flat = [m for name in result["corruptions"] for m in result["corruptions"][name].values()]
    keys = ["retain_acc", "forget_acc", "mia_loss", "mia_entropy", "mia_msp"]
    result["mean_all"] = {k: float(np.mean([m[k] for m in flat])) for k in keys}
    sev5 = []
    for name in result["corruptions"]:
        if "5" in result["corruptions"][name]:
            sev5.append(result["corruptions"][name]["5"])
    if sev5:
        result["mean_sev5"] = {k: float(np.mean([m[k] for m in sev5])) for k in keys}
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--forget_class", type=int, default=0)
    ap.add_argument("--corruptions", type=str, default="all")
    ap.add_argument("--severities", type=str, default="1,2,3,4,5")
    ap.add_argument("--tag", type=str, default="")
    args = ap.parse_args()

    model, ckpt = load_checkpoint(args.ckpt)
    model.cuda()
    names = get_corruption_names()
    if args.corruptions != "all":
        names = [n.strip() for n in args.corruptions.split(",") if n.strip()]
    severities = [int(s) for s in args.severities.split(",") if s.strip()]
    t0 = time.time()
    res = evaluate(model, args.forget_class, names, severities, None)
    res.update({"ckpt": args.ckpt, "tag": args.tag, "forget_class": args.forget_class,
                "config": ckpt.get("config", {}), "eval_time_sec": time.time() - t0})
    save_json(args.out, res)
    print("DONE", args.out, json.dumps({"clean": res["clean"], "mean_sev5": res.get("mean_sev5"), "mean_all": res.get("mean_all")}), flush=True)


if __name__ == "__main__":
    main()
