"""Parse Stanford CS329Z schedule HTML into raw/stanford/schedule.json."""
import html
import json
import re
import sys


def strip_tags(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def extract_links(fragment):
    out = []
    for m in re.finditer(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', fragment, re.S):
        out.append((html.unescape(m.group(1)), strip_tags(m.group(2))))
    return out


def parse_schedule(html_text):
    tbody = re.search(r"<tbody[^>]*>(.*?)</tbody>", html_text, re.S)
    if not tbody:
        raise RuntimeError("Could not find <tbody> in CS329Z HTML")
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", tbody.group(1), re.S)
    out = []
    cur_theme = None
    lec_num = 0
    off_num = 0
    for r in rows:
        tds = re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)
        if len(tds) < 4:
            continue
        date = strip_tags(tds[1])
        info = tds[2]
        mat = tds[3]

        m_theme = re.search(r'<span class="theme-tag">(.*?)</span>', info, re.S)
        if m_theme:
            cur_theme = strip_tags(m_theme.group(1))

        m_title = re.search(r'<span class="lec-title">(.*?)</span>', info, re.S)
        title = strip_tags(m_title.group(1)) if m_title else strip_tags(info)

        m_desc = re.search(r'<span class="lec-desc">(.*?)</span>', info, re.S)
        desc = strip_tags(m_desc.group(1)) if m_desc else None

        # guest speakers if any
        guest_links = []
        m_guest = re.search(r'<span class="guest-info">(.*?)</span>', info, re.S)
        if m_guest:
            guest_links = [lbl for _, lbl in extract_links(m_guest.group(1))]
            if not guest_links:
                gtxt = strip_tags(m_guest.group(1))
                if gtxt:
                    guest_links = [gtxt]

        slides_url, video_url, code_url = None, None, None
        m_sl = re.search(r'<span class="slides-link">(.*?)</span>', info, re.S)
        if m_sl:
            for url, lbl in extract_links(m_sl.group(1)):
                lo = lbl.lower()
                if "slide" in lo or url.endswith(".pdf"):
                    slides_url = url
                elif "video" in lo or "youtu" in url:
                    video_url = url
                elif "code" in lo:
                    code_url = url

        # Readings vs additional readings
        readings, references = [], []
        m_more = re.search(r'<details class="more-readings">(.*?)</details>', mat, re.S)
        main_mat = mat[: m_more.start()] if m_more else mat
        for url, lbl in extract_links(main_mat):
            readings.append({"label": lbl, "url": url})
        if m_more:
            for url, lbl in extract_links(m_more.group(1)):
                references.append({"label": lbl, "url": url})
        if code_url:
            references.insert(0, {"label": "Lecture Code / Demo", "url": code_url})

        is_off = not slides_url and not video_url
        if is_off:
            off_num += 1
            code = f"z0{off_num}" if off_num < 10 else f"z0{off_num}"
            code = f"zoff{off_num}"
        else:
            lec_num += 1
            code = f"z{lec_num}"

        item = {
            "code": code,
            "course": "stanford",
            "date": date,
            "title": re.sub(r"^📺\s*", "", title).strip(),
            "module": cur_theme or "Course",
            "slides": {"label": f"Lecture {lec_num} slides", "url": slides_url} if slides_url else None,
            "recording": {"label": f"Lecture {lec_num} recording", "url": video_url} if video_url else None,
            "lecturer": {"name": ", ".join(guest_links)} if guest_links else {"name": "Diyi Yang, Michael Ryan, John Yang"},
            "description": desc,
            "readings": readings,
            "references": references,
            "off": is_off,
        }
        out.append(item)
    return out


if __name__ == "__main__":
    src = sys.argv[1]
    dst = sys.argv[2]
    data = parse_schedule(open(src, encoding="utf-8").read())
    json.dump(data, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"Extracted {len(data)} rows ({sum(1 for x in data if not x['off'])} lectures, {sum(1 for x in data if x['slides'])} with slides, {sum(1 for x in data if x['recording'])} with video)")
