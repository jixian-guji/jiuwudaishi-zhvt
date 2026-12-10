# -*- coding: utf-8 -*-
"""《旧五代史》底本解析器 → vols.json

底本混合方案（殆知阁两个版本 + 维基校本）：
  - 卷1-70：殆知阁点校本《旧五代史.txt》，简体带标点，正文干净。
  - 卷71-150：维基文库《舊五代史/卷N》清洗（去模板/案语、繁转简），
    因点校本正文在卷70（唐书列传二十二）后即进入附录，缺后80卷。
  - 卷名/部类：统一取点校本总目 150 条「卷N（X书） 篇名」。
  - 论点：点校本「史臣曰」32 处已独立成段。
  - 附录「进旧五代史表 / 旧五代史提要」剥除。
  - 点校本正文少量 PUA（偏旁+部件拆字），交 pua_map_jwd.py 定字。
"""
import json
import os
import re
import opencc

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DIAN = "C:/git/daizhigev20/史藏/正史/旧五代史.txt"
WIKI_DIR = os.path.join(HERE, "wiki")
CC = opencc.OpenCC("t2s")

CN = "〇零一二三四五六七八九十百"

# 点校本正文截止卷（含）
DIAN_LAST = 70
TOTAL = 150
APPENDIX_MARK = "附录 进旧五代史表"


def cn2int(s):
    d = {c: i for i, c in enumerate("〇一二三四五六七八九")}
    d["零"] = 0
    if not s:
        return 0
    if s == "十":
        return 10
    if "百" in s:
        a, _, b = s.partition("百")
        h = (d.get(a, 0) if a else 1) * 100
        return h + (cn2int(b) if b else 0)
    if "十" in s:
        a, _, b = s.partition("十")
        t = (d.get(a, 1) if a else 1) * 10
        return t + (cn2int(b) if b else 0)
    return d.get(s, 0)


def parse_toc(lines):
    """总目 150 条 → [(no, '卷N', '梁书', '篇名')]"""
    toc = []
    for i in range(3, 153):
        m = re.match(r"^卷([%s]+)(?:（([^）]+)）)?\s+(.+)$" % CN, lines[i].strip())
        if m:
            num = cn2int(m.group(1))
            toc.append({"no": num, "juanstr": "卷" + m.group(1),
                        "bu": m.group(2) or "", "title": m.group(3).strip()})
    return toc


def parse_dian(lines):
    """点校本正文卷1-70 → {no: [段...]}"""
    # 正文卷首：顶格短行（非全角空格开头），在正文区内
    heads = []
    for i in range(154, len(lines)):
        l = lines[i]
        if APPENDIX_MARK in l:
            break
        if l.strip() and not l.startswith("　") and len(l.strip()) < 20:
            heads.append((i, l.strip()))
    vols = {}
    for k, (start, name) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else next(
            (j for j in range(start + 1, len(lines)) if APPENDIX_MARK in lines[j]), len(lines))
        paras = []
        for l in lines[start + 1:end]:
            if l.startswith("　　"):
                p = l.strip()
                if p:
                    # 点校本合体字 {部件} → 通行字
                    p = p.replace("{山义}", "峣").replace("{山并}", "并")
                    paras.append(p)
        vols[k + 1] = {"name": name, "paras": paras}
    return vols


def strip_templates_stack(s):
    """栈式剥离 {{...}} 模板：保留 YL/quote 的内容，删除 header/案语等的全部内容。"""
    out = []
    i = 0
    n = len(s)
    KEEP = ("YL|", "quote|")  # 内容需保留的模板
    while i < n:
        if s.startswith("{{", i):
            # 找匹配的 }}（栈深）
            depth = 0
            j = i
            while j < n:
                if s.startswith("{{", j):
                    depth += 1
                    j += 2
                elif s.startswith("}}", j):
                    depth -= 1
                    j += 2
                    if depth == 0:
                        break
                else:
                    j += 1
            inner = s[i + 2:j - 2] if j <= n else s[i + 2:]
            # 判定模板名
            head = inner.split("|", 1)[0].strip()
            if head == "YL":
                out.append(inner.split("|", 1)[1] if "|" in inner else "")
            elif head == "quote":
                # quote 内容可能含子模板，递归清洗后保留
                out.append(strip_templates_stack(inner.split("|", 1)[1] if "|" in inner else ""))
            else:
                pass  # header2/footer/案语(*)/Textquality 等：整块删除
            i = j
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def clean_wiki(raw):
    """维基 wikitext → 干净简体段落列表。"""
    s = raw
    # 栈式剥离所有模板（案语/header/YL/quote 一并处理）
    s = strip_templates_stack(s)
    # HTML / 链接 / 粗体 / 标题 / TOC
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"\[\[([^\]|]*\|)?([^\]]*)\]\]", r"\2", s)
    s = s.replace("'''", "").replace("''", "")
    s = re.sub(r"^=+[^=]+=+\s*$", "", s, flags=re.M)
    s = s.replace("__TOC__", "")
    # 繁转简
    s = CC.convert(s)
    # 维基合体字 {部件} → 通行字（如 {山义}=峣）
    HE_MAP = {"山义": "峣", "山并": "并", "鱼复": "鳆"}
    def _he(m):
        return HE_MAP.get(m.group(1), m.group(1))
    s = re.sub(r"\{([^{}]{2,4})\}", _he, s)
    # 消歧义标记 -{X}- → X
    s = re.sub(r"-\{([^{}]*)\}-", r"\1", s)
    # 生僻本字（字体无字形）→ 通行字
    EXT_MAP = {
        "\U0002b6db": "嶬", "\U00026d9f": "爇", "\U0002543b": "硇",
        "\U0002aafa": "险", "\U0002b136": "襁", "\U00027794": "袴",
        "\U0002348c": "椎", "\U0002b11f": "絁", "\U0002264f": "恭",
        "\U0002b235": "蕝", "\U00022f7e": "效", "\U0002b328": "缕",
        "\U00025bbe": "掺",
    }
    for k, v in EXT_MAP.items():
        s = s.replace(k, v)
    # 段：非空行，去行首维基残留参数行
    paras = []
    for ln in s.split("\n"):
        t = ln.strip()
        if not t:
            continue
        if re.match(r"^(title|section|author|previous|next|notes|times|theme)\s*=", t):
            continue
        # 兜底：段尾孤立的案语闭合（底本个别模板未闭合，如卷150武州条）
        t = re.sub(r"）\}\}$", "", t)
        t = re.sub(r"\}\}$", "", t)
        paras.append(t)
    return paras


def main():
    dian_lines = open(SRC_DIAN, encoding="utf-8-sig").read().splitlines()
    toc = parse_toc(dian_lines)
    assert len(toc) == TOTAL, "总目数 %d != %d" % (len(toc), TOTAL)
    dian = parse_dian(dian_lines)
    print("点校本正文卷数", len(dian), "首末", min(dian), max(dian))

    vols = []
    for item in toc:
        no = item["no"]
        if no <= DIAN_LAST and no in dian:
            paras = dian[no]["paras"]
            src = "dian"
        else:
            fp = os.path.join(WIKI_DIR, "%03d.txt" % no)
            if not os.path.exists(fp):
                print("缺维基卷", no)
                paras = []
                src = "missing"
            else:
                paras = clean_wiki(open(fp, encoding="utf-8").read())
                src = "wiki"
        # 乱码修复（点校本西里尔字母误码，据维基校本定字）
        FIX_MAP = {"糗Я": "糗糒"}   # 卷28/56「糗糒」= 干粮
        paras = [p.replace("糗Я", "糗糒") for p in paras]
        # 卷首篇名行：取总目篇名（规范），正文不重复卷首
        v = dict(item)
        v["paras"] = paras
        v["short"] = item["title"][:8]
        v["src"] = src
        vols.append(v)

    json.dump(vols, open(os.path.join(HERE, "vols.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    import re as _re
    hanpat = _re.compile(r"[\u4e00-\u9fff]")
    total = sum(len(hanpat.findall("".join(v["paras"]))) for v in vols)
    print("卷数", len(vols), "汉字", total,
          "点校卷", sum(1 for v in vols if v["src"] == "dian"),
          "维基卷", sum(1 for v in vols if v["src"] == "wiki"),
          "缺失", sum(1 for v in vols if v["src"] == "missing"))


if __name__ == "__main__":
    main()
