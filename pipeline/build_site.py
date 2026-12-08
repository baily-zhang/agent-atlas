"""Assemble shippable multi-course data (CMU 11-768 + Stanford CS329Z) and page editions.

Reads   raw/schedule.json, raw/stanford/schedule.json, raw/stanford/durations.json,
        raw/arxiv.json, raw/subs/*.json3 (optional), build/stats.json,
        build/glossary/*.json, build/notes/*.json, pipeline/terms_seed.py
Writes  site/index.html + site/data/*.json      (self-hosted edition, YouTube can embed)
        artifact/index.html + artifact/data/*    (claude.ai artifact edition, same data)
        public_site/index.html + public_site/data/* (when PUBLIC=1)

Nothing written here contains slide text or caption text: only our own prose, counts,
page numbers, links, and arXiv metadata (CC0).
"""
import collections
import datetime
import glob
import json
import math
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
from terms_seed import TERMS, MODULES  # noqa


def compile_alias(a):  # same rule as build_corpus.py
    if a.startswith("="):
        return re.compile(r"(?<![A-Za-z0-9])" + re.escape(a[1:]) + r"(?![A-Za-z0-9])")
    return re.compile(r"(?<![A-Za-z0-9])" + re.escape(a).replace(r"\ ", r"[\s\-]+") + r"(?![A-Za-z0-9])", re.I)


def yt_id(url):
    if not url:
        return None
    m = re.search(r"(?:youtu\.be/|v=)([A-Za-z0-9_-]{11})", url)
    return m.group(1) if m else None


CMU_SITE = "https://www.cmu-agents.com"
STANFORD_SITE = "https://cs329z.stanford.edu"

COURSES_META = [
    {
        "id": "cmu",
        "short": "CMU 11-768",
        "name_zh": "CMU 11-768：AI Agents",
        "name_en": "CMU 11-768: AI Agents",
        "term_zh": "2026 秋 · Neubig & Fried",
        "term_en": "Fall 2026 · Neubig & Fried",
        "focus_zh": "底层供给视角：Harness、评测、SFT/RL 训练与系统",
        "focus_en": "Supply-side: harness, eval, SFT/RL training & systems",
        "source": CMU_SITE,
        "default_lec": "1a",
    },
    {
        "id": "stanford",
        "short": "Stanford CS329Z",
        "name_zh": "Stanford CS329Z：Engineering AI Agents",
        "name_en": "Stanford CS329Z: Engineering AI Agents",
        "term_zh": "2026 秋 · Yang, Ryan & Yang",
        "term_en": "Fall 2026 · Yang, Ryan & Yang",
        "focus_zh": "应用工程视角：复合 AI 系统、RAG、编排、数据与评测",
        "focus_en": "Applied engineering: compound AI, RAG, orchestration, data & evals",
        "source": STANFORD_SITE,
        "default_lec": "z1",
    },
]

sched_cmu = json.load(open(f"{ROOT}/raw/schedule.json"))
sched_stf = (
    json.load(open(f"{ROOT}/raw/stanford/schedule.json"))
    if os.path.exists(f"{ROOT}/raw/stanford/schedule.json")
    else []
)
stf_dur = (
    json.load(open(f"{ROOT}/raw/stanford/durations.json"))
    if os.path.exists(f"{ROOT}/raw/stanford/durations.json")
    else {}
)
arxiv = json.load(open(f"{ROOT}/raw/arxiv.json"))
st = json.load(open(f"{ROOT}/build/stats.json"))
stats, cooc_raw = st["stats"], st["cooc"]
cooc_by_course_raw = st.get("cooc_by_course", {})
npages = {l["code"]: l["n_raw"] for l in st["lectures"]}

gloss = {}
for f in sorted(glob.glob(f"{ROOT}/build/glossary/*.json")):
    for e in json.load(open(f)):
        gloss[e["id"]] = e
notes = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob(f"{ROOT}/build/notes/*.json")}

if os.environ.get("PUBLIC") == "1":
    for f in glob.glob(f"{ROOT}/build/public/glossary_*.json"):
        for tid, ch in json.load(open(f)).items():
            if tid in gloss:
                gloss[tid].update(ch)
    for f in glob.glob(f"{ROOT}/build/public/notes_*.json"):
        for code, ch in json.load(open(f)).items():
            if code not in notes:
                continue
            secs = ch.pop("sections", {})
            notes[code].update(ch)
            for idx, sch in secs.items():
                notes[code]["sections"][int(idx)].update(sch)
    for n in notes.values():
        for sec in n["sections"]:
            sec["points_zh"] = [x.replace("对你的启示：", "启示：").replace("对你的启示", "启示") for x in sec["points_zh"]]
            sec["points_en"] = [x.replace("For you: ", "Takeaway: ").replace("For you:", "Takeaway:") for x in sec["points_en"]]

try:
    from private_meta import PLAN, PERSONAL  # personal data, never exported
except ImportError:
    PLAN, PERSONAL = {}, []
PUBLIC = os.environ.get("PUBLIC") == "1"
if PUBLIC:
    PLAN, PERSONAL = {}, []

DUR = {
    # CMU 11-768
    "UwfjzyLnvMg": 4073, "jXChFB4JSyw": 3442, "AiwCCvFW1uE": 4539, "6zigF2a-2Pw": 4523,
    "S8v-dR4s29M": 4514, "1BWeH1oOM7k": 4729, "jwGluLrrqjQ": 4466, "O3HSU0AoILc": 3899,
    "paAcPaaYZGM": 4666, "nKUBrXFQBUM": 4345, "jKx7_fOZRzg": 4095, "dwR6NP9nI-8": 3987,
    "Mbonnq-PUGM": 3251, "VAzZkT68h2Q": 4160,
    # Stanford CS329Z (merged from crawled durations)
    **stf_dur,
}

# Videos whose uploader disabled external embedding (playableInEmbed=false on YouTube)
NO_EMBED = {"DGI4vucR71w", "Vr1NzH8bT44"}

TITLE_ZH = {
    # CMU 11-768
    "1a": "课程总览：什么是 Agent？", "1b": "Agent 能力 1：工具调用", "2a": "Agent 能力 2：长上下文 Agent 的上下文管理",
    "2b": "Agent 能力 3：技能与记忆", "3a": "Agent 能力 4：规划、任务拆解与多 Agent 协作", "3b": "领域 1：编程 Agent",
    "4a": "电脑操作 Agent", "4b": "训练 1：监督微调（SFT）", "5a": "训练 2：强化学习基础", "5b": "领域 3：深度研究 Agent",
    "6a": "训练 3：进阶强化学习算法", "6b": "训练 4：强化学习系统", "7a": "安全 1：Agent 安全", "7b": "框架 1：OpenHands",
    "8a": "秋假，停课", "8b": "秋假，停课", "9a": "框架 2：编排与监控", "9b": "安全 2：可观测性与监控",
    "10a": "Agent 与未来的工作", "10b": "交互 1：多 Agent 交互", "11a": "校历假日，停课", "11b": "项目答疑时间",
    "12a": "交互 2：人与 Agent 的交互", "12b": "搜索 1：重排序与评论家模型", "13a": "搜索 2：树搜索", "13b": "如何信任你的 AI Agent",
    "14a": "构建编程 Agent 的经验", "14b": "感恩节，停课", "15a": "期末海报展示", "15b": "期末海报展示",
    # Stanford CS329Z
    "z1": "导论：什么是 Agent 系统？",
    "z2": "给构建者的 LLM 原理与上下文工程",
    "z3": "检索增强生成（RAG）全链路",
    "z4": "工具使用与函数调用",
    "z5": "框架与编排（DSPy、LangGraph、Temporal）",
    "z6": "Agent 设计模式与脚手架",
    "z7": "Agent 记忆架构",
    "z8": "多智能体系统",
    "z9": "优化：提示优化与权重训练",
    "z10": "客座讲座：Terminal-Bench",
    "z11": "Agent 需要什么样的数据？",
    "z12": "数据筛选与质量把控",
    "z13": "评测基础与基准设计",
    "z14": "吴恩达（Andrew Ng）炉边对谈",
    "z15": "LLM 当评委与评测基础设施",
    "z16": "客座讲座：SWE-bench",
    "z17": "Agent 安全与护栏",
    "z18": "编程与软件工程 Agent",
    "z19": "主动式与个人 Agent",
    "zoff1": "感恩节假期，停课",
    "zoff2": "感恩节假期，停课",
    "zoff3": "期末项目 Demo Day",
}

MODULE_ZH = {
    # CMU
    "Introduction and Agent Capabilities": "导论与 Agent 能力",
    "Domains": "应用领域",
    "Training Methods": "训练方法",
    "Agent Safety": "Agent 安全",
    "Agent Frameworks": "Agent 框架",
    "Frameworks and Safety": "框架与安全",
    "Interaction": "交互",
    "Search and Inference": "搜索与推理",
    "Advanced Topics": "进阶专题",
    # Stanford
    "Foundations & Landscape": "基础与全景",
    "Building Blocks": "核心积木",
    "Frameworks & Agent Design": "框架与 Agent 设计",
    "Memory & Multi-Agent Systems": "记忆与多智能体",
    "Optimization": "优化与调优",
    "Data for Agentic Systems": "Agent 数据工程",
    "Evaluation for Agentic Systems": "评测与基准",
    "Safety": "安全与护栏",
    "Coding Agents & Proactive Agents": "编程 Agent 与主动式 Agent",
    "Open Problems & Final Demos": "开放问题与项目展示",
}

# Editorial cross-course pair highlights: (cmu_code, stanford_code) -> (note_zh, note_en)
CURATED_OVERLAPS = {
    ("1a", "z1"): (
        "两门课的开篇总览：CMU 侧重 Harness 与模型训练的张力，Stanford 侧重复合 AI 系统与 Workflow vs. Agent 权衡。",
        "Both opening overviews: CMU frames harness vs. model training; Stanford frames compound AI systems and workflows vs. agents.",
    ),
    ("1b", "z4"): (
        "工具调用核心交集：CMU 深挖对话模板、受限解码与 OpenHands 调度，Stanford 串联 Toolformer / Gorilla / MCP 与 BFCL / τ-bench。",
        "Core tool-use overlap: CMU dives into chat templates and OpenHands dispatch; Stanford spans Toolformer, Gorilla, MCP, BFCL & τ-bench.",
    ),
    ("2a", "z2"): (
        "长上下文与 LLM 底层交集：CMU 聚焦上下文平方增长、KV 缓存与压缩，Stanford 串联解码策略、线性注意力、受限解码与上下文工程。",
        "LLM internals & context overlap: CMU focuses on quadratic growth, KV cache & compaction; Stanford covers decoding, structured I/O & context engineering.",
    ),
    ("2a", "z6"): (
        "上下文管理工程交集：两课都讲事件流、压缩（Compaction）、观察遮罩与脚手架设计。",
        "Context management overlap: both cover event logs, compaction, observation masking and harness patterns.",
    ),
    ("2b", "z7"): (
        "记忆架构核心交集：CMU 侧重 Skills、AGENTS.md 与 ReasoningBank，Stanford 系统拆解四种记忆类型、MemGPT 分层与遗忘/隐私难题。",
        "Memory overlap: CMU stresses skills, AGENTS.md and ReasoningBank; Stanford organizes working/episodic/semantic/procedural memory & MemGPT.",
    ),
    ("3a", "z8"): (
        "多智能体与规划交集：CMU 聚焦任务拆解、依赖图与子 Agent，Stanford 聚焦 Orchestrator/Swarm 拓扑、Handoff、A2A、任务账本与 worktree 隔离。",
        "Multi-agent overlap: CMU focuses on decomposition & sub-agents; Stanford covers orchestrator/swarm topologies, handoffs, A2A, ledgers & worktrees.",
    ),
    ("3b", "z18"): (
        "编程 Agent 核心交集：两课都剖析 SWE-agent、Claude Code、OpenHands 架构与 SWE-bench；CMU 附带后训练与代码数据，Stanford 结合 4-tuple 评测视角。",
        "Coding-agent overlap: both analyze SWE-agent, Claude Code, OpenHands and SWE-bench; CMU adds code SFT/RL while Stanford applies the 4-tuple eval lens.",
    ),
    ("3b", "z16"): (
        "SWE-bench 深度交集：CMU 3b 讲编程 Agent 与 SWE-bench 实践，Stanford z16 由 SWE-bench 原作者复盘其演进与未来。",
        "SWE-bench overlap: CMU 3b covers coding agents & SWE-bench; Stanford z16 features SWE-bench's creators on its evolution and future.",
    ),
    ("4b", "z9"): (
        "优化与训练交集：CMU 4b 专攻 SFT 轨迹与蒸馏，Stanford z9 横向对比何时该做提示/上下文优化（DSPy/MIPROv2/GEPA）vs. 权重优化（SFT/RL/同策略蒸馏）。",
        "Training vs. prompt optimization: CMU 4b focuses on SFT & distillation; Stanford z9 compares context optimization (DSPy/GEPA) against weight optimization (SFT/RL).",
    ),
    ("5a", "z9"): (
        "强化学习交集：CMU 5a/6a 深入策略梯度、PPO、GRPO 与多轮 RL，Stanford z9 从工程权衡角度把 RL 放进整体优化决策框架。",
        "RL overlap: CMU 5a/6a go deep on policy gradients, PPO & GRPO; Stanford z9 places RL in an engineering trade-off framework alongside prompt optimization.",
    ),
    ("5b", "z3"): (
        "检索与 RAG 交集：CMU 5b 聚焦深度研究 Agent 与推理检索（AgentIR/DR Tulu），Stanford z3 完整梳理分块、BM25/DPR/ColBERT 混合检索到 Agentic RAG。",
        "Retrieval & RAG overlap: CMU 5b covers deep research & reasoning-aware retrieval; Stanford z3 builds the full RAG stack from chunking & ColBERT to agentic RAG.",
    ),
    ("7a", "z17"): (
        "安全与护栏核心交集：两课都讲提示词注入、越狱、沙箱与权限模型，Stanford z17 进一步补充隐私、责任界定与输出护栏。",
        "Core safety overlap: both cover prompt injection, red-teaming, sandboxing and permissions; Stanford z17 adds privacy, output guardrails and liability.",
    ),
    ("7b", "z5"): (
        "框架与脚手架交集：CMU 7b 精讲 OpenHands 架构，Stanford z5 横评 DSPy、LangGraph、mini-SWE-agent、OpenHands、Pi 与 Temporal 持久化编排。",
        "Frameworks & harnesses overlap: CMU 7b deep-dives OpenHands; Stanford z5 compares DSPy, LangGraph, mini-SWE-agent, OpenHands, Pi and Temporal.",
    ),
    ("9a", "z5"): (
        "编排与可观测交集：两课都以 LangGraph 和可观测工具为例，CMU 9a 结合 Docent/Terminal-Bench 回归排查，Stanford z5 补充 DSPy 与 Temporal。",
        "Orchestration & observability overlap: both teach LangGraph and tracing tools; CMU 9a adds behavioral trace analysis while Stanford z5 adds DSPy & Temporal.",
    ),
    ("9a", "z10"): (
        "Terminal-Bench 交集：CMU 9a 用 Terminal-Bench 演示回归轨迹排查，Stanford z10 由 Terminal-Bench 联合创始人亲授终端评测设计。",
        "Terminal-Bench overlap: CMU 9a investigates a Terminal-Bench regression via traces; Stanford z10 features its co-creators on terminal benchmark design.",
    ),
    ("12a", "z19"): (
        "人机交互与主动式 Agent 核心交集：两课都讲混合主动（Mixed-Initiative）、从被动到主动及 GUM 用户建模，Stanford z19 补充下一步动作预测与 OpenClaw。",
        "Proactive & HAI overlap: both cover mixed-initiative design and GUM user modeling; Stanford z19 expands into Next Action Prediction and personal proactive agents.",
    ),
    ("13b", "z13"): (
        "评测与可信度交集：CMU 13b 探讨基准可信度与 pass^k，Stanford z13 系统拆解评测 4-tuple 框架（请求、环境、停止条件、评分器）与好基准的标准。",
        "Evaluation overlap: CMU 13b examines benchmark trust & reliability; Stanford z13 formalizes the 4-tuple framework (request, env, stopping criteria, scorer).",
    ),
    ("13b", "z15"): (
        "LLM 评委与评测基建交集：CMU 13b 关注可靠性与一致性，Stanford z15 专讲三类评分器、评委偏见、成对 vs. 单点评测及 pass@k vs. pass^k。",
        "Judge & eval infra overlap: CMU 13b covers reliability; Stanford z15 details grader types, judge biases, pairwise vs. pointwise eval and pass@k vs. pass^k.",
    ),
    ("4b", "z11"): (
        "Agent 数据交集：CMU 4b 讲合成轨迹与 SFT，Stanford z11 系统梳理轨迹/示范/反馈数据、数据飞轮与人机交互采数。",
        "Agent data overlap: CMU 4b covers synthetic trajectories for SFT; Stanford z11 maps traces, demonstrations, feedback and data flywheels.",
    ),
    ("4b", "z12"): (
        "数据筛选交集：CMU 4b 讲拒绝采样与过滤，Stanford z12 专讲高信息量数据筛选、小而准靶向基准与标注质检。",
        "Data selection overlap: CMU 4b covers rejection sampling & filtering; Stanford z12 covers maximally informative selection, tiny benchmarks and annotation QA.",
    ),
    ("10b", "z8"): (
        "多 Agent 协作交集：CMU 10b 探讨多 Agent 博弈、通信与实验结论，Stanford z8 侧重工程编排拓扑与失败模式。",
        "Multi-agent overlap: CMU 10b studies multi-agent communication and interaction; Stanford z8 focuses on engineering topologies and failure modes.",
    ),
    ("14a", "z18"): (
        "编程 Agent 实战经验交集：两课都从一线实战复盘编程 Agent 脚手架与工程取舍。",
        "Coding-agent lessons overlap: both distill hands-on lessons from building production coding-agent scaffolds.",
    ),
}


def arxiv_id(url):
    m = re.search(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})", url or "")
    return m.group(1) if m and m.group(1) in arxiv else None


def build_lectures():
    out = []
    recno = 0
    for l in sched_cmu:
        rec = l.get("recording")
        vid = yt_id(rec["url"]) if rec else None
        if vid:
            recno += 1
        off = not l.get("slides") and not rec and not l.get("lecturer")
        slides_url = None
        if l.get("slides"):
            u = l["slides"]["url"]
            slides_url = u if u.startswith("http") else CMU_SITE + u
        out.append({
            "course": "cmu",
            "code": l["code"],
            "date": l["date"],
            "title": l["title"],
            "title_zh": TITLE_ZH.get(l["code"], l["title"]),
            "module": l.get("module"),
            "module_zh": MODULE_ZH.get(l.get("module"), l.get("module")),
            "dur": DUR.get(vid) if vid else None,
            "lecturer": (l.get("lecturer") or {}).get("name"),
            "slides": slides_url,
            "video": vid,
            "plan": PLAN.get(recno) if vid else None,
            "npages": npages.get(l["code"]),
            "milestone": l.get("milestone"),
            "description": l.get("description"),
            "readings": [{"label": r["label"], "url": r["url"], "arxiv": arxiv_id(r["url"])} for r in l.get("readings", [])],
            "references": [{"label": r["label"], "url": r["url"], "arxiv": arxiv_id(r["url"])} for r in l.get("references", [])],
            "notes": notes.get(l["code"]),
            "off": off,
        })

    for l in sched_stf:
        rec = l.get("recording")
        vid = yt_id(rec["url"]) if rec else None
        off = bool(l.get("off")) or (not l.get("slides") and not rec)
        slides_url = l["slides"]["url"] if l.get("slides") else None
        out.append({
            "course": "stanford",
            "code": l["code"],
            "date": l["date"],
            "title": l["title"],
            "title_zh": TITLE_ZH.get(l["code"], l["title"]),
            "module": l.get("module"),
            "module_zh": MODULE_ZH.get(l.get("module"), l.get("module")),
            "dur": DUR.get(vid) if vid else None,
            "lecturer": (l.get("lecturer") or {}).get("name"),
            "slides": slides_url,
            "video": vid,
            **({"no_embed": True} if vid in NO_EMBED else {}),
            "plan": None,
            "npages": npages.get(l["code"]),
            "milestone": None,
            "description": l.get("description"),
            "readings": [{"label": r["label"], "url": r["url"], "arxiv": arxiv_id(r["url"])} for r in l.get("readings", [])],
            "references": [{"label": r["label"], "url": r["url"], "arxiv": arxiv_id(r["url"])} for r in l.get("references", [])],
            "notes": notes.get(l["code"]),
            "off": off,
        })
    return out


lectures = build_lectures()
by_code = {l["code"]: l for l in lectures}

# Also record term mentions inside notes so video-only talks & note links participate in course membership
LINK_RE = re.compile(r"\[\[([a-z0-9-]+)\|[^\]]+\]\]")
note_terms_by_lec = {}
term_courses_from_notes = collections.defaultdict(set)
for l in lectures:
    n = l.get("notes")
    if not n:
        continue
    bag = set(n.get("key_terms") or [])
    for k in ("tldr_zh", "tldr_en", "why_zh", "why_en", "watch_zh", "watch_en"):
        bag.update(LINK_RE.findall(n.get(k) or ""))
    for sec in n.get("sections", []):
        for p in (sec.get("points_zh") or []) + (sec.get("points_en") or []):
            bag.update(LINK_RE.findall(p))
    note_terms_by_lec[l["code"]] = bag
    for tid in bag:
        term_courses_from_notes[tid].add(l["course"])


# Compute cross-course lecture overlaps
GENERIC_STOP = {"agent", "llm", "action", "environment", "prompt", "token", "cost"}


def lec_term_weights(lec):
    code = lec["code"]
    w = {}
    for t in TERMS:
        tid = t[0]
        if tid in GENERIC_STOP:
            continue
        p = stats[tid]["per"].get(code)
        if p:
            w[tid] = p["share"] * (0.6 + 0.12 * t[6])
    n = lec.get("notes") or {}
    for idx, tid in enumerate(n.get("key_terms") or []):
        if tid not in GENERIC_STOP:
            w[tid] = max(w.get(tid, 0), 0.35 - idx * 0.02)
    for tid in note_terms_by_lec.get(code, set()):
        if tid not in GENERIC_STOP and tid not in w:
            w[tid] = 0.08
    return w


vec_of = {l["code"]: lec_term_weights(l) for l in lectures if not l["off"]}
papers_of = {
    l["code"]: {r["arxiv"] for r in (l["readings"] + l["references"]) if r["arxiv"]}
    for l in lectures
}


def compute_overlaps():
    by_course = {"cmu": [l for l in lectures if not l["off"] and l["course"] == "cmu"],
                 "stanford": [l for l in lectures if not l["off"] and l["course"] == "stanford"]}
    for l in lectures:
        if l["off"]:
            l["overlap"] = []
            continue
        other_cid = "stanford" if l["course"] == "cmu" else "cmu"
        v1 = vec_of.get(l["code"], {})
        n1 = math.sqrt(sum(x * x for x in v1.values())) or 1.0
        scored = []
        for o in by_course[other_cid]:
            pair_key = (l["code"], o["code"]) if l["course"] == "cmu" else (o["code"], l["code"])
            curated = CURATED_OVERLAPS.get(pair_key)
            v2 = vec_of.get(o["code"], {})
            n2 = math.sqrt(sum(x * x for x in v2.values())) or 1.0
            common = set(v1) & set(v2)
            dot = sum(v1[k] * v2[k] for k in common)
            cos = dot / (n1 * n2)
            sh_papers = sorted(papers_of.get(l["code"], set()) & papers_of.get(o["code"], set()))
            score = cos + 0.06 * len(sh_papers) + (0.65 if curated else 0.0)
            if not curated and (len(common) < 2 or score < 0.14):
                continue
            top_shared = sorted(common, key=lambda k: -(v1[k] + v2[k]))[:7]
            item = {
                "code": o["code"],
                "course": other_cid,
                "score": round(min(1.0, score), 2),
                "shared_terms": top_shared,
                "shared_papers": sh_papers[:4],
            }
            if curated:
                item["note_zh"], item["note_en"] = curated
            scored.append(item)
        scored.sort(key=lambda x: -x["score"])
        l["overlap"] = scored[:3]


compute_overlaps()

# caption timestamps (CMU subs if present; only positions, caption text is never shipped)
ts = collections.defaultdict(list)
for f in glob.glob(f"{ROOT}/raw/subs/*.en.json3"):
    code = os.path.basename(f).split(".")[0]
    if code not in by_code or not by_code[code].get("video"):
        continue
    ev = json.load(open(f)).get("events", [])
    segs = [
        (e["tStartMs"] // 1000, "".join(s.get("utf8", "") for s in e.get("segs", [])))
        for e in ev
        if e.get("segs")
    ]
    for t in TERMS:
        ms = [compile_alias(a) for a in t[3]]
        last = -999
        hits = 0
        for sec, txt in segs:
            if sec - last > 90 and any(m.search(txt) for m in ms):
                ts[t[0]].append([code, sec])
                last = sec
                hits += 1
                if hits >= 6:
                    break


def cap_edges(raw_edges):
    nb = collections.defaultdict(list)
    for a, b, n in raw_edges:
        nb[a].append((n, b))
        nb[b].append((n, a))
    keep, seen = [], set()
    for tid, lst in nb.items():
        for n, o in sorted(lst, reverse=True)[:3]:
            k = tuple(sorted((tid, o)))
            if k not in seen and n >= 3:
                seen.add(k)
                keep.append([k[0], k[1], n])
    return keep, nb


keep_edges, nb = cap_edges(cooc_raw)
cooc_by_course = {cid: cap_edges(cooc_by_course_raw.get(cid, []))[0] for cid in ("cmu", "stanford")}


def term_papers(t):
    names = [a.lstrip("=") for a in t[3] if a.lstrip("=")[:1].isupper() and len(a.lstrip("=")) > 3] + [
        t[1].split(" (")[0]
    ]
    out = []
    for aid, m in arxiv.items():
        if any(re.search(r"\b" + re.escape(n) + r"\b", m["title"], re.I) for n in names):
            out.append(aid)
    return out[:4]


terms = []
for t in TERMS:
    s = stats[t[0]]
    courses = sorted(set(s.get("courses", [])) | term_courses_from_notes.get(t[0], set()))
    terms.append({
        "id": t[0],
        "en": t[1],
        "zh": t[2],
        "aliases": [a.lstrip("=") for a in t[3]],
        "module": t[4],
        "kind": t[5],
        "imp": t[6],
        "related": t[7],
        "courses": courses,
        "stats": {
            "mentions": s["mentions"],
            "lectures": s["lectures"],
            "freq_score": s["freq_score"],
            "by_course": s.get("by_course", {}),
            "per": {c: {"pages": v["pages"], "share": v["share"]} for c, v in s["per"].items()},
        },
        "co": [o for n, o in sorted(nb.get(t[0], []), reverse=True)[:6]],
        "papers": term_papers(t),
        "g": gloss.get(t[0]),
        "ts": ts.get(t[0], []),
    })

used_papers = {r["arxiv"] for l in lectures for r in l["readings"] + l["references"] if r["arxiv"]} | {
    p for t in terms for p in t["papers"]
}
papers = {k: {"title": v["title"], "abstract": v["abstract"], "year": v["year"]} for k, v in arxiv.items() if k in used_papers}

NOTICE = [
    "非官方学习伴读，与卡内基梅隆大学（CMU 11-768）、斯坦福大学（CS329Z）及课程讲者均无隶属关系。幻灯片和录像版权归原作者，本站只做链接；笔记和解释是 AI 根据公开课件改写的原创内容，可能有错，请以课程原件为准。论文标题与摘要来自 arXiv（CC0）。",
    "Unofficial study companion, not affiliated with Carnegie Mellon University (11-768), Stanford University (CS329Z), or their instructors. Slides and recordings belong to their authors and are only linked. Notes and explanations are original AI-written paraphrases and may contain errors; the course materials are authoritative. Paper titles and abstracts come from arXiv (CC0).",
]

meta = {
    "courses": COURSES_META,
    "modules": MODULES,
    "cooc": keep_edges,
    "cooc_by_course": cooc_by_course,
    "personal": PERSONAL,
    "notice": NOTICE,
    "built": "" if PUBLIC else datetime.date.today().isoformat(),
    "source": CMU_SITE,
}


def write_edition(out, wrap, edition=None):
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(f"{out}/data")
    for name, obj in [("terms", terms), ("lectures", lectures), ("meta", meta), ("papers", papers)]:
        json.dump(obj, open(f"{out}/data/{name}.json", "w"), ensure_ascii=False, separators=(",", ":"))
    body = open(f"{ROOT}/src/app.html").read()
    if edition:
        body = body.replace(
            '<script src="https://cdn.jsdelivr.net',
            '<script>window.ATLAS_EDITION = "%s";</script>\n<script src="https://cdn.jsdelivr.net' % edition,
            1,
        )
    if wrap:
        body = (
            '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" '
            'content="width=device-width,initial-scale=1,viewport-fit=cover"><style>[hidden]{display:none!important}</style></head><body>\n'
            + body
            + "\n</body></html>\n"
        )
    open(f"{out}/index.html", "w").write(body)


if PUBLIC:
    write_edition(f"{ROOT}/public_site", True, "public")
else:
    write_edition(f"{ROOT}/site", True)
    write_edition(f"{ROOT}/artifact", False, "artifact")

shared_n = sum(1 for t in terms if len(t["courses"]) == 2)
cmu_notes = sum(1 for l in lectures if l["course"] == "cmu" and l["notes"])
stf_notes = sum(1 for l in lectures if l["course"] == "stanford" and l["notes"])
print(
    f"terms {len(terms)} (shared {shared_n}, glossary {sum(1 for t in terms if t['g'])}) | "
    f"notes: CMU {cmu_notes}, Stanford {stf_notes} | papers {len(papers)} | edges {len(keep_edges)}"
)
for f in glob.glob(f"{ROOT}/" + ("public_site" if PUBLIC else "site") + "/data/*.json"):
    print(os.path.basename(f), os.path.getsize(f) // 1024, "KB")
