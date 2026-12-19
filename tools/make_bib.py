"""Fetch arXiv metadata and emit draft BibTeX for the paper references."""
import os, re, ssl, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

os.environ.setdefault("HTTPS_PROXY", "http://127.0.0.1:7897")
os.environ.setdefault("HTTP_PROXY", "http://127.0.0.1:7897")
CTX = ssl._create_unverified_context()
NS = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
IDS = ["1912.03817", "1911.04933", "2310.12508", "2308.07707", "2405.15495", "2412.09119",
       "2504.13610", "2601.06967", "2605.01129", "2506.09923", "2602.16400", "2606.00380",
       "2607.21353", "2511.18660", "2407.00866", "2402.10098", "2507.15280", "2510.16629",
       "2611.00374", "1903.12261", "2503.09330"]


def fetch():
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"id_list": ",".join(IDS), "max_results": len(IDS)})
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 bibgen"})
    with urllib.request.urlopen(req, timeout=90, context=CTX) as r:
        return ET.fromstring(r.read())


def surname(name):
    name = name.strip()
    if "," in name:
        return name.split(",")[0].strip()
    return name.split()[-1]


def main():
    root = fetch()
    out = []
    for e in root.findall("a:entry", NS):
        aid = e.find("a:id", NS).text.split("/abs/")[-1]
        title = " ".join(e.find("a:title", NS).text.split())
        authors = [a.find("a:name", NS).text for a in e.findall("a:author", NS)]
        year = e.find("a:published", NS).text[:4]
        jr = e.find("arxiv:journal_ref", NS)
        comment = e.find("arxiv:comment", NS)
        key = f"{surname(authors[0]).lower()}{year}{aid.replace('.', '')}"
        author_str = " and ".join(authors)
        entry = [f"@article{{{key},",
                 f"  author = {{{author_str}}},",
                 f"  title = {{{title}}},",
                 f"  journal = {{arXiv preprint arXiv:{aid}}},",
                 f"  year = {{{year}}}"]
        if jr is not None and jr.text:
            entry.append(f"  note = {{{jr.text.strip()}}}")
        if comment is not None and comment.text:
            entry.append(f"  note = {{{comment.text.strip()}}}")
        entry.append("}")
        out.append("\n".join(entry))
        print(f"% {aid}: {title[:90]}", file=sys.stderr)
    print("\n\n".join(out))


if __name__ == "__main__":
    main()
