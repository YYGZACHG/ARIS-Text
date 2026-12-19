"""Generate aligned corruption-augmented retain-training images for SAU (single process)."""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
from torchvision import datasets
from imagecorruptions import corrupt, get_corruption_names

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import DATA  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=str, default="0,1,2")
    ap.add_argument("--forget_class", type=int, default=0)
    args = ap.parse_args()
    names = get_corruption_names()
    ds = datasets.CIFAR10(str(DATA), train=True, download=False, transform=None)
    imgs = np.asarray(ds.data)
    labels = np.asarray(ds.targets)
    retain_idx = np.where(labels != args.forget_class)[0]
    retain_imgs = imgs[retain_idx]
    for seed in [int(s) for s in args.seeds.split(",")]:
        out_path = DATA / f"sau_retain_corrupt_seed{seed}.npy"
        if out_path.exists():
            print("exists", out_path, flush=True)
            continue
        rng = np.random.default_rng(seed)
        cidx = rng.integers(0, len(names), size=len(retain_imgs))
        sev = rng.integers(1, 4, size=len(retain_imgs))
        np.random.seed(1000 + seed)
        out = np.empty_like(retain_imgs)
        t0 = time.time()
        for i in range(len(retain_imgs)):
            out[i] = corrupt(retain_imgs[i], corruption_name=names[int(cidx[i])], severity=int(sev[i]))
        np.save(out_path, out)
        print(f"saved {out_path} {out.shape} in {time.time()-t0:.1f}s", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
