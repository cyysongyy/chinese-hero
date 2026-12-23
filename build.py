"""bank/*.txt → questions.js。每課 10 題：4 情境填空、3 辨字（手寫）＋2 注音、1 部首（依教育部辭典資料自動產生）。"""
import json, re, os, random, subprocess, urllib.parse, glob

CACHE = 'dict_cache.json'
cache = json.load(open(CACHE, encoding='utf-8')) if os.path.exists(CACHE) else {}

def lookup(w):
    if w not in cache:
        url = 'https://www.moedict.tw/uni/' + urllib.parse.quote(w)
        r = subprocess.run(['curl', '-s', '-m', '20', '-A', 'quiz-builder', url], capture_output=True)
        try:
            cache[w] = json.loads(r.stdout.decode('utf-8'))
        except ValueError:
            cache[w] = None
        json.dump(cache, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False)
    return cache[w]

# 字典讀音與國小課本習慣不同的詞，不出字音題
SKIP = {'蛻變', '蛻', '操場', '困難', '佩服', '模糊', '早上', '俐落', '蜿蜒', '蜿'}

def zhuyin(word):
    """唯一讀音才回傳，破音字詞跳過"""
    if word in SKIP:
        return None
    d = lookup(word)
    if not d or not d.get('heteronyms'):
        return None
    z = {h.get('bopomofo', '').replace('　', ' ').replace(' ', ' ').strip() for h in d['heteronyms']}
    z = {x for x in z if x}
    if len(z) != 1:
        return None
    z = z.pop()
    if re.search(r'[（(]', z) or len(z.split()) != len(word):
        return None
    return ' '.join(z.split())

TONES = ['', 'ˊ', 'ˇ', 'ˋ']
def tone_variants(z, rng):
    syl = z.split()
    out = []
    for i, s in enumerate(syl):
        if s.startswith('˙'):
            continue
        base = s.rstrip('ˊˇˋ')
        for t in TONES:
            if base + t != s:
                out.append(' '.join(syl[:i] + [base + t] + syl[i + 1:]))
    rng.shuffle(out)
    return out[:3]

RADICALS = '水火木金土口手心人女糸言艸足目日月石竹虫衣宀力刀車雨食門'
ALIAS = {'水': '水（氵）', '火': '火（灬）', '手': '手（扌）', '心': '心（忄）', '人': '人（亻）', '艸': '艸（艹）', '衣': '衣（衤）', '刀': '刀（刂）', '足': '足（⻊）', '食': '食（飠）'}

def item(q, right, wrong, exp, concept, rng):
    opts = [right] + wrong
    rng.shuffle(opts)
    hint = ' '.join(f'({k}){v}' for k, v in zip('ABCD', opts))
    return ['選擇', q, hint, 'ABCD'[opts.index(right)], exp, concept, '']

def lesson(title, chars, lines, rng):
    qs, words = [], []
    gist = [ln.split('|') for ln in lines if ln.startswith('M|')]
    lines = [ln for ln in lines if not ln.startswith('M|')]
    for ln in lines:
        p = ln.split('|')
        if p[0] == 'F':
            q, right, wrong = p[1], p[2], p[3:]
            words.append(right)
            qs.append(item(q, right, wrong, f'這句話要用「{right}」。', '語詞運用', rng))
        else:
            right, wrong = p[1], p[2:]
            words.append(right)
            n = sum(1 for x in qs if x[5] == '字形辨識') + 1
            qs.append(item(f'下面哪一個語詞的寫法完全正確？（{title.split()[0]} 辨字 {n}）', right, wrong, f'正確寫法是「{right}」。', '字形辨識', rng))
        assert len(wrong) == 3 and len(set(wrong + [right])) == 4, ln
    # 注音
    got = 0
    for w in dict.fromkeys(words):
        if got == 2:
            break
        if not (2 <= len(w) <= 3) or re.search('[一不]', w) or not any(c in chars for c in w):
            continue
        z = zhuyin(w)
        if not z:
            continue
        v = tone_variants(z, rng)
        if len(v) == 3:
            qs.append(item(f'「{w}」的注音是哪一個？', z, v, f'「{w}」讀作 {z}。', '字音', rng))
            got += 1
    # 部首
    pool = list(chars)
    rng.shuffle(pool)
    for c in pool:
        d = lookup(c)
        r = d and d.get('radical')
        if r and r in RADICALS and r != c:
            wrong = rng.sample([x for x in RADICALS if x != r and x not in c], 3)
            qs.append(item(f'「{c}」字的部首是什麼？', ALIAS.get(r, r), [ALIAS.get(x, x) for x in wrong], f'「{c}」的部首是「{ALIAS.get(r, r)}」。', '部首', rng))
            break
    # 低年級語詞少：不足 10 題時，用本課其他語詞或單字補字音題
    used = {x[1] for x in qs}
    for w in list(dict.fromkeys(words)) + list(chars):
        if len(qs) >= 10:
            break
        q = f'「{w}」的注音是哪一個？'
        if q in used or len(w) > 3 or re.search('[一不]', w):
            continue
        z = zhuyin(w)
        v = tone_variants(z, rng) if z else []
        if len(v) == 3:
            qs.append(item(q, z, v, f'「{w}」讀作 {z}。', '字音', rng))
    assert len(qs) == 10, (title, len(qs))
    for p in gist:  # 課文大意題（有查到課文內容的課才有），排在最後
        assert len(set(p[2:])) == 4, p
        qs.append(item(p[1], p[2], p[3:], f'重點是「{p[2]}」。', '課文大意', rng))
    return {'unit': title, 'qs': qs}

QB = {}
for path in sorted(glob.glob('bank/*.txt')):
    grade = os.path.splitext(os.path.basename(path))[0]
    units, cur = [], None
    for ln in open(path, encoding='utf-8').read().split('\n'):
        if ln.startswith('##'):
            title, chars = ln[2:].strip().split('|')
            cur = (title, chars, [])
            units.append(cur)
        elif ln.strip():
            cur[2].append(ln.strip())
    QB[grade] = [lesson(t, c, l, random.Random(grade + t)) for t, c, l in units]
# 課文深究題（自編，不含課文原文）：依「第N課」併入對應單元，排在最後
if os.path.exists('deep_questions.json'):
    for grade, items in json.load(open('deep_questions.json', encoding='utf-8')).items():
        for q in items:
            no = re.match(r'第(\d+)課', q[6]).group(1)
            u = next(u for u in QB[grade] if re.match(r'第%s課' % no, u['unit']))
            u['qs'].append(['選擇'] + q[1:6] + [''])
open('questions.js', 'w', encoding='utf-8', newline='\n').write('window.QB=' + json.dumps(QB, ensure_ascii=False, separators=(',', ':')) + ';\n')
print({g: sum(len(u['qs']) for u in v) for g, v in QB.items()})
