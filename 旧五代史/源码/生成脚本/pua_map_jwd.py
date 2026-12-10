# -*- coding: utf-8 -*-
"""《旧五代史》PUA 定字表（点校本前70卷 14 种 63 处）。

据维基文库《舊五代史》校本逐处对齐定字。底本 PUA 多为「偏旁代字」：
  - 纯代字：PUA 直接代一个字（如 E16F→玘、E862→肼），后接字是正文。
  - 偏旁+部件：PUA 是偏旁，后接部件合成一字（如 E401+需→壖），
    用 NEXT_MAP 吞并后一部件字。
码位为殆知阁点校本专用，不跨书照搬（同码在隋/唐/新唐书定字不同）。
"""
import re

# ============ 纯代字 ============
PUA_MAP = {
    0xE16F: "玘",   # 刘玘、陶玘（17处，校本旁证）
    0xE4CC: "厅",   # 厅子马/厅事/厅直/升堂厅（13处）
    0xE4BE: "从",   # 李从严（11处，校本「李从严」；个别卷校本脱「从」）
    0xE862: "肼",   # 李肼，唐宗室（3处，校本「李肼」）
    0xE4C0: "璟",   # 钱传璟（2处）
    0xE167: "镴",   # 钅[E167]→镴（前置偏旁合并，见 PRE_RULES；2处）
    0xE848: "啉",   # 越啉毛（校本作啉）
    0xE3FF: "礰",   # 张礰（校本「张礰」）
    0xE4C1: "",     # 袁义——底本「袁[E4C1]义」衍字，校本径作「袁义」，删
    0xE0A4: "忧",   # 丁母忧（卷91）
}

# ============ 偏旁+部件 → 合字（吞后一部件字） ============
NEXT_MAP = {
    (0xE401, "需"): "壖",   # 河壖（3处，校本「河壖」）
    (0xE401, "单"): "墠",   # 汜水之墠（卷69，校本作异体𫮃，归墠）
    (0xE4BC, "童"): "童",   # 梯童（2处，校本径作「梯童」，保留部件）
    (0xE4BC, "免"): "挽",   # 飞挽（卷3，「飞挽之勤」，校本PUA存疑，据文义定）
    (0xE400, "奚"): "鞵",   # 丝鞵（卷30，龙凤丝鞵）
    (0xE400, "录"): "镴",   # 胡镴（卷43，金装胡镴）
    (0xE400, "登"): "镴",   # 断镴卧辙（卷70，攀辕卧辙义，据校本同码）
    (0xE40E, "角"): "髫",   # 髫角事太祖（卷19，校本用异体𪻐，归髫）
}

# 空字典（兼容校勘/验收脚本）
LAT_MAP = {}
PAIR_MAP = {}
BARE_MAP = {}
SPLIT_MAP = {}
PRE_MAP = {}
CHAR_FIX = {}
OCR_MAP = {}
REPEAT_MARK = {}
RULES = []
_RULES = []


# 前置偏旁合并：偏旁字 + PUA → 一字（吞前偏旁）
PRE_RULES = {
    ("钅", "\ue167"): "镴",   # 钅[E167] → 镴
}


def map_pua(s):
    """按 PRE_RULES（前偏旁）→ NEXT_MAP（后部件）→ PUA_MAP 映射。"""
    out = []
    i = 0
    n = len(s)
    # 先处理前置偏旁合并
    s2 = s
    for (pre, pua), val in PRE_RULES.items():
        s2 = s2.replace(pre + pua, val)
    s = s2
    n = len(s)
    while i < n:
        c = s[i]
        cp = ord(c)
        if 0xE000 <= cp <= 0xF8FF:
            nxt = s[i + 1] if i + 1 < n else ""
            hit = False
            for (code, part), val in NEXT_MAP.items():
                if code == cp and nxt == part:
                    out.append(val)
                    i += 2
                    hit = True
                    break
            if not hit:
                out.append(PUA_MAP.get(cp, "□"))
                i += 1
        else:
            out.append(c)
            i += 1
    return "".join(out)
