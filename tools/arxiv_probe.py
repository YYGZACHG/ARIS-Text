import os, ssl, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

os.environ.setdefault("HTTPS_PROXY", "http://127.0.0.1:7897")
os.environ.setdefault("HTTP_PROXY", "http://127.0.0.1:7897")
ctx = ssl._create_unverified_context()
API = "https://export.arxiv.org/api/query"
NS = {"a": "http://www.w3.org/2005/Atom"}

def q(search, max_results=8):
    url = API + "?" + urllib.parse.urlencode(
        {"search_query": search, "start": 0, "max_results": max_results, "sortBy": "relevance"}
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 aris-lit"})
    with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
        root = ET.fromstring(r.read())
    out = []
    for e in root.findall("a:entry", NS):
        aid = e.find("a:id", NS).text.split("/abs/")[-1]
        title = " ".join(e.find("a:title", NS).text.split())
        pub = e.find("a:published", NS).text[:10]
        abs_ = " ".join(e.find("a:summary", NS).text.split())[:300]
        out.append((aid, pub, title, abs_))
    return out

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "search":
        for query in sys.argv[2:]:
            print("=" * 20, query, flush=True)
            try:
                for aid, pub, title, abs_ in q(query, 10):
                    print(f"[{aid}] ({pub}) {title}\n    {abs_}\n", flush=True)
            except Exception as e:
                print("ERR", repr(e), flush=True)
    elif mode == "ids":
        ids = ",".join(sys.argv[2:])
        url = API + "?" + urllib.parse.urlencode({"id_list": ids, "max_results": len(sys.argv[2:])})
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 aris-lit"})
        with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
            root = ET.fromstring(r.read())
        for e in root.findall("a:entry", NS):
            aid = e.find("a:id", NS).text.split("/abs/")[-1]
            title = " ".join(e.find("a:title", NS).text.split())
            pub = e.find("a:published", NS).text[:10]
            abs_ = " ".join(e.find("a:summary", NS).text.split())
            print(f"[{aid}] ({pub}) {title}\n  {abs_[:900]}\n", flush=True)
