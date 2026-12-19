"""Patch imagecorruptions 1.1.2 for scikit-image >= 0.22.

The package calls ``skimage.filters.gaussian(..., multichannel=True)``; newer
scikit-image versions use ``channel_axis=-1``. Run this once after installing
the requirements.
"""
from pathlib import Path

import imagecorruptions


def main():
    p = Path(imagecorruptions.__file__).parent / "corruptions.py"
    s = p.read_text(encoding="utf-8")
    if "multichannel=True" not in s:
        print("no patch needed (already patched or different version)")
        return
    s = s.replace("multichannel=True", "channel_axis=-1")
    p.write_text(s, encoding="utf-8")
    print("patched", p)


if __name__ == "__main__":
    main()
