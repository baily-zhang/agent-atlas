"""Count terms across all courses (CMU 11-768 + Stanford CS329Z) and build stats, co-occurrence and excerpts.

Inputs (local only, never committed):
  raw/schedule.json, raw/slides_text.json
  raw/stanford/schedule.json, raw/stanford/slides_text.json
Outputs:
  build/stats.json         - combined + per-course term counts, per-lecture distribution, page numbers
  build/excerpts.json      - per-term short slide excerpts for glossary writers (local only, NOT shipped)
  build/lecture_pages.json - per-lecture deduped slide pages for note writers (local only, NOT shipped)
  build/term_index.txt     - full term index for writers (local only)
"""
import collections
import difflib
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from terms_seed import TERMS, MODULES  # noqa

CITE = re.compile(
    r"(et al\.?|arXiv|\b(NeurIPS|ICML|ICLR|ACL|EMNLP|NAACL|COLM|AAAI|TMLR)\s*'?\d{2,4}|\(\d{4}\)|https?://\S+)",
    re.I,
)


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


def load_course(course_id, sched_path, slides_path):
    if not os.path.exists(sched_path) or not os.path.exists(slides_path):
        return []
    sched = json.load(open(sched_path))
    slides = json.load(open(slides_path))
    out = []
    for l in sched:
        if not l.get("slides"):
            continue
        fn = os.path.basename(l["slides"]["url"])
        raw_pages = slides.get(fn, [])
        pages, kept_idx, prev = [], [], ""
        for i, p in enumerate(raw_pages):
            c = clean(p)
            if (
                prev
                and difflib.SequenceMatcher(None, prev, c).quick_ratio() > 0.9
                and difflib.SequenceMatcher(None, prev, c).ratio() > 0.85
            ):
                pages[-1] = c if len(c) > len(pages[-1]) else pages[-1]
                kept_idx[-1] = i + 1
                prev = c
                continue
            pages.append(c)
            kept_idx.append(i + 1)
            prev = c
        out.append(
            {
                "course": course_id,
                "code": l["code"],
                "file": fn,
                "pages": pages,
                "pageno": kept_idx,
                "n_raw": len(raw_pages),
            }
        )
    return out


matchers = {t[0]: [compile_alias(a) for a in t[3]] for t in TERMS}
COURSES = ["cmu", "stanford"]
lectures = load_course("cmu", f"{ROOT}/raw/schedule.json", f"{ROOT}/raw/slides_text.json") + load_course(
    "stanford", f"{ROOT}/raw/stanford/schedule.json", f"{ROOT}/raw/stanford/slides_text.json"
)
course_of = {L["code"]: L["course"] for L in lectures}

stats, excerpts = {}, {}
cooc = collections.Counter()
cooc_by = {c: collections.Counter() for c in COURSES}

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
                    n += 1
                    spans.append(mm.start())
            if n:
                mentions += n
                hits_pages.append(no)
                if len(ex) < 16:
                    s = spans[0]
                    ex.append(f"[{L['code']} p{no}] " + " ".join(p[max(0, s - 220) : s + 260].split()))
        if mentions:
            per[L["code"]] = {
                "mentions": mentions,
                "pages": hits_pages,
                "share": round(len(hits_pages) / max(1, len(L["pages"])), 4),
            }
    by_course = {}
    for cid in COURSES:
        cper = {c: v for c, v in per.items() if course_of.get(c) == cid}
        by_course[cid] = {
            "mentions": sum(v["mentions"] for v in cper.values()),
            "lectures": len(cper),
            "share_sum": round(sum(v["share"] for v in cper.values()), 3),
        }
    total = sum(v["mentions"] for v in per.values())
    spread = len(per)
    share_sum = sum(v["share"] for v in per.values())
    stats[tid] = {
        "mentions": total,
        "lectures": spread,
        "share_sum": round(share_sum, 3),
        "per": per,
        "by_course": by_course,
        "courses": [cid for cid in COURSES if by_course[cid]["mentions"] > 0],
    }
    excerpts[tid] = ex

# co-occurrence on the same deduped page (combined + per-course)
for L in lectures:
    cid = L["course"]
    for p in L["pages"]:
        present = [t[0] for t in TERMS if any(m.search(p) for m in matchers[t[0]])]
        for i in range(len(present)):
            for j in range(i + 1, len(present)):
                pair = (present[i], present[j])
                cooc[pair] += 1
                cooc_by[cid][pair] += 1

# measured frequency score 0-100: combined and per-course
mx_share = max(s["share_sum"] for s in stats.values()) or 1
mx_spread = max(s["lectures"] for s in stats.values()) or 1
for tid, s in stats.items():
    s["freq_score"] = round(100 * (0.7 * (s["share_sum"] / mx_share) ** 0.5 + 0.3 * s["lectures"] / mx_spread), 1)

for cid in COURSES:
    mx_sh = max(s["by_course"][cid]["share_sum"] for s in stats.values()) or 1
    mx_sp = max(s["by_course"][cid]["lectures"] for s in stats.values()) or 1
    for tid, s in stats.items():
        cs = s["by_course"][cid]
        cs["freq_score"] = round(100 * (0.7 * (cs["share_sum"] / mx_sh) ** 0.5 + 0.3 * cs["lectures"] / mx_sp), 1)

os.makedirs(f"{ROOT}/build", exist_ok=True)
json.dump(
    {
        "stats": stats,
        "cooc": [[a, b, n] for (a, b), n in cooc.most_common() if n >= 2],
        "cooc_by_course": {cid: [[a, b, n] for (a, b), n in cooc_by[cid].most_common() if n >= 2] for cid in COURSES},
        "lectures": [
            {"course": L["course"], "code": L["code"], "file": L["file"], "n_pages": len(L["pages"]), "n_raw": L["n_raw"]}
            for L in lectures
        ],
    },
    open(f"{ROOT}/build/stats.json", "w"),
    ensure_ascii=False,
)
json.dump(excerpts, open(f"{ROOT}/build/excerpts.json", "w"), ensure_ascii=False)
json.dump(
    {L["code"]: [{"p": no, "t": p} for p, no in zip(L["pages"], L["pageno"])] for L in lectures},
    open(f"{ROOT}/build/lecture_pages.json", "w"),
    ensure_ascii=False,
)
with open(f"{ROOT}/build/term_index.txt", "w") as f:
    for t in TERMS:
        f.write(f"{t[0]} — {t[1]} / {t[2]}\n")

shared = [tid for tid, s in stats.items() if len(s["courses"]) == 2]
cmu_only = [tid for tid, s in stats.items() if s["courses"] == ["cmu"]]
stf_only = [tid for tid, s in stats.items() if s["courses"] == ["stanford"]]
zero = [tid for tid, s in stats.items() if s["mentions"] == 0]
print(f"Total terms: {len(TERMS)} | shared: {len(shared)} | cmu_only: {len(cmu_only)} | stanford_only: {len(stf_only)} | zero: {zero}")
top = sorted(stats.items(), key=lambda kv: -kv[1]["freq_score"])
for tid, s in top[:20]:
    print(f"{tid:22} all={s['freq_score']:5} cmu={s['by_course']['cmu']['freq_score']:5} stf={s['by_course']['stanford']['freq_score']:5} courses={s['courses']}")
