"""Push a directory tree to an empty GitHub repo using the Git Data API.

Usage: set GH_TOKEN, then:
  python tools/push_to_github.py --dir release/unlearn-c --owner YYGZACHG --repo ARIS-Text \
      --branch main --message "Initial Unlearn-C release"
"""
import argparse
import base64
import json
import os
import ssl
import sys
import urllib.error
import urllib.request
from pathlib import Path

# Local proxy TLS interception requires an unverified context for API calls.
SSL_CONTEXT = ssl._create_unverified_context()


def call(method, url, token, body=None):
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
        "User-Agent": "dsh-aristext",
        "Content-Type": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=90, context=SSL_CONTEXT) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--owner", required=True)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--branch", default="main")
    ap.add_argument("--message", default="Unlearn-C release")
    args = ap.parse_args()
    token = os.environ.get("GH_TOKEN")
    if not token:
        raise SystemExit("GH_TOKEN is not set")
    root = Path(args.dir).resolve()
    files = sorted(p for p in root.rglob("*") if p.is_file())
    print("files:", len(files))
    api = f"https://api.github.com/repos/{args.owner}/{args.repo}"

    # Existing branch? The intended target is an empty repo, but handle both.
    st, ref = call("GET", f"{api}/git/ref/heads/{args.branch}", token)
    parents = []
    if st == 200 and isinstance(ref, dict):
        parents = [ref["object"]["sha"]]
    print("branch status:", st, "parents:", parents)

    tree = []
    for i, p in enumerate(files, 1):
        rel = p.relative_to(root).as_posix()
        content = base64.b64encode(p.read_bytes()).decode("ascii")
        st, blob = call("POST", f"{api}/git/blobs", token, {"content": content, "encoding": "base64"})
        if st != 201:
            print("BLOB FAILED", rel, st, blob)
            sys.exit(1)
        tree.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
        if i % 25 == 0 or i == len(files):
            print("blobs", i, "/", len(files))

    st, t = call("POST", f"{api}/git/trees", token, {"tree": tree})
    if st != 201:
        print("TREE FAILED", st, t)
        sys.exit(1)
    print("tree:", t["sha"])
    st, c = call("POST", f"{api}/git/commits", token,
                 {"message": args.message, "tree": t["sha"], "parents": parents})
    if st != 201:
        print("COMMIT FAILED", st, c)
        sys.exit(1)
    print("commit:", c["sha"])
    if parents:
        st, r = call("PATCH", f"{api}/git/refs/heads/{args.branch}", token, {"sha": c["sha"]})
    else:
        st, r = call("POST", f"{api}/git/refs", token,
                     {"ref": f"refs/heads/{args.branch}", "sha": c["sha"]})
    if st not in (200, 201):
        print("REF FAILED", st, r)
        sys.exit(1)
    print("PUSHED", f"https://github.com/{args.owner}/{args.repo}/tree/{args.branch}")


if __name__ == "__main__":
    main()
