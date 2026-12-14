"""清洗维基 wikitext：剥离模板/校勘注/链接，保留正文，繁转简。"""
import re, sys, os, opencc
cc = opencc.OpenCC('t2s')

def strip_templates(s):
    """迭代剥离 {{...}}（支持一层嵌套），YL 保留内容。"""
    # YL 年号模板：{{YL|開平元年}} -> 開平元年
    s = re.sub(r'\{\{YL\|([^}|]+)(?:\|[^}]*)?\}\}', r'\1', s)
    # 其他简单模板（Textquality/header2/footer/北宋作品等）先删
    s = re.sub(r'\{\{Textquality[^}]*\}\}', '', s)
    s = re.sub(r'\{\{北宋作品[^}]*\}\}', '', s)
    # {{*|...}} 校勘注，内容可能含嵌套 {{YL}}：迭代删到无 {{*|
    for _ in range(6):
        prev = s
        # 匹配 {{*| 到最后一个 }}（贪婪到行尾或到右括号），用非嵌套近似：
        s = re.sub(r'\{\*\|.*?\}\}', '', s, flags=re.S)
        s = re.sub(r'\{\{\*\|.*?\}\}', '', s, flags=re.S)
        if s == prev: break
    # 剩余 {{...}}（header2 多行等）：逐段删
    for _ in range(6):
        prev = s
        s = re.sub(r'\{\{[^{}]*\}\}', '', s, flags=re.S)
        if s == prev: break
    return s

def clean(raw):
    s = raw
    # 去 HTML 标签
    s = re.sub(r'<[^>]+>', '', s)
    s = s.replace('__TOC__', '')
    # 模板
    s = strip_templates(s)
    # 去wiki链 [[x|y]]->y, [[x]]->x
    s = re.sub(r'\[\[([^\]|]*\|)?([^\]]*)\]\]', r'\2', s)
    # 去粗体斜体标记
    s = s.replace("'''", '').replace("''", '')
    # 去标题行 =..=
    s = re.sub(r'^=+[^=]+=+\s*$', '', s, flags=re.M)
    # 段首全角空格保留；繁转简
    s = cc.convert(s)
    # 归一：去掉行首残留的 template 参数行（|title= 等）
    lines = []
    for ln in s.split('\n'):
        t = ln.strip()
        if re.match(r'^(title|section|author|previous|next|notes|times|theme)\s*=', t):
            continue
        lines.append(ln)
    s = '\n'.join(lines)
    # 合并过多空行
    s = re.sub(r'\n{3,}', '\n\n', s)
    return s

if __name__ == '__main__':
    for v in [1, 100, 150]:
        fp = 'wiki/%03d.txt' % v
        if not os.path.exists(fp): print('缺', v); continue
        raw = open(fp, encoding='utf-8').read()
        out = clean(raw)
        han = len(re.findall(r'[\u4e00-\u9fff]', out))
        pua = sum(1 for c in out if 0xE000 <= ord(c) <= 0xF8FF)
        print('卷%d 清洗后汉字%d PUA%d 残留{{ %d 残留{{*| %d' % (v, han, pua, out.count('{{'), out.count('{{*|')))
        print('  前150:', repr(''.join(out.split())[:150]))
