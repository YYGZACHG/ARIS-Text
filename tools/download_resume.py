"""Resumable single-connection downloader (proxy + unverified SSL)."""
import argparse
import hashlib
import os
import ssl
import sys
import time
import urllib.request

os.environ.setdefault("HTTPS_PROXY", "http://127.0.0.1:7897")
os.environ.setdefault("HTTP_PROXY", "http://127.0.0.1:7897")
CTX = ssl._create_unverified_context()


def download(url, out, md5=None, chunk=1 << 20, max_retries=20):
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    for attempt in range(max_retries):
        have = os.path.getsize(out) if os.path.exists(out) else 0
        headers = {"User-Agent": "Mozilla/5.0"}
        if have:
            headers["Range"] = f"bytes={have}-"
            mode = "ab"
        else:
            mode = "wb"
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=60, context=CTX) as r:
                total = int(r.headers.get("Content-Length", "0") or 0) + have
                with open(out, mode) as f:
                    got = have
                    t0 = time.time()
                    while True:
                        b = r.read(chunk)
                        if not b:
                            break
                        f.write(b)
                        f.flush()
                        got += len(b)
                        if got % (5 << 20) < chunk:
                            print(f"  {out}: {got/1e6:.1f}/{total/1e6:.1f} MB ({time.time()-t0:.0f}s)", flush=True)
                print(f"DONE attempt {attempt} {out} size={os.path.getsize(out)}", flush=True)
            if os.path.getsize(out) >= (total or 0) and total > 0:
                break
        except Exception as e:
            print(f"attempt {attempt} error: {e!r}", flush=True)
            time.sleep(3)
    if md5:
        h = hashlib.md5()
        with open(out, "rb") as f:
            for b in iter(lambda: f.read(1 << 22), b""):
                h.update(b)
        print("md5", h.hexdigest(), "expected", md5, "OK" if h.hexdigest() == md5 else "MISMATCH", flush=True)
        return h.hexdigest() == md5
    return True


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("out")
    ap.add_argument("--md5", default=None)
    args = ap.parse_args()
    ok = download(args.url, args.out, args.md5)
    sys.exit(0 if ok else 1)
