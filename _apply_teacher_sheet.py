# -*- coding: utf-8 -*-
"""按老师整理的《拼音卷》(IMG_8496~8499 第1~4页、IMG_8514~8515 第5~6页，
覆盖第1~18课、语文园地二/四/六，及第20/21/24/25课、语文园地七)
核对并更新词表：
1. 每课补 title（课名），听写页标题渲染为「第N课：课名」；
2. 课内战词顺序对齐老师拼音卷的横行排列；
3. 更正 OCR 误字：语文园地六「陵寝」->「陵墓」(líng mù)，并同步易错讲解；
4. 易错分析 JSON 同步：补 title、按同序重排、改名与讲解。

只做改名/补字段/重排，不增删词语；运行后断言总数220、集合与目标顺序。
第24课课名按老师拼音卷为「我将无我，不负人民」（2024修订版教材）。
"""
import json
import os

BASE = "/Users/Think/本地桌面/11/作业"
BASE_JSON = os.path.join(BASE, "小学语文词语表.json")
ANALYSIS_JSON = os.path.join(BASE, "小学语文词语表_易错频次分析.json")

# 课次 -> 课名（依据课本目录；含未拍到拼音卷的20/21/24/25课）
TITLES = {
    1: "观潮",
    2: "繁星",
    4: "一个豆荚里的五粒豆",
    5: "夜间飞行的秘密",
    6: "方帽子店",
    9: "爬山虎的脚",
    10: "蟋蟀的住宅",
    11: "盘古开天地",
    13: "普罗米修斯",
    15: "麻雀",
    16: "爬天都峰",
    17: "长城",
    18: "颐和园",
    20: "牛和鹅",
    21: "一只窝囊的大老虎",
    24: "我将无我，不负人民",
    25: "为中华之崛起而读书",
}

# 老师拼音卷横行顺序（仅含本次拍到并逐字核对的课）
LESSON_ORDER = {
    1: ["奇观", "据说", "顿时", "逐渐", "霎时", "余波",
        "人山人海", "风平浪静", "齐头并进", "浩浩荡荡", "山崩地裂"],
    2: ["繁星", "忘记", "谈话", "渐渐", "模糊", "周围",
        "飞舞", "柔和", "梦幻", "怀抱", "沉睡", "密密麻麻"],
    4: ["舒适", "揭晓", "身份", "暖和", "的确", "曾经",
        "打滚", "水沟", "注视", "暖洋洋"],
    5: ["蚊子", "即使", "问题", "绳子", "苍蝇", "证明",
        "相互", "配合", "研究", "类似", "能够"],
    6: ["帽子", "脑袋", "舒服", "假如", "设法", "懂事",
        "摆放", "玻璃", "一溜烟", "各式各样"],
    9: ["操场", "嫩绿", "新鲜", "均匀", "空隙", "叶柄",
        "触角", "弯曲", "痕迹", "牢固", "爬山虎", "瞧不起"],
    10: ["住宅", "选择", "住址", "大厅", "柔弱", "平坦",
         "光滑", "修理", "重要", "增长"],
    11: ["宇宙", "翻身", "下降", "飘动", "照耀", "四肢",
         "茂盛", "整个", "黑乎乎", "精疲力竭", "奔流不息"],
    13: ["喷射", "严厉", "立即", "执行", "敬佩", "坚定",
         "忍受", "遭受", "尽管", "屈服", "肝脏", "获得", "气急败坏"],
    15: ["麻雀", "悄悄", "猛烈", "身躯", "掩护", "紧张",
         "浑身", "牺牲", "庞大", "强大", "力量", "勇气", "无可奈何"],
    16: ["石级", "发颤", "年纪", "奋力", "猴子", "纪念", "鼓舞", "笑呵呵"],
    17: ["盘旋", "扩建", "修筑", "平整", "打仗", "自然",
         "当地", "耗费", "大量", "智慧", "工程", "奇迹", "崇山峻岭"],
    18: ["柱子", "栏杆", "人物", "建筑", "耸立", "镜子",
         "游人", "狮子", "姿态", "半山腰", "神清气爽", "金碧辉煌", "隐隐约约"],
    # 第5~6页（IMG_8514~8515）
    20: ["虽然", "拳头", "故意", "神气", "忙乱", "鞋子",
         "助威", "胳膊", "纷纷", "可笑", "无缘无故"],
    21: ["文艺", "表演", "角色", "排练", "主意", "充分",
         "提示", "演技", "撤换", "等候", "通情达理", "哄堂大笑", "垂头丧气"],
    24: ["主席", "举行", "心情", "补充", "激动", "状态",
         "奉献", "训练", "建设", "勤劳", "邀请", "运动员"],
    25: ["崛起", "严肃", "干脆", "默默", "清晰", "离开",
         "随便", "忘怀", "非凡", "惩处", "训斥", "燃烧", "响亮", "若有所思"],
}

# 语文园地：按单元号 -> 老师卷顺序
YUANDI_ORDER = {
    2: ["提纲", "生锈", "泡沫", "综合", "氧气", "结账", "矿物", "俱乐部"],
    4: ["花卉", "玫瑰", "牡丹", "花蕾", "茉莉", "海棠"],
    6: ["陵墓", "景观", "丝绸"],
    7: ["韭菜", "芹菜", "辣椒", "红薯", "莲藕", "芋头"],
}

RENAMES = {"陵寝": "陵墓"}

# 陵墓的易错讲解（替换原“陵寝”讲解）
MU_ANALYSIS = ("“陵”是左耳旁，“墓”上半是“莫”、下面是“土”；"
               "陵墓指帝王、诸侯的坟墓。")
MU_EXPLANATION = ("陵本来指高大的土山，也指高大的坟墓；陵墓就是帝王或诸侯的坟墓。"
                  "本单元学习长城、颐和园、秦兵马俑等文化遗产，陵墓也是古代建筑与文化遗产的一类。")


def word_of(item):
    return item if isinstance(item, str) else item.get("word")


def process(data, is_analysis):
    total_before = 0
    total_after = 0
    changes = []

    for unit in data["units"]:
        unum = unit.get("unit")
        for sec in unit["sections"]:
            words = sec["words"]
            total_before += len(words)

            # 1) 课名
            if sec.get("type") == "lesson":
                ln = sec.get("lesson_num")
                if ln in TITLES:
                    sec["title"] = TITLES[ln]

            # 2) 改名（分析文件同时改讲解）
            for i, w in enumerate(words):
                if isinstance(w, str):
                    if w in RENAMES:
                        words[i] = RENAMES[w]
                        changes.append(f"rename {w}->{RENAMES[w]}")
                elif isinstance(w, dict):
                    if w.get("word") in RENAMES:
                        old = w["word"]
                        w["word"] = RENAMES[old]
                        if old == "陵寝":
                            w["analysis"] = MU_ANALYSIS
                            w["explanation"] = MU_EXPLANATION
                        changes.append(f"rename {old}->{w['word']}")

            # 3) 目标顺序
            target = None
            if sec.get("type") == "lesson":
                target = LESSON_ORDER.get(sec.get("lesson_num"))
            elif sec.get("type") == "yuandi":
                target = YUANDI_ORDER.get(unum)

            if target is not None:
                current = [word_of(x) for x in words]
                # 集合一致（改名后）
                assert sorted(current) == sorted(target), (
                    f"词集合不一致 {unit.get('unit_name')} {sec.get('label')}: "
                    f"current={current} target={target}"
                )
                # 按 target 重排（分析文件是 dict 列表）
                if is_analysis:
                    by_word = {w["word"]: w for w in words}
                    words[:] = [by_word[w] for w in target]
                else:
                    words[:] = list(target)
                if current != target:
                    changes.append(f"reorder {sec.get('label')} ({len(target)}词)")

            total_after += len(words)

    assert total_before == total_after == 220, f"词数异常 {total_before}->{total_after}"
    return changes


def main():
    for path, is_analysis in [(BASE_JSON, False), (ANALYSIS_JSON, True)]:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        changes = process(data, is_analysis)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"== {os.path.basename(path)} ==")
        for c in changes:
            print("  ", c)
        print(f"   共 {len(changes)} 处变更；总词数 220")


if __name__ == "__main__":
    main()
