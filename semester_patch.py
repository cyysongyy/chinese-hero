"""學生選年級後，依日期自動切換上／下學期題庫（8/1～1/20 上學期；1/21～7/31 下學期）。"""
import re

def patch_class(s):
    """依登入的班級（例如「三甲」）自動選好年級並列出單元；學生仍可從下拉選單改選。"""
    old = "    $('s-grade').selectedIndex = 0;\n    $('unit-area').classList.add('hidden');\n    bookBanner();\n    show('v-home');"
    new = ("    const gi = CN.indexOf(String(player.cls || '')[0]);\n"
           "    if (gi >= 0) { $('s-grade').value = String(gi + 1); loadUnits(); }\n"
           "    else { $('s-grade').selectedIndex = 0; $('unit-area').classList.add('hidden'); }\n"
           "    bookBanner();\n    show('v-home');")
    assert old in s
    return s.replace(old, new, 1)

def patch_sem(s):
    """年級選單旁加「學期」選單：預設依日期自動，學生也可手動改選上／下學期。"""
    def sub(old, new):
        nonlocal s
        assert old in s, old
        s = s.replace(old, new, 1)
    sub('<select id="s-grade"></select><span id="sem-note" class="twnote"></span>',
        '<select id="s-grade"></select>\n    <select id="s-sem" style="margin-top:8px"><option value="">學期：依日期自動</option><option value="上">上學期</option><option value="下">下學期</option></select><span id="sem-note" class="twnote"></span>')
    sub("  function loadUnits() {\n    grade = $('s-grade').value + curSem();\n    $('sem-note').textContent = '　依日期自動選擇：' + gname(grade);",
        "  function loadUnits() {\n    if (!$('s-grade').value) return;\n    const manual = $('s-sem').value;\n    grade = $('s-grade').value + (manual || curSem());\n    $('sem-note').textContent = '　' + (manual ? '已選擇：' : '依日期自動選擇：') + gname(grade);")
    sub("  $('s-grade').onchange = loadUnits;", "  $('s-grade').onchange = loadUnits;\n  $('s-sem').onchange = loadUnits;")
    sub("    const gi = CN.indexOf(", "    $('s-sem').value = '';\n    const gi = CN.indexOf(")
    return s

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
    return patch_sem(patch_class(s))
