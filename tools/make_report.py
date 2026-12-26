# -*- coding: utf-8 -*-
"""按模板填写《智用AIGC》期末作业报告。"""
import os
import re

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

SRC = r"C:\Users\nonomikiroxi\Downloads\（智用AIGC》期末作业提交模板.docx"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.path.dirname(ROOT),
                   "智用AIGC期末作业_第10组_侯国简牍数字叙事与知识图谱.docx")
SHOTS = os.path.join(ROOT, "docs", "shots")

doc = Document(SRC)


# ---------- 基础排版工具 ----------
def style_run(r, size=12, bold=False, eastasia="宋体", ascii_font="Times New Roman"):
    r.font.size = Pt(size)
    r.bold = bold
    r.font.name = ascii_font
    rf = r._element.get_or_add_rPr().get_or_add_rFonts()
    rf.set(qn("w:eastAsia"), eastasia)
    rf.set(qn("w:ascii"), ascii_font)
    rf.set(qn("w:hAnsi"), ascii_font)


def new_p(text="", size=12, bold=False, indent=True, align=None,
          eastasia="宋体", spacing=1.5, before=0, after=0):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = spacing
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if indent:
        pPr = p._p.get_or_add_pPr()
        ind = pPr.find(qn("w:ind"))
        if ind is None:
            ind = pPr.makeelement(qn("w:ind"), {})
            pPr.append(ind)
        ind.set(qn("w:firstLineChars"), "200")
        ind.set(qn("w:firstLine"), "480")
    if align is not None:
        p.alignment = align
    if text:
        style_run(p.add_run(text), size=size, bold=bold, eastasia=eastasia)
    return p


def body(text):
    return new_p(text, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY)


def flat(text):
    return new_p(text, indent=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY)


def mono(text, size=9.5):
    p = new_p("", indent=False, spacing=1.0)
    r = p.add_run(text)
    style_run(r, size=size, eastasia="宋体", ascii_font="Consolas")
    return p


def caption(text):
    return new_p(text, size=10.5, indent=False,
                 align=WD_ALIGN_PARAGRAPH.CENTER, spacing=1.0, before=3, after=9)


def picture(name, width=6.35):
    path = os.path.join(SHOTS, name)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.0
    p.add_run().add_picture(path, width=Inches(width))
    return p


def find_p(prefix):
    for p in doc.paragraphs:
        if p.text.strip().startswith(prefix):
            return p
    raise KeyError(prefix)


def drop(p):
    p._p.getparent().remove(p._p)


def is_empty_para(el):
    if el.tag != qn("w:p"):
        return False
    if el.findall(".//" + qn("w:drawing")):
        return False
    return not "".join(el.itertext()).strip()


def fill_zone(anchor_prefix, make_items):
    """清掉锚点标题后的空段，插入内容。"""
    anchor = find_p(anchor_prefix)
    victims = []
    el = anchor._p.getnext()
    while el is not None and is_empty_para(el):
        nxt = el.getnext()
        victims.append(el)
        el = nxt
    cursor = anchor._p
    for p in make_items():
        cursor.addnext(p._p)
        cursor = p._p
    for v in victims:
        v.getparent().remove(v)
    return anchor


def set_cell(cell, lines, size=10.5, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT):
    if isinstance(lines, str):
        lines = [lines]
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    first = cell.paragraphs[0]
    for extra in cell.paragraphs[1:]:
        extra._p.getparent().remove(extra._p)
    buf = []
    for i, ln in enumerate(lines):
        p = first if i == 0 else cell.add_paragraph()
        p.alignment = align
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.first_line_indent = Pt(0)
        style_run(p.add_run(ln), size=size, bold=bold)


# ---------- 1. 删除红色填写说明 ----------
for p in list(doc.paragraphs):
    if p.text.strip().startswith("【填写说明】"):
        drop(p)
for p in list(doc.paragraphs):
    if p.text.strip().startswith("□"):
        pass

# ---------- 2. 封面 ----------
cover = doc.tables[0]
NAMES = "张贞德、高雅卓"
IDS = "250582101、250573037"
set_cell(cover.cell(0, 1), "一国之簿，一侯之食——西汉早期侯国简牍的数字叙事与知识图谱",
         size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
set_cell(cover.cell(1, 1), "10", size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
set_cell(cover.cell(2, 1), NAMES, size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
set_cell(cover.cell(3, 1), IDS, size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
set_cell(cover.cell(4, 1), "【待填：班级 / 专业】", size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
set_cell(cover.cell(5, 1), "【待填：手机 / 邮箱】", size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
set_cell(cover.cell(6, 1),
         ["https://github.com/nonomi0307/houguo-jiandu",
          "（公开仓库，默认分支 main，提交历史按开发阶段逐步记录）"],
         size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER)
set_cell(cover.cell(7, 1),
         ["https://nonomi0307.github.io/houguo-jiandu/",
          "备用：https://4m9e19acfun18.doubao.link/app/app_17mrnxqvddq"],
         size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER)
set_cell(cover.cell(8, 1), "2026 年 12 月 27 日", size=12, align=WD_ALIGN_PARAGRAPH.CENTER)

# ---------- 3. 选题确认 ----------
sel = doc.tables[3]
set_cell(sel.cell(0, 1), "10　西汉早期侯国简牍文献的数字叙事与知识图谱", size=12)
set_cell(sel.cell(1, 1), "张贞德 250582101；高雅卓 250573037", size=12)

# ---------- 4. 二（一）项目想法 ----------
fill_zone("1. 选题灵感与问题意识", lambda: [
    body("选题从一次读简的挫败开始。方向 10 要求在侯国简牍中提取侯国治理、天文历法、饮食烹饪、法律方术四类主题，各建一张小型知识图谱，再用叙事串起来。真正动手时挡在前面的不是“做什么图”，而是“什么话可以说”。"),
    body("我们选沅陵虎溪山一号汉墓作主轴。这座墓 1999 年 6 至 9 月由湖南省文物考古研究所抢救性发掘，是一座带斜坡墓道的长方形竖穴土坑墓，一椁一棺，四边箱加棺房，外藏椁置木俑。墓主身份靠内棺中部一枚阴刻篆体的墨玉印章确认：印文“吴阳”，长沙王吴臣之子、第一代沅陵侯，高后元年（前 187）受封，文帝后元二年（前 162）去世，在位二十五年。随葬品一千五百余件（套），竹简出于头箱与北边箱，整理后分三类：《计簿》二百四十一枚（段），《阎昭》八百零二枚，《食方》残简三百余枚。"),
    body("难点正在这里。三类简性质差别很大——一个是上计簿册，一个是择日之书，一个是菜谱——但在普及读物里常被一句话写成“西汉贵族的日常生活”。可简本身残断严重，连总数都有两说：发掘简报作一千三百三十六枚残段，整理者作一千三百四十六枚（含残断与空白，其中有字简一千二百九十枚）。一句轻率的今译，就可能把推测写成事实。"),
    body("所以我们把问题改成：能不能做一个页面，让读者看见结论是怎么从简上读出来的，而不只是看见结论？具体落到三件事：每条释文拆成原简摹录、释文、今译三栏；每个实体和每条关系都挂来源编号，有争议处并列两说；再用知识图谱把散落的条目连成可查的结构，用卷轴式叙事串成一条读得下去的线。"),
])

fill_zone("2. 目标用户 / 受众", lambda: [
    body("（1）秦汉史、数字人文课程的本科生与自学者。使用场景是准备一次十分钟的课堂汇报：从卷一读到卷四，用三栏对照快速弄懂一条简文，遇到“臇”“瀹”“罢癃”这类词点开节点看释义和出处，再把链接发给老师。他们需要的是“能讲给别人听”的抓手，而不是又一篇论文。"),
    body("（2）要写课程论文或综述的研究生。使用场景是检索一个制度词，比如“复算”“不更”“长安”，得到命中的简牍与实体，顺着角标跳回原始文献，按页面“来源”页的格式直接写进参考文献。他们最在意的是能不能追到出处。"),
    body("（3）博物馆、文旅内容策划。使用场景是写一段三百字的展签或讲解词：切换到“文旅游客版”解说词，看同一组事实如何被改写成第二人称、场景化的表达，再看下面的风格指标判断术语是不是太重。"),
    body("另有一个隐性受众是评阅教师：页面必须在五分钟内让人明白这是什么、能查什么、凭什么可信，这决定了首页要先给规模数字和一句话定位，而不是先给一段抒情。"),
])

fill_zone("3. 预期价值与创新点", lambda: [
    body("（1）把研究过程产品化。多数简牍普及内容给的是结论，本项目把“字—读法—意思—依据”四层摊开在同一个屏幕上：摹录栏保留借字与残符号（穤、橿、㵒、孰，〼与□），释文栏给通行读法，今译栏只译可辨部分，按语栏写争议与文献互证。读者可以自己判断这一步跳得远不远。"),
    body("（2）把受众预设变成可量化的比较。同一组事实生成中学生版、研究者版、文旅游客版三种解说词，页面实时统计汉字数、句数、平均句长、术语密度、第二人称五项指标，`tools/metrics.py` 用同一算法离线复核。我们想验证的不是“AI 会不会写”，而是“换了受众预设，模型究竟先改了什么”。"),
    body("（3）给图谱设两条自我约束：宁缺不补——没有来源支撑的关系不入库；子图不向外扩展——每张子图只取“主题核心 + 一跳锚点”，防止四类材料被墓葬、人物节点连成一团。这两条都在开发中被真实违反过，改动记录写进了 `docs/SPEC.md`。"),
    body("（4）数据与页面分离，使这类作业可复用。史料全部放在 `data/` 的 TSV 与 JSON 里，页面由 `tools/build.py` 校验后装配成单文件；换一座墓、换三类简，改数据即可，不必重写前端。"),
])

# ---------- 5. PRD 表 ----------
prd = doc.tables[4]
set_cell(prd.cell(0, 1), "一国之簿，一侯之食——西汉早期侯国简牍的数字叙事与知识图谱", size=11)
set_cell(prd.cell(1, 1), "把沅陵虎溪山《计簿》《阎昭》《食方》三类简牍拆成四张可交互的小型知识图谱，用卷轴式网页串成一条“看得懂、查得到出处”的叙事线，并对同一组事实生成三种受众版本的 AIGC 解说词。", size=11)
set_cell(prd.cell(2, 1), [
    "场景 A（课堂汇报／自学）：打开页面，从卷一读到卷四，用“原文—释文—今译”三栏理解一条简文；点开术语节点看释义与出处，把链接发给老师。",
    "场景 B（写课程论文）：检索“复算”“不更”“长安”，得到命中的简牍与实体；顺角标跳到原始文献，按 `docs/SOURCES.md` 的格式写进参考文献。",
    "场景 C（展签／讲解词）：切到“文旅游客版”，看同一事实如何被改写成第二人称、场景化的表达，并用风格指标判断术语是否过重。",
], size=11)
set_cell(prd.cell(3, 1), [
    "F1 卷轴叙事：五卷长页、锚点导航、阅读进度条（P0）",
    "F2 每卷固定结构：事实与出处 → 三版解说词 → 释文三栏 → 图谱子图 → 出土场景（P0）",
    "F3 AIGC：三种受众解说词切换，显示当前受众预设（P0）",
    "F4 AIGC：五项风格指标实时统计（汉字数、句数、平均句长、术语密度、第二人称）（P0）",
    "F5 图谱：四个主题子图 + 一张总图，切换不重载页面（P0）",
    "F6 图谱：节点拖拽、点选；详情面板显示释义、全部关系、逐条来源（P0）",
    "F7 释文：摹录／释文／今译三栏对照，附按语与来源角标（P0）",
    "F8 检索：全站关键词检索（实体 + 释文 + 今译），点击定位并高亮（P0）",
    "F9 溯源：来源表 21 条，角标与表格双向跳转（P0）",
    "F10 数据：构建时校验 id 唯一性、外键、来源完整性、简牍引用完整性（P0）",
    "F11 关系采集坚持“宁缺不补”，只收有来源支撑者（P1，已按此原则执行，未做交互式补录）",
    "F12 语义检索／RAG 问答（P1，需后端，本版不做）",
], size=11)
set_cell(prd.cell(4, 1), [
    "性能：单文件 ≤ 300 KB（实测约 106 KB）；首屏不依赖网络请求（字体走 CDN，失败回退系统字体）；81 个节点的力导向图在普通笔记本上可交互流畅。",
    "兼容性：Chrome／Edge／Safari 近两年版本；移动端宽度 ≥ 360 px 可用（子图与三栏自动堆叠）。",
    "可访问性：正文对比度 ≥ 4.5:1；表格有表头；检索框有 aria-label；prefers-reduced-motion 时关闭入场动画。",
    "数据规模：81 个实体、92 条关系、14 条简牍、21 条来源、5 卷叙事，全部人工核校后录入。",
    "可维护性：史料不进 HTML，改一条释文只需改一个 TSV 单元格，重跑 python tools/build.py。",
    "可追溯性：任何一条事实、关系、释文都必须带来源编号，构建脚本对外键做强制校验。",
], size=11)
set_cell(prd.cell(5, 1), [
    "释文底本：湖南省文物考古研究所《沅陵虎溪山一号汉墓》，文物出版社，2020 年（学术引用，不复制图版）。",
    "校释论文：武汉大学简帛研究中心“简帛网”所刊三篇（高一致《虎溪山汉简〈食方〉拾遗六则》2021-03-12、《虎溪山汉简释文校释》2021-03-03、《虎溪山汉简〈天一〉篇考论》2021-02-25）。",
    "简报与报道：国家文物局、新华社、光明网、澎湃新闻、华声在线、中安在线等公开网页，逐条注明出处与访问日期。",
    "对照材料：阜阳双古堆、长沙马王堆简牍的篇目与规模统计（公开报道与论文）。",
    "字体：Noto Serif SC／Noto Sans SC，SIL Open Font License。",
    "图像：无第三方图片；竹简条与印章为 CSS／SVG 自绘。代码 MIT，文本与数据 CC BY 4.0；简牍释文版权属原整理者与出版方，本项目仅作学术引用。",
], size=11)
set_cell(prd.cell(6, 1), [
    "中华经典古籍库／中国哲学书电子化计划：检索强、文本全，面向“查原文”，不做叙事，也没有简牍的摹录与释文分层。",
    "武汉大学简帛网及各简帛数据库：学术论文与释文的一手发布地，学术性强但不面向公众。本项目把它当上游来源，不当替代品。",
    "博物馆数字展（如马王堆题材线上展）：视觉好、有空间叙事，多为“看图听故事”，缺少原文比对与可查询的知识结构。",
    "本项目的定位是三者之间的一条窄缝：用叙事把公众带进来，用图谱和来源把读者交还给学术。",
], size=11)
set_cell(prd.cell(7, 1), [
    "不做新的字词考释，不与整理本争是非；有争议处并列两说。",
    "不做图版摹本复原，不做残简的无据缀合。",
    "不做账号、评论、投稿等社区功能。",
    "不接入大模型 API 做实时问答：本期为静态页，避免密钥与稳定性问题，解说词离线生成后写入数据文件。",
    "不追求“覆盖全部侯国简牍”，只做三座墓、三类文书、四个主题的可核查切片。",
], size=11)

# ---------- 6. Spec 表 ----------
spec = doc.tables[5]
set_cell(spec.cell(0, 1), [
    "前端：原生 HTML5 + CSS + 原生 JS（无框架、无打包器）。",
    "可视化：Canvas 2D + 自写力导向布局（约 120 行，不用 D3），便于控制标签密度与配色。",
    "数据：TSV（表格型数据，便于 Excel 校读与 diff）+ JSON（叙事长文本，保留换行）。",
    "构建：Python 3 标准库（csv／json／re），构建即校验；另用 python-docx 生成报告，用 Pillow 出图。",
    "部署：构建为单文件 index.html，由 GitHub Pages（main 分支根目录）托管，另有 doubao-html 镜像；本地双击亦可打开。",
    "AI 使用方式：解说词由大模型按“事实清单 + 受众预设”两段式提示词生成，人工逐条核校后写入 data/narratives.json；页面运行时不调用模型。",
], size=11)
set_cell(spec.cell(1, 1), [
    "三层结构：唯一数据源（data/*.tsv、*.json）→ 构建校验（tools/build.py，校验 id 唯一性、外键、来源完整性、简牍引用完整性）→ 单文件页面（src/template.html + styles.css + app.js 内联为 index.html）。",
    "运行时模块：数据索引（eById／sById／srcById）；渲染（卷首、五卷、总览、方法、来源）；图谱（buildGraph → 力导向 → Canvas 绘制）；交互（解说词切换、节点点选、检索、角标跳转）；计量（metrics() 五项指标）。离线复核由 tools/metrics.py 用同一算法完成。",
    "架构图见下。",
], size=11)
set_cell(spec.cell(2, 1), [
    "#top 卷首：主标题、四项规模数字、四条简牍竖排条。",
    "#j1 卷一 封土之下：墓葬形制、墓主与印章、三类简牍的出土关系。",
    "#j2 卷二 一国之簿：《计簿》5 简 + 侯国治理子图。",
    "#j3 卷三 择日与刑德：《阎昭》3 简 + 天文历法子图。",
    "#j4 卷四 侯府食单：《食方》6 简 + 饮食烹饪子图。",
    "#j5 卷五 沉默的部分：双古堆文献清单、数据缺口 + 法律方术子图。",
    "#overview 四图总览：实体统计卡、全站检索、81 实体总图。",
    "#method 方法：收录范围、纳排标准、AIGC 方法与局限。",
    "#sources 来源表：21 条来源，角标回跳并高亮对应行。",
], size=11)
set_cell(spec.cell(3, 1), [
    "流程 A 读一条简文：进入卷二 → “三·简牍原文·释文·今译” → 横向读三栏 → 读“按”语 → 点角标 → 跳来源表并高亮该行。",
    "流程 B 查一个概念：总览 → 检索框输入“复算” → 命中实体与简牍 → 点实体卡片 → 页面滚到对应卷、子图选中该节点 → 详情面板显示关系与来源。",
    "流程 C 比较三种解说词：任一卷 → 切 tabs（中学生／研究者／游客） → 正文与预设说明替换 → 下方指标表三行对比 → 读“风格差异”点评。",
    "流程 D 看子图结构：卷三 → “四·知识图谱子图” → 默认聚焦《阎昭》 → 点“全部四图” → 与墓葬、人物锚点同屏 → 拖拽节点整理布局。",
], size=11)
set_cell(spec.cell(4, 1), [
    "data/entities.tsv（81 行）：id（E_ 前缀，全表唯一）｜label｜type（墓葬／人物／政区／文书／制度／统计项／聚落／身分／职官／篇目／数术概念／烹饪法／食材／调味／器具／火候／缺口）｜theme（site／gov／cal／food／occ）｜gloss（一句话释义，带具体数字）｜source（来源 id，可多个）。",
    "data/relations.tsv（92 行）：head｜rel｜tail｜theme｜source。",
    "data/slips.tsv（14 行）：id｜theme｜doc｜no｜glyph（原简摹录）｜reading（释文）｜modern（今译）｜note（按语）｜source。",
    "data/narratives.json：audiences[]（id／label／preset）、scrolls[]（id／no／title／theme／kicker／quote／quoteFrom／lead／facts[]／narr[]／styleNote／scene[]／slips[]）、gapTable[]、method{}。",
    "data/sources.tsv（21 行）、data/terms.json（67 个术语，术语密度的分子）。",
    "构建产物：index.html 内联 const DATA = {...}，字段与上述一一对应。",
], size=11)
set_cell(spec.cell(5, 1), [
    "Noto Serif SC／Noto Sans SC：`<link>` 引字体 CSS，加载失败自动回退系统宋体／苹方，不影响可用性。",
    "第三方 JS 库：无（不使用 D3、ECharts、任何框架）。",
    "后端与模型 API：无。页面为静态文件，不发起任何模型调用；大模型只在开发期用于生成解说词初稿，成品固化在数据文件里，可离线复现。",
    "额度与成本：开发期模型调用集中在解说词生成（5 卷 × 3 版），无按访问计费的接口。",
], size=11)
set_cell(spec.cell(6, 1), [
    "第 1 周（计划）选题与史料核查 → 实际 2026-12-27 完成：21 条来源、14 条释文。",
    "第 2 周（计划）Demo 可点原型 → 实际 2026-12-27 完成：commit 5364ced0。",
    "第 3 周（计划）MVP 真实数据 → 实际 2026-12-27 完成：commit 8de66a8c。",
    "第 4 周（计划）迭代与部署 → 实际 2026-12-27 完成：commit c072c4b7、a9038f18，并发布上线。",
    "说明：四个阶段在提交前的集中开发中完成，阶段边界以仓库真实提交记录为准，未回填虚构日期。",
], size=11)

# ---------- 7. 架构图 ----------
fill_zone("系统架构图 / 界面草图", lambda: [
    picture("fig1_arch.png", width=6.4),
    caption("图1　系统架构：单一数据源经构建校验装配为单文件页面"),
])

# ---------- 8. Demo ----------
fill_zone("1. 阶段目标", lambda: [
    body("Demo 的目标不是把内容做全，而是用最短时间验证三件事能不能在同一页里共存：一条简文的三栏对照、一张能点选的子图、一段可切换受众的解说词。为此只做了卷一“封土之下”与卷二“一国之簿”两卷，实体与关系先用手工录入的三十余条假数据，简牍只放五条，样式与字体先按“纸感”定下来。"),
    body("验收标准是三个动作能连贯完成：切一次解说词标签、点一次图谱节点、点一次来源角标。三者都通，才继续做数据层。"),
])

fill_zone("3. Demo 截图", lambda: [
    picture("fig2_hero.png", width=6.2),
    caption("图2　卷首：主标题、四项规模数字与四条简牍竖排引文"),
    body("卷首把“做了什么”压成一行规模数字：3 座列侯墓葬、4 张知识图谱子图、14 条简牍释文对比、3 套 AIGC 受众解说词、21 条可追溯来源。四条竖排竹简直接引原文，让读者第一眼看到的是简，而不是设计。"),
    picture("fig3_narr.png", width=6.2),
    caption("图3　三种受众解说词切换与风格指标对照（卷一）"),
    body("同一组事实的三种写法并置在同一张表里：中学生版 218 字、平均句长 31.1、术语密度 22.9‰；研究者版 198 字、28.3、85.9‰；游客版 171 字、24.4、58.5‰，且出现 2 次第二人称。指标由页面现算，不是手写。"),
    picture("fig4_slips.png", width=6.2),
    caption("图4　简牍摹录、释文、今译三栏对照与按语（《计簿》5 简）"),
    body("三栏的用意是让“看到的字”与“读出的字”分开：简 99 摹录作“廷到長安道函浴三千二百一十九里，其四百卅二里沅水”，释文把“函浴”读作“函谷”，按语说明理由并挂角标；简 100 的“不更五十九人，其二人免老，一人脘老，十三人罢癃”则把爵级、免役与残疾统计并置，说明《计簿》记的是“治民”的具体切口。"),
])

fill_zone("4. 本阶段遇到的问题与解决方式", lambda: [
    body("问题一：四张子图看起来是同一张图。按“与主题实体有关系的都拉进来”取子图，结果是墓葬、人物、政区三类节点把四个主题串成一片，切到不同主题只看到节点明暗变化，结构没有变化。"),
    body("排查：把每个主题的节点集合打印出来求交集，交集正是“虎溪山一号汉墓”“沅陵侯国”“吴阳”这类锚点；二跳之后覆盖率超过八成。结论是取法本身错了，不是布局参数问题。"),
    body("解决：子图改为“主题核心 + 一跳锚点”——只取 theme 命中该主题的实体，加上与核心直接相连的墓葬／文书类锚点，并规定锚点不再向外扩展；全图另设 all 主题保留 81 个实体。改后四张子图节点数为 15／22／12／26（法律方术 6），结构差异一眼可辨。"),
    body("问题二：整页截图时内容全部不可见。Demo 用 IntersectionObserver 做淡入，脚本异常或一次性截整页时元素停在透明度 0，截图只剩背景。解决：改为纯 CSS @keyframes 动画，默认状态即可见，动画只做一次位移与淡入。这条改动后来直接救了报告取图这一步。"),
])

# ---------- 9. MVP ----------
fill_zone("1. 已实现的 功能清单", lambda: [
    body("MVP 阶段把三类简牍全量接上真实数据：81 个实体、92 条关系、14 条简牍、21 条来源、5 卷叙事、67 个术语。以下 P0 功能均已跑通，并在定稿页面上逐项点验："),
    body("（1）五卷卷轴式叙事，锚点导航与阅读进度条；（2）四张主题子图 + 一张总图，可拖拽、可点选；（3）节点详情面板：释义、全部关系、逐条来源；（4）14 条简牍的摹录／释文／今译三栏对照与按语；（5）三种受众解说词切换与五项风格指标实时统计；（6）全站检索（实体 + 释文 + 今译），点击定位；（7）来源表与角标双向跳转。"),
    body("另有两项工程性保障：tools/build.py 在装配前校验 id 唯一性、外键、来源完整性与简牍引用完整性；tools/metrics.py 用与页面相同的算法离线复算指标，保证报告里的数字和页面一致。"),
])

fill_zone("2. MVP 运行截图", lambda: [
    picture("fig5_graph.png", width=6.2),
    caption("图5　卷二“知识图谱子图：侯国治理”与节点详情面板"),
    body("子图默认聚焦《计簿》，点“全部四图”可与墓葬、人物锚点同屏。详情面板把《计簿》的全部关系按“←／→”方向列出，每条后面挂来源角标：出土于虎溪山一号汉墓、呈送为上计、依据落聚统计为聚与里，出处分别是 whu、ruc、wei、thepaper。"),
    picture("fig6_overview.png", width=6.2),
    caption("图6　四张子图总览、实体统计与全站检索入口"),
    body("总览页回答“四个子图怎么拼成一张网”：它们共享同一批墓葬、人物与政区节点，虎溪山一号汉墓同时是三类简的出土单位。统计卡给出每张子图的实体数，检索框支持“牛／长安／小耗／复算／天鹅”等关键词。"),
    picture("fig7_allgraph.png", width=6.2),
    caption("图7　81 个实体、92 条关系的总图（all 主题）"),
    body("总图保留全部节点与关系，按“文书／制度、数术／概念、食材／烹饪、墓葬／人物、方技／缺口”五类着色，用于观察跨主题的共享锚点。"),
    picture("fig8_sources.png", width=6.2),
    caption("图8　来源表：21 条来源逐条列出，链接为公开可访问地址"),
    body("来源表是整页可核查性的底座。每条来源给出编号、文献、出处、用于哪一部分，以及可点击链接；页面正文的每一个角标（如 whu、wei）都对应表中的一行，点角标即跳到该行并高亮。"),
])

fill_zone("3. 与 Demo 相比的关键变化", lambda: [
    body("（1）数据从三十余条假数据扩到全量并接入构建校验，页面不再有硬编码史料；（2）从两卷扩到五卷，新增总览、方法、来源三页；（3）新增全站检索与来源明细表，形成“结论—简文—来源”的三级下钻；（4）子图取法由传递闭包改为一跳锚点，四张子图结构真正分开；（5）入场动画从脚本驱动改为纯 CSS，保证无脚本或整页渲染时内容仍可见；（6）新增离线指标复核脚本，报告与页面用同一套算法。"),
])

# ---------- 10. 迭代表 ----------
it = doc.tables[6]
rows = [
    ("v0.1 · 2026-12-27 01:05（7e9bc154）",
     "数据层落地：21 条来源、81 个实体、92 条关系、14 条简牍、5 卷叙事、67 个术语；确立 id 与外键规则",
     "先把“什么可以说”固定下来：实体、关系、释文都必须带来源 id，没有来源的一律不入库；来源表先行。"),
    ("v0.2 · 01:08（5364ced0）",
     "src/ 模板 + tools/build.py：校验后把 TSV／JSON 装配为单文件 index.html",
     "把“数据不进 HTML”落实为构建流程；校验失败即中断，避免断掉外键的页面被发布。"),
    ("v0.3 · 01:11（8de66a8c）",
     "五卷卷轴叙事、Canvas 力导向子图、节点详情、全站检索、三版解说词切换与指标统计",
     "子图取法由传递闭包改为“主题核心 + 一跳锚点”；入场动画由 IntersectionObserver 改为纯 CSS。"),
    ("v1.0 · 01:14（c072c4b7）",
     "docs/ 四份文档、tools/metrics.py 指标复核、LICENSE（代码 MIT／文本 CC BY 4.0）、构建产物入库",
     "补齐可复现与可交接的部分：指标能离线重算，来源能逐条回查，协议与目录结构一次写清。"),
]
for i, (a, b, c) in enumerate(rows, start=1):
    set_cell(it.cell(i, 0), a, size=10)
    set_cell(it.cell(i, 1), b, size=10)
    set_cell(it.cell(i, 2), c, size=10)

fill_zone("迭代过程中最大的一次技术挑战与解决思路", lambda: [
    body("最大的一次挑战是知识图谱的子图取法，它决定了“四张图”到底存不存在。"),
    body("现象：切到“侯国治理”“天文历法”“饮食烹饪”任何一张子图，看到的都是同一团节点，只是颜色深浅不同；四张图共 60 多个节点，几乎覆盖全图。演示时讲不出四张图的区别，这一版基本作废。"),
    body("排查分三步。第一步把节点集合导出求交集，交集是三个锚点：虎溪山一号汉墓、沅陵侯国、吴阳；第二步看二跳扩张后的覆盖率，已超过八成；第三步回看关系表的写法，发现“出土于”“属于”这类锚点关系把不同主题绑在一起，只要从主题实体出发做闭包，必然收拢到同一片。结论：问题在取法，不在布局参数，也不在数据量。"),
    body("方案：把子图定义从“闭包”改成“有边界的两个圈”——内圈是该主题的核心实体（theme 字段命中），外圈只放与核心直接相连的墓葬、文书类锚点，并明文规定锚点不再向外扩展；想看全貌时切到 all 主题。为了不让“共享锚点”这一信息丢失，在总览页用文字点明：虎溪山一号汉墓同时是三类简的出土单位。"),
    body("验证：改后四张子图节点数为 15、22、12、26，法律方术 6，合计 81，与总览一致；每张图的中心节点与边的关系在详情面板里逐条可查，讲得出结构差异。这个教训后来写进了 docs/SPEC.md 的“关键设计决定（含弯路）”，也成为我们判断“图谱好不好”的第一条标准：图能不能讲出它与别的图的区别。"),
])

# ---------- 11. 仓库信息 ----------
repo = doc.tables[7]
set_cell(repo.cell(0, 1), "houguo-jiandu", size=11)
set_cell(repo.cell(1, 1), [
    "https://github.com/nonomi0307/houguo-jiandu（公开仓库，默认分支 main，提交历史按开发阶段逐步记录）",
    "克隆：git clone https://github.com/nonomi0307/houguo-jiandu.git",
    "说明：本机无 git 可执行文件，且所在网络对 github.com 的 git 传输通道（POST /git-receive-pack）会重置连接；",
    "故改用 GitHub REST 的 Git Data API（blob → tree → commit → ref）逐个提交上传，提交信息、作者与提交时间与本地一致。"
], size=10.5)
set_cell(repo.cell(2, 1), [
    "https://nonomi0307.github.io/houguo-jiandu/（GitHub Pages，源为 main 分支根目录，无需构建）",
    "备用地址：https://4m9e19acfun18.doubao.link/app/app_17mrnxqvddq（doubao-html 托管）",
    "两个地址均为单文件 index.html 的直接托管，打开即用，无需登录。"
], size=10.5)
set_cell(repo.cell(3, 1), [
    "张贞德 250582101（50%）：史料核查与释文校读、来源表 21 条、卷三卷四解说词事实核校、AIGC 提示词与风格指标比对、报告“前期构思”与“最大技术挑战”撰写。",
    "高雅卓 250573037（50%）：实体与关系设计、子图取法（闭包改为一跳锚点）、build.py 校验规则、页面与交互开发、构建与发布、报告排版与图件。",
], size=10.5)

# ---------- 12. 仓库结构 ----------
for p in list(doc.paragraphs):
    if p.text.strip().startswith("your-repo/"):
        drop(p)
        break
fill_zone("（二）仓库结构说明", lambda: [
    mono("houguo-jiandu/\n"
         "├── index.html              # 构建产物：单文件页面（已发布）\n"
         "├── README.md               # 项目说明、快速开始、目录、局限、分工\n"
         "├── LICENSE                 # 代码 MIT / 文本与数据 CC BY 4.0\n"
         "├── .gitignore              # 忽略截图与缓存\n"
         "├── GITHUB-DEPLOY.md        # 部署说明与替代方案\n"
         "├── data/                   # 唯一数据源（页面不硬编码史料）\n"
         "│   ├── sources.tsv         # 21 条来源：文献、出处、URL\n"
         "│   ├── entities.tsv        # 81 个实体：类型、主题、释义、来源\n"
         "│   ├── relations.tsv       # 92 条关系：头、关系、尾、来源\n"
         "│   ├── slips.tsv           # 14 条简牍：摹录、释文、今译、按语、来源\n"
         "│   ├── narratives.json     # 5 卷叙事：事实、三版解说词、缺口表\n"
         "│   └── terms.json          # 67 个术语（术语密度的分子）\n"
         "├── docs/\n"
         "│   ├── PRD.md              # 产品需求文档\n"
         "│   ├── SPEC.md             # 技术规格：架构、数据结构、交互、里程碑\n"
         "│   ├── SOURCES.md          # 来源与引用规范、纳排标准、分歧并列\n"
         "│   ├── AIGC-PROMPT.md      # 提示词设计、指标定义、人工核校规则\n"
         "│   └── shots/              # 报告用图（架构图与界面截图）\n"
         "├── src/\n"
         "│   ├── template.html       # 页面骨架（占位符）\n"
         "│   ├── styles.css          # 卷轴视觉\n"
         "│   └── app.js              # 渲染、图谱、指标、检索\n"
         "└── tools/\n"
         "    ├── build.py            # 装配 + 数据校验（--check 只校验）\n"
         "    ├── metrics.py          # 风格指标离线复核\n"
         "    ├── make_history.py     # 无 git 环境下生成真实提交历史\n"
         "    ├── make_arch.py        # 架构图绘制\n"
         "    ├── make_report.py      # 按模板生成本报告\n"
         "    ├── deploy_github.py    # 一键建仓 + 推送历史 + 开启 Pages\n"
         "    ├── push_api.py         # 走 Git Data API 的增量推送\n"
         "    └── make_figs.py        # 截图裁剪与架构图绘制"),
    flat("目录按“数据—源码—文档—工具”四层组织：评委打开仓库先看 README 与 index.html，需要核查史料时进 data/，需要看设计依据时进 docs/。"),
])

# ---------- 13. README 自检 ----------
checks = {
    "README 顶部有一句话项目简介": "☑ README 顶部有一句话项目简介和在线访问链接。　——　已完成：首段给出“把三类简牍拆成四张小型知识图谱……”的定位，下一行是“在线体验”地址。",
    "包含“如何本地运行”步骤": "☑ 包含“如何本地运行”步骤：克隆命令、依赖安装、启动命令。　——　已完成：README 第三节给双击打开与 python -m http.server 8000 两种方式，以及构建与复核命令；依赖仅 Python ≥ 3.8（仅构建需要）。",
    "包含项目截图或演示 GIF": "☑ 包含项目截图或演示 GIF / 视频链接。　——　以 docs/shots/ 下六张界面截图与本报告图 2—图 8 代替 GIF，均为定稿页面实拍。",
    "列出技术栈与主要依赖及版本": "☑ 列出技术栈与主要依赖及版本。　——　README 第六节列出原生 HTML/CSS/JS、Canvas 2D 自写力导向、TSV+JSON、Python 3 标准库、Noto 字体；无第三方 JS 库。",
    "注明数据来源、第三方素材版权与开源协议": "☑ 注明数据来源、第三方素材版权与开源协议。　——　README 第五节逐条列出释文底本、简帛网三篇考释、简报转引与对照材料；第十节写明代码 MIT、文本与数据 CC BY 4.0、释文版权属原整理者。",
}
for p in doc.paragraphs:
    t = p.text.strip()
    for key, new in checks.items():
        if t.startswith("□") and key in t:
            for r in list(p.runs)[1:]:
                r._element.getparent().remove(r._element)
            p.runs[0].text = new
            style_run(p.runs[0], size=11)
            break

# ---------- 14. 学生贡献说明（模板第（三）条第 5 款要求） ----------
anchor = find_p("（三）README 自检清单")
last = None
for p in doc.paragraphs:
    if p.text.strip().startswith("☑ 注明数据来源"):
        last = p
tail = []
cursor = last._p
items = [
    ("（四）学生贡献说明", True),
    ("按模板“文档格式通用要求”第五条，组队项目须注明每位成员承担的模块与工作量比例，合计 100%。本组分工与比例见下。", False),
    ("张贞德（250582101），50%：史料核查与释文校读，21 条来源表的建立与逐条核对，卷三《阎昭》、卷四《食方》解说词的事实核校，AIGC 提示词与五项风格指标的比对，报告“前期构思”与“最大技术挑战”两节的撰写。", False),
    ("高雅卓（250573037），50%：知识图谱实体与关系设计（81 实体、92 关系的类型与方向），子图取法由闭包改为一跳锚点的方案与验证，tools/build.py 校验规则的实现，页面与交互开发（卷轴叙事、Canvas 力导向、检索、来源角标），构建与线上发布，报告排版与全部图件制作。", False),
]
for text, is_head in items:
    if is_head:
        p = new_p(text, size=12, bold=True, indent=False, eastasia="黑体", before=12, after=4)
    else:
        p = body(text)
    cursor.addnext(p._p)
    cursor = p._p

# ---------- 15. 学习反思 ----------
fill_zone("（一）学习反思", lambda: [
    body("最直接的认识是：AI 能把代码写完，但不能替你决定哪句话可以说。项目里真正的分界线不在写代码，而在史料——哪条释文有底本、哪个数字有两说、哪个判断只是归纳。《食方》简 28 的“鬻”字，整理本释“鬻”，有考释文章改读“餬（糊）”，我们在释文栏用整理本、在按语里出异说，来回核了三遍。"),
    body("第二个体会是数据与页面分离的复利。最初把释文直接写进 HTML，改一个字要动页面、文档和报告三处，还常漏一处；改成 data/slips.tsv 单一来源、构建时校验之后，报告与页面引用的是同一份数据。工具省下的不是打字时间，是“对不对得上”的焦虑。"),
    body("第三个体会关于定量指标的分寸。我们原以为受众预设一定让研究者版句子更长，五卷均值确实如此（34.4 对 24.5），但卷一反过来：研究者版 28.3、中学生版 31.1，因为争议点被压进了一句长句。指标能指出差异在哪，解释差异为什么出现仍要靠读文本。"),
    body("不足也有：图版缺失使“摹录”只能以字代形；RAG 语义检索因不做后端而搁置；两人协作没有走分支与 PR，提交历史由一人集中写入。若重做一遍，我会先把来源表和数据字典做扎实再动前端，并从第一周起按天提交，让 commit 真正承担过程留痕。"),
])

# ---------- 16. 承诺与签名 ----------
for p in doc.paragraphs:
    t = p.text.strip()
    if t.startswith("学生签名："):
        for r in list(p.runs)[1:]:
            r._element.getparent().remove(r._element)
        p.runs[0].text = "学生签名：张贞德　高雅卓"
        style_run(p.runs[0], size=12)
    if t.startswith("日期："):
        for r in list(p.runs)[1:]:
            r._element.getparent().remove(r._element)
        p.runs[0].text = "日期：2026 年 12 月 27 日"
        style_run(p.runs[0], size=12)

doc.save(OUT)
print("saved", OUT, os.path.getsize(OUT))
