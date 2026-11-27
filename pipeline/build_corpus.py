"""Count terms in the course slides and build stats, co-occurrence and excerpts.

Inputs (local only, never committed): raw/schedule.json, raw/slides_text.json, raw/arxiv.json
Outputs:
  build/stats.json     - per-term counts, per-lecture distribution, slide page numbers (shippable: facts + numbers)
  build/excerpts.json  - per-term short slide excerpts for the glossary writers (local only, NOT shipped)
"""
import json, re, sys, unicodedata, collections, difflib, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from terms_seed import TERMS, MODULES  # noqa

sched = json.load(open(f"{ROOT}/raw/schedule.json"))
slides = json.load(open(f"{ROOT}/raw/slides_text.json"))

CITE = re.compile(r"(et al\.?|arXiv|\b(NeurIPS|ICML|ICLR|ACL|EMNLP|NAACL|COLM|AAAI|TMLR)\s*'?\d{2,4}|\(\d{4}\)|https?://\S+)", re.I)


def clean(page):
    page = unicodedata.normalize("NFKC", page)
    lines = [l.strip() for l in page.splitlines()]
    lines = [l for l in lines if l and not CITE.search(l)]
    return "\n".join(lines)


def compile_alias(a):
    if a.startswith("="):
        return re.compile(r"(?<![A-Za-z0-9])" + re.escape(a[1:]) + r"(?![A-Za-z0-9])")
    pat = re.escape(a).replace(r"\ ", r"[\s\-]+")
    return re.compile(r"(?<![A-Za-z0-9])" + pat + r"(?![A-Za-z0-9])", re.I)


matchers = {t[0]: [compile_alias(a) for a in t[3]] for t in TERMS}

lectures = []
for l in sched:
    if not l.get("slides"):
        continue
    fn = os.path.basename(l["slides"]["url"])
    raw_pages = slides.get(fn, [])
    pages, kept_idx, prev = [], [], ""
    for i, p in enumerate(raw_pages):
        c = clean(p)
        # collapse animation build frames: near-duplicate of previous page
        if prev and difflib.SequenceMatcher(None, prev, c).quick_ratio() > 0.9 and difflib.SequenceMatcher(None, prev, c).ratio() > 0.85:
            pages[-1] = c if len(c) > len(pages[-1]) else pages[-1]
            kept_idx[-1] = i + 1
            prev = c
            continue
        pages.append(c); kept_idx.append(i + 1); prev = c
    lectures.append({"code": l["code"], "file": fn, "pages": pages, "pageno": kept_idx, "n_raw": len(raw_pages)})

stats, excerpts = {}, {}
cooc = collections.Counter()
for t in TERMS:
    tid = t[0]
    per = {}
    ex = []
    for L in lectures:
        hits_pages, mentions = [], 0
        for p, no in zip(L["pages"], L["pageno"]):
            n = 0
            spans = []
            for m in matchers[tid]:
                for mm in m.finditer(p):
                    n += 1; spans.append(mm.start())
            if n:
                mentions += n; hits_pages.append(no)
                if len(ex) < 14:
                    s = spans[0]
                    ex.append(f"[{L['code']} p{no}] " + " ".join(p[max(0, s - 220): s + 260].split()))
        if mentions:
            per[L["code"]] = {"mentions": mentions, "pages": hits_pages, "share": round(len(hits_pages) / max(1, len(L["pages"])), 4)}
    total = sum(v["mentions"] for v in per.values())
    spread = len(per)
    share_sum = sum(v["share"] for v in per.values())
    stats[tid] = {"mentions": total, "lectures": spread, "share_sum": round(share_sum, 3), "per": per}
    excerpts[tid] = ex

# co-occurrence on the same deduped page
for L in lectures:
    for p in L["pages"]:
        present = [t[0] for t in TERMS if any(m.search(p) for m in matchers[t[0]])]
        for i in range(len(present)):
            for j in range(i + 1, len(present)):
                cooc[(present[i], present[j])] += 1

# measured frequency score 0-100: page share across lectures (not raw mentions) + spread
mx_share = max(s["share_sum"] for s in stats.values()) or 1
mx_spread = max(s["lectures"] for s in stats.values()) or 1
for tid, s in stats.items():
    s["freq_score"] = round(100 * (0.7 * (s["share_sum"] / mx_share) ** 0.5 + 0.3 * s["lectures"] / mx_spread), 1)

os.makedirs(f"{ROOT}/build", exist_ok=True)
json.dump({"stats": stats, "cooc": [[a, b, n] for (a, b), n in cooc.most_common() if n >= 2],
           "lectures": [{"code": L["code"], "file": L["file"], "n_pages": len(L["pages"]), "n_raw": L["n_raw"]} for L in lectures]},
          open(f"{ROOT}/build/stats.json", "w"), ensure_ascii=False)
json.dump(excerpts, open(f"{ROOT}/build/excerpts.json", "w"), ensure_ascii=False)
# per-lecture page text for note writers (local only)
json.dump({L["code"]: [{"p": no, "t": p} for p, no in zip(L["pages"], L["pageno"])] for L in lectures},
          open(f"{ROOT}/build/lecture_pages.json", "w"), ensure_ascii=False)

top = sorted(stats.items(), key=lambda kv: -kv[1]["freq_score"])
for tid, s in top[:40]:
    print(f"{tid:22} score={s['freq_score']:5} mentions={s['mentions']:4} lectures={s['lectures']:2}")
print("zero:", [tid for tid, s in stats.items() if s["mentions"] == 0])
