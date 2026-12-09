"""由數學版後台產生國語版 backend/Code.gs（含密碼，backend/ 不上傳 GitHub）。"""
import os, re, json, subprocess

src = open(r'E:\辰光\evaluation\數學英雄傳\backend\Code_secure.gs', encoding='utf-8-sig').read().replace('\r\n', '\n')
roster = json.loads(subprocess.run(['node', '-e', "global.window={};require('./roster.js');process.stdout.write(JSON.stringify(window.ROSTER))"],
                                   capture_output=True, check=True).stdout.decode('utf-8'))
rows = [[c, int(seat), name] for c, lst in roster.items() for seat, name in lst]

s, n = re.subn(r"var SS_ID = '[^']*';", "var SS_ID = ''; // 綁定在試算表上的指令碼，用目前這份試算表", src)
assert n == 1
s = s.replace('數學英雄傳', '國語英雄傳').replace('https://cyysongyy.github.io/math-hero/', 'https://cyysongyy.github.io/chinese-hero/').replace('「數學英雄」', '「國語英雄」')
a = s.index('// 安裝（取代舊的程式）：'); b = s.index('// 密碼規則：')
s = s[:a] + """// 安裝：
// 1. 新試算表「國語英雄」→「擴充功能」→「Apps Script」，把這整個檔案貼進 Code.gs，儲存。
// 2. 上方函式選單選「初始設定」→「執行」→ 允許授權。
// 3. 右上「部署」→「新增部署作業」→ 類型「網頁應用程式」
//    → 執行身分「我」、誰可以存取「任何人」→「部署」→ 複製網址。
""" + s[b:]
s += """
// ================================================================
// 第一次安裝執行一次：建立成績分頁、學生名單、班級密碼（重複執行不會清掉資料）
// ================================================================
var INIT_ROSTER = """ + json.dumps(rows, ensure_ascii=False, separators=(',', ':')) + """;
function 初始設定() {
  sheet_(SH_LOG, LOG_HEAD);
  var sh = rosterSheet_();
  INIT_ROSTER.forEach(function (r) {
    if (!findRosterRow_(sh, r[0], String(r[1]))) sh.appendRow([r[0], r[1], r[2], 0, 0, 0, 0]);
  });
  建立班級密碼();
}
"""
# 建立班級密碼 會把預設碼寫回 001，但不動老師自訂密碼
os.makedirs('backend', exist_ok=True)
open('backend/Code.gs', 'w', encoding='utf-8', newline='\n').write(s)
print('students', len(rows), 'classes', len(roster))
