"""由數學英雄傳的頁面產生國語版。後台網址放在 backend_url.txt。"""
import re, shutil, os

SRC = r'E:\辰光\evaluation\數學英雄傳'
URL = 'https://cyysongyy.github.io/chinese-hero/'
GAS = open('backend_url.txt').read().strip() if os.path.exists('backend_url.txt') else ''
s = open(SRC + r'\index.html', encoding='utf-8').read().replace('\r\n', '\n')

def sub(pattern, new, count=1, flags=re.S):
    global s
    s, n = re.subn(pattern, lambda m: new, s, flags=flags)
    assert n >= count, pattern

sub(r"const BACKEND = '[^']*';", "const BACKEND = '%s';" % GAS)
sub(r"const GRADES = \[[^\]]*\];", "const GRADES = ['1上','1下','2上','2下','3上','3下','4上','4下','5上','5下','6上','6下'];")
sub(r"mh_", "ch_")                      # 與數學版同網域，瀏覽器紀錄要分開
sub(r"數學英雄傳", "國語英雄傳")
sub(r"國小 1–6 全年級　數學闖關", "國小 1–6 全年級　國語生字語詞闖關")
sub(r'<p>約 \d 分 \d+ 秒。</p>', '<p>約 2 分 5 秒。</p>')   # 國語版也保留說明影片（student-guide.mp4）
sub(r'\s*<div class="teacher-bar">.*?</div>\s*(?=<p class="note")', '\n    <div class="teacher-bar"><div class="grp"><span class="glab">學生／家長</span><a class="pillbtn" href="student-guide.html">📖 使用說明</a></div><div class="grp"><span class="glab">老師</span><a class="pillbtn" href="teacher.html">👩‍🏫 班級後台</a></div><div class="grp"><a class="pillbtn" href="principal.html">校長後台</a></div></div>\n    ')
if not GAS:
    sub(r'成績會記錄給老師。', '試用版：成績只存在這台電腦。')
sub(r'<script src="(?:hard|figures)\.js"></script>\n', '', 2)
sub(r"if \(useTTS\(\)\) \{", "if (useTTS() && !/注音/.test(it.q)) {")   # 字音題不唸，避免洩題
sub(r"function leave\(\) \{\n    if \(!player\) return;", "function leave() {\n    if (!player || !BACKEND) return;")
sub(r'➕ ➖ ✖️ ➗', '📖 ✏️ 📝')
sub(r'僅供學生練習使用', '僅供校內練習之用')
sub(r'https://cyysongyy\.github\.io/math-hero/', URL)
from semester_patch import patch
if 'curSem' not in s:   # 數學版已含此功能時不重複套用
    s = patch(s)
open('index.html', 'w', encoding='utf-8', newline='\n').write(s)
shutil.copy(SRC + r'\roster.js', 'roster.js')

# 老師頁、校長頁
for src_name, out_name in [('teacher.html', 'teacher.html'), ('math-hero-principal.html', 'principal.html')]:
    p = open(os.path.join(SRC, src_name), encoding='utf-8').read().replace('\r\n', '\n')
    p, n = re.subn(r"(const (?:BACKEND|GAS_URL)\s*=\s*)'[^']*'", lambda m: m.group(1) + "'" + GAS + "'", p)
    assert n == 1, src_name
    p = re.sub(r'<a class="pillbtn" href="teacher-guide\.html">[^<]*</a>', '', p)
    p = p.replace('數學英雄傳', '國語英雄傳').replace('math-hero', 'chinese-hero').replace('mh_', 'ch_').replace('數學', '國語')
    open(out_name, 'w', encoding='utf-8', newline='\n').write(p)
open('README.md', 'w', encoding='utf-8').write(
    '# 國語英雄傳（試用版）\n\n' + URL + '\n\n國小一至六年級國語生字語詞練習。字詞範圍依教育部教育百科公告的南一版生字詞彙表'
    '（上冊 115 學年度、下冊 114 學年度），題目由 AI 協助編寫，未使用課文。本網站與南一書局無關。\n\n'
    '改題目：編輯 `bank/*.txt`，依序執行 `python build.py`、`python make_zhuyin.py`。\n')
open('.gitignore', 'w').write('backend/\ndict_cache.json\n__pycache__/\n')
