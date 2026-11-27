# Agent Atlas

A study companion for CMU 11-768 **AI Agents** (Fall 2026), meant to stay open while you watch the lectures. It is unofficial.

[中文说明在下方](#中文)

## What it does

- **Lectures:** original notes for each lecture, with wiki-style term highlights.
  - Hover a term for a one-line explanation. Click it for a side panel in Chinese, English or both.
  - Slides and videos open inside the page, and each section jumps to its slide.
- **Notes:** one notebook per lecture plus per-term notes. You can insert timestamps. Export everything as Markdown.
- **Watch history:** progress per lecture, with resume links and a log of recent sessions.
- **Galaxy:** a 3D knowledge graph of 165 terms, grouped into one constellation per module. Filter by module, lecture or what you still need to learn.
- **Rank:** a word cloud of the most frequent terms, plus a sortable table. Measured slide frequency and editorial importance are separate columns.
- **Matrix:** a terms × lectures heatmap showing where each idea is taught.
- **Progress:** each term moves through *not yet / seen / can explain*. Includes flashcards.

Three light reading styles (Book, Trace, Card) and three language modes (中文, both, English).

Progress and notes are stored in **your own browser** (localStorage). Nothing is sent anywhere.

## Copyright and sources

- Course slides and recordings belong to the instructors. This site does not copy them. It embeds or links the official PDF on cmu-agents.com and the videos on YouTube.
- The notes and term explanations are original, AI-assisted paraphrases grounded in the slides. They are not official and may contain mistakes; the course materials are authoritative.
- Paper titles and abstracts come from arXiv. Their metadata is CC0.
- See [`NOTICE`](NOTICE). If you are a rights holder and want something changed, please open an issue.

## Rebuild

Requirements: Python 3 and [uv](https://docs.astral.sh/uv/).

```bash
make crawl            # local crawl into raw/ (git-ignored, never committed)
make corpus           # term counts per slide page
PUBLIC=1 make site    # rebuild public_site/
make serve PORT=8817  # preview
```

## Licence

- Code: MIT.
- Original explanatory text in `build/glossary` and `build/notes`: CC BY 4.0.

---

## 中文

一个非官方的 CMU 11-768《AI Agents》课程伴读网站，适合边看课程视频边用。

- **跟课：** 每讲都有原创笔记，术语以 wiki 方式高亮。
  - 鼠标停在术语上看一句话解释，点击在右侧看中、英或双语的详细解释。
  - 幻灯片和视频都能在页内打开，点每节的页码可以直接跳到对应的那一页幻灯片。
- **笔记：** 每讲一个笔记本，也可以给术语单独记笔记，能插入视频时间点，全部可以导出为 Markdown。
- **观看记录：** 每讲的进度，可以从上次看到的位置继续，并保留最近的观看记录。
- **星图：** 165 个术语的 3D 知识图谱，按模块聚成星座，可以按模块、课程或学习状态筛选。
- **排行和矩阵：** 高频词云、可排序的重要性排行，以及「术语 × 课程」热力图。
- **我的：** 每个术语分三档：还没懂 / 看过了 / 能讲回，另有抽卡复习。

学习进度和笔记只保存在你自己的浏览器里，不会上传。

课程幻灯片和录像的版权归讲者所有，本站只做嵌入和链接，不做复制；笔记和解释为 AI 辅助的原创改写，以课程原件为准。
