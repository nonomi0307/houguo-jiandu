#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
极简静态构建：把 data/ 下的表数据、说明文本、样式与脚本，装配成单文件 index.html。

用法：
    python tools/build.py            # 生成 index.html
    python tools/build.py --check    # 只做数据一致性校验，不写文件

设计原则：
1. 数据与展示分离：所有史料信息都来自 data/*.tsv 与 data/*.json，页面不硬编码史料。
2. 零依赖、零构建工具：产物是单个 html，可直接双击打开，也可放到 GitHub Pages。
3. 可校验：--check 会检查 id 唯一性、外键引用、来源编号是否都存在。
"""
import argparse
import csv
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
SRC = os.path.join(ROOT, "src")


def read_tsv(name):
    path = os.path.join(DATA, name)
    with io.open(path, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f, delimiter="|") if any((v or "").strip() for v in r.values())]
    for r in rows:
        for k in list(r.keys()):
            if isinstance(r[k], str):
                r[k] = r[k].strip()
    return rows


def load_json(name):
    with io.open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


def expand_sources(field):
    """'[src_a,src_b]' -> ['src_a','src_b']"""
    if not field:
        return []
    return [x.strip().strip("[]") for x in re.split(r"[,\s]+", field) if x.strip().strip("[]")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="只校验，不写文件")
    args = ap.parse_args()

    entities = read_tsv("entities.tsv")
    relations = read_tsv("relations.tsv")
    slips = read_tsv("slips.tsv")
    sources = read_tsv("sources.tsv")
    narratives = load_json("narratives.json")
    terms = load_json("terms.json")

    # ---------- 校验 ----------
    errors = []
    eids = [e["id"] for e in entities]
    if len(eids) != len(set(eids)):
        errors.append("entities.tsv 存在重复 id")
    sids = [s["id"] for s in slips]
    if len(sids) != len(set(sids)):
        errors.append("slips.tsv 存在重复 id")
    srcids = set(s["id"] for s in sources)
    eset = set(eids)

    for r in relations:
        if r["head"] not in eset:
            errors.append("relations.tsv 未知头实体：%s" % r["head"])
        if r["tail"] not in eset:
            errors.append("relations.tsv 未知尾实体：%s" % r["tail"])
        for sid in expand_sources(r.get("source", "")):
            if sid not in srcids:
                errors.append("relations.tsv 未知来源：%s" % sid)

    for e in entities:
        for sid in expand_sources(e.get("source", "")):
            if sid not in srcids:
                errors.append("entities.tsv 未知来源：%s (%s)" % (sid, e["id"]))

    for s in slips:
        for sid in expand_sources(s.get("source", "")):
            if sid not in srcids:
                errors.append("slips.tsv 未知来源：%s (%s)" % (sid, s["id"]))

    all_theme = {"site", "gov", "cal", "food", "occ"}
    for e in entities:
        if e["theme"] not in all_theme:
            errors.append("entities.tsv 未知主题：%s (%s)" % (e["theme"], e["id"]))

    for sc in narratives["scrolls"]:
        for sid in sc.get("slips", []):
            if sid not in set(sids):
                errors.append("narratives.json 引用了不存在的简：%s" % sid)
        for f in sc["facts"] + sc["scene"]:
            for sid in expand_sources(f.get("s", "")):
                if sid not in srcids:
                    errors.append("narratives.json 未知来源：%s (%s)" % (sid, sc["id"]))
        auds = set(n["aud"] for n in sc["narr"])
        for a in narratives["audiences"]:
            if a["id"] not in auds:
                errors.append("%s 缺少受众版本：%s" % (sc["id"], a["id"]))

    # 未被引用但存在的意图：只要有释文的简都应至少被一卷引用
    used = set()
    for sc in narratives["scrolls"]:
        used |= set(sc.get("slips", []))
    for s in slips:
        if s["id"] not in used:
            errors.append("slips.tsv 中的 %s 未被任何卷引用" % s["id"])

    if errors:
        print("数据校验未通过：")
        for e in errors:
            print("  -", e)
        return 1
    print("数据校验通过：%d 实体 / %d 关系 / %d 简 / %d 来源 / %d 卷"
          % (len(entities), len(relations), len(slips), len(sources), len(narratives["scrolls"])))

    if args.check:
        return 0

    # ---------- 装配 ----------
    payload = {
        "entities": entities,
        "relations": relations,
        "slips": slips,
        "sources": sources,
        "narratives": narratives,
        "terms": terms,
    }
    data_js = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))

    with io.open(os.path.join(SRC, "template.html"), encoding="utf-8") as f:
        tpl = f.read()
    with io.open(os.path.join(SRC, "styles.css"), encoding="utf-8") as f:
        css = f.read()
    with io.open(os.path.join(SRC, "app.js"), encoding="utf-8") as f:
        app = f.read()

    html = tpl.replace("/*__STYLES__*/", css).replace("/*__DATA__*/null", data_js).replace("/*__APP__*/", app)

    out = os.path.join(ROOT, "index.html")
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print("已生成 %s（%.1f KB）" % (out, os.path.getsize(out) / 1024.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
