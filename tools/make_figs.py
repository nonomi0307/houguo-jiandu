# -*- coding: utf-8 -*-
"""从整页截图裁出报告用图，并绘制系统架构图。"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOT = os.path.join(ROOT, "report_full.png")
OUT = os.path.join(ROOT, "docs", "shots")
os.makedirs(OUT, exist_ok=True)

FONT = "C:/Windows/Fonts/msyh.ttc"
FONTB = "C:/Windows/Fonts/msyhbd.ttc"

CROPS = [
    ("fig2_hero.png", 0, 1210),
    ("fig3_narr.png", 1875, 2555),
    ("fig4_slips.png", 5730, 6830),
    ("fig5_graph.png", 6810, 7830),
    ("fig6_overview.png", 19745, 20440),
    ("fig7_allgraph.png", 20440, 21150),
    ("fig8_sources.png", 22460, 23210),
]

im = Image.open(SHOT)
W = 974
for name, y0, y1 in CROPS:
    im.crop((0, y0, W, y1)).save(os.path.join(OUT, name))
    print(name, W, y1 - y0)


def box(d, xy, text, fill="#F7F4EC", outline="#8C7B5F", fs=22, bold=False):
    d.rectangle(xy, fill=fill, outline=outline, width=2)
    f = ImageFont.truetype(FONTB if bold else FONT, fs)
    lines = text.split("\n")
    h = sum(d.textbbox((0, 0), ln, font=f)[3] for ln in lines) + 6 * (len(lines) - 1)
    y = xy[1] + ((xy[3] - xy[1]) - h) / 2
    for ln in lines:
        w = d.textbbox((0, 0), ln, font=f)[2]
        d.text((xy[0] + (xy[2] - xy[0] - w) / 2, y), ln, font=f, fill="#2B2118")
        y += d.textbbox((0, 0), ln, font=f)[3] + 6


def arrow(d, p1, p2):
    d.line([p1, p2], fill="#8C7B5F", width=3)
    x, y = p2
    if p1[0] == p2[0]:
        d.polygon([(x, y), (x - 7, y - 12), (x + 7, y - 12)], fill="#8C7B5F")
    else:
        d.polygon([(x, y), (x - 12, y - 7), (x - 12, y + 7)], fill="#8C7B5F")


cv = Image.new("RGB", (1640, 980), "#FFFFFF")
d = ImageDraw.Draw(cv)
f18 = ImageFont.truetype(FONT, 20)
f28 = ImageFont.truetype(FONTB, 30)

d.text((40, 26), "图1  系统架构：单一数据源 → 构建校验 → 单文件页面", font=f28, fill="#2B2118")

# 左：数据源
box(d, (40, 110, 380, 700),
    "data/  唯一数据源\n\nsources.tsv   21 条来源\nentities.tsv  81 个实体\n"
    "relations.tsv 92 条关系\nslips.tsv     14 条简牍\nnarratives.json 5 卷叙事\nterms.json    67 个术语",
    fs=21)

# 中：构建
box(d, (470, 150, 780, 330), "tools/build.py\n校验：id 唯一 / 外键 /\n来源完整性 / 简牍引用", fs=21)
box(d, (470, 380, 780, 500), "tools/metrics.py\n风格指标离线复核\n（与 app.js 同算法）", fs=21)
box(d, (470, 560, 780, 700), "src/\ntemplate.html + styles.css\n+ app.js（占位符替换）", fs=21)

# 右：产物
box(d, (880, 150, 1220, 300), "index.html\n单文件页面（内联 DATA/CSS/JS）\n约 106 KB", fs=21, fill="#EFF3E8")
box(d, (880, 360, 1220, 470), "doubao-html\n在线访问地址", fs=21, fill="#EFF3E8")
box(d, (880, 520, 1220, 700), "页面运行时\n五卷叙事 / 四张子图 + 总图\n释文三栏 / 检索 / 来源角标\nmetrics() 实时统计", fs=21, fill="#EFF3E8")

arrow(d, (380, 300), (470, 250))
arrow(d, (380, 400), (470, 430))
arrow(d, (380, 600), (470, 620))
arrow(d, (780, 250), (880, 225))
arrow(d, (1050, 300), (1050, 360))
arrow(d, (1050, 470), (1050, 520))
arrow(d, (780, 620), (880, 620))

d.text((40, 730), "校验不通过即中断构建，页面不会带错上线；改一条释文只需改 data/ 中一个单元格，重跑 build.py。",
       font=f18, fill="#5C4B36")
d.text((40, 770), "构建输出为单文件，无后端、无第三方 JS 库；页面所有史料与关系均来自 data/，HTML 内不硬编码。",
       font=f18, fill="#5C4B36")
cv.save(os.path.join(OUT, "fig1_arch.png"))
print("fig1_arch.png", cv.size)
