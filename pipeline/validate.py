"""Check writer output: every term has an entry, links resolve, fields present, no long slide quotes."""
import json, glob, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
from terms_seed import TERMS  # noqa
ids = {t[0] for t in TERMS}
KEYS = ["id", "hover_zh", "hover_en", "explain_zh", "explain_en", "analogy_zh", "analogy_en", "precise_zh", "precise_en",
        "example_zh", "example_en", "pm_zh", "pm_en", "pitfall_zh", "pitfall_en", "level", "confidence", "source_refs", "note"]
LINK = re.compile(r"\[\[([^|\]]+)\|[^\]]+\]\]")
problems, got = [], {}
for f in sorted(glob.glob(f"{ROOT}/build/glossary/*.json")):
    for e in json.load(open(f)):
        got[e["id"]] = os.path.basename(f)
        miss = [k for k in KEYS if k not in e]
        if miss: problems.append(f"{e['id']}: missing {miss}")
        for k, v in e.items():
            if isinstance(v, str):
                for m in LINK.findall(v):
                    if m not in ids: problems.append(f"{e['id']}.{k}: bad link {m}")
print("glossary entries", len(got), "/", len(ids), "missing:", sorted(ids - set(got)))
# slide-overlap check: flag notes points sharing a 12-word run with slide text
pages = json.load(open(f"{ROOT}/build/lecture_pages.json"))
for f in sorted(glob.glob(f"{ROOT}/build/notes/*.json")):
    n = json.load(open(f)); code = n["code"]
    src = " ".join(re.sub(r"\s+", " ", p["t"].lower()) for p in pages.get(code, []))
    for s in n["sections"]:
        for p in s.get("points_en", []):
            for m in LINK.findall(p):
                if m not in ids: problems.append(f"notes {code}: bad link {m}")
            words = re.sub(r"\[\[[^|]+\|([^\]]+)\]\]", r"\1", p).lower().split()
            for i in range(len(words) - 11):
                if " ".join(words[i:i + 12]) in src:
                    problems.append(f"notes {code}: 12-word overlap: {' '.join(words[i:i+12])}"); break
        for p in s.get("points_zh", []):
            for m in LINK.findall(p):
                if m not in ids: problems.append(f"notes {code}: bad link {m}")
    for k in n.get("key_terms", []):
        if k not in ids: problems.append(f"notes {code}: bad key_term {k}")
print("notes", len(glob.glob(f"{ROOT}/build/notes/*.json")))
print("\n".join(problems) or "no problems")

# ---- extended checks: overlap on all English prose, and unsupported numbers ----
allsrc = " ".join(re.sub(r"\s+", " ", p["t"].lower()) for ps in pages.values() for p in ps)
ax = json.load(open(f"{ROOT}/raw/arxiv.json"))
axsrc = " ".join((m["title"] + " " + m["abstract"]).lower() for m in ax.values())
NUM = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?%?|\d{1,3}(?:,\d{3})+)(?![\w])")
def strip(s): return re.sub(r"\[\[[^|]+\|([^\]]+)\]\]", r"\1", s)
def overlap(s, src, n=10):
    w = strip(s).lower().split()
    for i in range(len(w) - n + 1):
        if " ".join(w[i:i + n]) in src: return " ".join(w[i:i + n])
flags = []
def scan(label, text, src):
    o = overlap(text, src)
    if o: flags.append(f"OVERLAP {label}: {o}")
    for m in NUM.findall(strip(text)):
        v = m.rstrip("%")
        if (len(v.replace(".", "")) >= 2 or "." in v or m.endswith("%")) and not re.fullmatch(r"(19|20)\d\d", v):
            if v not in src and v not in axsrc: flags.append(f"NUMBER {label}: {m}")
for f in sorted(glob.glob(f"{ROOT}/build/glossary/*.json")):
    for e in json.load(open(f)):
        for k, v in e.items():
            if k.endswith("_en") and isinstance(v, str): scan(f"{e['id']}.{k}", v, allsrc)
for f in sorted(glob.glob(f"{ROOT}/build/notes/*.json")):
    n = json.load(open(f)); src = " ".join(re.sub(r"\s+", " ", p["t"].lower()) for p in pages.get(n["code"], []))
    for k in ["tldr_en", "why_en", "watch_en"]: scan(f"notes {n['code']}.{k}", n.get(k, ""), src)
    for q in n.get("check_en", []): scan(f"notes {n['code']}.check", q, src)
    for s in n["sections"]:
        for p in s.get("points_en", []): scan(f"notes {n['code']}.point", p, src)
print(len(flags), "flags"); print("\n".join(flags))
