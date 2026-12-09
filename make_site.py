"""由數學英雄傳的 index.html 產生國語版（試用版：尚未接成績後台）。"""
import re, shutil

SRC = r'E:\辰光\evaluation\數學英雄傳'
URL = 'https://cyysongyy.github.io/chinese-hero/'
s = open(SRC + r'\index.html', encoding='utf-8').read().replace('\r\n', '\n')

def sub(pattern, new, count=1, flags=re.S):
    global s
    s, n = re.subn(pattern, lambda m: new, s, flags=flags)
    assert n >= count, pattern

sub(r"const BACKEND = '[^']*';", "const BACKEND = ''; // 國語版成績後台尚未建立")
sub(r"const GRADES = \[[^\]]*\];", "const GRADES = ['3上','3下'];")
sub(r"mh_", "ch_")                      # 與數學版同網域，瀏覽器紀錄要分開
sub(r"數學英雄傳", "國語英雄傳")
sub(r"國小 1–6 全年級　數學闖關", "三年級　國語生字語詞闖關")
sub(r'\s*<div class="howto">.*?</video>\s*</div>', '')
sub(r'\s*<div class="teacher-bar">.*?</div>\s*(?=<p class="note")', '\n    ')
sub(r'成績會記錄給老師。', '試用版：成績只存在這台電腦。')
sub(r'<script src="(?:hard|zhuyin|figures)\.js"></script>\n', '', 3)
sub(r'\s*<div class="qr-box">.*?class="qr-url" id="qr-url"></div>\s*</div>', '')
sub(r"\$\('qr-url'\)\.textContent = '[^']*';", '')
sub(r"function leave\(\) \{\n    if \(!player\) return;", "function leave() {\n    if (!player || !BACKEND) return;")
sub(r'➕ ➖ ✖️ ➗', '📖 ✏️ 📝')
sub(r'grid-template-columns:200px 1fr; gap:26px;', 'grid-template-columns:1fr; gap:26px;')
sub(r'</style>', '  .login-body { text-align:center; } .login-body .steps { justify-content:center; }\n</style>')
open('index.html', 'w', encoding='utf-8', newline='\n').write(s)
shutil.copy(SRC + r'\roster.js', 'roster.js')
open('README.md', 'w', encoding='utf-8').write(
    '# 國語英雄傳（試用版）\n\n' + URL + '\n\n三年級國語生字語詞練習。字詞範圍依教育部教育百科公告的南一版生字詞彙表'
    '（上冊 115 學年度、下冊 114 學年度），題目由 AI 協助編寫，未使用課文。本網站與南一書局無關。\n\n'
    '改題目：編輯 `bank/*.txt`，執行 `python build.py`。\n')
open('.gitignore', 'w').write('backend/\ndict_cache.json\n__pycache__/\n')
