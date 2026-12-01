# -*- coding: utf-8 -*-
"""根据三张词语表照片的人工复核识别结果生成 JSON 数据源，并自检。"""
import json
import sys

data = {
    "title": "小学语文词语表",
    "description": "按课本词语表整理，以语文园地作为单元分割；课号保留课本印刷编号。",
    "total_words": 220,
    "units": [
        {
            "unit": 1,
            "unit_name": "第一单元",
            "sections": [
                {
                    "type": "lesson",
                    "lesson_num": 1,
                    "label": "第1课",
                    "words": ["奇观", "据说", "人山人海", "顿时", "风平浪静", "逐渐",
                              "齐头并进", "浩浩荡荡", "山崩地裂", "霎时", "余波"],
                },
                {
                    "type": "lesson",
                    "lesson_num": 2,
                    "label": "第2课",
                    "words": ["繁星", "密密麻麻", "忘记", "谈话", "渐渐", "模糊", "周围",
                              "飞舞", "柔和", "梦幻", "怀抱", "沉睡"],
                },
                {
                    "type": "lesson",
                    "lesson_num": 4,
                    "label": "第4课",
                    "words": ["暖洋洋", "舒适", "揭晓", "身份", "暖和", "的确", "曾经",
                              "打滚", "水沟", "注视"],
                },
                {
                    "type": "lesson",
                    "lesson_num": 5,
                    "label": "第5课",
                    "words": ["蚊子", "即使", "问题", "绳子", "苍蝇", "证明", "相互",
                              "配合", "研究", "类似", "能够"],
                },
                {
                    "type": "lesson",
                    "lesson_num": 6,
                    "label": "第6课",
                    "words": ["帽子", "脑袋", "舒服", "假如", "设法", "懂事", "一溜烟",
                              "各式各样", "摆放", "玻璃"],
                },
                {
                    "type": "yuandi",
                    "label": "第一单元语文园地",
                    "words": ["提纲", "生锈", "泡沫", "综合", "氧气", "结账", "矿物", "俱乐部"],
                },
            ],
        },
        {
            "unit": 2,
            "unit_name": "第二单元",
            "sections": [
                {
                    "type": "lesson",
                    "lesson_num": 9,
                    "label": "第9课",
                    "words": ["爬山虎", "操场", "嫩绿", "新鲜", "均匀", "空隙", "叶柄",
                              "触角", "弯曲", "痕迹", "瞧不起", "牢固"],
                },
                {
                    "type": "lesson",
                    "lesson_num": 10,
                    "label": "第10课",
                    "words": ["住宅", "选择", "住址", "大厅", "柔弱", "平坦", "光滑",
                              "修理", "重要", "增长"],
                },
                {
                    "type": "lesson",
                    "lesson_num": 11,
                    "label": "第11课",
                    "words": ["宇宙", "黑乎乎", "翻身", "下降", "精疲力竭", "飘动",
                              "照耀", "四肢", "奔流不息", "茂盛", "整个"],
                },
                {
                    "type": "lesson",
                    "lesson_num": 13,
                    "label": "第13课",
                    "words": ["喷射", "气急败坏", "严厉", "立即", "执行", "敬佩", "坚定",
                              "忍受", "遭受", "尽管", "屈服", "肝脏", "获得"],
                },
                {
                    "type": "yuandi",
                    "label": "第二单元语文园地",
                    "words": ["花卉", "玫瑰", "牡丹", "花蕾", "茉莉", "海棠"],
                },
            ],
        },
        {
            "unit": 3,
            "unit_name": "第三单元",
            "sections": [
                {
                    "type": "lesson",
                    "lesson_num": 15,
                    "label": "第15课",
                    "words": ["麻雀", "悄悄", "猛烈", "无可奈何", "身躯", "掩护", "紧张",
                              "浑身", "牺牲", "庞大", "强大", "力量", "勇气"],
                },
                {
                    "type": "lesson",
                    "lesson_num": 16,
                    "label": "第16课",
                    "words": ["石级", "发颤", "年纪", "奋力", "猴子", "纪念", "笑呵呵", "鼓舞"],
                },
                {
                    "type": "lesson",
                    "lesson_num": 17,
                    "label": "第17课",
                    "words": ["崇山峻岭", "盘旋", "扩建", "修筑", "平整", "打仗", "自然",
                              "当地", "耗费", "大量", "智慧", "工程", "奇迹"],
                },
                {
                    "type": "lesson",
                    "lesson_num": 18,
                    "label": "第18课",
                    "words": ["柱子", "栏杆", "人物", "神清气爽", "建筑", "耸立", "半山腰",
                              "金碧辉煌", "镜子", "隐隐约约", "游人", "狮子", "姿态"],
                },
                {
                    "type": "yuandi",
                    "label": "第三单元语文园地",
                    "words": ["陵寝", "景观", "丝绸"],
                },
            ],
        },
        {
            "unit": 4,
            "unit_name": "第四单元",
            "sections": [
                {
                    "type": "lesson",
                    "lesson_num": 20,
                    "label": "第20课",
                    "words": ["虽然", "拳头", "故意", "神气", "忙乱", "鞋子", "助威",
                              "胳膊", "纷纷", "可笑", "无缘无故"],
                },
                {
                    "type": "lesson",
                    "lesson_num": 21,
                    "label": "第21课",
                    "words": ["文艺", "表演", "角色", "排练", "主意", "通情达理", "充分",
                              "提示", "演技", "撤换", "等候", "哄堂大笑", "垂头丧气"],
                },
                {
                    "type": "yuandi",
                    "label": "第四单元语文园地",
                    "words": ["韭菜", "芹菜", "辣椒", "红薯", "莲藕", "芋头"],
                },
            ],
        },
        {
            "unit": 5,
            "unit_name": "第五单元",
            "sections": [
                {
                    "type": "lesson",
                    "lesson_num": 24,
                    "label": "第24课",
                    "words": ["主席", "举行", "心情", "补充", "激动", "状态", "奉献",
                              "运动员", "训练", "建设", "勤劳", "邀请"],
                },
                {
                    "type": "lesson",
                    "lesson_num": 25,
                    "label": "第25课",
                    "words": ["崛起", "严肃", "干脆", "默默", "若有所思", "清晰", "离开",
                              "随便", "忘怀", "非凡", "惩处", "训斥", "燃烧", "响亮"],
                },
            ],
        },
    ],
}

# ---------- 自检 ----------
errors = []
total = 0
all_words = []
for u in data["units"]:
    unit_count = 0
    for s in u["sections"]:
        words = s["words"]
        if not words:
            errors.append(f"{u['unit_name']} {s['label']} 词表为空")
        for w in words:
            if not w or not w.strip():
                errors.append(f"{u['unit_name']} {s['label']} 存在空词")
            if any(ch.isspace() for ch in w):
                errors.append(f"词含空格: {w}")
        if len(words) != len(set(words)):
            errors.append(f"{u['unit_name']} {s['label']} 课内有重复词")
        unit_count += len(words)
        all_words.extend(words)
    print(f"{u['unit_name']}: {unit_count} 词")
    total += unit_count

print(f"合计: {total} 词（课本标注 {data['total_words']} 词）")

if len(all_words) != len(set(all_words)):
    dup = {w for w in all_words if all_words.count(w) > 1}
    errors.append(f"跨课重复词: {sorted(dup)}")

if total != data["total_words"]:
    errors.append(f"总数不符: 识别 {total}，标注 {data['total_words']}")

if errors:
    print("\n自检未通过：")
    for e in errors:
        print(" -", e)
    sys.exit(1)

out = "/Users/Think/Desktop-Local/11/作业/小学语文词语表.json"
with open(out, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

# 重新加载校验 JSON 合法性
with open(out, encoding="utf-8") as f:
    reload = json.load(f)
print("\nJSON 已写出并重新加载校验通过:", out)
print("单元数:", len(reload["units"]), " 总词数:", sum(len(s['words']) for u in reload['units'] for s in u['sections']))
