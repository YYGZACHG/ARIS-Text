"""Train a base (all-class) or retrain (retained-classes-only) ResNet-18 on CIFAR."""
import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Subset

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (DATA, ROOT, build_model, class_indices, get_test_dataset,
                    get_train_dataset, set_seed)


def evaluate_clean(model, test_ds, forget_class, batch_size=512):
    model.eval()
    loader = DataLoader(test_ds, batch_size=batch_size, shuffle=False, num_workers=0)
    correct = torch.zeros(10, dtype=torch.long)
    total = torch.zeros(10, dtype=torch.long)
    with torch.no_grad():
        for x, y in loader:
            x = x.cuda(non_blocking=True)
            with torch.autocast("cuda", dtype=torch.float16):
                logits = model(x)
            pred = logits.argmax(1).cpu()
            for c in range(10):
                m = y == c
                correct[c] += (pred[m] == y[m]).sum()
                total[c] += m.sum()
    per_class = (correct / total.clamp_min(1)).float()
    retain = [c for c in range(10) if c != forget_class]
    return {
        "per_class_acc": [float(v) for v in per_class],
        "retain_acc": float(per_class[retain].mean()),
        "forget_acc": float(per_class[forget_class]),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--epochs", type=int, default=80)
    ap.add_argument("--batch_size", type=int, default=256)
    ap.add_argument("--lr", type=float, default=0.2)
    ap.add_argument("--num_workers", type=int, default=0)
    ap.add_argument("--forget_class", type=int, default=0)
    ap.add_argument("--exclude_class", type=int, default=-1,
                    help="for retrain: train only on classes != this value")
    ap.add_argument("--out", type=str, required=True)
    ap.add_argument("--amp", action="store_true", default=True)
    args = ap.parse_args()

    set_seed(args.seed)
    device = "cuda"
    train_ds = get_train_dataset()
    test_ds = get_test_dataset()
    if args.exclude_class >= 0:
        retain_idx, _ = class_indices(train_ds, args.exclude_class)
        train_ds = Subset(train_ds, retain_idx.tolist())
    else:
        train_ds = Subset(train_ds, list(range(len(train_ds))))

    loader = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True,
                        num_workers=args.num_workers, pin_memory=True,
                        drop_last=True, persistent_workers=args.num_workers > 0)
    model = build_model(10).to(device)
    opt = torch.optim.SGD(model.parameters(), lr=args.lr, momentum=0.9, weight_decay=5e-4)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=args.epochs)
    scaler = torch.amp.GradScaler("cuda", enabled=args.amp)
    criterion = nn.CrossEntropyLoss()

    history = []
    t0 = time.time()
    for epoch in range(args.epochs):
        model.train()
        ep_loss, n_seen, n_correct = 0.0, 0, 0
        for x, y in loader:
            x = x.to(device, non_blocking=True)
            y = y.to(device, non_blocking=True)
            opt.zero_grad(set_to_none=True)
            with torch.autocast("cuda", dtype=torch.float16, enabled=args.amp):
                out = model(x)
                loss = criterion(out, y)
            scaler.scale(loss).backward()
            scaler.step(opt)
            scaler.update()
            ep_loss += loss.item() * x.size(0)
            n_seen += x.size(0)
            n_correct += (out.detach().argmax(1) == y).sum().item()
        sched.step()
        msg = {"epoch": epoch, "loss": ep_loss / max(n_seen, 1), "train_acc": n_correct / max(n_seen, 1), "lr": sched.get_last_lr()[0], "time": time.time() - t0}
        history.append(msg)
        if epoch % 10 == 0 or epoch == args.epochs - 1:
            print(json.dumps(msg), flush=True)

    metrics = evaluate_clean(model, test_ds, args.forget_class)
    metrics["train_history"] = history
    metrics["train_time_sec"] = time.time() - t0
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": {k: v.cpu() for k, v in model.state_dict().items()},
                "config": vars(args), "metrics": metrics}, out)
    out.with_suffix(".json").write_text(json.dumps({"config": vars(args), "metrics": metrics}, indent=2))
    print("FINAL", out, json.dumps({k: metrics[k] for k in ("retain_acc", "forget_acc")}), flush=True)


if __name__ == "__main__":
    main()
