"""
scripts/make_word_formulas.py
把论文中的 4 个文本公式替换为 Word 原生公式对象(OMML),
满足老师批注要求:公式用 Word 公式编辑器、矢量渲染、变量斜体。
"""
from docx import Document
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

DOC = 'docs/秦简论文_公文格式.docx'


def t(text):
    """普通文本 run。"""
    return '<m:r><m:t xml:space="preserve">' + text + '</m:t></m:r>'


def i(text):
    """斜体变量 run(数学惯例)。"""
    return ('<m:r><m:rPr><m:sty m:val="i"/></m:rPr>'
            '<m:t xml:space="preserve">' + text + '</m:t></m:r>')


def sSub(base, sub):
    """下标。"""
    return '<m:sSub><m:e>' + base + '</m:e><m:sub>' + sub + '</m:sub></m:sSub>'


def frac(num, den):
    """分数。"""
    return '<m:f><m:num>' + num + '</m:num><m:den>' + den + '</m:den></m:f>'


def nary(char, sub, sup, body):
    """带上下限的求和运算符。"""
    return ('<m:nary><m:naryPr><m:chr m:val="' + char + '"/></m:naryPr>'
            '<m:sub>' + sub + '</m:sub><m:sup>' + sup + '</m:sup>'
            '<m:e>' + body + '</m:e></m:nary>')


NS = ('xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
      'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"')


def wrap(inner):
    return ('<m:oMathPara ' + NS + '><m:oMath>' + inner + '</m:oMath></m:oMathPara>')


# 公式1:RRF(d) = Σ(r∈{v,k}) 1/(k+rank_r(d))
F1 = wrap(
    i("RRF") + t("(") + i("d") + t(")") + t("=")
    + nary("∑", t("r∈{v,k}"), t(""),
           frac(t("1"), t("k+") + sSub(i("rank"), i("r")) + t("(") + i("d") + t(")")))
)

# 公式2:S_a ⊆ S_d
F2 = wrap(sSub(i("S"), i("a")) + t("⊆") + sSub(i("S"), i("d")))

# 公式3:P(e) = {(e,x,s) | R_co(e,x,s) ∈ E}
F3 = wrap(
    i("P") + t("(") + i("e") + t(")") + t("=")
    + t("{(") + i("e") + t(",") + i("x") + t(",") + i("s") + t(")") + t("|")
    + sSub(i("R"), t("co")) + t("(") + i("e") + t(",") + i("x") + t(",") + i("s") + t(")")
    + t("∈") + i("E") + t("}")
)

# 公式4:H(a) = |A_u| / |A|
F4 = wrap(
    i("H") + t("(") + i("a") + t(")") + t("=")
    + frac(t("|") + sSub(i("A"), i("u")) + t("|"), t("|") + i("A") + t("|"))
)

FORMULAS = {
    'RRF(d)': F1,
    'S_a': F2,
    'P(e)': F3,
    'H(a)': F4,
}


def main():
    doc = Document(DOC)
    replaced = 0
    for p in doc.paragraphs:
        tt = p.text.strip()
        if not tt:
            continue
        for key, omml in FORMULAS.items():
            if tt.startswith(key) and '=' in tt and (
                    'Σ' in tt or '⊆' in tt or '∈' in tt or ('|' in tt and 'H(a)' in tt)):
                for run in list(p.runs):
                    run._element.getparent().remove(run._element)
                p._element.append(parse_xml(omml))
                replaced += 1
                break
    doc.save(DOC)
    print(f'已替换 {replaced}/4 个公式为 Word 原生公式对象')


if __name__ == '__main__':
    main()
