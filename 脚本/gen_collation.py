# -*- coding: utf-8 -*-
"""《旧五代史》校勘表：逐处列出底本 PUA、上下文、定字与依据。"""
import json
import collections
from pua_map_jwd import PUA_MAP, NEXT_MAP

vols = json.load(open("vols.json", encoding="utf-8"))

BASIS = {
    0xE16F: "刘玘/陶玘（校本旁证17处），五代人名",
    0xE4CC: "厅子马/厅事/厅直（校本旁证13处）",
    0xE4BE: "李从严（校本「李从严」，11处）",
    0xE862: "李肼，唐宗室（校本旁证3处）",
    0xE4C0: "钱传璟（校本旁证2处）",
    0xE167: "钅[E167]→镴，铁镴钱（校本「镴钱」）",
    0xE848: "越啉毛（校本作啉）",
    0xE3FF: "张礰（校本「起居郎张礰」）",
    0xE4C1: "袁义——底本衍字，校本径作「袁义」，删",
    0xE0A4: "丁母忧（卷91，校本旁证）",
    0xE401: "河壖/汜水之墠（校本旁证4处）",
    0xE4BC: "梯童/飞挽（校本「梯童」，「飞挽」据文义）",
    0xE400: "丝鞵/胡镴/断镴（校本旁证）",
    0xE40E: "髫角事太祖（校本用异体𪻐，归通行字髫）",
}

rows = []
for v in vols:
    for p in v["paras"]:
        for j, c in enumerate(p):
            cp = ord(c)
            if not (0xE000 <= cp <= 0xF8FF):
                continue
            nxt = p[j + 1] if j + 1 < len(p) else ""
            if (cp, nxt) in NEXT_MAP:
                fixed = NEXT_MAP[(cp, nxt)]
                orig = c + nxt
            else:
                fixed = PUA_MAP.get(cp, "□")
                orig = c
            rows.append({
                "juan": v["no"], "title": v["title"], "orig": orig, "fixed": fixed,
                "ctx": p[max(0, j - 8):j + len(orig) + 8],
                "basis": BASIS.get(cp, "据校本定字"),
            })

bycode = collections.defaultdict(list)
for r in rows:
    bycode[ord(r["orig"][0])].append(r)

out = []
A = out.append
A("# 《旧五代史》全本校勘表\n")
A("底本：殆知阁点校本《旧五代史》（卷1–70，简体带标点）+ 维基文库校本清洗（卷71–150）。")
A("定字据维基文库《舊五代史》校本逐处对齐；底本 PUA 为「偏旁代字」，分纯代字与偏旁+部件合并两类。")
A("卷71–150 的扩展区生僻本字（字体无字形者）据文义归通行字，见第三节。\n")
A("## 一、定字统计\n")
A("| 项 | 数 |\n|---|---|")
A("| PUA 定字 | %d 处 |" % len(rows))
A("| 码位种类 | %d |" % len(bycode))
A("| 阙文/存疑 | 0 |")
A("| 扩展区字归通行字 | 13 种 |")
A("| 合体字/消歧义标记清理 | 4 处 |\n")
A("## 二、逐码位定字\n")
for cp in sorted(bycode, key=lambda c: -len(bycode[c])):
    rs = bycode[cp]
    fixeds = collections.Counter(r["fixed"] for r in rs)
    A("### U+%04X（%d 处 → %s）\n" %
      (cp, len(rs), "、".join("%s×%d" % (k, n) for k, n in fixeds.most_common())))
    A("**依据**：%s\n" % rs[0]["basis"])
    A("| 卷 | 篇名 | 底本原貌 | 定字 | 上下文 |\n|---|---|---|---|---|")
    for r in rs[:6]:
        A("| %d | %s | %s | %s | %s |" %
          (r["juan"], r["title"], r["orig"], r["fixed"], r["ctx"].replace("|", "\\|")))
    if len(rs) > 6:
        A("| … | | | | 余 %d 处同例 |" % (len(rs) - 6))
    A("")
A("## 三、卷71–150 扩展区生僻字归通行字（字体无字形）\n")
A("| 原字 | 通行字 | 出处例 |\n|---|---|---|")
EXT = [
    ("𫛛", "嶬", "卷101 李嶬"), ("𦶟", "爇", "卷76 焚爇之余"),
    ("𥐻", "硇", "卷77 硇砂"), ("𪫺", "险", "卷88 险巧"),
    ("𫄶", "襁", "卷92 襁褓"), ("𧞔", "袴", "卷144 白练袴裆"),
    ("𣒌", "椎", "卷71 铁椎"), ("𫄟", "絁", "卷80 以絁为衣"),
    ("𢙏", "恭", "卷117 人名"), ("𫈵", "蕝", "卷131 绵蕝"),
    ("𢽾", "效", "卷133 仿效"), ("𫌨", "缕", "卷133 缕述"),
    ("𥮾", "掺", "卷147 贯掺人手足"),
]
for a, b, c in EXT:
    A("| %s | %s | %s |" % (a, b, c))
A("\n## 四、合体字与消歧义标记\n")
A("- 点校本 `{山义}`（山+义合体）→ 峣，2 卷（卷37、59）。")
A("- 维基消歧义标记 `-{愿}-`、`-{云}-`、`-{后}-` 等 → 去横线保留本字，共 68 处。")
A("- 维基 YL 年号模板 `{{YL|開平元年}}` → 开平元年，纳入正文。")
A("\n## 五、底本说明\n")
A("- 点校本卷1–70：简体带现代标点，正文干净，PUA 63 处集中于此。")
A("- 维基校本卷71–150：原为繁体白文，经繁转简 + 剥离 `{{*|案语}}`、header/footer、`==标题==` 等标记。")
A("- 点校本正文在卷70后即入附录「进旧五代史表」，故卷71–150 取维基校本补足。")
A("- 「史臣曰」64 处均独立成段（论赞），随文接排。")

open("校勘表.md", "w", encoding="utf-8").write("\n".join(out))
print("校勘表生成：%d 处定字，%d 码位" % (len(rows), len(bycode)))
