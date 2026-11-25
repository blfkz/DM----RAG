"""
scripts/make_roadmap_fig.py
申报书用:技术路线链路图(关键科学问题→研究方法→研究成果,一一对应闭环)。
黑白学术风格,三行链路。
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

FONT_PATH = r"C:\Windows\Fonts\simhei.ttf"
OUT = Path("docs/技术路线链路图.png")

WHITE, INK = (255, 255, 255), (0, 0, 0)
BOX_BG = (248, 248, 248)
ARROW_GREY = (60, 60, 60)


def _font(size):
    return ImageFont.truetype(FONT_PATH, size)


def draw_box(d, x1, y1, x2, y2, text, fs=17, bold=False):
    d.rounded_rectangle([x1, y1, x2, y2], radius=6, fill=BOX_BG, outline=INK, width=2)
    f = _font(fs)
    lines = text.split("\n")
    line_h = fs + 6
    total_h = line_h * len(lines)
    y = (y1 + y2) / 2 - total_h / 2 + 3
    for ln in lines:
        bbox = d.textbbox((0, 0), ln, font=f)
        w = bbox[2] - bbox[0]
        d.text(((x1 + x2) / 2 - w / 2, y), ln, font=f, fill=INK)
        y += line_h


def draw_arrow(d, x1, y1, x2, y2):
    d.line([x1, y1, x2, y2], fill=ARROW_GREY, width=2)
    d.polygon([(x2 - 12, y2 - 5), (x2 - 12, y2 + 5), (x2, y2)], fill=ARROW_GREY)


def main():
    W, H = 1500, 620
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    d.text((W / 2 - 220, 18), "图 2 技术路线链路图(问题—方法—成果)", font=_font(26), fill=INK)

    col_x = [40, 560, 1080]
    col_w = 380
    heads = ["关键科学问题", "对应研究方法", "对应研究成果"]
    rows = [
        ("问题1:残损简牍检索召回不足\n(异体字、通假字导致证据缺失)",
         "锚点混合检索\n+证据充分度分级\n+简号硬校验",
         "检索模块与失实判定规则\n(硬校验阻断编造简号)"),
        ("问题2:残简补全缺乏可核查依据\n(自由生成致误缀残简)",
         "三类关系可追溯子图\n+受约束关联路径\n+路径落地释文原文",
         "可追溯图谱证据集\n(补全依据锚定原文)"),
        ("问题3:协同效果缺少组件级验证\n(无法判定抑制来源)",
         "差异化对照实验\n+声明级失实率指标\n+人工独立判定",
         "评估协议与对照结论\n(剥离各组件边际贡献)"),
    ]

    for i, h in enumerate(heads):
        draw_box(d, col_x[i], 78, col_x[i] + col_w, 128, h, fs=18, bold=True)

    row_y = [160, 300, 440]
    for ri, (q, m, r) in enumerate(rows):
        y = row_y[ri]
        draw_box(d, col_x[0], y, col_x[0] + col_w, y + 110, q, fs=16)
        draw_box(d, col_x[1], y, col_x[1] + col_w, y + 110, m, fs=16)
        draw_box(d, col_x[2], y, col_x[2] + col_w, y + 110, r, fs=16)
        mid = y + 55
        draw_arrow(d, col_x[0] + col_w + 8, mid, col_x[1] - 8, mid)
        draw_arrow(d, col_x[1] + col_w + 8, mid, col_x[2] - 8, mid)

    d.text((W / 2 - 340, 578), "三个问题与三组方法、三项成果一一对应,构成“界定问题→设计方法→产出成果→验证协同”的闭环",
           font=_font(17), fill=ARROW_GREY)
    img.save(OUT)
    print(f"[完成] {OUT}")


if __name__ == "__main__":
    main()
