"""
scripts/apply_official_format.py
按《文件格式》要求重排申报书终稿(基于组员版):
- 页面:上3.7 下3.5 左2.8 右2.6cm
- 标题(申报书):方正小标宋简体 2号(22pt)居中
- 一级标题:黑体 3号(16pt);二级:楷体加粗 3号;三级:仿宋GB2312 3号
- 正文:仿宋GB2312 3号(16pt),两端对齐,首行缩进2字符,行距固定29磅
- 公式段:居中加粗保留;图题:仿宋小四居中
- 页码:页脚右侧
"""
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

SRC = '组员版_修复可编辑.docx'
DST = 'docs/申报书_终稿_公文格式.docx'

H1_RE = re.compile(r'^[1-5]\.\s*\S|^[一二三四五]、')      # 一级标题
H2_RE = re.compile(r'^[1-5]\.[1-9]\s')                     # 二级标题
H3_RE = re.compile(r'^[1-5]\.[1-9]\.[1-9]')                # 三级标题
FORMULA_RE = re.compile(r'^.*[Σ∈⊆⇒∧]\s*\(\d{1,2}\)\s*$|^.*=.*\(\d{1,2}\)\s*$')


def set_run(run, cn_font, size, bold=False, ascii_font=None):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = ascii_font or 'Times New Roman'
    rPr = run._element.get_or_add_rPr()
    rPr.get_or_add_rFonts().set(qn('w:eastAsia'), cn_font)
    rPr.get_or_add_rFonts().set(qn('w:ascii'), ascii_font or 'Times New Roman')
    rPr.get_or_add_rFonts().set(qn('w:hAnsi'), ascii_font or 'Times New Roman')


def style_para(p, cn_font, size, bold=False, center=False, indent=True):
    for run in p.runs:
        set_run(run, cn_font, size, bold)
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.first_line_indent = Pt(0) if (center or not indent) else Pt(size * 2)
    pf.line_spacing = Pt(29)  # 固定值29磅
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)


def main():
    doc = Document(SRC)

    # 1) 页边距
    sec = doc.sections[0]
    sec.top_margin = Cm(3.7)
    sec.bottom_margin = Cm(3.5)
    sec.left_margin = Cm(2.8)
    sec.right_margin = Cm(2.6)

    # 2) 封面段落(正文前的段落)
    cover_titles = {
        '湖南省社会科学研究基地里耶秦简研究院开放基金项目': ('方正小标宋简体', 22, True, True),
        '申报书': ('方正小标宋简体', 22, True, True),
        '2026年11月制': ('仿宋_GB2312', 16, False, True),
        '申请人承诺': ('黑体', 16, True, True),
        '申请人（签章）': ('黑体', 16, False, True),
        '年   月   日': ('黑体', 16, False, True),
    }
    for p in doc.paragraphs:
        t = p.text.strip()
        if t in cover_titles:
            font, size, bold, center = cover_titles[t]
            style_para(p, font, size, bold, center=center, indent=False)
        elif t.startswith(('项目名称', '项目类别', '申 请 人', '所在单位', '填表日期')):
            style_para(p, '仿宋_GB2312', 16, center=True, indent=False)
        elif p.text.strip() and '认真阅读' in p.text:
            style_para(p, '仿宋_GB2312', 16, indent=True)
        elif t == '协同失实抑制研究':  # 项目名称断行的第二行,也居中
            style_para(p, '仿宋_GB2312', 16, center=True, indent=False)

    # 3) 表格2(课题设计论证)内全文
    cell = doc.tables[1].rows[0].cells[0]
    for p in cell.paragraphs:
        t = p.text.strip()
        if not t:
            continue
        if p.paragraph_format.tab_stops:
            # 公式段:居中加粗,保留
            for run in p.runs:
                set_run(run, '仿宋_GB2312', 16, bold=True)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = Pt(29)
            continue
        if t.startswith('图') and len(t) < 40:
            # 图题
            style_para(p, '仿宋_GB2312', 12, bold=True, center=True, indent=False)
            continue
        if H3_RE.match(t):
            style_para(p, '仿宋_GB2312', 16, bold=True, indent=False)
        elif H2_RE.match(t) and len(t) < 45:
            style_para(p, '楷体', 16, bold=True, indent=False)
        elif H1_RE.match(t) and len(t) < 40 and not re.match(r'^\d+\.\d', t):
            style_para(p, '黑体', 16, bold=False, indent=False)
        elif re.match(r'^[（(]\d+[）)]', t) or re.match(r'^\[\d+\]', t):
            # 列表条目/参考文献:不缩进
            style_para(p, '仿宋_GB2312', 16, indent=False)
        else:
            style_para(p, '仿宋_GB2312', 16, indent=True)

    # 4) 表格3(研究基础)
    cell3 = doc.tables[2].rows[0].cells[0]
    for p in cell3.paragraphs:
        t = p.text.strip()
        if not t:
            continue
        if re.match(r'^[1-6]\.\s', t) and len(t) < 40:
            style_para(p, '黑体', 16, indent=False)
        elif t.startswith('本表参照'):
            style_para(p, '仿宋_GB2312', 10.5, indent=False)
        else:
            style_para(p, '仿宋_GB2312', 16, indent=True)

    # 5) 页码:页脚右侧
    footer = sec.footer
    fp = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    from docx.oxml import OxmlElement
    fld = OxmlElement('w:fldSimple')
    fld.set(qn('w:instr'), 'PAGE')
    fp._element.append(fld)

    doc.save(DST)
    print(f'[完成] {DST}')


if __name__ == '__main__':
    main()
