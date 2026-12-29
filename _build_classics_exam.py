# -*- coding: utf-8 -*-
"""四年级上册古诗文情境默写与重点字词生成器。

读取 `小学语文古诗文情境默写.json`，生成：
- 古诗词情境默写_四上.html
- 古诗词情境默写_答案_四上.html

题型：情境默写（田字格）、重点字词释义（加点词）、文言文断句、句子翻译、
语言运用（写话/改写）。按单元分页，每页带姓名/日期/用时/成绩栏。
"""
import copy
import html
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "小学语文古诗文情境默写.json")
OUT_HTML = os.path.join(BASE, "古诗词情境默写_四上.html")
OUT_ANSWER_HTML = os.path.join(BASE, "古诗词情境默写_答案_四上.html")

CELL_MM = 12.0       # 田字格边长
PUNCT_MM = 4.0       # 标点占位宽度
MAX_ROW_MM = 184.0   # 单行最大宽度（正文 190mm，留出左边距）
PUNCT_CHARS = set("，。；：？！、“”‘’（）《》〈〉—…·,.;:?!()[]{}—-")
CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳"
CN_NUM = ["零", "一", "二", "三", "四", "五", "六", "七", "八", "九", "十", "十一", "十二"]


def esc(s):
    return html.escape(str(s), quote=False)


def is_punct(ch):
    return ch in PUNCT_CHARS


def text_width_mm(s):
    return sum(PUNCT_MM if is_punct(ch) else CELL_MM for ch in s if not ch.isspace())


def circled(n):
    return CIRCLED[n - 1] if 1 <= n <= len(CIRCLED) else f"({n})"


def annotate(data):
    """给每个 section 编中文序号，给每道题编题号。"""
    data = copy.deepcopy(data)
    for u in data["units"]:
        sec_idx = 0
        for pg in u["pages"]:
            for b in pg["blocks"]:
                if b.get("kind") != "section":
                    continue
                sec_idx += 1
                b["_num"] = CN_NUM[sec_idx] if sec_idx < len(CN_NUM) else str(sec_idx)
                for qi, q in enumerate(b["questions"], 1):
                    q["_no"] = qi
                    if q["type"] == "meanings":
                        for mi, item in enumerate(q["items"], 1):
                            item["_no"] = mi
    return data


def validate(data):
    errors = []
    units = data.get("units", [])
    if [u["unit"] for u in units] != [1, 2, 3, 4, 6, 7, 8]:
        errors.append("单元顺序应覆盖 1,2,3,4,6,7,8（第五单元无内容）")
    total_pages = 0
    total_sections = 0
    total_questions = 0
    total_meanings = 0
    total_cells = 0
    for u in units:
        if not u.get("pages"):
            errors.append(f"{u['unit_name']} 没有页面")
        for pi, pg in enumerate(u["pages"]):
            total_pages += 1
            for b in pg["blocks"]:
                kind = b.get("kind")
                if kind == "subhead":
                    if not b.get("text"):
                        errors.append("subhead 缺少 text")
                elif kind == "note":
                    pass
                elif kind == "wordbank":
                    if not b.get("words"):
                        errors.append("wordbank 为空")
                elif kind == "section":
                    total_sections += 1
                    if not b.get("questions"):
                        errors.append(f"section 无题目: {b.get('title')}")
                    for q in b["questions"]:
                        total_questions += 1
                        t = q.get("type")
                        if t == "fill":
                            if not q.get("prompt") or not q.get("lines"):
                                errors.append(f"fill 缺少 prompt/lines: {q}")
                            for line in q.get("lines", []):
                                if not line.strip():
                                    errors.append(f"fill 空行: {q}")
                                    continue
                                w = text_width_mm(line)
                                total_cells += sum(1 for ch in line if not is_punct(ch) and not ch.isspace())
                                if w > MAX_ROW_MM:
                                    errors.append(f"fill 行过宽({w:.1f}mm > {MAX_ROW_MM}mm): {line}")
                        elif t == "meanings":
                            for item in q.get("items", []):
                                if item.get("target") not in item.get("sentence", ""):
                                    errors.append(f"加点词不在句中: {item}")
                                if not item.get("answer"):
                                    errors.append(f"释义为空: {item}")
                                total_meanings += 1
                            if not q.get("items"):
                                errors.append("meanings 为空")
                        elif t == "slash":
                            if not q.get("text") or not q.get("answer"):
                                errors.append(f"slash 缺少内容: {q}")
                            if "/" not in q.get("answer", ""):
                                errors.append(f"slash 答案缺少 /: {q}")
                        elif t == "translate":
                            if not q.get("text") or not q.get("answer"):
                                errors.append(f"translate 缺少内容: {q}")
                        elif t == "write":
                            if not q.get("prompt") or not q.get("answer"):
                                errors.append(f"write 缺少内容: {q}")
                        else:
                            errors.append(f"未知题型: {t}")
                else:
                    errors.append(f"未知 block.kind: {kind}")
    stats = {
        "pages": total_pages,
        "sections": total_sections,
        "questions": total_questions,
        "meanings": total_meanings,
        "cells": total_cells,
    }
    return errors, stats


def render_verse(line):
    pieces = []
    for ch in line:
        if ch.isspace():
            continue
        if is_punct(ch):
            pieces.append(f'<span class="punct">{esc(ch)}</span>')
        else:
            pieces.append('<span class="cell"></span>')
    return f'<div class="verse">{"".join(pieces)}</div>'


def render_prompt(prompt):
    return esc(prompt)


def render_question(q):
    no = q["_no"]
    qid = f'<span class="qno">{no}.</span>'
    t = q["type"]
    if t == "fill":
        rows = "".join(render_verse(line) for line in q["lines"])
        note = f'<div class="q-tip">{esc(q["tip"])}</div>' if q.get("tip") else ""
        return f'<div class="q q-fill">{qid}<div class="q-body"><div class="prompt">{render_prompt(q["prompt"])}</div>{note}<div class="fill-lines">{rows}</div></div></div>'

    if t == "meanings":
        cells = []
        for item in q["items"]:
            sentence = esc(item["sentence"])
            target = esc(item["target"])
            marked = sentence.replace(target, f'<span class="dot">{target}</span>', 1)
            cells.append(
                f'<div class="meaning"><span class="mno">{circled(item["_no"])}</span>'
                f'<span class="m-sent">{marked}</span>'
                f'<span class="blank"><span class="blank-inner"></span></span></div>'
            )
        prompt_html = f'<div class="prompt">{render_prompt(q["prompt"])}</div>' if q.get("prompt") else ""
        return f'<div class="q q-meanings">{qid}<div class="q-body">{prompt_html}<div class="meaning-grid">{"".join(cells)}</div></div></div>'

    if t == "slash":
        text = "".join(f'<span class="sc">{esc(ch)}</span>' for ch in q["text"] if not ch.isspace())
        return f'<div class="q q-slash">{qid}<div class="q-body"><div class="prompt">{render_prompt(q["prompt"])}</div><div class="slash-text">{text}</div></div></div>'

    if t == "translate":
        lines = "".join('<div class="ruled-line"></div>' for _ in range(q.get("lines", 2)))
        return (
            f'<div class="q q-translate">{qid}<div class="q-body">'
            f'<div class="prompt">{render_prompt(q["prompt"])}</div>'
            f'<div class="given-text">“{esc(q["text"])}”</div>'
            f'<div class="write-lines">{lines}</div></div></div>'
        )

    if t == "write":
        lines = "".join('<div class="ruled-line"></div>' for _ in range(q.get("lines", 2)))
        given = f'<div class="given-text small">{esc(q["given"])}</div>' if q.get("given") else ""
        return (
            f'<div class="q q-write">{qid}<div class="q-body">'
            f'<div class="prompt">{render_prompt(q["prompt"])}</div>{given}'
            f'<div class="write-lines">{lines}</div></div></div>'
        )

    raise ValueError(t)


def render_block(b):
    kind = b["kind"]
    if kind == "subhead":
        return f'<div class="subhead">{esc(b["text"])}</div>'
    if kind == "note":
        return f'<div class="note-box">{esc(b["text"])}</div>'
    if kind == "wordbank":
        words = "　".join(f'<span class="wb-word">{esc(w)}</span>' for w in b["words"])
        return f'<div class="wordbank"><span class="wb-label">备选词语：</span>{words}</div>'
    if kind == "section":
        note = f'<div class="sec-note">{esc(b["note"])}</div>' if b.get("note") else ""
        qs = "".join(render_question(q) for q in b["questions"])
        return f'<div class="section"><div class="sec-title"><span class="sec-bar"></span>{esc(b["_num"])}、{esc(b["title"])}</div>{note}{qs}</div>'
    raise ValueError(kind)


def build_main(data, total_pages):
    pages_html = []
    page_no = 0
    for u in data["units"]:
        for pi, pg in enumerate(u["pages"]):
            page_no += 1
            head_title = f'{u["unit_name"]}　古诗文情境默写与重点字词'
            if pi > 0:
                head_title += "（续）"
            info = ""
            if pi == 0:
                info = (
                    '<div class="info-row">'
                    '<span>姓名：<span class="info-line w26"></span></span>'
                    '<span>日期：<span class="info-line w16"></span></span>'
                    '<span>用时：<span class="info-line w14"></span></span>'
                    '<span>成绩：<span class="info-line w14"></span></span>'
                    '</div>'
                )
            if page_no == 1:
                tip = '<div class="top-tip">答题提示：先读懂情境，再在田字格里写出对应的诗句、原文或名言；解释加点字词要写准关键词；开放题写出通顺合理的句子即可。</div>'
            else:
                tip = ""
            blocks = "".join(render_block(b) for b in pg["blocks"])
            pages_html.append(
                f'<section class="page" id="page-{page_no}">'
                f'<div class="page-head"><div class="page-title">{esc(head_title)}</div>{info}{tip}</div>'
                f'<div class="page-body">{blocks}</div>'
                f'<div class="page-foot">第 {page_no} 页 / 共 {total_pages} 页</div>'
                f'</section>'
            )
    body = "\n".join(pages_html)
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>四年级上册 古诗文情境默写与重点字词</title>
<style>
@page {{ size: A4 portrait; margin: 10mm 10mm 9mm 10mm; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; }}
body {{
  font-family: "PingFang SC", "Hiragino Sans GB", "Songti SC", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif;
  color: #1b1b1b;
  background: #eceef1;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}
.toolbar {{
  position: fixed; top: 14px; right: 16px; z-index: 99;
  background: #fff; border: 1px solid #cbd5e1; border-radius: 10px;
  padding: 8px 12px; box-shadow: 0 4px 14px rgba(15,23,42,.12);
  font-size: 13px; color: #334155; display: flex; align-items: center; gap: 10px;
}}
.toolbar button {{
  background: #1d4ed8; color: #fff; border: none; border-radius: 7px;
  padding: 6px 12px; font-size: 13px; cursor: pointer; font-family: inherit;
}}
.page {{
  position: relative;
  width: 190mm;
  min-height: 272mm;
  margin: 16px auto;
  padding: 0 0 8mm 0;
  background: #fff;
  page-break-after: always;
  break-after: page;
}}
.page:last-child {{ page-break-after: auto; break-after: auto; }}
.page-head {{ margin-bottom: 3mm; }}
.page-title {{ text-align: center; font-size: 17pt; font-weight: 700; letter-spacing: .5px; line-height: 1.5; }}
.info-row {{
  display: flex; justify-content: space-between; align-items: flex-end;
  font-size: 10pt; color: #222; margin-top: 2.5mm; padding: 0 1mm;
}}
.info-line {{ display: inline-block; border-bottom: 0.8px solid #333; height: 4mm; vertical-align: -0.5mm; }}
.w26 {{ width: 26mm; }} .w16 {{ width: 16mm; }} .w14 {{ width: 14mm; }}
.top-tip {{
  margin-top: 2mm; padding: 1.8mm 3mm; background: #f5f8ff;
  border-left: 1.2mm solid #4472c4; color: #334155; font-size: 8.8pt; line-height: 1.55;
}}
.page-body {{ padding: 0; }}
.page-foot {{
  position: absolute; left: 0; right: 0; bottom: 0; text-align: center;
  font-size: 8.5pt; color: #64748b; letter-spacing: .3px;
}}
.subhead {{
  margin: 4mm 0 2.2mm 0; padding: 1.2mm 2.4mm;
  background: #fff7e8; border-left: 1.4mm solid #d97706;
  font-size: 11.5pt; font-weight: 700; color: #7c2d12; line-height: 1.5;
  page-break-inside: avoid; break-inside: avoid;
}}
.subhead:first-child {{ margin-top: 0; }}
.section {{ margin: 0 0 2mm 0; }}
.sec-title {{
  display: flex; align-items: center; gap: 1.6mm;
  font-size: 10.5pt; font-weight: 700; color: #1e3a8a;
  margin: 2.6mm 0 1.2mm 0; line-height: 1.5;
  page-break-after: avoid; break-after: avoid;
}}
.sec-bar {{ display: inline-block; width: 1.2mm; height: 4.4mm; background: #2563eb; border-radius: .3mm; }}
.sec-note {{ font-size: 8.6pt; color: #64748b; margin: 0 0 1.2mm 2.8mm; line-height: 1.4; }}
.q {{ display: flex; align-items: flex-start; margin: 0 0 2.2mm 0; page-break-inside: avoid; break-inside: avoid; }}
.qno {{ flex: 0 0 7mm; font-size: 10.5pt; font-weight: 600; line-height: 1.55; color: #111; }}
.q-body {{ flex: 1 1 auto; min-width: 0; }}
.prompt {{ font-size: 10.3pt; line-height: 1.62; color: #111; text-align: justify; }}
.q-tip {{ font-size: 8.5pt; color: #b45309; margin-top: .4mm; }}
.fill-lines {{ margin: 1.2mm 0 0 1.2mm; }}
.verse {{ display: flex; flex-wrap: nowrap; align-items: center; margin-bottom: 1.2mm; line-height: 1; }}
.verse:last-child {{ margin-bottom: 0; }}
.cell {{
  display: inline-block; width: 12mm; height: 12mm; flex: 0 0 12mm;
  border: 0.65px solid #3f3f46;
  background-image:
    linear-gradient(to right, transparent 49.2%, #b8bcc4 49.2%, #b8bcc4 50.8%, transparent 50.8%),
    linear-gradient(to bottom, transparent 49.2%, #b8bcc4 49.2%, #b8bcc4 50.8%, transparent 50.8%);
  background-size: 100% 100%;
}}
.punct {{
  display: inline-flex; align-items: center; justify-content: center;
  width: 4mm; height: 12mm; flex: 0 0 4mm;
  font-size: 11.5pt; color: #111; line-height: 1;
}}
.meaning-grid {{
  display: grid; grid-template-columns: 1fr 1fr; column-gap: 5mm; row-gap: 1.6mm;
  margin: 1.2mm 0 0 .8mm;
}}
.meaning {{ font-size: 9.9pt; line-height: 1.65; display: flex; align-items: flex-end; min-width: 0; }}
.mno {{ flex: 0 0 4.2mm; color: #475569; font-size: 9pt; }}
.m-sent {{ flex: 0 1 auto; white-space: nowrap; }}
.dot {{
  -webkit-text-emphasis: filled dot; text-emphasis: filled dot;
  -webkit-text-emphasis-position: under right; text-emphasis-position: under right;
  font-weight: 600;
}}
.blank {{
  flex: 1 1 auto; min-width: 20mm; margin-left: 1.2mm;
  display: inline-flex; align-items: flex-end; font-size: 10pt; color: #444;
}}
.blank::before {{ content: "（"; }}
.blank::after {{ content: "）"; }}
.blank-inner {{
  flex: 1 1 auto; display: inline-block; min-width: 18mm;
  border-bottom: 0.8px dotted #555; height: 4.2mm; margin: 0 .2mm 0.4mm .2mm;
}}
.slash-text {{
  margin: 1.5mm 0 0 1.2mm; padding: 1.2mm 0;
  font-size: 12pt; line-height: 1.9; letter-spacing: .34em; white-space: nowrap;
  font-family: "Songti SC", "STSong", "Noto Serif CJK SC", serif;
}}
.sc {{ display: inline-block; }}
.given-text {{
  margin: 1mm 0 1.4mm 1mm; font-size: 10.2pt; line-height: 1.6;
  font-family: "Songti SC", "STSong", "Noto Serif CJK SC", serif;
}}
.given-text.small {{ font-size: 9.6pt; color: #333; }}
.write-lines {{ margin: 1mm 0 0 1.2mm; }}
.ruled-line {{ height: 8.6mm; border-bottom: 0.7px solid #4b5563; }}
.wordbank {{
  margin: 1mm 0 1.8mm 0; padding: 1.6mm 2.6mm;
  background: #f8fafc; border: 0.8px dashed #94a3b8; border-radius: 1.2mm;
  font-size: 10.2pt; line-height: 1.7; color: #111;
}}
.wb-label {{ font-weight: 700; color: #1e3a8a; }}
.wb-word {{ display: inline-block; margin-right: 2.8mm; }}
.note-box {{
  margin-top: 4mm; padding: 2mm 3mm; background: #f0fdf4;
  border-left: 1.2mm solid #16a34a; font-size: 9.6pt; color: #166534; line-height: 1.6;
}}
@media print {{
  body {{ background: #fff; }}
  .toolbar {{ display: none; }}
  .page {{ margin: 0; box-shadow: none; width: 190mm; min-height: 271mm; }}
}}
@media screen {{
  .page {{ box-shadow: 0 2px 14px rgba(15,23,42,.14); }}
  body {{ padding: 10px 0 24px; }}
}}
</style>
</head>
<body>
<div class="toolbar">
  <span>打印：A4 纵向，默认边距</span>
  <button onclick="window.print()">打印 / 另存为 PDF</button>
</div>
{body}
</body>
</html>
'''


def answer_question(q):
    t = q["type"]
    if t == "fill":
        return "<br>".join(esc(line) for line in q["lines"])
    if t == "meanings":
        parts = []
        for item in q["items"]:
            parts.append(f'{circled(item["_no"])} <b>{esc(item["target"])}</b>：{esc(item["answer"])}')
        return "<br>".join(parts)
    if t == "slash":
        return esc(q["answer"])
    if t == "translate":
        return f'“{esc(q["text"])}”<br>→ {esc(q["answer"])}'
    if t == "write":
        prefix = "示例：" if q["answer"].startswith("示例：") else ""
        ans = q["answer"][2:] if q["answer"].startswith("示例：") else q["answer"]
        return f'{prefix}{esc(ans)}'
    raise ValueError(t)


def build_answer(data):
    parts = []
    for u in data["units"]:
        unit_parts = []
        for pg in u["pages"]:
            for b in pg["blocks"]:
                if b.get("kind") == "subhead":
                    # 答案页只在小节变化处做轻量提示
                    unit_parts.append(f'<div class="a-sub">{esc(b["text"])}</div>')
                elif b.get("kind") == "section":
                    qs = []
                    for q in b["questions"]:
                        ans = answer_question(q)
                        qs.append(
                            f'<div class="a-q"><span class="a-no">{q["_no"]}.</span>'
                            f'<div class="a-text">{ans}</div></div>'
                        )
                    unit_parts.append(
                        f'<div class="a-sec"><div class="a-sec-title">{esc(b["_num"])}、{esc(b["title"])}</div>{"".join(qs)}</div>'
                    )
        parts.append(
            f'<section class="a-unit"><h2>{esc(u["unit_name"])}</h2>{"".join(unit_parts)}</section>'
        )
    ans_body = "\n".join(parts)
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>四年级上册 古诗文情境默写答案（家长批改对照）</title>
<style>
@page {{ size: A4 portrait; margin: 10mm 11mm 9mm 11mm; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; }}
body {{
  font-family: "PingFang SC", "Hiragino Sans GB", "Songti SC", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif;
  color: #1b1b1b; background: #eceef1;
  -webkit-print-color-adjust: exact; print-color-adjust: exact;
}}
.toolbar {{
  position: fixed; top: 14px; right: 16px; z-index: 99;
  background: #fff; border: 1px solid #cbd5e1; border-radius: 10px;
  padding: 8px 12px; box-shadow: 0 4px 14px rgba(15,23,42,.12);
  font-size: 13px; color: #334155; display: flex; align-items: center; gap: 10px;
}}
.toolbar button {{ background: #1d4ed8; color: #fff; border: none; border-radius: 7px; padding: 6px 12px; font-size: 13px; cursor: pointer; font-family: inherit; }}
.answer-sheet {{
  width: 188mm; margin: 16px auto; background: #fff; padding: 8mm 8mm 9mm 8mm;
  box-shadow: 0 2px 14px rgba(15,23,42,.14);
}}
.ans-title {{ text-align: center; font-size: 17pt; font-weight: 700; margin: 0 0 1.5mm; }}
.ans-sub {{ text-align: center; font-size: 9.3pt; color: #475569; margin-bottom: 5mm; }}
.a-unit {{ page-break-inside: avoid; break-inside: avoid; margin: 0 0 4mm 0; }}
.a-unit h2 {{
  font-size: 12.5pt; color: #b91c1c; margin: 0 0 1.8mm 0; padding: 1mm 2mm;
  border-left: 1.4mm solid #dc2626; background: #fef2f2; line-height: 1.5;
}}
.a-sub {{ font-size: 10pt; font-weight: 700; color: #7c2d12; margin: 2mm 0 1mm 0; }}
.a-sec {{ margin: 0 0 1.6mm 0; }}
.a-sec-title {{ font-size: 10pt; font-weight: 700; color: #1e3a8a; margin: 1mm 0 .8mm 0; }}
.a-q {{ display: flex; align-items: flex-start; margin: 0 0 1mm 0; font-size: 10.2pt; line-height: 1.62; }}
.a-no {{ flex: 0 0 6.5mm; color: #334155; }}
.a-text {{ flex: 1 1 auto; min-width: 0; }}
.a-text b {{ color: #b91c1c; font-weight: 700; }}
.ans-note {{ margin-top: 3mm; padding: 1.8mm 3mm; background: #f5f8ff; border-left: 1.2mm solid #4472c4; font-size: 9pt; color: #334155; line-height: 1.6; }}
@media print {{
  body {{ background: #fff; }}
  .toolbar {{ display: none; }}
  .answer-sheet {{ margin: 0; box-shadow: none; width: 188mm; padding: 0; }}
}}
</style>
</head>
<body>
<div class="toolbar">
  <span>打印：A4 纵向，默认边距</span>
  <button onclick="window.print()">打印 / 另存为 PDF</button>
</div>
<div class="answer-sheet">
  <div class="ans-title">古诗文情境默写与重点字词 · 答案</div>
  <div class="ans-sub">四年级上册 · 家长批改对照 · 按单元分页排版，题号与试卷一一对应</div>
  {ans_body}
  <div class="ans-note">批改提示：情境默写题以课本原文为准，重点检查错别字和标点；字词释义写出关键词即可；断句题答案用“/”隔开；翻译和写话题意思合理、语句通顺即可。</div>
</div>
</body>
</html>
'''


def main():
    data = json.load(open(DATA, encoding="utf-8"))
    errors, stats = validate(data)
    if errors:
        print("校验失败：")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    data = annotate(data)
    main_html = build_main(data, stats["pages"])
    ans_html = build_answer(data)
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(main_html)
    with open(OUT_ANSWER_HTML, "w", encoding="utf-8") as f:
        f.write(ans_html)
    print("已写出：", OUT_HTML)
    print("已写出：", OUT_ANSWER_HTML)
    print(f"单元: {len(data['units'])}；页面: {stats['pages']}；大题: {stats['sections']}；题目: {stats['questions']}；字词释义条目: {stats['meanings']}；田字格汉字: {stats['cells']}")


if __name__ == "__main__":
    main()