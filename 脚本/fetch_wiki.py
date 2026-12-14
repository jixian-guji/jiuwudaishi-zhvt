"""下载维基文库《舊五代史》150卷原始 wikitext。"""
import urllib.request, ssl, urllib.parse, os, time
ctx = ssl._create_unverified_context()
def raw(vol):
    title = urllib.parse.quote('舊五代史/卷' + str(vol))
    url = 'https://zh.wikisource.org/w/index.php?title=%s&action=raw' % title
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    return urllib.request.urlopen(req, timeout=30, context=ctx).read().decode('utf-8')
os.makedirs('wiki', exist_ok=True)
ok = fail = 0
for v in range(1, 151):
    fp = 'wiki/%03d.txt' % v
    if os.path.exists(fp) and os.path.getsize(fp) > 100:
        ok += 1; continue
    try:
        t = raw(v)
        open(fp, 'w', encoding='utf-8').write(t)
        ok += 1
        if v % 20 == 0: print('downloaded', v, flush=True)
    except Exception as e:
        fail += 1
        print('FAIL', v, repr(e)[:60], flush=True)
        time.sleep(1)
print('done ok=%d fail=%d' % (ok, fail), flush=True)
