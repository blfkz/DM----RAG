"""
scripts/apply_official_format_paper.py
把《文件格式》公文排版规范套用到论文(秦简论文初稿):
- 页面:上3.7 下3.5 左2.8 右2.6cm
- 大标题:方正小标宋简体 2号(22pt)居中
- 一级标题(1./2.):黑体 3号;二级(1.1):楷体加粗 3号;三级(1.1.1):仿宋GB2312 3号加粗
- 正文:仿宋GB2312 3号(16pt),两端对齐,首行缩进2字符,行距固定29磅
- 公式段:居中加粗;图题:仿宋小四居中;页码:页脚右侧
"""
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

SRC = 'docs/秦简论文初稿.docx'
DST = 'docs/秦简论文_公文格式.docx'

H1_RE = re.compile(r'^[1-7]\s+\S|^[1-7]\.\s*\S|^[一二三四五六七]、')  # 一级标题("1 引言"或"1.")
H2_RE = re.compile(r'^[1-7]\.[1-9]\s')                          # 二级标题
H3_RE = re.compile(r'^[1-7]\.[1-9]\.[1-9]')                     # 三级标题


def set_run(run, cn_font, size, bold=False, ascii_font='Times New Roman'):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = ascii_font
    rPr = run._element.get_or_add_rPr()
    rPr.get_or_add_rFonts().set(qn('w:eastAsia'), cn_font)
    rPr.get_or_add_rFonts().set(qn('w:ascii'), ascii_font)
    rPr.get_or_add_rFonts().set(qn('w:hAnsi'), ascii_font)


def style_para(p, cn_font, size, bold=False, center=False, indent=True, justify=True):
    for run in p.runs:
        set_run(run, cn_font, size, bold)
    p.alignment = (WD_ALIGN_PARAGRAPH.CENTER if center
                   else (WD_ALIGN_PARAGRAPH.JUSTIFY if justify else None))
    pf = p.paragraph_format
    pf.first_line_indent = Pt(0) if (center or not indent) else Pt(size * 2)
    pf.line_spacing = Pt(29)
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)


def main():
    doc = Document(SRC)

    # 页面与页码
    sec = doc.sections[0]
    sec.top_margin = Cm(3.7)
    sec.bottom_margin = Cm(3.5)
    sec.left_margin = Cm(2.8)
    sec.right_margin = Cm(2.6)
    from docx.oxml import OxmlElement
    footer = sec.footer
    fp = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fld = OxmlElement('w:fldSimple')
    fld.set(qn('w:instr'), 'PAGE')
    fp._element.append(fld)

    for p in doc.paragraphs:
        t = p.text.strip()
        if not t:
            continue
        # 大标题(第一行,含 AG-CRAG)
        if p is doc.paragraphs[0] or (t.startswith('AG-CRAG:') and len(t) < 60):
            style_para(p, '方正小标宋简体', 22, bold=True, center=True, indent=False, justify=False)
        elif t.startswith('**摘要**') or t.startswith('**关键词') or t.startswith('**中图分类号'):
            style_para(p, '仿宋_GB2312', 16, indent=True)
        elif t.startswith('邓铭') or t.startswith('(吉首大学'):
            style_para(p, '仿宋_GB2312', 16, center=True, indent=False, justify=False)
        elif p.paragraph_format.tab_stops:  # 公式段
            for run in p.runs:
                set_run(run, '仿宋_GB2312', 16, bold=True)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = Pt(29)
        elif re.match(r'^图\s*\d|^Fig\.', t) and len(t) < 50:  # 图题
            style_para(p, '仿宋_GB2312', 12, bold=True, center=True, indent=False, justify=False)
        elif re.match(r'^表\s*\d|^Table', t) and len(t) < 60:  # 表题
            style_para(p, '仿宋_GB2312', 12, bold=True, center=True, indent=False, justify=False)
        elif H3_RE.match(t):
            style_para(p, '仿宋_GB2312', 16, bold=True, indent=False)
        elif H2_RE.match(t) and len(t) < 50:
            style_para(p, '楷体', 16, bold=True, indent=False)
        elif H1_RE.match(t) and len(t) < 40 and not re.match(r'^\d+\.\d', t) and not re.match(r'^\d\s+\d', t):
            style_para(p, '黑体', 16, indent=False)
        elif re.match(r'^\[\d+\]', t) or re.match(r'^[（(]\d+[）)]', t):  # 文献/列举条目
            style_para(p, '仿宋_GB2312', 16, indent=False)
        else:
            style_para(p, '仿宋_GB2312', 16, indent=True)

    doc.save(DST)
    print(f'[完成] {DST}')


if __name__ == '__main__':
    main()
