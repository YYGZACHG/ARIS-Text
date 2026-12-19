"""Precompute CIFAR-10-C style corruptions for the test set and a forget-train subset.

Single-process (works under the Windows sandbox, which disallows multiprocessing pipes).
"""
import sys
import time
from pathlib import Path

import numpy as np
from torchvision import datasets
from imagecorruptions import corrupt, get_corruption_names

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import DATA  # noqa: E402

TEST_DIR = DATA / "cifar10c"
FORGET_DIR = DATA / "cifar10c_forget_train"


def main():
    TEST_DIR.mkdir(parents=True, exist_ok=True)
    FORGET_DIR.mkdir(parents=True, exist_ok=True)
    trainset = datasets.CIFAR10(str(DATA), train=True, download=False, transform=None)
    testset = datasets.CIFAR10(str(DATA), train=False, download=False, transform=None)
    train_imgs = np.asarray(trainset.data)
    train_labels = np.asarray(trainset.targets)
    test_imgs = np.asarray(testset.data)
    test_labels = np.asarray(testset.targets)

    np.save(TEST_DIR / "clean.npy", test_imgs)
    np.save(TEST_DIR / "targets.npy", test_labels)

    rng = np.random.default_rng(0)
    cand = np.where(train_labels == 0)[0]
    chosen = np.sort(rng.choice(cand, size=1000, replace=False))
    np.save(TEST_DIR / "forget_train_indices.npy", chosen)
    forget_imgs = train_imgs[chosen]
    np.save(FORGET_DIR / "clean.npy", forget_imgs)
    np.save(FORGET_DIR / "targets.npy", np.zeros(len(forget_imgs), dtype=np.int64))
    print("saved clean arrays; forget-train subset", forget_imgs.shape, flush=True)

    names = get_corruption_names()
    t0 = time.time()
    for ci, name in enumerate(names):
        for sev in range(1, 6):
            f_test = TEST_DIR / f"{name}_{sev}.npy"
            f_forget = FORGET_DIR / f"{name}_{sev}.npy"
            if f_test.exists() and f_forget.exists():
                continue
            # deterministic per-configuration RNG seed for reproducible arrays
            np.random.seed(100000 + ci * 10 + sev)
            out = np.empty_like(test_imgs)
            for i in range(len(test_imgs)):
                out[i] = corrupt(test_imgs[i], corruption_name=name, severity=sev)
            np.save(f_test, out)
            np.random.seed(200000 + ci * 10 + sev)
            out = np.empty_like(forget_imgs)
            for i in range(len(forget_imgs)):
                out[i] = corrupt(forget_imgs[i], corruption_name=name, severity=sev)
            np.save(f_forget, out)
            print(f"[{ci+1}/{len(names)}] {name} sev{sev} done ({time.time()-t0:.1f}s)", flush=True)
    print("ALL CORRUPTIONS DONE", flush=True)


if __name__ == "__main__":
    main()
