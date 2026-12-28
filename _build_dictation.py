# -*- coding: utf-8 -*-
"""读取《小学语文词语表.json》，附拼音，生成田字格听写页 HTML（每单元一页，可打印）。"""
import json, os, html, sys

BASE_DIR = "/Users/Think/本地桌面/11/作业"
BASE_JSON = os.path.join(BASE_DIR, "小学语文词语表.json")
OUT_HTML = os.path.join(BASE_DIR, "听写页.html")

# 词 -> 逐词拼音（空格分隔，与汉字一一对应；轻声不标调）
PINYIN = {
    # 第一单元
    "奇观": "qí guān", "据说": "jù shuō", "人山人海": "rén shān rén hǎi",
    "顿时": "dùn shí", "风平浪静": "fēng píng làng jìng", "逐渐": "zhú jiàn",
    "齐头并进": "qí tóu bìng jìn", "浩浩荡荡": "hào hào dàng dàng",
    "山崩地裂": "shān bēng dì liè", "霎时": "shà shí", "余波": "yú bō",
    "繁星": "fán xīng", "密密麻麻": "mì mì má má", "忘记": "wàng jì",
    "谈话": "tán huà", "渐渐": "jiàn jiàn", "模糊": "mó hu", "周围": "zhōu wéi",
    "飞舞": "fēi wǔ", "柔和": "róu hé", "梦幻": "mèng huàn",
    "怀抱": "huái bào", "沉睡": "chén shuì",
    "暖洋洋": "nuǎn yáng yáng", "舒适": "shū shì", "揭晓": "jiē xiǎo",
    "身份": "shēn fèn", "暖和": "nuǎn huo", "的确": "dí què", "曾经": "céng jīng",
    "打滚": "dǎ gǔn", "水沟": "shuǐ gōu", "注视": "zhù shì",
    "蚊子": "wén zi", "即使": "jí shǐ", "问题": "wèn tí", "绳子": "shéng zi",
    "苍蝇": "cāng ying", "证明": "zhèng míng", "相互": "xiāng hù",
    "配合": "pèi hé", "研究": "yán jiū", "类似": "lèi sì", "能够": "néng gòu",
    "帽子": "mào zi", "脑袋": "nǎo dai", "舒服": "shū fu", "假如": "jiǎ rú",
    "设法": "shè fǎ", "懂事": "dǒng shì", "一溜烟": "yī liù yān",
    "各式各样": "gè shì gè yàng", "摆放": "bǎi fàng", "玻璃": "bō li",
    "提纲": "tí gāng", "生锈": "shēng xiù", "泡沫": "pào mò", "综合": "zōng hé",
    "氧气": "yǎng qì", "结账": "jié zhàng", "矿物": "kuàng wù", "俱乐部": "jù lè bù",
    # 第二单元
    "爬山虎": "pá shān hǔ", "操场": "cāo chǎng", "嫩绿": "nèn lǜ",
    "新鲜": "xīn xiān", "均匀": "jūn yún", "空隙": "kòng xì", "叶柄": "yè bǐng",
    "触角": "chù jiǎo", "弯曲": "wān qū", "痕迹": "hén jì",
    "瞧不起": "qiáo bu qǐ", "牢固": "láo gù",
    "住宅": "zhù zhái", "选择": "xuǎn zé", "住址": "zhù zhǐ", "大厅": "dà tīng",
    "柔弱": "róu ruò", "平坦": "píng tǎn", "光滑": "guāng huá", "修理": "xiū lǐ",
    "重要": "zhòng yào", "增长": "zēng zhǎng",
    "宇宙": "yǔ zhòu", "黑乎乎": "hēi hū hū", "翻身": "fān shēn",
    "下降": "xià jiàng", "精疲力竭": "jīng pí lì jié", "飘动": "piāo dòng",
    "照耀": "zhào yào", "四肢": "sì zhī", "奔流不息": "bēn liú bù xī",
    "茂盛": "mào shèng", "整个": "zhěng gè",
    "喷射": "pēn shè", "气急败坏": "qì jí bài huài", "严厉": "yán lì",
    "立即": "lì jí", "执行": "zhí xíng", "敬佩": "jìng pèi", "坚定": "jiān dìng",
    "忍受": "rěn shòu", "遭受": "zāo shòu", "尽管": "jǐn guǎn", "屈服": "qū fú",
    "肝脏": "gān zàng", "获得": "huò dé",
    "花卉": "huā huì", "玫瑰": "méi gui", "牡丹": "mǔ dān", "花蕾": "huā lěi",
    "茉莉": "mò lì", "海棠": "hǎi táng",
    # 第三单元
    "麻雀": "má què", "悄悄": "qiāo qiāo", "猛烈": "měng liè",
    "无可奈何": "wú kě nài hé", "身躯": "shēn qū", "掩护": "yǎn hù",
    "紧张": "jǐn zhāng", "浑身": "hún shēn", "牺牲": "xī shēng", "庞大": "páng dà",
    "强大": "qiáng dà", "力量": "lì liàng", "勇气": "yǒng qì",
    "石级": "shí jí", "发颤": "fā chàn", "年纪": "nián jì", "奋力": "fèn lì",
    "猴子": "hóu zi", "纪念": "jì niàn", "笑呵呵": "xiào hē hē", "鼓舞": "gǔ wǔ",
    "崇山峻岭": "chóng shān jùn lǐng", "盘旋": "pán xuán", "扩建": "kuò jiàn",
    "修筑": "xiū zhù", "平整": "píng zhěng", "打仗": "dǎ zhàng", "自然": "zì rán",
    "当地": "dāng dì", "耗费": "hào fèi", "大量": "dà liàng", "智慧": "zhì huì",
    "工程": "gōng chéng", "奇迹": "qí jì",
    "柱子": "zhù zi", "栏杆": "lán gān", "人物": "rén wù",
    "神清气爽": "shén qīng qì shuǎng", "建筑": "jiàn zhù", "耸立": "sǒng lì",
    "半山腰": "bàn shān yāo", "金碧辉煌": "jīn bì huī huáng", "镜子": "jìng zi",
    "隐隐约约": "yǐn yǐn yuē yuē", "游人": "yóu rén", "狮子": "shī zi",
    "姿态": "zī tài",
    "陵墓": "líng mù", "景观": "jǐng guān", "丝绸": "sī chóu",
    # 第四单元
    "虽然": "suī rán", "拳头": "quán tóu", "故意": "gù yì", "神气": "shén qì",
    "忙乱": "máng luàn", "鞋子": "xié zi", "助威": "zhù wēi", "胳膊": "gē bo",
    "纷纷": "fēn fēn", "可笑": "kě xiào", "无缘无故": "wú yuán wú gù",
    "文艺": "wén yì", "表演": "biǎo yǎn", "角色": "jué sè", "排练": "pái liàn",
    "主意": "zhǔ yi", "通情达理": "tōng qíng dá lǐ", "充分": "chōng fèn",
    "提示": "tí shì", "演技": "yǎn jì", "撤换": "chè huàn", "等候": "děng hòu",
    "哄堂大笑": "hōng táng dà xiào", "垂头丧气": "chuí tóu sàng qì",
    "韭菜": "jiǔ cài", "芹菜": "qín cài", "辣椒": "là jiāo", "红薯": "hóng shǔ",
    "莲藕": "lián ǒu", "芋头": "yù tou",
    # 第五单元
    "主席": "zhǔ xí", "举行": "jǔ xíng", "心情": "xīn qíng", "补充": "bǔ chōng",
    "激动": "jī dòng", "状态": "zhuàng tài", "奉献": "fèng xiàn",
    "运动员": "yùn dòng yuán", "训练": "xùn liàn", "建设": "jiàn shè",
    "勤劳": "qín láo", "邀请": "yāo qǐng",
    "崛起": "jué qǐ", "严肃": "yán sù", "干脆": "gān cuì", "默默": "mò mò",
    "若有所思": "ruò yǒu suǒ sī", "清晰": "qīng xī", "离开": "lí kāi",
    "随便": "suí biàn", "忘怀": "wàng huái", "非凡": "fēi fán",
    "惩处": "chéng chǔ", "训斥": "xùn chì", "燃烧": "rán shāo", "响亮": "xiǎng liàng",
}


def esc(s):
    return html.escape(s, quote=False)


def sec_heading(sec):
    """小节展示名：课文为「第N课：课名」，语文园地保持原 label。"""
    label = sec.get("label", "")
    title = sec.get("title")
    if title and sec.get("type") == "lesson":
        return f"{label}：{title}"
    return label


def main():
    with open(BASE_JSON, encoding="utf-8") as f:
        base = json.load(f)

    total = 0
    problems = []
    pages_html = []

    for u in base["units"]:
        sections_html = []
        for sec in u["sections"]:
            words_html = []
            for w in sec["words"]:
                total += 1
                if w not in PINYIN:
                    problems.append(f"缺拼音: {w}")
                    continue
                pys = PINYIN[w].split(" ")
                chars = list(w)
                if len(chars) != len(pys):
                    problems.append(f"拼音字数不匹配: {w} / {PINYIN[w]}")
                ch_html = []
                for ch, py in zip(chars, pys):
                    ch_html.append(
                        f'<span class="ch"><span class="py">{esc(py)}</span>'
                        f'<span class="cell"></span></span>'
                    )
                words_html.append(f'<span class="word"><span class="chars">{"".join(ch_html)}</span></span>')
            sections_html.append(
                f'<div class="section-title">{esc(sec_heading(sec))}</div>'
                f'<div class="words">{"".join(words_html)}</div>'
            )
        mistakes_html = (
            '<div class="mistakes">'
            '<div class="mistakes-title">错字汇总</div>'
            '<div class="mistake-line"></div>'
            '<div class="mistake-line"></div>'
            '</div>'
        )
        pages_html.append(
            f'<section class="page">'
            f'<div class="head"><h1>{esc(u["unit_name"])} 词语听写</h1>'
            f'<div class="meta">'
            f'<span class="field">姓名：<span class="line"></span></span>'
            f'<span class="field">用时：<span class="line time-line"></span></span>'
            f'<span class="field">成绩：<span class="line score-line"></span></span>'
            f'</div></div>'
            f'{"".join(sections_html)}{mistakes_html}</section>'
        )

    # ===== 末尾答案页（家长批改对照） =====
    ans_blocks = []
    for u in base["units"]:
        sec_lines = []
        for sec in u["sections"]:
            words = "、".join(sec["words"])
            sec_lines.append(
                f'<div class="ans-sec"><span class="ans-label">{esc(sec_heading(sec))}</span>'
                f'<span class="ans-words">{esc(words)}</span></div>'
            )
        ans_blocks.append(
            f'<div class="ans-unit"><div class="ans-unit-title">{esc(u["unit_name"])}</div>'
            f'{"".join(sec_lines)}</div>'
        )
    pages_html.append(
        '<section class="page answer-page">'
        '<div class="head"><h1>参考答案（家长批改对照）</h1></div>'
        f'<div class="answer-units">{"".join(ans_blocks)}</div>'
        '</section>'
    )

    if problems:
        print("校验问题：")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    if total != base["total_words"]:
        print(f"总词数不符: {total} != {base['total_words']}")
        sys.exit(1)

    page_tpl = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>四年级上册 词语听写页（A4 可打印）</title>
<style>
  :root{{ --cell: 15mm; --line: #333; --dash: #c9c9c9; }}
  *{{ box-sizing: border-box; margin: 0; padding: 0; }}
  body{{ font-family: "Noto Sans SC", "Microsoft YaHei", "PingFang SC", sans-serif; color:#222; background:#e9ecef; padding:16px 0; }}
  .toolbar{{ max-width:210mm; margin:0 auto 14px; display:flex; justify-content:flex-end; padding:0 4mm; }}
  .btn{{ padding:8px 20px; border:0; border-radius:6px; background:#4a90d9; color:#fff; font-size:15px; cursor:pointer; }}
  .btn:hover{{ background:#357ab8; }}
  .page{{ width:210mm; min-height:297mm; margin:0 auto 16px; background:#fff; padding:9mm 12mm;
         box-shadow:0 2px 12px rgba(0,0,0,.18); page-break-after:always; break-after:page; position:relative; }}
  .page:last-child{{ page-break-after:auto; break-after:auto; }}
  .head h1{{ text-align:center; font-size:22px; letter-spacing:4px; margin-bottom:6px; }}
  .meta{{ display:flex; justify-content:space-between; align-items:flex-end; font-size:15px; margin-bottom:8px; gap:20px; }}
  .field{{ display:inline-flex; align-items:flex-end; gap:6px; }}
  .line{{ display:inline-block; width:130px; border-bottom:1px solid #333; height:20px; }}
  .score-line{{ width:80px; }}
  .time-line{{ width:70px; }}
  .mistakes{{ margin-top:8px; break-inside:avoid; page-break-inside:avoid; }}
  .mistakes-title{{ font-size:15px; font-weight:700; margin:6px 0 5px; padding-left:8px; border-left:4px solid #e08a3c;
                  break-after:avoid; page-break-after:avoid; }}
  .mistake-line{{ border-bottom:1px solid #333; height:10mm; margin-bottom:3mm; }}
  .ans-unit{{ margin-bottom:6px; }}
  .ans-unit-title{{ font-size:16px; font-weight:700; margin:10px 0 4px; color:#2c5f8a; border-left:4px solid #4a90d9; padding-left:8px; }}
  .ans-sec{{ font-size:14px; line-height:1.9; padding-left:8px; break-inside:avoid; page-break-inside:avoid; }}
  .ans-label{{ font-weight:700; color:#444; margin-right:6px; }}
  .ans-words{{ color:#222; }}
  .section-title{{ font-size:15px; font-weight:700; margin:6px 0 4px; padding-left:8px; border-left:4px solid #4a90d9;
                  break-after:avoid; page-break-after:avoid; }}
  .words{{ display:flex; flex-wrap:wrap; gap:3.5mm 4mm; }}
  .word{{ display:inline-flex; flex-direction:column; break-inside:avoid; page-break-inside:avoid; }}
  .chars{{ display:flex; gap:0; }}
  .ch{{ display:inline-flex; flex-direction:column; align-items:center; }}
  .ch + .ch{{ margin-left:-1px; }}
  .py{{ font-size:19px; font-weight:700; height:7.5mm; line-height:7.5mm; color:#1a1a1a; font-family:"Times New Roman",serif; letter-spacing:.5px; }}
  .cell{{ width:var(--cell); height:var(--cell); border:1px solid var(--line); position:relative; background:#fff; }}
  .cell::before{{ content:""; position:absolute; left:0; right:0; top:50%; border-top:1px dashed var(--dash); }}
  .cell::after{{ content:""; position:absolute; top:0; bottom:0; left:50%; border-left:1px dashed var(--dash); }}
  @page{{ size:A4 portrait; margin:10mm; }}
  @media print{{
    body{{ background:#fff; padding:0; }}
    .toolbar{{ display:none !important; }}
    .page{{ margin:0; width:auto; min-height:auto; padding:0; box-shadow:none; }}
    .cell, .section-title, .line{{ -webkit-print-color-adjust:exact; print-color-adjust:exact; }}
  }}
</style>
</head>
<body>
<div class="toolbar"><button class="btn" onclick="window.print()">打印 / 保存为 PDF</button></div>
{pages}
</body>
</html>"""

    html_out = page_tpl.format(pages="\n".join(pages_html))
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_out)
    print(f"总词数: {total}；已写出: {OUT_HTML}")


if __name__ == "__main__":
    main()
