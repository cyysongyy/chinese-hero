"""從教育部教育百科抓南一版各冊生字語詞表 → words.json（上冊 115 學年度、下冊 114 學年度）。"""
import json, re, subprocess, html

def get(url):
    return subprocess.run(['curl', '-s', '-m', '30', url], capture_output=True).stdout.decode('utf-8', 'replace')

def cells(tr):
    return [html.unescape(re.sub(r'<[^>]+>', '', td)).strip() for td in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]

out = {}
for g in range(1, 7):
    for sem, ycode in (('上', '11501'), ('下', '11402')):
        lessons = []
        for i in range(1, 17):
            page = get(f'https://pedia.cloud.edu.tw/Bookmark/TCollection?TextNameId=010{2}0{g}{ycode}{i:02d}')
            m = re.search(r'生字詞彙表：\s*([^<]+)', page)
            chars, words = [], []
            for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', page, re.S):
                c = cells(tr)
                if len(c) >= 2 and c[0] == '生字':
                    chars.append(c[1])
                elif len(c) >= 2 and c[0] == '語詞':
                    words.append(c[1])
            if not chars:
                continue
            lessons.append({'no': i, 'title': html.unescape(m.group(1)).strip() if m else '', 'chars': ''.join(dict.fromkeys(chars)), 'words': list(dict.fromkeys(words))})
        out[f'{g}{sem}'] = lessons
        print(g, sem, len(lessons), flush=True)
json.dump(out, open('words.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
