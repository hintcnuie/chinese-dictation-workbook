# -*- coding: utf-8 -*-
"""人教PEP英语四年级上册（2024版）单词默写页生成器。

数据来源：课本 Appendix 2「Words in each unit」、Appendix 4「Useful expressions」，
U3/U4 按家长提供的默写样页（IMG_8511）的词条与顺序还原。
输出：A4 纵向、每页两个单元、5 列中文提示 + 三条书写线；另出答案页。
"""
import html
import os

BASE = os.path.dirname(os.path.abspath(__file__))

# 每个词条：(中文提示, 英文答案)。短语为课本重点短语。
UNITS = [
    (1, "Helping at home", [
        ("体育（课）", "PE"),
        ("工作；职业", "job"),
        ("医生", "doctor"),
        ("农场主；农民", "farmer"),
        ("护士", "nurse"),
        ("公司职员", "office worker"),
        ("工厂工人", "factory worker"),
        ("忙碌的", "busy"),
        ("疲倦的", "tired"),
        ("家庭杂务", "chore"),
        ("烹饪；煮", "cook"),
        ("打扫；干净的", "clean"),
        ("房间", "room"),
        ("照顾", "look after"),
        ("扫", "sweep"),
        ("地板；地面", "floor"),
        ("在一起；共同", "together"),
        ("人；人们", "people"),
        ("儿童；小孩", "child（复数 children）"),
        ("做一些家务", "do some chores"),
        ("打扫房间", "clean the room"),
        ("扫地", "sweep the floor"),
    ]),
    (2, "My friends", [
        ("他的", "his"),
        ("强壮的", "strong"),
        ("头发", "hair"),
        ("友好的", "kind"),
        ("文静的", "quiet"),
        ("最好的", "best"),
        ("阅读", "read"),
        ("中文；中国人；中国的", "Chinese"),
        ("玩耍", "play"),
        ("游戏", "game"),
        ("足球运动", "football"),
        ("篮球运动", "basketball"),
        ("总是", "always"),
        ("踢足球", "play football"),
        ("打篮球", "play basketball"),
        ("玩游戏", "play games"),
        ("最好的朋友", "best friend"),
        ("读书", "read books"),
    ]),
    (3, "Places we live in", [
        ("下午", "afternoon"),
        ("（表示存在或发生）", "there"),
        ("游乐场；操场", "playground"),
        ("公园", "park"),
        ("在……的远端", "over"),
        ("医院", "hospital"),
        ("商店", "shop"),
        ("厕所；卫生间", "toilet"),
        ("公共汽车站", "bus stop"),
        ("图书馆", "library"),
        ("体育运动", "sport"),
        ("散步；行走", "walk"),
        ("和……一起；带有", "with"),
        ("最喜欢的", "favourite"),
        ("地方；场所", "place"),
        ("照片", "photo"),
        ("故事", "story"),
        ("购买", "buy"),
        ("去公园", "go to the park"),
        ("在操场上", "on the playground"),
        ("拍照", "take photos"),
        ("读故事", "read a story"),
        ("在医院附近", "near the hospital"),
    ]),
    (4, "Helping in the community", [
        ("消防队员", "firefighter"),
        ("为什么", "why"),
        ("司机", "driver"),
        ("清洁工", "cleaner"),
        ("厨师", "cook"),
        ("快递员", "delivery worker"),
        ("重要的", "important"),
        ("警察；警员", "police officer"),
        ("大量；许多", "a lot of"),
        ("那些", "those"),
        ("床", "bed"),
        ("铺床", "make the bed"),
        ("过去的；年纪大的", "old"),
        ("讲述；告诉", "tell"),
        ("每人", "everyone"),
        ("志愿者", "volunteer"),
        ("太太；夫人", "Mrs"),
        ("帮助社区", "help the community"),
        ("打扫房间", "clean the room"),
        ("送食物", "give food"),
        ("一起工作", "work together"),
        ("帮助老人", "help old people"),
        ("打扫街道", "clean the street"),
        ("许多人", "many people"),
        ("在社区", "in the community"),
    ]),
    (5, "The weather and us", [
        ("说话；发言", "speak"),
        ("天气", "weather"),
        ("阳光充足的", "sunny"),
        ("热的", "hot"),
        ("令人不快的；坏的", "bad"),
        ("冷的", "cold"),
        ("多风的", "windy"),
        ("多云的", "cloudy"),
        ("阴雨的", "rainy"),
        ("多雪的", "snowy"),
        ("凉爽的", "cool"),
        ("温暖的", "warm"),
        ("在明天", "tomorrow"),
        ("下雨；雨", "rain"),
        ("关闭的", "closed"),
        ("电影", "film"),
        ("想法；主意", "idea"),
        ("操纵（飞行器等）；飞", "fly"),
        ("风筝", "kite"),
        ("雪人", "snowman"),
        ("享乐；乐趣", "fun"),
        ("他们的；她们的；它们的", "their"),
        ("游泳", "swim"),
        ("悉尼", "Sydney"),
        ("去图书馆", "go to the library"),
        ("在公园里打篮球", "play basketball in the park"),
        ("在游泳池里游泳", "swim in the pool"),
    ]),
    (6, "Changing for the seasons", [
        ("谁的", "whose"),
        ("毛衣", "sweater"),
        ("短袜", "sock"),
        ("我的", "mine"),
        ("穿；戴", "wear"),
        ("衬衫", "shirt"),
        ("大衣；外套", "coat"),
        ("连衣裙", "dress"),
        ("哪一个；哪一些", "which"),
        ("季节", "season"),
        ("冬天", "winter"),
        ("下雪；雪", "snow"),
        ("聚会", "get together"),
        ("春天", "spring"),
        ("夏天", "summer"),
        ("秋天", "autumn"),
        ("T恤衫", "T-shirt"),
        ("落下", "fall"),
        ("叶", "leaf（复数 leaves）"),
        ("手套", "glove"),
        ("然后；那时", "then"),
        ("穿毛衣", "wear a sweater"),
        ("穿外套", "wear a coat"),
        ("吃月饼", "enjoy mooncakes"),
        ("许多节日", "many festivals"),
    ]),
]

CSS = """
@page { size: A4 portrait; margin: 9mm 10mm 8mm; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body {
  font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "SimSun", sans-serif;
  color: #111;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}
.page {
  width: 190mm;
  min-height: 278mm;
  display: flex;
  flex-direction: column;
  page-break-after: always;
}
.page:last-child { page-break-after: auto; }
h1 {
  text-align: center;
  font-size: 20pt;
  font-weight: 800;
  margin: 0 0 1.6mm;
  letter-spacing: 1px;
}
h2 {
  text-align: center;
  font-size: 13pt;
  font-weight: 700;
  margin: 0 0 3.6mm;
  font-family: Arial, "Helvetica Neue", sans-serif;
}
.grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  column-gap: 3.2mm;
  row-gap: 3mm;
}
.item .zh {
  text-align: center;
  font-size: 10pt;
  line-height: 1.18;
  min-height: 6.4mm;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding: 0 0.6mm;
}
.lines {
  margin-top: 0.8mm;
  height: 10.4mm;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.lines i { display: block; border-top: 1px solid #222; height: 0; }
.sep { border-top: 1.4px dotted #888; margin: 4.2mm 0 4.6mm; }
.footer {
  margin-top: auto;
  padding-top: 2.5mm;
  text-align: center;
  font-size: 9pt;
  color: #555;
}
/* 答案页 */
.ans-page { page-break-after: always; }
.ans-page:last-child { page-break-after: auto; }
.ans-page h1 { font-size: 18pt; margin-bottom: 4mm; }
.ans-unit { break-inside: avoid; margin-bottom: 3.5mm; }
.ans-unit h3 {
  font-size: 12pt; margin: 0 0 1.6mm;
  font-family: Arial, "PingFang SC", sans-serif;
}
.ans-grid {
  column-count: 2;
  column-gap: 8mm;
}
.ans-item {
  break-inside: avoid;
  font-size: 10pt;
  line-height: 1.5;
  margin-bottom: 1.1mm;
}
.ans-item .zh { color: #333; }
.ans-item .en { font-weight: 700; font-family: Arial, sans-serif; }
"""


def render_dictation():
    pages = []
    for pi in range(0, len(UNITS), 2):
        pair = UNITS[pi:pi + 2]
        blocks = []
        for ui, (no, title, words) in enumerate(pair):
            items = "\n".join(
                '<div class="item"><div class="zh">%s</div>'
                '<div class="lines"><i></i><i></i><i></i></div></div>'
                % html.escape(zh)
                for zh, _en in words
            )
            blocks.append(
                '<section class="unit"><h1>人教PEP英语 四年级上册 单词默写</h1>'
                '<h2>Unit %d %s</h2><div class="grid">%s</div></section>'
                % (no, html.escape(title), items)
            )
            if ui == 0 and len(pair) == 2:
                blocks.append('<div class="sep"></div>')
        page_no = pi // 2 + 1
        pages.append(
            '<div class="page">%s'
            '<div class="footer">第 %d 页 / 共 3 页</div></div>'
            % ("".join(blocks), page_no)
        )
    return (
        "<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>"
        "<title>人教PEP英语四年级上册单词默写</title><style>%s</style></head>"
        "<body>%s</body></html>" % (CSS, "\n".join(pages))
    )


def render_answers():
    blocks = []
    for no, title, words in UNITS:
        items = "\n".join(
            '<div class="ans-item"><span class="zh">%s</span> '
            '<span class="en">%s</span></div>'
            % (html.escape(zh), html.escape(en))
            for zh, en in words
        )
        blocks.append(
            '<section class="ans-unit"><h3>Unit %d %s</h3>'
            '<div class="ans-grid">%s</div></section>'
            % (no, html.escape(title), items)
        )
    return (
        "<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>"
        "<title>人教PEP英语四年级上册单词默写答案</title><style>%s</style></head>"
        "<body><div class='ans-page'><h1>单词默写答案（家长批改对照）</h1>%s</div>"
        "</body></html>" % (CSS, "\n".join(blocks))
    )


def main():
    dict_path = os.path.join(BASE, "英语单词默写_四上_人教PEP.html")
    ans_path = os.path.join(BASE, "英语单词默写_答案_四上.html")
    with open(dict_path, "w", encoding="utf-8") as f:
        f.write(render_dictation())
    with open(ans_path, "w", encoding="utf-8") as f:
        f.write(render_answers())
    total = sum(len(w) for _, _, w in UNITS)
    print("已写出:", dict_path)
    print("已写出:", ans_path)
    print("单元数:", len(UNITS), "词条总数:", total)


if __name__ == "__main__":
    main()
