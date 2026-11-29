"""Assemble shippable data and the two page editions.

Reads   raw/schedule.json, raw/arxiv.json, raw/subs/*.json3 (optional), build/stats.json,
        build/glossary/*.json, build/notes/*.json, pipeline/terms_seed.py
Writes  site/index.html + site/data/*.json      (self-hosted edition, YouTube can embed)
        artifact/index.html + artifact/data/*    (claude.ai artifact edition, same data)

Nothing written here contains slide text or caption text: only our own prose, counts,
page numbers, links, and arXiv metadata (CC0).
"""
import json, os, re, sys, glob, datetime, shutil, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
from terms_seed import TERMS, MODULES  # noqa


def compile_alias(a):  # same rule as build_corpus.py
    if a.startswith("="):
        return re.compile(r"(?<![A-Za-z0-9])" + re.escape(a[1:]) + r"(?![A-Za-z0-9])")
    return re.compile(r"(?<![A-Za-z0-9])" + re.escape(a).replace(r"\ ", r"[\s\-]+") + r"(?![A-Za-z0-9])", re.I)

SITE = "https://www.cmu-agents.com"
sched = json.load(open(f"{ROOT}/raw/schedule.json"))
arxiv = json.load(open(f"{ROOT}/raw/arxiv.json"))
st = json.load(open(f"{ROOT}/build/stats.json"))
stats, cooc_raw = st["stats"], st["cooc"]
npages = {l["code"]: l["n_raw"] for l in st["lectures"]}

gloss = {}
for f in sorted(glob.glob(f"{ROOT}/build/glossary/*.json")):
    for e in json.load(open(f)):
        gloss[e["id"]] = e
notes = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob(f"{ROOT}/build/notes/*.json")}
if os.environ.get("PUBLIC") == "1":
    for f in glob.glob(f"{ROOT}/build/public/glossary_*.json"):
        for tid, ch in json.load(open(f)).items():
            if tid in gloss: gloss[tid].update(ch)
    for f in glob.glob(f"{ROOT}/build/public/notes_*.json"):
        for code, ch in json.load(open(f)).items():
            if code not in notes: continue
            secs = ch.pop("sections", {})
            notes[code].update(ch)
            for idx, sch in secs.items():
                notes[code]["sections"][int(idx)].update(sch)
    for n in notes.values():
        for sec in n["sections"]:
            sec["points_zh"] = [x.replace("对你的启示：", "启示：").replace("对你的启示", "启示") for x in sec["points_zh"]]
            sec["points_en"] = [x.replace("For you: ", "Takeaway: ").replace("For you:", "Takeaway:") for x in sec["points_en"]]

# optional per-lecture study dates for a private edition
try:
    from private_meta import PLAN, PERSONAL  # personal data, never exported
except ImportError:
    PLAN, PERSONAL = {}, []
PUBLIC = os.environ.get("PUBLIC") == "1"
if PUBLIC:
    PLAN, PERSONAL = {}, []


DUR = {"UwfjzyLnvMg": 4073, "jXChFB4JSyw": 3442, "AiwCCvFW1uE": 4539, "6zigF2a-2Pw": 4523, "S8v-dR4s29M": 4514, "1BWeH1oOM7k": 4729,
       "jwGluLrrqjQ": 4466, "O3HSU0AoILc": 3899, "paAcPaaYZGM": 4666, "nKUBrXFQBUM": 4345, "jKx7_fOZRzg": 4095, "dwR6NP9nI-8": 3987,
       "Mbonnq-PUGM": 3251, "VAzZkT68h2Q": 4160}
TITLE_ZH = {
    "1a": "课程总览：什么是 Agent？", "1b": "Agent 能力 1：工具调用", "2a": "Agent 能力 2：长上下文 Agent 的上下文管理",
    "2b": "Agent 能力 3：技能与记忆", "3a": "Agent 能力 4：规划、任务拆解与多 Agent 协作", "3b": "领域 1：编程 Agent",
    "4a": "电脑操作 Agent", "4b": "训练 1：监督微调（SFT）", "5a": "训练 2：强化学习基础", "5b": "领域 3：深度研究 Agent",
    "6a": "训练 3：进阶强化学习算法", "6b": "训练 4：强化学习系统", "7a": "安全 1：Agent 安全", "7b": "框架 1：OpenHands",
    "8a": "秋假，停课", "8b": "秋假，停课", "9a": "框架 2：编排与监控", "9b": "安全 2：可观测性与监控",
    "10a": "Agent 与未来的工作", "10b": "交互 1：多 Agent 交互", "11a": "校历假日，停课", "11b": "项目答疑时间",
    "12a": "交互 2：人与 Agent 的交互", "12b": "搜索 1：重排序与评论家模型", "13a": "搜索 2：树搜索", "13b": "如何信任你的 AI Agent",
    "14a": "构建编程 Agent 的经验", "14b": "感恩节，停课", "15a": "期末海报展示", "15b": "期末海报展示"}
MODULE_ZH = {"Introduction and Agent Capabilities": "导论与 Agent 能力", "Domains": "应用领域", "Training Methods": "训练方法",
             "Agent Safety": "Agent 安全", "Agent Frameworks": "Agent 框架", "Frameworks and Safety": "框架与安全",
             "Interaction": "交互", "Search and Inference": "搜索与推理", "Advanced Topics": "进阶专题"}


def arxiv_id(url):
    m = re.search(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})", url or "")
    return m.group(1) if m and m.group(1) in arxiv else None


lectures, recno = [], 0
for l in sched:
    rec = l.get("recording")
    vid = rec["url"].split("v=")[1].split("&")[0] if rec else None
    if vid:
        recno += 1
    off = not l.get("slides") and not rec and not l.get("lecturer")
    lectures.append({
        "code": l["code"], "date": l["date"], "title": l["title"], "title_zh": TITLE_ZH.get(l["code"], l["title"]),
        "module": l.get("module"), "module_zh": MODULE_ZH.get(l.get("module"), l.get("module")), "dur": DUR.get(vid) if vid else None,
        "lecturer": (l.get("lecturer") or {}).get("name"),
        "slides": SITE + l["slides"]["url"] if l.get("slides") else None,
        "video": vid, "plan": PLAN.get(recno) if vid else None,
        "npages": npages.get(l["code"]), "milestone": l.get("milestone"), "description": l.get("description"),
        "readings": [{"label": r["label"], "url": r["url"], "arxiv": arxiv_id(r["url"])} for r in l.get("readings", [])],
        "references": [{"label": r["label"], "url": r["url"], "arxiv": arxiv_id(r["url"])} for r in l.get("references", [])],
        "notes": notes.get(l["code"]), "off": off,
    })
vid_of = {l["code"]: l["video"] for l in lectures}

# caption timestamps (only positions; caption text is never shipped)
ts = collections.defaultdict(list)
for f in glob.glob(f"{ROOT}/raw/subs/*.en.json3"):
    code = os.path.basename(f).split(".")[0]
    ev = json.load(open(f)).get("events", [])
    segs = [(e["tStartMs"] // 1000, "".join(s.get("utf8", "") for s in e.get("segs", []))) for e in ev if e.get("segs")]
    for t in TERMS:
        ms = [compile_alias(a) for a in t[3]]
        last = -999
        hits = 0
        for sec, txt in segs:
            if sec - last > 90 and any(m.search(txt) for m in ms):
                ts[t[0]].append([code, sec]); last = sec; hits += 1
                if hits >= 6:
                    break

# co-occurrence: top neighbours per term
nb = collections.defaultdict(list)
for a, b, n in cooc_raw:
    nb[a].append((n, b)); nb[b].append((n, a))
keep_edges, seen = [], set()
for tid, lst in nb.items():
    for n, o in sorted(lst, reverse=True)[:3]:   # cap: top-3 co-occurrence edges per node
        k = tuple(sorted((tid, o)))
        if k not in seen and n >= 3:
            seen.add(k); keep_edges.append([k[0], k[1], n])


def term_papers(t):
    names = [a.lstrip("=") for a in t[3] if a.lstrip("=")[:1].isupper() and len(a.lstrip("=")) > 3] + [t[1].split(" (")[0]]
    out = []
    for aid, m in arxiv.items():
        if any(re.search(r"\b" + re.escape(n) + r"\b", m["title"], re.I) for n in names):
            out.append(aid)
    return out[:4]


terms = []
for t in TERMS:
    s = stats[t[0]]
    terms.append({
        "id": t[0], "en": t[1], "zh": t[2], "aliases": [a.lstrip("=") for a in t[3]], "module": t[4], "kind": t[5], "imp": t[6], "related": t[7],
        "stats": {"mentions": s["mentions"], "lectures": s["lectures"], "freq_score": s["freq_score"],
                  "per": {c: {"pages": v["pages"], "share": v["share"]} for c, v in s["per"].items()}},
        "co": [o for n, o in sorted(nb.get(t[0], []), reverse=True)[:6]],
        "papers": term_papers(t), "g": gloss.get(t[0]), "ts": ts.get(t[0], []),
    })

used_papers = {r["arxiv"] for l in lectures for r in l["readings"] + l["references"] if r["arxiv"]} | {p for t in terms for p in t["papers"]}
papers = {k: {"title": v["title"], "abstract": v["abstract"], "year": v["year"]} for k, v in arxiv.items() if k in used_papers}

NOTICE = ["非官方学习伴读，与卡内基梅隆大学及课程讲者无隶属关系。幻灯片和录像版权归原作者，本站只做链接；笔记和解释是 AI 根据课件改写的原创内容，可能有错，请以课程原件为准。论文标题与摘要来自 arXiv（CC0）。",
          "Unofficial study companion, not affiliated with Carnegie Mellon University or the instructors. Slides and recordings belong to their authors and are only linked. Notes and explanations are original AI-written paraphrases and may contain errors; the course materials are authoritative. Paper titles and abstracts come from arXiv (CC0)."]
meta = {"modules": MODULES, "cooc": keep_edges, "personal": PERSONAL, "notice": NOTICE,
        "built": "" if PUBLIC else datetime.date.today().isoformat(), "source": SITE}


PUBLIC_LABELS = []  # src/app.html in this repo already uses the public labels


def write_edition(out, wrap, edition=None):
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(f"{out}/data")
    for name, obj in [("terms", terms), ("lectures", lectures), ("meta", meta), ("papers", papers)]:
        json.dump(obj, open(f"{out}/data/{name}.json", "w"), ensure_ascii=False, separators=(",", ":"))
    body = open(f"{ROOT}/src/app.html").read()
    if edition == "public":
        for x, y in PUBLIC_LABELS:
            body = body.replace(x, y)
    if edition:
        body = body.replace('<script src="https://cdn.jsdelivr.net', '<script>window.ATLAS_EDITION = "%s";</script>\n<script src="https://cdn.jsdelivr.net' % edition, 1)
    if wrap:
        body = '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><style>[hidden]{display:none!important}</style></head><body>\n' + body + "\n</body></html>\n"
    open(f"{out}/index.html", "w").write(body)


if PUBLIC:
    write_edition(f"{ROOT}/public_site", True, "public")
else:
    write_edition(f"{ROOT}/site", True)
    write_edition(f"{ROOT}/artifact", False, "artifact")
print("terms", len(terms), "with glossary", sum(1 for t in terms if t["g"]), "| lectures with notes", sum(1 for l in lectures if l["notes"]),
      "| papers", len(papers), "| edges", len(keep_edges), "| caption ts terms", len(ts))
for f in glob.glob(f"{ROOT}/" + ("public_site" if PUBLIC else "site") + "/data/*.json"):
    print(os.path.basename(f), os.path.getsize(f) // 1024, "KB")
