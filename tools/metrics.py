#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
风格指标离线复核。算法与 src/app.js 的 metrics() 完全一致：
  汉字数 = 汉字字符数
  句数   = 以 [。！？；\n] 切分后长度 > 1 的片段数
  平均句长 = 汉字数 / 句数（1 位小数）
  术语密度 = 命中术语表次数 / 汉字数 * 1000（1 位小数）
  第二人称 = "你/您" 出现次数

用法：python tools/metrics.py
输出：Markdown 表格，可直接贴进报告。
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")


def load(name):
    with io.open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


def metrics(text, terms):
    han = len(re.findall(r"[\u4e00-\u9fa5]", text))
    sents = [s for s in re.split(r"[。！？；\n]", text) if len(s.strip()) > 1]
    hits = 0
    for t in terms:
        hits += text.count(t)
    return {
        "han": han,
        "sents": len(sents),
        "avg": round(han / len(sents), 1) if sents else 0.0,
        "density": round(hits / han * 1000, 1) if han else 0.0,
        "second": len(re.findall(r"[你您]", text)),
    }


def main():
    narr = load("narratives.json")
    terms = load("terms.json")["terms"]
    rows = []
    for sc in narr["scrolls"]:
        for n in sc["narr"]:
            m = metrics(n["text"], terms)
            label = {a["id"]: a["label"] for a in narr["audiences"]}[n["aud"]]
            rows.append((sc["no"] + " " + sc["title"], label, m))

    print("| 卷 | 受众版本 | 汉字数 | 句数 | 平均句长 | 术语密度(‰) | 第二人称 |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for sec, label, m in rows:
        print("| %s | %s | %d | %d | %.1f | %.1f | %d |"
              % (sec, label, m["han"], m["sents"], m["avg"], m["density"], m["second"]))

    # 汇总：三版的均值
    print()
    print("| 受众版本 | 平均字数 | 平均句长 | 平均术语密度(‰) | 第二人称合计 |")
    print("| --- | --- | --- | --- | --- |")
    for a in narr["audiences"]:
        sel = [m for _, label, m in rows if label == a["label"]]
        n = len(sel)
        print("| %s | %.1f | %.1f | %.1f | %d |" % (
            a["label"],
            sum(x["han"] for x in sel) / n,
            sum(x["avg"] for x in sel) / n,
            sum(x["density"] for x in sel) / n,
            sum(x["second"] for x in sel),
        ))
    return 0


if __name__ == "__main__":
    sys.exit(main())
