"""Class-level unlearning methods for CIFAR-10 ResNet-18."""
import argparse
import json
import math
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, Dataset, Subset

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (DATA, ROOT, build_model, class_indices, eval_transform,
                    get_train_dataset, load_checkpoint, save_json, set_seed, train_transform)


# ----------------------------------------------------------------------------- helpers
def make_loader(dataset, batch_size, shuffle=True, num_workers=0, drop_last=True):
    return DataLoader(dataset, batch_size=batch_size, shuffle=shuffle,
                      num_workers=num_workers, pin_memory=True, drop_last=drop_last)


def get_train_loaders(forget_class, batch_size, num_workers=0):
    train_ds = get_train_dataset()
    retain_idx, forget_idx = class_indices(train_ds, forget_class)
    retain_ds = Subset(train_ds, retain_idx.tolist())
    forget_ds = Subset(train_ds, forget_idx.tolist())
    return retain_ds, forget_ds


def trainable_params_mask(model, keep_all=True):
    return {n: torch.ones_like(p, device=p.device) for n, p in model.named_parameters()}


def apply_mask_to_grads(model, mask):
    for n, p in model.named_parameters():
        if p.grad is not None and n in mask:
            p.grad.mul_(mask[n])


def restore_masked_params(model, mask, theta0, optimizer):
    with torch.no_grad():
        for n, p in model.named_parameters():
            if n not in mask:
                continue
            m = mask[n].to(device=p.device, dtype=p.dtype)
            inv = 1.0 - m
            if torch.count_nonzero(inv) == 0:
                continue
            p.data.mul_(m).add_(theta0[n].to(p.device) * inv)
            st = optimizer.state.get(p, None)
            if st is not None and "momentum_buffer" in st and st["momentum_buffer"] is not None:
                st["momentum_buffer"].mul_(m)


def fit_simple(model, loader, epochs, lr, forget_class, mode="ce", batch_size=128,
               num_workers=2, mask=None, optimizer=None, grad_clip=0.0):
    """Train with CE (retain) or negative CE (gradient ascent)."""
    model.cuda()
    if optimizer is None:
        optimizer = torch.optim.SGD(model.parameters(), lr=lr, momentum=0.9, weight_decay=5e-4)
    scaler = torch.amp.GradScaler("cuda", enabled=True)
    criterion = nn.CrossEntropyLoss()
    theta0 = None
    if mask is not None:
        theta0 = {n: p.detach().clone() for n, p in model.named_parameters() if n in mask}
    t0 = time.time()
    for epoch in range(epochs):
        model.train()
        tot_loss, n_seen, correct = 0.0, 0, 0
        for x, y in loader:
            x = x.cuda(non_blocking=True)
            y = y.cuda(non_blocking=True)
            optimizer.zero_grad(set_to_none=True)
            with torch.autocast("cuda", dtype=torch.float16):
                out = model(x)
                loss = criterion(out, y)
                if mode == "ga":
                    loss = -loss
            if mask is not None:
                scaler.scale(loss).backward()
                scaler.unscale_(optimizer)
                apply_mask_to_grads(model, mask)
                scaler.step(optimizer)
                scaler.update()
                restore_masked_params(model, mask, theta0, optimizer)
            else:
                scaler.scale(loss).backward()
                if grad_clip > 0:
                    scaler.unscale_(optimizer)
                    torch.nn.utils.clip_grad_norm_(model.parameters(), grad_clip)
                scaler.step(optimizer)
                scaler.update()
            tot_loss += loss.item() * x.size(0)
            n_seen += x.size(0)
            correct += (out.detach().argmax(1) == y).sum().item()
        print(f"  epoch {epoch} loss={tot_loss/max(n_seen,1):.4f} acc(train)={correct/max(n_seen,1):.4f} t={time.time()-t0:.0f}s", flush=True)
    return model


def fit_random_labeling(model, forget_loader, retain_loader, epochs, lr, forget_class,
                        batch_size=128, num_workers=2, mask=None):
    model.cuda()
    optimizer = torch.optim.SGD(model.parameters(), lr=lr, momentum=0.9, weight_decay=5e-4)
    scaler = torch.amp.GradScaler("cuda", enabled=True)
    criterion = nn.CrossEntropyLoss()
    choices = [c for c in range(10) if c != forget_class]
    theta0 = None
    if mask is not None:
        theta0 = {n: p.detach().clone() for n, p in model.named_parameters() if n in mask}
    t0 = time.time()
    for epoch in range(epochs):
        model.train()
        for phase, loader in (("forget", forget_loader), ("retain", retain_loader)):
            for x, y in loader:
                x = x.cuda(non_blocking=True)
                y = y.cuda(non_blocking=True)
                if phase == "forget":
                    y = torch.tensor(choices, device=y.device)[torch.randint(0, len(choices), (x.size(0),), device=y.device)]
                optimizer.zero_grad(set_to_none=True)
                with torch.autocast("cuda", dtype=torch.float16):
                    out = model(x)
                    loss = criterion(out, y)
                if mask is not None:
                    scaler.scale(loss).backward()
                    scaler.unscale_(optimizer)
                    apply_mask_to_grads(model, mask)
                    scaler.step(optimizer)
                    scaler.update()
                    restore_masked_params(model, mask, theta0, optimizer)
                else:
                    scaler.scale(loss).backward()
                    scaler.step(optimizer)
                    scaler.update()
        print(f"  RL epoch {epoch} done t={time.time()-t0:.0f}s", flush=True)
    return model


def compute_saliency_mask(model, forget_loader, ratio=0.5):
    model.cuda()
    model.eval()
    grads = {n: torch.zeros_like(p) for n, p in model.named_parameters()}
    for x, y in forget_loader:
        x = x.cuda(non_blocking=True)
        y = y.cuda(non_blocking=True)
        model.zero_grad(set_to_none=True)
        with torch.autocast("cuda", dtype=torch.float16):
            out = model(x)
            loss = -F.cross_entropy(out, y)
        loss.backward()
        for n, p in model.named_parameters():
            if p.grad is not None:
                grads[n] += p.grad.detach()
    all_abs = torch.cat([g.abs().flatten() for g in grads.values()])
    k = max(1, int(all_abs.numel() * ratio))
    kth = torch.topk(all_abs, k).values[-1]
    mask = {n: (g.abs() >= kth).to(device=next(model.parameters()).device, dtype=torch.float32)
            for n, g in grads.items()}
    frac = sum(float(m.sum()) for m in mask.values()) / sum(m.numel() for m in mask.values())
    print(f"saliency mask ratio={frac:.3f}", flush=True)
    return mask


def calc_importance(model, loader, device="cuda"):
    model.eval()
    imp = {n: torch.zeros_like(p) for n, p in model.named_parameters()}
    nb = 0
    for x, y in loader:
        x = x.to(device, non_blocking=True)
        y = y.to(device, non_blocking=True)
        model.zero_grad(set_to_none=True)
        out = model(x)
        loss = F.cross_entropy(out, y)
        loss.backward()
        for n, p in model.named_parameters():
            if p.grad is not None:
                imp[n] += p.grad.detach().pow(2)
        nb += 1
    for n in imp:
        imp[n] /= max(nb, 1)
    return imp


def run_ssd(model, full_loader, forget_loader, alpha=10.0, lam=1.0, exponent=1.0,
            lower_bound=1.0):
    oimp = calc_importance(model, full_loader)
    fimp = calc_importance(model, forget_loader)
    with torch.no_grad():
        for n, p in model.named_parameters():
            o = oimp[n]
            f = fimp[n]
            sel = f > alpha * o
            update = torch.ones_like(f)
            if sel.any():
                upd = ((o[sel] * lam) / f[sel].clamp_min(1e-12)).pow(exponent)
                update[sel] = upd.clamp(max=lower_bound)
            p.mul_(update)
    return model


class PairedRetainDataset(Dataset):
    """Returns (clean, corrupted, label) with aligned images; no spatial augmentation."""
    def __init__(self, clean_uint8, corrupt_uint8, labels, mean, std):
        self.clean = clean_uint8
        self.corrupt = corrupt_uint8
        self.labels = labels
        self.mean = torch.tensor(mean).view(3, 1, 1)
        self.std = torch.tensor(std).view(3, 1, 1)

    def __len__(self):
        return len(self.labels)

    def _norm(self, arr):
        x = torch.from_numpy(np.asarray(arr)).permute(2, 0, 1).float().div_(255.0)
        return (x - self.mean) / self.std

    def __getitem__(self, i):
        return self._norm(self.clean[i]), self._norm(self.corrupt[i]), int(self.labels[i])


def fit_sau(model, paired_loader, forget_loader, args, forget_class):
    from common import MEAN, STD
    model.cuda()
    optimizer = torch.optim.SGD(model.parameters(), lr=args.lr, momentum=0.9, weight_decay=5e-4)
    scaler = torch.amp.GradScaler("cuda", enabled=True)
    criterion = nn.CrossEntropyLoss()
    t0 = time.time()
    for epoch in range(args.epochs):
        model.train()
        fit = iter(forget_loader)
        tot = 0.0
        nbatch = 0
        for clean, corrupt, y in paired_loader:
            try:
                fx, fy = next(fit)
            except StopIteration:
                fit = iter(forget_loader)
                fx, fy = next(fit)
            clean = clean.cuda(non_blocking=True)
            corrupt = corrupt.cuda(non_blocking=True)
            y = y.cuda(non_blocking=True)
            fx = fx.cuda(non_blocking=True)
            fy = fy.cuda(non_blocking=True)
            optimizer.zero_grad(set_to_none=True)
            with torch.autocast("cuda", dtype=torch.float16):
                oc = model(clean)
                oa = model(corrupt)
                loss = criterion(oc, y) + criterion(oa, y)
                if args.consistency_weight > 0:
                    kl1 = F.kl_div(F.log_softmax(oc, -1), F.softmax(oa, -1), reduction="batchmean")
                    kl2 = F.kl_div(F.log_softmax(oa, -1), F.softmax(oc, -1), reduction="batchmean")
                    loss = loss + args.consistency_weight * 0.5 * (kl1 + kl2)
                if args.forget_weight > 0:
                    of = model(fx)
                    loss = loss + args.forget_weight * (-criterion(of, fy))
            if not torch.isfinite(loss):
                print(f"  SAU epoch {epoch} non-finite loss; stopping early", flush=True)
                return model
            scaler.scale(loss).backward()
            if args.grad_clip > 0:
                scaler.unscale_(optimizer)
                torch.nn.utils.clip_grad_norm_(model.parameters(), args.grad_clip)
            scaler.step(optimizer)
            scaler.update()
            tot += loss.item()
            nbatch += 1
        print(f"  SAU epoch {epoch} loss={tot/max(nbatch,1):.4f} t={time.time()-t0:.0f}s", flush=True)
    return model


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--method", required=True, choices=["ft", "ga", "rl", "ssd", "salun", "sau"])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--forget_class", type=int, default=0)
    ap.add_argument("--base_ckpt", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--epochs", type=int, default=10)
    ap.add_argument("--lr", type=float, default=0.01)
    ap.add_argument("--batch_size", type=int, default=128)
    ap.add_argument("--num_workers", type=int, default=0)
    ap.add_argument("--grad_clip", type=float, default=0.0)
    ap.add_argument("--salun_ratio", type=float, default=0.5)
    ap.add_argument("--ssd_alpha", type=float, default=10.0)
    ap.add_argument("--ssd_lambda", type=float, default=1.0)
    ap.add_argument("--consistency_weight", type=float, default=0.5)
    ap.add_argument("--forget_weight", type=float, default=1.0)
    ap.add_argument("--use_corrupt", type=int, default=1)
    ap.add_argument("--sau_corrupt_path", type=str, default="")
    args = ap.parse_args()

    set_seed(args.seed)
    model, ckpt = load_checkpoint(args.base_ckpt)
    model.cuda()
    train_ds = get_train_dataset()
    retain_idx, forget_idx = class_indices(train_ds, args.forget_class)
    retain_ds = Subset(train_ds, retain_idx.tolist())
    forget_ds = Subset(train_ds, forget_idx.tolist())
    retain_loader = make_loader(retain_ds, args.batch_size, True, args.num_workers)
    forget_loader = make_loader(forget_ds, args.batch_size, True, args.num_workers)
    full_loader = make_loader(Subset(train_ds, list(range(len(train_ds)))), args.batch_size, True, args.num_workers)

    t0 = time.time()
    if args.method == "ft":
        fit_simple(model, retain_loader, args.epochs, args.lr, args.forget_class, mode="ce", grad_clip=args.grad_clip)
    elif args.method == "ga":
        fit_simple(model, forget_loader, args.epochs, args.lr, args.forget_class, mode="ga", grad_clip=args.grad_clip)
    elif args.method == "rl":
        fit_random_labeling(model, forget_loader, retain_loader, args.epochs, args.lr, args.forget_class)
    elif args.method == "salun":
        mask = compute_saliency_mask(model, forget_loader, ratio=args.salun_ratio)
        fit_random_labeling(model, forget_loader, retain_loader, args.epochs, args.lr, args.forget_class, mask=mask)
    elif args.method == "ssd":
        # deterministic, non-augmented images for Fisher estimation
        from torchvision import datasets
        plain = datasets.CIFAR10(str(DATA), train=True, download=False, transform=eval_transform(10))
        full_loader = make_loader(Subset(plain, list(range(len(plain)))), args.batch_size, False, args.num_workers)
        forget_loader = make_loader(Subset(plain, forget_idx.tolist()), args.batch_size, False, args.num_workers)
        run_ssd(model, full_loader, forget_loader, alpha=args.ssd_alpha, lam=args.ssd_lambda)
        print("SSD done", flush=True)
    elif args.method == "sau":
        from common import MEAN, STD
        clean = np.asarray(train_ds.data)[retain_idx]
        labels = np.asarray(train_ds.targets)[retain_idx]
        if args.use_corrupt:
            path = args.sau_corrupt_path
            if not path:
                path = str(DATA / f"sau_retain_corrupt_seed{args.seed}.npy")
            corrupt = np.load(path)
            assert corrupt.shape == clean.shape, (corrupt.shape, clean.shape)
            print(f"SAU: corruption-augmented retain from {path}", flush=True)
        else:
            corrupt = clean
            print("SAU: no corruption augmentation", flush=True)
        paired = PairedRetainDataset(clean, corrupt, labels, MEAN[10], STD[10])
        paired_loader = make_loader(paired, args.batch_size, True, args.num_workers)
        fit_sau(model, paired_loader, forget_loader, args, args.forget_class)

    metrics = {"method": args.method, "seed": args.seed, "forget_class": args.forget_class,
               "time_sec": time.time() - t0, "config": vars(args)}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": {k: v.cpu() for k, v in model.state_dict().items()},
                "config": vars(args), "metrics": metrics}, out)
    save_json(out.with_suffix(".json"), metrics)
    print("SAVED", out, flush=True)


if __name__ == "__main__":
    main()
