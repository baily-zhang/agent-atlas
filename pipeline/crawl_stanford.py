"""Download Stanford CS329Z PDFs, fetch YouTube video durations, and merge arXiv metadata."""
import concurrent.futures
import json
import os
import re
import time
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHED_PATH = os.path.join(ROOT, "raw/stanford/schedule.json")
SLIDES_DIR = os.path.join(ROOT, "raw/stanford/slides")
DUR_PATH = os.path.join(ROOT, "raw/stanford/durations.json")
ARXIV_PATH = os.path.join(ROOT, "raw/arxiv.json")


def yt_id(url):
    if not url:
        return None
    m = re.search(r"(?:youtu\.be/|v=)([A-Za-z0-9_-]{11})", url)
    return m.group(1) if m else None


def dl_pdf(lec):
    if not lec.get("slides"):
        return None
    u = lec["slides"]["url"]
    fn = os.path.join(SLIDES_DIR, os.path.basename(u))
    if os.path.exists(fn) and os.path.getsize(fn) > 1000:
        return (lec["code"], os.path.basename(u), "cached")
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=90).read()
    with open(fn, "wb") as f:
        f.write(data)
    return (lec["code"], os.path.basename(u), f"{len(data)//1024}KB")


def fetch_duration(vid):
    url = f"https://www.youtube.com/watch?v={vid}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US,en;q=0.9"})
    html_txt = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    m = re.search(r'"lengthSeconds":"(\d+)"', html_txt)
    return vid, int(m.group(1)) if m else None


def merge_arxiv(sched):
    existing = json.load(open(ARXIV_PATH)) if os.path.exists(ARXIV_PATH) else {}
    urls = []
    for l in sched:
        for r in (l.get("readings") or []) + (l.get("references") or []):
            if "arxiv.org" in (r.get("url") or ""):
                urls.append(r["url"])
    ids = sorted({
        re.sub(r"v\d+$", "", m.group(1))
        for u in urls
        for m in [re.search(r"(\d{4}\.\d{4,5}(?:v\d+)?)", u)]
        if m
    })
    missing = [i for i in ids if i not in existing]
    print(f"Stanford arXiv IDs: {len(ids)} total, {len(missing)} new to fetch")
    if not missing:
        return
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for i in range(0, len(missing), 40):
        q = "http://export.arxiv.org/api/query?max_results=60&id_list=" + ",".join(missing[i : i + 40])
        req = urllib.request.Request(q, headers={"User-Agent": "agent-atlas-builder/0.2"})
        x = ET.fromstring(urllib.request.urlopen(req, timeout=60).read())
        for e in x.findall("a:entry", ns):
            aid = re.sub(r"v\d+$", "", e.find("a:id", ns).text.rsplit("/", 1)[-1])
            existing[aid] = {
                "title": " ".join(e.find("a:title", ns).text.split()),
                "abstract": " ".join(e.find("a:summary", ns).text.split()),
                "year": e.find("a:published", ns).text[:4],
                "authors": [a.find("a:name", ns).text for a in e.findall("a:author", ns)][:6],
            }
        if i + 40 < len(missing):
            time.sleep(3)
    json.dump(existing, open(ARXIV_PATH, "w"), ensure_ascii=False, indent=0)
    print(f"Merged arXiv total: {len(existing)}")


def main():
    os.makedirs(SLIDES_DIR, exist_ok=True)
    sched = json.load(open(SCHED_PATH))
    for l in sched:
        if not l["off"]:
            print(f"{l['code']:4} | {l['date']:11} | {l['module']:30} | {l['title']:46} | sl={bool(l['slides'])} vid={yt_id((l.get('recording') or {}).get('url'))}")

    print("\n--- Downloading PDFs ---")
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for res in ex.map(dl_pdf, sched):
            if res:
                print("PDF:", res)

    print("\n--- Fetching YouTube durations ---")
    durs = json.load(open(DUR_PATH)) if os.path.exists(DUR_PATH) else {}
    vids = [yt_id((l.get("recording") or {}).get("url")) for l in sched if l.get("recording")]
    vids = [v for v in vids if v and not durs.get(v)]
    if vids:
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
            for vid, sec in ex.map(fetch_duration, vids):
                if sec:
                    durs[vid] = sec
                print(f"YT {vid}: {sec}s")
        json.dump(durs, open(DUR_PATH, "w"), ensure_ascii=False, indent=2)
    print(f"Total durations cached: {len(durs)}")

    print("\n--- Merging arXiv metadata ---")
    merge_arxiv(sched)


if __name__ == "__main__":
    main()
