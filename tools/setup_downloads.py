import os, ssl, sys, time, urllib.request

os.environ.setdefault("HTTPS_PROXY", "http://127.0.0.1:7897")
os.environ.setdefault("HTTP_PROXY", "http://127.0.0.1:7897")
ctx = ssl._create_unverified_context()

items = [
    ("data/cifar-10-python.tar.gz", "https://www.cs.toronto.edu/~kriz/cifar-10-python.tar.gz"),
    ("data/cifar-100-python.tar.gz", "https://www.cs.toronto.edu/~kriz/cifar-100-python.tar.gz"),
    ("tools/TinyTeX-1.zip", "https://github.com/rstudio/tinytex-releases/releases/download/daily/TinyTeX-1.zip"),
]

for dest, url in items:
    if os.path.exists(dest) and os.path.getsize(dest) > 1_000_000:
        print(f"SKIP {dest} ({os.path.getsize(dest)} bytes)", flush=True)
        continue
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = dest + ".part"
    for attempt in range(4):
        try:
            print(f"GET {url} -> {dest} (attempt {attempt+1})", flush=True)
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=120, context=ctx) as r, open(tmp, "wb") as f:
                total = int(r.headers.get("Content-Length", "0") or 0)
                got = 0
                t0 = time.time()
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
                    got += len(chunk)
                    if got % (20 << 20) < (1 << 20):
                        print(f"  {dest}: {got/1e6:.1f}/{total/1e6:.1f} MB ({time.time()-t0:.0f}s)", flush=True)
            os.replace(tmp, dest)
            print(f"DONE {dest} {os.path.getsize(dest)/1e6:.1f} MB", flush=True)
            break
        except Exception as e:
            print(f"ERROR attempt {attempt+1}: {e!r}", flush=True)
            time.sleep(3)
    else:
        print(f"FAILED {dest}", flush=True)
print("ALL DONE", flush=True)
