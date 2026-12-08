# Agent Atlas

An unofficial study companion for **CMU 11-768: AI Agents** (Fall 2026) and **Stanford CS329Z: Engineering AI Agents** (Fall 2026), meant to stay open while you watch the lectures.

**Live site:** https://baily-zhang.github.io/agent-atlas/

[中文说明](#中文)

## Features

- **Switch between two courses, share the overlap:** toggle between CMU 11-768 (21 lectures with notes, 14 recordings) and Stanford CS329Z (19 lectures with notes & recordings) at the top.
  - Every lecture shows a **Cross-course overlap** card linking directly to the matching lectures, shared papers, and shared key terms in the other course.
  - Term mastery status (`not yet / seen / can explain`) and per-term notes are shared across both courses.
- **Follow a lecture:** original notes for every lecture, with key terms highlighted like a wiki.
  - Hover a term for a one-line explanation. Click it for the full entry in English, Chinese or both: plain version, analogy, precise definition, a real agent example, a common pitfall, and every lecture across both courses where it appears.
  - Slides and videos play inside the page. Click a section's page number and the slides jump to that page.
- **Notes:** a notebook per lecture (grouped by course) plus shared per-term notes. Insert live video timestamps and export everything to Markdown.
- **Unified progress & watch history:** the sidebar progress card and **Progress** page summarize total lectures watched, total watch time, progress tiers, per-course breakdowns, shared terms mastered, and notes count — updating live as you pause the in-page player.
- **Galaxy:** a 3D knowledge graph of 185 terms (166 shared across both courses), grouped into one constellation per module. Filter by course scope (Both / Shared overlap / CMU / Stanford), module, lecture, or learning status.
- **Rank:** a frequency word cloud and a sortable table with course-scope switching (including **Shared overlap**). Frequency counted from the slides is shown separately from editorial importance.
- **Matrix:** a terms × lectures heatmap across both courses (red underline = CMU, green = Stanford) so you can see side by side where each course teaches the same concept.
- **Me (Progress):** track shared term mastery, combined & per-course watch history, and review with flashcards.

Three light themes (Book, Trace, Card) and three language modes (English, bilingual, 中文). The **?** button at the top right of each page explains how to use it.

Your progress and notes are stored only in your own browser (localStorage). Nothing is uploaded.

## Copyright and sources

- Slides and lecture recordings belong to the instructors. This site does not copy them; it embeds or links the official PDFs on `cmu-agents.com` / `web.stanford.edu/class/cs329z` and the official YouTube videos.
- The notes and term explanations are original, AI-assisted paraphrases based on the slides. They are not official and may contain mistakes; the course materials are the authority.
- Paper titles and abstracts come from arXiv, whose metadata is CC0.
- See [`NOTICE`](NOTICE). If you are a rights holder and want anything changed, please open an issue.

## Build it yourself

Requires Python 3 and [uv](https://docs.astral.sh/uv/).

```bash
make crawl            # fetch CMU & Stanford materials locally into raw/ (git-ignored, never committed)
make corpus           # count term occurrences across both courses
PUBLIC=1 make site    # regenerate public_site/
make serve PORT=8817  # preview locally
```

## License

- Code: MIT.
- Original explanatory text in `build/glossary` and `build/notes`: CC BY 4.0.

---

## 中文

**CMU 11-768《AI Agents》**（2026 秋）与 **Stanford CS329Z《Engineering AI Agents》**（2026 秋）的非官方双课伴读网站，适合边看课程视频边用。

**在线访问：** https://baily-zhang.github.io/agent-atlas/

### 功能

- **双课随时切换，交集内容共享：** 顶部一键在 CMU 11-768（21 讲笔记、14 讲录像）与 Stanford CS329Z（19 讲笔记与录像）之间切换。
  - 每讲内置**跨课交集卡片**，列出另一门课的对应讲次、共同论文与共享核心术语，点一下即可跨课直达对照。
  - 两门课共享同一套术语掌握状态（还没懂 / 看过了 / 能讲回）与术语笔记。
- **跟课：** 每讲都有原创笔记，术语以 wiki 方式高亮。
  - 鼠标停在术语上看一句话解释，点击在右侧看中文、英文或双语的详细解释：通俗版、比喻、精确定义、真实 agent 例子、常见误区，以及它在两门课各讲里的出现位置。
  - 幻灯片和视频可以在页内看，点每节的页码可以直接跳到对应的那一页幻灯片。
- **笔记：** 按课程分组的每讲笔记本，加跨课共享的术语笔记；支持插入当前视频时间点，一键导出全部 Markdown。
- **汇总进度与观看数据：** 左侧进度卡与「我的」页实时汇总两门课的总观看讲数、总观看时长、分档进度条、分课拆解条、已掌握术语与笔记数；页内播放每次暂停自动保存并刷新。
- **星图：** 185 个术语（其中 166 个为两课交集）的 3D 知识图谱，按模块聚成星座，可按课程范围（全部两课 / 两课交集 / CMU / Stanford）、模块、某一讲或学习状态筛选。
- **排行：** 高频词云和可排序表格，支持按两课交集或单课筛选；课件里数出来的频率和编辑打的重要度分开显示。
- **矩阵：** 覆盖两门课的「术语 × 课程」热力图（红底线 CMU、绿底线 Stanford），一眼对照同一概念在两门课分别落在哪几讲。
- **我的：** 追踪共享术语掌握、全部与分课观看记录，另有抽卡复习。

三种浅色版式：书页、轨迹、卡片。三种语言模式：English、双语、中文。每个页面右上角的 **?** 按钮会说明这一页怎么用。

学习进度和笔记只保存在你自己的浏览器里（localStorage），不会上传到任何地方。

### 版权与来源

- 课程幻灯片和录像的版权归各自讲者所有。本站不复制它们，只嵌入或链接 `cmu-agents.com`、`web.stanford.edu/class/cs329z` 上的官方 PDF 和官方 YouTube 视频。
- 笔记和术语解释是依据公开课件、由 AI 辅助写成的原创改写，不是官方内容，可能有错，请以课程原件为准。
- 论文标题和摘要来自 arXiv，其元数据采用 CC0 协议。
- 详见 [`NOTICE`](NOTICE)。如果你是权利人，希望修改任何内容，请提 issue。

### 自己构建

需要 Python 3 和 [uv](https://docs.astral.sh/uv/)。

```bash
make crawl            # 在本地抓取 CMU 与 Stanford 课程资料到 raw/（已在 .gitignore 中，不会提交）
make corpus           # 统计两门课每一页幻灯片里出现的术语
PUBLIC=1 make site    # 重新生成 public_site/
make serve PORT=8817  # 本地预览
```

### 许可

- 代码：MIT。
- `build/glossary` 和 `build/notes` 中的原创解释文字：CC BY 4.0。
