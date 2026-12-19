"""Shared data/model/eval utilities for unlearning under distribution shift."""
import json
import os
import random
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision
from torchvision import datasets, transforms

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
MEAN = {10: (0.4914, 0.4822, 0.4465), 100: (0.5071, 0.4867, 0.4408)}
STD = {10: (0.2023, 0.1994, 0.2010), 100: (0.2675, 0.2565, 0.2761)}


def set_seed(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.benchmark = True


def build_model(num_classes: int = 10):
    model = torchvision.models.resnet18(num_classes=num_classes)
    model.conv1 = nn.Conv2d(3, 64, kernel_size=3, stride=1, padding=1, bias=False)
    model.maxpool = nn.Identity()
    return model


def train_transform(num_classes: int = 10):
    return transforms.Compose([
        transforms.RandomCrop(32, padding=4),
        transforms.RandomHorizontalFlip(),
        transforms.ToTensor(),
        transforms.Normalize(MEAN[num_classes], STD[num_classes]),
    ])


def eval_transform(num_classes: int = 10):
    return transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize(MEAN[num_classes], STD[num_classes]),
    ])


def get_train_dataset(num_classes: int = 10, transform=None):
    ds_cls = datasets.CIFAR10 if num_classes == 10 else datasets.CIFAR100
    return ds_cls(str(DATA), train=True, download=False,
                  transform=transform if transform is not None else train_transform(num_classes))


def get_test_dataset(num_classes: int = 10, transform=None):
    ds_cls = datasets.CIFAR10 if num_classes == 10 else datasets.CIFAR100
    return ds_cls(str(DATA), train=False, download=False,
                  transform=transform if transform is not None else eval_transform(num_classes))


def class_indices(dataset, forget_class: int):
    targets = np.asarray(dataset.targets)
    retain = np.where(targets != forget_class)[0]
    forget = np.where(targets == forget_class)[0]
    return retain, forget


def normalize_uint8(x_uint8: torch.Tensor, num_classes: int = 10):
    """(N,H,W,C) uint8 -> (N,C,H,W) normalized float32 tensor on same device."""
    x = x_uint8.permute(0, 3, 1, 2).float().div_(255.0)
    mean = torch.tensor(MEAN[num_classes], device=x.device).view(1, -1, 1, 1)
    std = torch.tensor(STD[num_classes], device=x.device).view(1, -1, 1, 1)
    return (x - mean) / std


@torch.no_grad()
def predict_logits(model, x_uint8, batch_size=512, num_classes=10, device="cuda", use_amp=True):
    """Return logits (N,C) on CPU for an (N,H,W,C) uint8 tensor."""
    model.eval()
    outs = []
    for i in range(0, x_uint8.shape[0], batch_size):
        xb = x_uint8[i:i + batch_size].to(device)
        xb = normalize_uint8(xb, num_classes)
        with torch.autocast("cuda", dtype=torch.float16, enabled=(use_amp and device == "cuda")):
            out = model(xb)
        outs.append(out.float().cpu())
    return torch.cat(outs)


def classification_metrics(logits, labels, forget_class: int):
    labels_t = torch.as_tensor(np.asarray(labels), dtype=torch.long)
    pred = logits.argmax(1)
    retain = labels_t != forget_class
    forget = labels_t == forget_class
    ce = F.cross_entropy(logits, labels_t, reduction="none")
    ent = -(F.softmax(logits, -1) * F.log_softmax(logits, -1)).sum(-1)
    return {
        "acc_all": float((pred == labels_t).float().mean()),
        "retain_acc": float((pred[retain] == labels_t[retain]).float().mean()) if retain.any() else float("nan"),
        "forget_acc": float((pred[forget] == forget_class).float().mean()) if forget.any() else float("nan"),
        "loss": ce, "entropy": ent,
    }


def mia_scores(logits, label: int, score_type="loss"):
    labels = torch.full((logits.shape[0],), int(label), dtype=torch.long)
    if score_type == "loss":
        return -F.cross_entropy(logits, labels, reduction="none")
    if score_type == "entropy":
        p = F.softmax(logits, -1)
        ent = -(p * torch.log(p.clamp_min(1e-12))).sum(-1)
        return -ent
    if score_type == "msp":
        return F.softmax(logits, -1).max(-1).values
    raise ValueError(score_type)


def auroc(member_scores, nonmember_scores):
    from sklearn.metrics import roc_auc_score
    y = np.concatenate([np.ones(len(member_scores)), np.zeros(len(nonmember_scores))])
    s = np.concatenate([np.asarray(member_scores), np.asarray(nonmember_scores)])
    return float(roc_auc_score(y, s))


def save_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)


def load_checkpoint(path, device="cuda"):
    ckpt = torch.load(path, map_location=device)
    model = build_model(ckpt.get("config", {}).get("num_classes", 10)).to(device)
    model.load_state_dict(ckpt["state_dict"])
    model.eval()
    return model, ckpt
