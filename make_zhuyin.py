"""一、二年級題目的注音 → zhuyin.js（格式同數學版）。字音題與辨字選項不標，避免洩題。
用法：python make_zhuyin.py [--check]；--check 會列出破音字供人工核對。"""
import json, re, sys, os, subprocess, urllib.parse, collections

HAN = re.compile('[一-鿿]')
cache = json.load(open('dict_cache.json', encoding='utf-8'))

def lookup(w):
    if w not in cache:
        r = subprocess.run(['curl', '-s', '-m', '20', '-A', 'quiz-builder', 'https://www.moedict.tw/uni/' + urllib.parse.quote(w)], capture_output=True)
        try:
            cache[w] = json.loads(r.stdout.decode('utf-8'))
        except ValueError:
            cache[w] = None
    return cache[w]

def readings(ch):
    d = lookup(ch) or {}
    out = [h.get('bopomofo', '').split('（')[0].strip() for h in d.get('heteronyms', [])]
    return list(dict.fromkeys(x for x in out if x))

# 數學版注音檔裡每個字最常見的讀音（臺灣用法）
common = collections.defaultdict(collections.Counter)
mz = open(r'E:\辰光\evaluation\數學英雄傳\zhuyin.js', encoding='utf-8').read()
for text, z in json.loads(mz[mz.index('{'):mz.rindex('}') + 1]).items():
    chars = HAN.findall(text)
    if len(chars) == len(z.split()):
        for c, p in zip(chars, z.split()):
            common[c][p] += 1

# 依詞語指定讀音（後面的規則蓋過前面）
OVERRIDE = json.load(open('zhuyin_fix.json', encoding='utf-8')) if os.path.exists('zhuyin_fix.json') else {}

FALLBACK = json.load(open('zhuyin_fallback.json', encoding='utf-8')) if os.path.exists('zhuyin_fallback.json') else {}

def annotate(text):
    chars = list(text)
    z = {}
    for i, c in enumerate(chars):
        if HAN.match(c):
            r = readings(c)
            z[i] = common[c].most_common(1)[0][0] if common[c] else (r[0] if r else FALLBACK.get(c, ''))
            assert z[i], (c, text)
    for word, val in OVERRIDE.items():
        start = text.find(word)
        while start >= 0:
            for k, p in enumerate(val.split()):
                if p != '-':
                    z[start + k] = p
            start = text.find(word, start + 1)
    return ' '.join(z[i] for i in sorted(z))

QB = json.loads(open('questions.js', encoding='utf-8').read()[10:-2])
texts = []
for grade in ('1上', '1下', '2上', '2下'):
    for unit in QB[grade]:
        texts.append(unit['unit'])
        for q in unit['qs']:
            if q[5] == '字音':
                continue
            texts.append(q[1])
            if q[5] != '字形辨識':
                texts += [o for o in re.split(r'\s*\([A-D]\)', q[2]) if o.strip() and '（' not in o]
ZY = {t: annotate(t) for t in dict.fromkeys(texts) if HAN.search(t)}
json.dump(cache, open('dict_cache.json', 'w', encoding='utf-8'), ensure_ascii=False)
open('zhuyin.js', 'w', encoding='utf-8', newline='\n').write('window.ZY=' + json.dumps(ZY, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(len(ZY), 'strings')

if '--check' in sys.argv:
    seen = collections.defaultdict(list)
    for t, z in ZY.items():
        chars = [(i, c) for i, c in enumerate(t) if HAN.match(c)]
        for (i, c), p in zip(chars, z.split()):
            if len(readings(c)) > 1:
                ctx = t[max(0, i - 1):i + 2]
                if ctx not in [x for x in seen[(c, p)]]:
                    seen[(c, p)].append(ctx)
    for (c, p), v in sorted(seen.items()):
        print(c, p, ' '.join(v[:14]))
