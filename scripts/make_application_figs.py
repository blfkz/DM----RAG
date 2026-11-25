"""
scripts/make_application_figs.py
申报书图文并茂版配套图(黑白学术风):
  图B 简号硬校验流程  图C 可追溯子图结构示意
  图D 失实率三组对照柱状  图E 消融实验柱状
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

FONT_PATH = r"C:\Windows\Fonts\simhei.ttf"
OUT = Path("docs")

WHITE, INK = (255, 255, 255), (0, 0, 0)
GREY = (60, 60, 60)
BOX_BG = (248, 248, 248)
BAR_BG = (225, 225, 225)
BAR_HL = (90, 90, 90)


def _font(size):
    return ImageFont.truetype(FONT_PATH, size)


def draw_box(d, x1, y1, x2, y2, text, fs=16, bg=BOX_BG):
    d.rounded_rectangle([x1, y1, x2, y2], radius=6, fill=bg, outline=INK, width=2)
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


def draw_arrow(d, x1, y1, x2, y2, label=""):
    d.line([x1, y1, x2, y2], fill=GREY, width=2)
    if x2 > x1:
        d.polygon([(x2 - 12, y2 - 5), (x2 - 12, y2 + 5), (x2, y2)], fill=GREY)
    else:
        d.polygon([(x2 + 12, y2 - 5), (x2 + 12, y2 + 5), (x2, y2)], fill=GREY)
    if label:
        f = _font(14)
        bbox = d.textbbox((0, 0), label, font=f)
        w = bbox[2] - bbox[0]
        d.text(((x1 + x2) / 2 - w / 2, (y1 + y2) / 2 - 18), label, font=f, fill=INK)


def fig_hardcheck(path):
    W, H = 1150, 330
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    d.text((30, 14), "图 3 简号硬校验流程", font=_font(22), fill=INK)
    draw_box(d, 30, 70, 240, 180, "模型回答 a\n提取简号集合 S_a")
    draw_box(d, 290, 70, 500, 180, "检索片段简号集合 S_d")
    draw_box(d, 550, 70, 780, 180, "校验:S_a ⊆ S_d ?")
    draw_box(d, 830, 50, 1100, 110, "通过:输出回答\n(附引用溯源)")
    draw_box(d, 830, 150, 1100, 210, "违反:保守模板\n重生成一次\n再违反则拒答")
    draw_arrow(d, 240, 125, 290, 125)
    draw_arrow(d, 500, 125, 550, 125)
    draw_arrow(d, 780, 100, 830, 80, "是")
    draw_arrow(d, 780, 150, 830, 180, "否")
    d.text((30, 280), "核心公式:S_a ⊆ S_d(程序化集合校验,零误伤:编造简号必被拦截,真实简号必在片段中)",
           font=_font(16), fill=GREY)
    img.save(path)
    print(f"[图B] {path}")


def fig_subgraph(path):
    W, H = 1150, 430
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    d.text((30, 14), "图 4 可追溯子图结构示意(共现/缀合/行政语境三类边)", font=_font(22), fill=INK)
    # 实体节点
    nodes = {"少内": (150, 130), "遷陵": (420, 90), "卅二年": (420, 230),
             "令史": (700, 130), "洞庭郡": (420, 350)}
    for name, (x, y) in nodes.items():
        d.ellipse([x - 55, y - 28, x + 55, y + 28], fill=BOX_BG, outline=INK, width=2)
        f = _font(18)
        bbox = d.textbbox((0, 0), name, font=f)
        d.text((x - (bbox[2] - bbox[0]) / 2, y - 10), name, font=f, fill=INK)
    # 边:共现(实线,标简号)、缀合(虚线)
    d.line([205, 130, 365, 95], fill=INK, width=2)  # 少内-遷陵 共现
    d.text((250, 92), "共现于简93", font=_font(14), fill=GREY)
    d.line([205, 140, 365, 225], fill=INK, width=2)  # 少内-卅二年
    d.text((240, 195), "共现于简186", font=_font(14), fill=GREY)
    d.line([475, 105, 645, 125], fill=INK, width=2)  # 遷陵-令史 行政语境
    d.text((500, 88), "行政语境(第七層)", font=_font(14), fill=GREY)
    d.line([475, 245, 645, 140], fill=INK, width=2)  # 卅二年-令史
    d.text((520, 205), "共现于简42", font=_font(14), fill=GREY)
    d.line([440, 250, 440, 322], fill=INK, width=2)  # 卅二年-洞庭郡
    d.text((452, 290), "缀合依据(已发表成果)", font=_font(14), fill=GREY)
    d.text((750, 150), "每条边锚定来源简号\n图不生成文本\n仅输出受约束关联路径",
           font=_font(16), fill=INK)
    d.text((30, 395), "推理规则:P(e) = { (e, x, s) | R_co(e, x, s) ∈ E }(关联路径必然可核查)",
           font=_font(16), fill=GREY)
    img.save(path)
    print(f"[图C] {path}")


def fig_bars(path, title, labels, values, hl_idx=-1, ylabel="失实率(%)"):
    W, H = 1150, 420
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    d.text((30, 14), title, font=_font(22), fill=INK)
    n = len(labels)
    area_l, area_r, top, bottom = 90, W - 40, 60, H - 90
    maxv = max(values) * 1.15
    bw = (area_r - area_l) / n * 0.55
    gap = (area_r - area_l) / n
    for i, v in enumerate(values):
        x0 = area_l + i * gap + (gap - bw) / 2
        h = (v / maxv) * (bottom - top)
        color = BAR_HL if i == hl_idx else BAR_BG
        d.rectangle([x0, bottom - h, x0 + bw, bottom], fill=color, outline=INK, width=1)
        f = _font(15)
        txt = f"{v}%"
        bbox = d.textbbox((0, 0), txt, font=f)
        d.text((x0 + bw / 2 - (bbox[2] - bbox[0]) / 2, bottom - h - 24), txt, font=f, fill=INK)
        # 标签(竖排换行)
        for j, ch in enumerate(labels[i]):
            bbox2 = d.textbbox((0, 0), ch, font=f)
            d.text((x0 + bw / 2 - (bbox2[2] - bbox2[0]) / 2, bottom + 8 + j * 20), ch, font=f, fill=INK)
    d.text((area_l, top - 30), ylabel, font=_font(15), fill=GREY)
    img.save(path)
    print(f"[柱状] {path}")


def main():
    fig_hardcheck(OUT / "图3_简号硬校验流程.png")
    fig_subgraph(OUT / "图4_可追溯子图示意.png")
    fig_bars(OUT / "图5_失实率对照.png", "图 5 不同方法失实率对照(修正协议)",
             ["纯大模型", "基础RAG", "Self-RAG式", "三层防幻觉", "AG-CRAG", "AG-CRAG+图谱"],
             [44.92, 11.49, 11.71, 8.19, 5.28, 4.48], hl_idx=5)
    fig_bars(OUT / "图6_消融实验.png", "图 6 消融实验(关闭各组件后的失实率)",
             ["完整方法", "无图谱", "无锚点检索", "无简号校验", "无保守分级"],
             [4.48, 6.08, 4.67, 9.46, 5.10], hl_idx=0)


if __name__ == "__main__":
    main()
