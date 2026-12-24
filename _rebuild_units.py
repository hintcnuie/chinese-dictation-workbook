# -*- coding: utf-8 -*-
"""按课本目录（8 个单元）重建词语表 / 易错分析 JSON 的单元归属。

规则（依据 2024 修订版四上目录照片 + 词语表 p127-129 印刷顺序核对）：
- 课次按目录范围归入单元：
  1-3 一、4-7 二、8-10 三、11-14 四、15-16 五、17-19 六、20-23 七、24-27 八。
- 语文园地在词语表中紧跟本单元最后一个“有词语”的课（略读*、古诗、
  文言文等可能不进词语表），因此归入当前已遇到课次所在单元。
- 词语表未收录的课 / 园地（如第3课现代诗、一/三/八单元园地）不产生词条，
  不凭空补词。
- 只移动 section，不改任何词语内容；保留 type / lesson_num / words。
"""
import json
import os
import sys

BASE = "/Users/Think/本地桌面/11/作业"
FILES = ["小学语文词语表.json", "小学语文词语表_易错频次分析.json"]

UNIT_NAMES = ["第一单元", "第二单元", "第三单元", "第四单元",
              "第五单元", "第六单元", "第七单元", "第八单元"]
# 课次 -> 单元序号（0-based）
def unit_of_lesson(n):
    if 1 <= n <= 3: return 0
    if 4 <= n <= 7: return 1
    if 8 <= n <= 10: return 2
    if 11 <= n <= 14: return 3
    if 15 <= n <= 16: return 4
    if 17 <= n <= 19: return 5
    if 20 <= n <= 23: return 6
    if 24 <= n <= 27: return 7
    return None


def rebuild(data):
    old_units = data["units"]
    flat = []
    for u in old_units:
        for s in u["sections"]:
            flat.append(s)

    buckets = [{"unit": i + 1, "unit_name": UNIT_NAMES[i], "sections": []}
               for i in range(8)]
    cur = None  # 最近一个课次所在单元
    log = []
    for s in flat:
        typ = s.get("type")
        if typ == "lesson":
            idx = unit_of_lesson(int(s["lesson_num"]))
            if idx is None:
                raise SystemExit(f"无法识别课次: {s.get('lesson_num')}")
            cur = idx
            buckets[idx]["sections"].append(s)
            log.append((UNIT_NAMES[idx], s.get("label"), "课"))
        elif typ == "yuandi":
            if cur is None:
                raise SystemExit("语文园地出现在任何课次之前，无法归属")
            # 规范化园地 label 为其归属单元
            s = dict(s)
            s["label"] = f"{UNIT_NAMES[cur]}语文园地"
            buckets[cur]["sections"].append(s)
            log.append((UNIT_NAMES[cur], s["label"], "园地"))
        else:
            raise SystemExit(f"未知 section 类型: {typ}")

    data["units"] = buckets
    return data, log


def count_words(data):
    total = 0
    per = []
    for u in data["units"]:
        c = 0
        for s in u["sections"]:
            c += len(s["words"])
        per.append(c)
        total += c
    return total, per


def main():
    for fn in FILES:
        path = os.path.join(BASE, fn)
        with open(path, encoding="utf-8") as f:
            data = json.load(f)

        before_total, before_per = count_words(data)
        before_words = []
        for u in data["units"]:
            for s in u["sections"]:
                before_words.extend(s["words"])

        data, log = rebuild(data)
        after_total, after_per = count_words(data)
        after_words = []
        for u in data["units"]:
            for s in u["sections"]:
                after_words.extend(s["words"])

        # 完整性校验：词数、词集合、顺序（仅移动，不应重排）
        def keyof(x):
            return x if isinstance(x, str) else x.get("word")
        assert before_total == after_total, "总词数变化"
        assert sorted(map(keyof, before_words)) == sorted(map(keyof, after_words)), "词集合变化"
        assert [keyof(x) for x in before_words] == [keyof(x) for x in after_words], "词语顺序被改变（只应按组移动）"

        # 更新说明
        if "description" in data and "按课本目录" not in data["description"]:
            data["description"] = (
                "按2024修订版四年级上册目录划分8个单元；课次按目录范围归属，"
                "语文园地按词语表印刷位置归入本单元。略读课、古诗、文言文及"
                "词语表未收录的园地不产生词条。"
            )

        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f"\n===== {fn} =====")
        print(f"总词数 {before_total} -> {after_total}；各单元 {after_per}")
        for name, label, kind in log:
            print(f"  {name} | {label} ({kind})")


if __name__ == "__main__":
    main()
