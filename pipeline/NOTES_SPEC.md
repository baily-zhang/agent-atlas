# Lecture notes writer spec

You write original study notes for one or more lectures of CMU 11-768 "AI Agents" (Fall 2026). The notes go in an unofficial companion site that the reader keeps open while watching the lecture video.

Read `pipeline/WRITER_SPEC.md` first, for the reader profile, the teacher voice (the reader's own prompt) and the grounding rules. All of it applies here.

## Inputs

- `build/lecture_pages.json` is keyed by lecture code. Each value is a list of `{p: original PDF page number, t: slide text}`. Animation build frames are already merged.
- `build/lecture_meta.json` gives title, module, lecturer, readings and references.
- `build/term_index.txt` lists every glossary term as `id — English / 中文`.

All paths are relative to the repository root.

## Copyright rule (important)

The slides are the instructors' copyrighted work, with no licence granted. Your notes must be your own explanation, far shorter than the source:

- Never reproduce slide sentences, lists or tables.
- Paraphrase, and quote at most 8 words when unavoidable.
- No speaker jokes, no images described in detail, no code copied.

## Output

For each lecture, write `build/notes/<code>.json` with exactly this shape:

```json
{
  "code": "1a",
  "tldr_zh": "2–3 句：这节课讲了什么、核心结论",
  "tldr_en": "2–3 sentences",
  "why_zh": "对做、评测或使用 Agent 的人为什么重要，1–2 句，具体",
  "why_en": "same",
  "sections": [
    {
      "title_zh": "小节标题",
      "title_en": "Section title",
      "pages": [3, 9],
      "points_zh": ["3–6 条要点，每条 1–2 句，高中生能懂；用 [[term-id|显示文字]] 标出术语"],
      "points_en": ["same points in English with [[term-id|text]] links"]
    }
  ],
  "key_terms": ["up to 10 term ids most central to this lecture, most important first"],
  "check_zh": ["3 道『讲回』自测题：读者需要用自己的话讲出来的问题"],
  "check_en": ["same 3 questions"],
  "watch_zh": "看视频时的 1–2 条提示：哪里最值得暂停、哪里可以快进",
  "watch_en": "same"
}
```

Rules for the content:

- Use 6–10 sections that follow the slide order.
  - `pages` is the original PDF page range, taken from the `p` values, so the site can deep-link into the official PDF.
- Link liberally with `[[term-id|text]]`. Aim for 2–4 links per point, but only on real term mentions. Use ids exactly as they appear in `term_index.txt`.
  - In Chinese text, the display text can be Chinese: for example `[[context-window|上下文窗口]]`.
- Mark uncertainty instead of inventing.
  - For post-2025 systems and results, state only what the slide text shows.
  - Never invent numbers. A number that does appear on a slide may be cited briefly.
- Keep the Chinese natural, not translated-sounding. Keep the English natural too.

Write each file with the Write tool. Write valid JSON (UTF-8). Then reply with only the paths you wrote and any lecture where the slide text was too thin to write good notes.
