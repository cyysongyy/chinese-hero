"""學生選年級後，依日期自動切換上／下學期題庫（8/1～1/20 上學期；1/21～7/31 下學期）。"""
import re

def patch(s):
    def sub(pattern, new):
        nonlocal s
        s, n = re.subn(pattern, lambda m: new, s, count=1, flags=re.S)
        assert n == 1, pattern
    # 年級下拉選單：只列一～六年級
    sub(r"GRADES\.forEach\(g => \$\('s-grade'\)\.append\(el\('option', \{ value: g \}, gname\(g\)\)\)\);",
        "CN.forEach((c, i) => $('s-grade').append(el('option', { value: String(i + 1) }, c + '年級')));")
    # 依日期決定學期
    sub(r"function loadUnits\(\) \{\n    grade = \$\('s-grade'\)\.value;",
        "function curSem() { const d = new Date(), m = d.getMonth() + 1, day = d.getDate(); return (m >= 8 || (m === 1 && day <= 20)) ? '上' : '下'; }\n"
        "  function loadUnits() {\n    grade = $('s-grade').value + curSem();\n"
        "    $('sem-note').textContent = '　依日期自動選擇：' + gname(grade);")
    sub(r'<select id="s-grade"></select>', '<select id="s-grade"></select><span id="sem-note" class="twnote"></span>')
    return s
