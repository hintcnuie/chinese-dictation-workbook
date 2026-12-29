# -*- coding: utf-8 -*-
"""四年级上册古诗文默写纸生成器。

读取 `小学语文古诗文默写.json`，生成与语文词语听写页同风格的 A4 田字格默写页：
- 按单元分页，按「课文 → 语文园地」顺序排列；
- 诗题、作者、标点预印，每个汉字留一个 14mm 田字格；
- 每个单元末尾保留两行「错字汇总」；
- 末尾另出家长批改对照的答案页（独立 HTML）。
"""
import html
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "小学语文古诗文默写.json")
OUT_HTML = os.path.join(BASE, "古诗词默写_四上.html")
OUT_ANSWER_HTML = os.path.join(BASE, "古诗词默写_答案_四上.html")

CELL_MM = 14          # 田字格边长，沿用词语听写页 15mm 的近似尺寸
PUNCT_MM = 5          # 标点占位宽度
MAX_WIDTH_MM = 188    # 正文可用宽度 190mm，留 2mm 余量
PUNCT_CHARS = set("，。；：？！、“”‘’（）《》〈〉—…·,.;:?!()[]{}—-")

# 2026—2027 学年统编版四年级上册（新教材）目录课次范围。
UNIT_LESSON_RANGE = {
    1: (1, 3),
    2: (4, 7),
    3: (8, 10),
    4: (11, 14),
    5: (15, 16),
    6: (17, 19),
    7: (20, 23),
    8: (24, 27),
}


def esc(s):
    return html.escape(s, quote=False)


def is_punct(ch):
    return ch in PUNCT_CHARS


def count_chars(s):
    return sum(1 for ch in s if not is_punct(ch) and not ch.isspace())


def text_width_mm(s):
    return sum(PUNCT_MM if is_punct(ch) else CELL_MM for ch in s if not ch.isspace())


def tokenize_clauses(text):
    """按中文句内标点切成小句；引号内不拆行，收尾引号/右括号粘在前一小句末尾。"""
    clauses = []
    i = 0
    n = len(text)
    while i < n:
        j = i
        depth = 0
        while j < n:
            ch = text[j]
            if ch == "“":
                depth += 1
            elif ch == "”":
                depth = max(0, depth - 1)
                if depth == 0:
                    j += 1
                    while j < n and text[j] in "，。；：？！":
                        j += 1
                    break
            elif ch in "，。；：？！" and depth == 0:
                j += 1
                while j < n and text[j] in "”’）》":
                    j += 1
                break
            j += 1
        clauses.append(text[i:j])
        i = j
    return clauses


def wrap_text(text, max_chars):
    """按标点小句贪心折行：每行不超过 max_chars 个汉字且宽度不超过 188mm。"""
    clauses = tokenize_clauses(text)
    rows = []
    cur = ""
    for clause in clauses:
        candidate = cur + clause
        if cur and (count_chars(candidate) > max_chars or text_width_mm(candidate) > MAX_WIDTH_MM):
            rows.append(cur)
            cur = clause
        else:
            cur = candidate
    if cur:
        rows.append(cur)
    # 极长无标点小句兜底：按宽度硬切
    final = []
    for row in rows:
        if text_width_mm(row) <= MAX_WIDTH_MM:
            final.append(row)
            continue
        piece = ""
        for ch in row:
            if piece and text_width_mm(piece + ch) > MAX_WIDTH_MM:
                final.append(piece)
                piece = ch
            else:
                piece += ch
        if piece:
            final.append(piece)
    return final


def section_heading(sec):
    label = sec.get("label", "")
    title = sec.get("title")
    subtitle = sec.get("subtitle")
    if sec.get("type") == "lesson" and title:
        return f"{label}：{title}"
    if subtitle:
        return f"{label} · {subtitle}"
    return label


def render_verse(row):
    pieces = []
    for ch in row:
        if ch.isspace():
            continue
        if is_punct(ch):
            pieces.append(f'<span class="punct">{esc(ch)}</span>')
        else:
            pieces.append(f'<span class="cell"></span>')
    return f'<div class="verse">{"".join(pieces)}</div>'


def render_item(item):
    kind = item["kind"]
    if kind == "poem":
        title = esc(item["title"])
        author = esc(item.get("author", ""))
        tag = item.get("tag")
        tag_html = f'<span class="tag">{esc(tag)}</span>' if tag else ""
        head = (
            f'<div class="item-head"><span class="item-title">{title}</span>'
            f'<span class="item-author">{author}</span>{tag_html}</div>'
        )
        verses = "".join(render_verse(line) for line in item["lines"])
        return f'<div class="item">{head}{verses}</div>'

    if kind == "prose":
        rows = wrap_text(item["text"], max_chars=12)
        verses = "".join(render_verse(row) for row in rows)
        return f'<div class="item">{verses}</div>'

    if kind == "saying":
        rows = wrap_text(item["text"], max_chars=10)
        verses = "".join(render_verse(row) for row in rows)
        source = item.get("source")
        src_html = f'<div class="source">{esc(source)}</div>' if source else ""
        return f'<div class="item saying">{verses}{src_html}</div>'

    raise ValueError(f"未知 item.kind: {kind}")


def validate(data):
    errors = []
    units = data.get("units", [])
    if [u.get("unit") for u in units] != list(range(1, 9)):
        errors.append("单元必须是 1..8 顺序")
    total_sections = 0
    total_items = 0
    total_chars = 0
    for u in units:
        unum = u["unit"]
        lo, hi = UNIT_LESSON_RANGE[unum]
        prev_lesson = 0
        seen_yuandi = False
        for sec in u.get("sections", []):
            total_sections += 1
            if sec.get("type") == "lesson":
                ln = sec.get("lesson_num")
                if ln is None or not (lo <= ln <= hi):
                    errors.append(f"第{unum}单元课次 {ln} 不在 {lo}-{hi} 范围内")
                if seen_yuandi:
                    errors.append(f"第{unum}单元语文园地应放在本单元最后")
                if ln is not None and ln < prev_lesson:
                    errors.append(f"第{unum}单元课次顺序错误: {ln} < {prev_lesson}")
                prev_lesson = ln or prev_lesson
            elif sec.get("type") == "yuandi":
                seen_yuandi = True
            else:
                errors.append(f"未知 section.type: {sec.get('type')}")
            items = sec.get("items", [])
            if not items:
                errors.append(f"{u['unit_name']} {sec.get('label')} 没有默写条目")
            for item in items:
                total_items += 1
                kind = item.get("kind")
                if kind == "poem":
                    if not item.get("title") or not item.get("lines"):
                        errors.append(f"古诗缺少标题或诗句: {item}")
                    for line in item.get("lines", []):
                        if count_chars(line) not in (5, 7):
                            errors.append(f"诗句字数异常({count_chars(line)}字): {item.get('title')} / {line}")
                        if text_width_mm(line) > MAX_WIDTH_MM:
                            errors.append(f"诗句过宽: {line}")
                        total_chars += count_chars(line)
                elif kind == "prose":
                    total_chars += count_chars(item.get("text", ""))
                    if not item.get("text"):
                        errors.append(f"文言文缺少正文: {item}")
                    for row in wrap_text(item.get("text", ""), 12):
                        if text_width_mm(row) > MAX_WIDTH_MM:
                            errors.append(f"文言文行过宽: {row}")
                elif kind == "saying":
                    total_chars += count_chars(item.get("text", ""))
                    if not item.get("text"):
                        errors.append(f"日积月累缺少正文: {item}")
                    for row in wrap_text(item.get("text", ""), 10):
                        if text_width_mm(row) > MAX_WIDTH_MM:
                            errors.append(f"日积月累行过宽: {row}")
                else:
                    errors.append(f"未知 kind: {kind}")
    if not any(not u.get("sections") for u in units):
        errors.append("第五单元应为空（习作单元）")
    for u in units:
        if u["unit"] == 5 and u.get("sections"):
            errors.append("第五单元为习作单元，不应有默写内容")
    if data.get("total_sections") != total_sections:
        errors.append(f"total_sections {data.get('total_sections')} != {total_sections}")
    if data.get("total_items") != total_items:
        errors.append(f"total_items {data.get('total_items')} != {total_items}")
    return errors, total_sections, total_items, total_chars


def build_paper(data, total_chars):
    pages = []
    for u in data["units"]:
        if not u.get("sections"):
            continue
        sections_html = []
        for sec in u["sections"]:
            items_html = "".join(render_item(item) for item in sec.get("items", []))
            block = f'<div class="section-title">{esc(section_heading(sec))}</div>{items_html}'
            # 多条日积月累（谚语/名言/成语）整体不拆页，避免孤零零一行落在上一页
            if any(it.get("kind") == "saying" for it in sec.get("items", [])):
                block = f'<div class="sayings-block">{block}</div>'
            sections_html.append(block)
        guide = ""
        if u["unit"] == 1:
            guide = (
                '<div class="guide">先背诵，再在田字格中默写；题目、作者和标点已印好。'
                '不会写的字先空着，写完对照答案，把错字记到“错字汇总”；第五单元为习作单元，无默写内容。</div>'
            )
        mistakes = (
            '<div class="mistakes">'
            '<div class="mistakes-title">错字汇总</div>'
            '<div class="mistake-line"></div>'
            '<div class="mistake-line"></div>'
            '</div>'
        )
        pages.append(
            f'<section class="page">'
            f'<div class="head"><h1>{esc(u["unit_name"])} 古诗文默写</h1>'
            f'<div class="meta">'
            f'<span class="field">姓名：<span class="line name-line"></span></span>'
            f'<span class="field">用时：<span class="line time-line"></span></span>'
            f'<span class="field">成绩：<span class="line score-line"></span></span>'
            f'</div></div>'
            f'{guide}{"".join(sections_html)}{mistakes}</section>'
        )
    return "\n".join(pages)


PAPER_CSS = """
  @page { size: A4 portrait; margin: 10mm 10mm 9mm; }
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; }
  body { font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "SimSun", sans-serif;
         color: #111; background: #e9ecef; padding: 14px 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  .toolbar { max-width: 190mm; margin: 0 auto 12px; display: flex; justify-content: flex-end; }
  .btn { padding: 7px 18px; border: 0; border-radius: 6px; background: #4a90d9; color: #fff; font-size: 14px; cursor: pointer; }
  .page { width: 190mm; min-height: 278mm; margin: 0 auto 14px; background: #fff; padding: 0;
          page-break-after: always; break-after: page; }
  .page:last-child { page-break-after: auto; break-after: auto; }
  .head h1 { text-align: center; font-size: 20pt; font-weight: 800; letter-spacing: 2px; margin: 0 0 1.4mm; }
  .meta { display: flex; justify-content: space-between; align-items: flex-end; font-size: 11.5pt; margin: 0 0 2.2mm; gap: 5mm; }
  .field { display: inline-flex; align-items: flex-end; gap: 1.2mm; white-space: nowrap; }
  .line { display: inline-block; border-bottom: 1px solid #222; height: 4.6mm; }
  .name-line { width: 46mm; } .time-line { width: 25mm; } .score-line { width: 25mm; }
  .guide { font-size: 9.2pt; line-height: 1.5; color: #555; margin: 0 0 2.4mm; padding: 1.2mm 2.4mm;
           background: #f4f8fc; border-left: 1mm solid #9bbbd8; border-radius: 1.5mm; }
  .section-title { font-size: 12.5pt; font-weight: 700; margin: 3.6mm 0 0.8mm 0; padding-left: 2mm;
                   border-left: 1.2mm solid #4a90d9; break-after: avoid; page-break-after: avoid; }
  .section-title:first-of-type { margin-top: 2.4mm; }
  .sayings-block { break-inside: avoid; page-break-inside: avoid; }
  .item { break-inside: avoid; page-break-inside: avoid; margin-bottom: 2.2mm; }
  .item-head { display: flex; align-items: baseline; gap: 2mm; margin: 0 0 1.1mm 0.6mm; break-after: avoid; page-break-after: avoid; }
  .item-title { font-size: 12.5pt; font-weight: 700; letter-spacing: 0.5px; }
  .item-author { font-size: 10pt; color: #333; }
  .tag { font-size: 8.5pt; color: #a45100; background: #fff6ea; border: 0.3mm solid #e2b27a;
         border-radius: 1.4mm; padding: 0.2mm 1.5mm; margin-left: 1mm; }
  .verse { display: flex; align-items: center; white-space: nowrap; margin: 0 0 1.9mm 0; }
  .cell { width: 14mm; height: 14mm; border: 0.3mm solid #333; position: relative; flex: none; background: #fff; }
  .cell + .cell { margin-left: -0.3mm; }
  .cell::before { content: ""; position: absolute; left: 0; right: 0; top: 50%; border-top: 0.25mm dashed #c9c9c9; }
  .cell::after { content: ""; position: absolute; top: 0; bottom: 0; left: 50%; border-left: 0.25mm dashed #c9c9c9; }
  .punct { width: 5mm; flex: none; text-align: center; font-size: 15pt; line-height: 14mm; color: #222;
           font-family: "Songti SC", "SimSun", "STSong", serif; }
  .source { text-align: right; font-size: 9.5pt; color: #333; margin: -0.4mm 3mm 1.6mm 0; }
  .saying { margin-bottom: 0.6mm; }
  .mistakes { margin-top: 1.6mm; break-inside: avoid; page-break-inside: avoid; }
  .mistakes-title { font-size: 11.5pt; font-weight: 700; margin: 1.2mm 0 1.2mm; padding-left: 2mm;
                    border-left: 1.2mm solid #e08a3c; break-after: avoid; page-break-after: avoid; }
  .mistake-line { border-bottom: 1px solid #333; height: 9.6mm; margin-bottom: 2.6mm; }
  @media print {
    body { background: #fff; padding: 0; }
    .toolbar { display: none !important; }
    .page { margin: 0; width: auto; min-height: auto; }
  }
"""


def build_answer(data, total_sections, total_items, total_chars):
    blocks = []
    for u in data["units"]:
        if not u.get("sections"):
            continue
        secs = []
        for sec in u["sections"]:
            items_html = []
            for item in sec.get("items", []):
                kind = item["kind"]
                if kind == "poem":
                    author = f'<span class="ans-author">{esc(item.get("author", ""))}</span>'
                    tag = f'<span class="ans-tag">{esc(item["tag"])}</span>' if item.get("tag") else ""
                    lines = "".join(f'<div class="ans-line">{esc(line)}</div>' for line in item["lines"])
                    items_html.append(
                        f'<div class="ans-item"><div class="ans-item-title">{esc(item["title"])} {author}{tag}</div>'
                        f'<div class="ans-poem">{lines}</div></div>'
                    )
                elif kind == "prose":
                    items_html.append(
                        f'<div class="ans-item"><div class="ans-text">{esc(item["text"])}</div></div>'
                    )
                elif kind == "saying":
                    source = f'<span class="ans-source">{esc(item["source"])}</span>' if item.get("source") else ""
                    items_html.append(
                        f'<div class="ans-item ans-saying"><span class="ans-text">{esc(item["text"])}</span>{source}</div>'
                    )
            secs.append(
                f'<div class="ans-sec"><div class="ans-label">{esc(section_heading(sec))}</div>'
                f'{"".join(items_html)}</div>'
            )
        blocks.append(
            f'<div class="ans-unit"><div class="ans-unit-title">{esc(u["unit_name"])}</div>{"".join(secs)}</div>'
        )
    return (
        '<section class="answer-page">'
        '<div class="ans-head"><h1>古诗文默写答案（家长批改对照）</h1>'
        f'<div class="ans-sub">四年级上册 · 共 {total_sections} 个小节 / {total_items} 条默写内容 / {total_chars} 个汉字</div>'
        '<div class="ans-sub">第五单元为习作单元，无古诗文及日积月累默写内容。</div></div>'
        f'{"".join(blocks)}'
        '</section>'
    )


ANSWER_CSS = """
  @page { size: A4 portrait; margin: 10mm 11mm 9mm; }
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; }
  body { font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "SimSun", sans-serif;
         color: #111; background: #e9ecef; padding: 14px 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  .toolbar { max-width: 188mm; margin: 0 auto 12px; display: flex; justify-content: flex-end; }
  .btn { padding: 7px 18px; border: 0; border-radius: 6px; background: #4a90d9; color: #fff; font-size: 14px; cursor: pointer; }
  .answer-page { width: 188mm; margin: 0 auto; background: #fff; padding: 0; }
  .ans-head h1 { text-align: center; font-size: 19pt; font-weight: 800; margin: 0 0 1.2mm; }
  .ans-sub { text-align: center; font-size: 9.5pt; color: #555; margin: 0 0 0.6mm; }
  .ans-unit { margin-top: 2.6mm; }
  .ans-unit-title { font-size: 13pt; font-weight: 700; color: #2c5f8a; border-left: 1.2mm solid #4a90d9;
                    padding-left: 2mm; margin: 2.4mm 0 1.2mm; break-after: avoid; page-break-after: avoid; }
  .ans-sec { margin: 0 0 1.6mm 1.4mm; break-inside: avoid; page-break-inside: avoid; }
  .ans-label { font-size: 10.5pt; font-weight: 700; color: #444; margin: 0 0 0.5mm; break-after: avoid; page-break-after: avoid; }
  .ans-item { font-size: 11pt; line-height: 1.72; margin: 0 0 1.4mm 1.4mm; break-inside: avoid; page-break-inside: avoid; }
  .ans-item-title { font-size: 11.5pt; font-weight: 700; margin-bottom: 0.3mm; }
  .ans-author { font-size: 9.5pt; font-weight: 400; color: #444; margin-left: 1.2mm; }
  .ans-tag { font-size: 8.5pt; font-weight: 400; color: #a45100; background: #fff6ea; border: 0.3mm solid #e2b27a;
             border-radius: 1.2mm; padding: 0.1mm 1.4mm; margin-left: 1.2mm; }
  .ans-poem { margin-left: 1mm; }
  .ans-line { line-height: 1.62; }
  .ans-text { line-height: 1.72; }
  .ans-saying { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 0.7mm; }
  .ans-source { color: #444; font-size: 10pt; margin-left: 4mm; white-space: nowrap; }
  @media print {
    body { background: #fff; padding: 0; }
    .toolbar { display: none !important; }
    .answer-page { margin: 0; width: auto; }
  }
"""


def wrap_page(title, css, body):
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<style>{css}</style>
</head>
<body>
<div class="toolbar"><button class="btn" onclick="window.print()">打印 / 保存为 PDF</button></div>
{body}
</body>
</html>
"""


def main():
    with open(DATA, encoding="utf-8") as f:
        data = json.load(f)
    errors, total_sections, total_items, total_chars = validate(data)
    if errors:
        print("校验失败：", file=sys.stderr)
        for e in errors:
            print(" -", e, file=sys.stderr)
        sys.exit(1)

    paper_body = build_paper(data, total_chars)
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(wrap_page("四年级上册 古诗文默写纸（A4 可打印）", PAPER_CSS, paper_body))
    answer_body = build_answer(data, total_sections, total_items, total_chars)
    with open(OUT_ANSWER_HTML, "w", encoding="utf-8") as f:
        f.write(wrap_page("四年级上册 古诗文默写答案（家长批改对照）", ANSWER_CSS, answer_body))
    print(f"单元: 8（第五单元无内容）；小节: {total_sections}；条目: {total_items}；汉字: {total_chars}")
    print("已写出：", OUT_HTML)
    print("已写出：", OUT_ANSWER_HTML)


if __name__ == "__main__":
    main()
