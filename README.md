# Agent Atlas

CMU 11-768《AI Agents》（2026 秋）的非官方伴读网站，适合边看课程视频边用。

**在线访问：** https://baily-zhang.github.io/agent-atlas/

[English below](#english)

## 功能

- **跟课：** 每讲都有原创笔记，术语以 wiki 方式高亮。
  - 鼠标停在术语上看一句话解释，点击在右侧看中文、英文或双语的详细解释。
  - 幻灯片和视频可以在页内看，点每节的页码可以直接跳到对应的那一页幻灯片。
- **笔记：** 每讲一个笔记本，也可以给术语单独记笔记，能插入视频时间点，全部可以导出为 Markdown。
- **观看记录：** 每讲的观看进度，可以从上次的位置继续，并保留最近的观看记录。
- **星图：** 165 个术语的 3D 知识图谱，按模块聚成星座，可以按模块、课程或学习状态筛选。
- **排行：** 高频词云和可排序的表格，课件里数出来的频率和编辑打的重要度分开显示。
- **矩阵：** 「术语 × 课程」热力图，一眼看出每个概念主要在哪一讲出现。
- **我的：** 每个术语分三档：还没懂 / 看过了 / 能讲回，另有抽卡复习。

三种浅色版式：书页、轨迹、卡片。三种语言模式：中文、双语、English。每个页面右上角的 ? 按钮会说明这一页怎么用。

学习进度和笔记只保存在你自己的浏览器里（localStorage），不会上传到任何地方。

## 版权与来源

- 课程幻灯片和录像的版权归讲者所有。本站不复制它们，只嵌入或链接 cmu-agents.com 上的官方 PDF 和 YouTube 视频。
- 笔记和术语解释是依据课件、由 AI 辅助写成的原创改写，不是官方内容，可能有错，请以课程原件为准。
- 论文标题和摘要来自 arXiv，其元数据采用 CC0 协议。
- 详见 [`NOTICE`](NOTICE)。如果你是权利人，希望修改任何内容，请提 issue。

## 自己构建

需要 Python 3 和 [uv](https://docs.astral.sh/uv/)。

```bash
make crawl            # 在本地抓取课程资料到 raw/（已在 .gitignore 中，不会提交）
make corpus           # 统计每一页幻灯片里出现的术语
PUBLIC=1 make site    # 重新生成 public_site/
make serve PORT=8817  # 本地预览
```

## 许可

- 代码：MIT。
- `build/glossary` 和 `build/notes` 中的原创解释文字：CC BY 4.0。

---

## English

An unofficial study companion for CMU 11-768 **AI Agents** (Fall 2026), meant to stay open while you watch the lectures.

- Original notes for each lecture, with hoverable bilingual term explanations.
- Slides and videos open inside the page.
- Per-lecture notes with Markdown export, and watch history with resume links.
- A 3D knowledge graph, a frequency ranking, and a terms × lectures matrix.
- Explain-back progress tracking. Everything is stored in your browser only.

Slides and recordings belong to the instructors and are linked or embedded, never copied. The notes are AI-assisted paraphrases and are not official. Code is MIT; the original explanatory text is CC BY 4.0.
