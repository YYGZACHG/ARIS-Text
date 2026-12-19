import os, ssl, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

os.environ.setdefault("HTTPS_PROXY", "http://127.0.0.1:7897")
os.environ.setdefault("HTTP_PROXY", "http://127.0.0.1:7897")
ctx = ssl._create_unverified_context()
API = "https://export.arxiv.org/api/query"
NS = {"a": "http://www.w3.org/2005/Atom"}

QUERIES = [
    'abs:"machine unlearning" AND abs:"distribution shift"',
    'abs:"machine unlearning" AND abs:"corruption"',
    'abs:"machine unlearning" AND abs:"robustness"',
    'abs:"machine unlearning" AND abs:"out-of-distribution"',
    'abs:"unlearning" AND abs:"natural corruption"',
    'abs:"unlearning" AND abs:"domain shift"',
    'abs:"unlearning" AND abs:"test-time"',
    'abs:"unlearning" AND abs:"worst-case"',
    'abs:"machine unlearning" AND abs:"evaluation"',
    'abs:"unlearning" AND abs:"retain" AND abs:"forget"',
]

def search(q, n=12):
    url = API + "?" + urllib.parse.urlencode(
        {"search_query": q, "start": 0, "max_results": n, "sortBy": "relevance"}
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 research-lit"})
    with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
        root = ET.fromstring(r.read())
    for e in root.findall("a:entry", NS):
        aid = e.find("a:id", NS).text.split("/abs/")[-1]
        title = " ".join(e.find("a:title", NS).text.split())
        pub = e.find("a:published", NS).text[:10]
        print(f"[{aid}] ({pub}) {title}", flush=True)

for q in QUERIES:
    print("=" * 20, q, flush=True)
    try:
        search(q)
    except Exception as e:
        print("ERR", repr(e), flush=True)
