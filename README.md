# Agent Atlas

An unofficial study companion for CMU 11-768 **AI Agents** (Fall 2026), meant to stay open while you watch the lectures.

**Live site:** https://baily-zhang.github.io/agent-atlas/

[中文说明](#中文)

## Features

- **Follow a lecture:** original notes for every lecture, with key terms highlighted like a wiki.
  - Hover a term for a one-line explanation. Click it for the full entry in English, Chinese or both: plain version, analogy, precise definition, a real agent example and a common pitfall.
  - Slides and videos play inside the page. Click a section's page number and the slides jump to that page.
- **Notes:** a notebook per lecture plus per-term notes. Insert video timestamps and export everything to Markdown.
- **Watch history:** progress per lecture, saved every time you pause the in-page player. Resume where you left off, with colored progress tiers and a recent-sessions log.
- **Galaxy:** a 3D knowledge graph of 165 terms, grouped into one constellation per module. Filter by module, lecture or learning status.
- **Rank:** a frequency word cloud and a sortable table. Frequency counted from the slides is shown separately from editorial importance.
- **Matrix:** a terms × lectures heatmap that shows where each idea is taught.
- **Me:** track each term as not yet / seen / can explain, and review with flashcards.

Three light themes (Book, Trace, Card) and three language modes (English, bilingual, 中文). The **?** button at the top right of each page explains how to use it.

Your progress and notes are stored only in your own browser (localStorage). Nothing is uploaded.

## Copyright and sources

- Slides and lecture recordings belong to the instructors. This site does not copy them; it embeds or links the official PDFs on cmu-agents.com and the YouTube videos.
- The notes and term explanations are original, AI-assisted paraphrases based on the slides. They are not official and may contain mistakes; the course materials are the authority.
- Paper titles and abstracts come from arXiv, whose metadata is CC0.
- See [`NOTICE`](NOTICE). If you are a rights holder and want anything changed, please open an issue.

## Build it yourself

Requires Python 3 and [uv](https://docs.astral.sh/uv/).

```bash
make crawl            # fetch course materials locally into raw/ (git-ignored, never committed)
make corpus           # count term occurrences on every slide
PUBLIC=1 make site    # regenerate public_site/
make serve PORT=8817  # preview locally
```

## License

- Code: MIT.
- Original explanatory text in `build/glossary` and `build/notes`: CC BY 4.0.

---

## 中文

CMU 11-768《AI Agents》（2026 秋）的非官方伴读网站，适合边看课程视频边用。

**在线访问：** https://baily-zhang.github.io/agent-atlas/

### 功能

- **跟课：** 每讲都有原创笔记，术语以 wiki 方式高亮。
  - 鼠标停在术语上看一句话解释，点击在右侧看中文、英文或双语的详细解释：通俗版、比喻、精确定义、真实 agent 例子和常见误区。
  - 幻灯片和视频可以在页内看，点每节的页码可以直接跳到对应的那一页幻灯片。
- **笔记：** 每讲一个笔记本，也可以给术语单独记笔记，能插入视频时间点，全部可以导出为 Markdown。
- **观看记录：** 每讲的观看进度，页内播放时每次暂停都会自动保存。可以从上次的位置继续，用颜色区分进度阶段，并保留最近的观看记录。
- **星图：** 165 个术语的 3D 知识图谱，按模块聚成星座，可以按模块、课程或学习状态筛选。
- **排行：** 高频词云和可排序的表格，课件里数出来的频率和编辑打的重要度分开显示。
- **矩阵：** 「术语 × 课程」热力图，一眼看出每个概念主要在哪一讲出现。
- **我的：** 每个术语分三档：还没懂 / 看过了 / 能讲回，另有抽卡复习。

三种浅色版式：书页、轨迹、卡片。三种语言模式：English、双语、中文。每个页面右上角的 **?** 按钮会说明这一页怎么用。

学习进度和笔记只保存在你自己的浏览器里（localStorage），不会上传到任何地方。

### 版权与来源

- 课程幻灯片和录像的版权归讲者所有。本站不复制它们，只嵌入或链接 cmu-agents.com 上的官方 PDF 和 YouTube 视频。
- 笔记和术语解释是依据课件、由 AI 辅助写成的原创改写，不是官方内容，可能有错，请以课程原件为准。
- 论文标题和摘要来自 arXiv，其元数据采用 CC0 协议。
- 详见 [`NOTICE`](NOTICE)。如果你是权利人，希望修改任何内容，请提 issue。

### 自己构建

需要 Python 3 和 [uv](https://docs.astral.sh/uv/)。

```bash
make crawl            # 在本地抓取课程资料到 raw/（已在 .gitignore 中，不会提交）
make corpus           # 统计每一页幻灯片里出现的术语
PUBLIC=1 make site    # 重新生成 public_site/
make serve PORT=8817  # 本地预览
```

### 许可

- 代码：MIT。
- `build/glossary` 和 `build/notes` 中的原创解释文字：CC BY 4.0。
