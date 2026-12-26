# -*- coding: utf-8 -*-
"""绘制系统架构图（图注由 Word 生成，图内不重复标题）。"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "shots")
os.makedirs(OUT, exist_ok=True)
FONT = "C:/Windows/Fonts/msyh.ttc"
FONTB = "C:/Windows/Fonts/msyhbd.ttc"


def box(d, xy, text, fill="#F7F4EC", outline="#8C7B5F", fs=21, bold=False):
    d.rectangle(xy, fill=fill, outline=outline, width=2)
    f = ImageFont.truetype(FONTB if bold else FONT, fs)
    lines = text.split("\n")
    hs = [d.textbbox((0, 0), ln, font=f)[3] for ln in lines]
    h = sum(hs) + 6 * (len(lines) - 1)
    y = xy[1] + ((xy[3] - xy[1]) - h) / 2
    for ln, lh in zip(lines, hs):
        w = d.textbbox((0, 0), ln, font=f)[2]
        d.text((xy[0] + (xy[2] - xy[0] - w) / 2, y), ln, font=f, fill="#2B2118")
        y += lh + 6


def arrow(d, p1, p2):
    d.line([p1, p2], fill="#8C7B5F", width=3)
    x, y = p2
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    if abs(dx) > abs(dy):
        s = 1 if dx > 0 else -1
        d.polygon([(x, y), (x - 13 * s, y - 7), (x - 13 * s, y + 7)], fill="#8C7B5F")
    else:
        s = 1 if dy > 0 else -1
        d.polygon([(x, y), (x - 7, y - 13 * s), (x + 7, y - 13 * s)], fill="#8C7B5F")


cv = Image.new("RGB", (1400, 860), "#FFFFFF")
d = ImageDraw.Draw(cv)
f19 = ImageFont.truetype(FONT, 19)
f22 = ImageFont.truetype(FONTB, 22)

box(d, (30, 90, 390, 640),
    "data/  唯一数据源\n\nsources.tsv\n21 条来源\n\nentities.tsv\n81 个实体\n\n"
    "relations.tsv\n92 条关系\n\nslips.tsv\n14 条简牍", fs=20)
box(d, (30, 675, 390, 790), "src/\ntemplate.html · styles.css · app.js", fs=20)
box(d, (470, 150, 790, 330), "tools/build.py\n校验 id 唯一性、外键、\n来源完整性、简牍引用", fs=20)
box(d, (470, 380, 790, 500), "tools/metrics.py\n风格指标离线复核\n（与 app.js 同一算法）", fs=20)
box(d, (880, 150, 1250, 300), "index.html\n单文件页面\n内联 DATA / CSS / JS，约 106 KB", fs=20, fill="#EFF3E8")
box(d, (880, 360, 1250, 470), "doubao-html 托管\n在线访问地址", fs=20, fill="#EFF3E8")

arrow(d, (390, 250), (470, 235))
arrow(d, (390, 430), (470, 415))
d.line([(390, 730), (430, 730), (430, 340), (462, 340)], fill="#8C7B5F", width=3, joint="curve")
d.polygon([(470, 340), (457, 333), (457, 347)], fill="#8C7B5F")
arrow(d, (790, 240), (880, 225))
arrow(d, (1065, 300), (1065, 360))

d.text((880, 520), "页面运行时：五卷卷轴叙事、四张主题子图 + 总图、", font=f19, fill="#5C4B36")
d.text((880, 552), "释文三栏对照、全站检索、来源角标回跳、", font=f19, fill="#5C4B36")
d.text((880, 584), "metrics() 实时统计四项风格指标。", font=f19, fill="#5C4B36")

d.text((30, 812), "校验不通过即中断构建，带错的页面不会上线；改一条释文只需改 data/ 中一个单元格。",
       font=f19, fill="#5C4B36")
cv.save(os.path.join(OUT, "fig1_arch.png"))
print("ok", cv.size)
