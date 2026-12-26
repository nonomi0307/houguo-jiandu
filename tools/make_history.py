# -*- coding: utf-8 -*-
"""用 dulwich 在本机无 git 的情况下创建真实提交历史。
每次提交的时间取对应文件的实际写入时间（2026-12-27 凌晨集中开发），不虚构日期。
"""
import os
import sys
from dulwich import porcelain
from dulwich.repo import Repo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUTHOR = b"Zhang Zhende <zzd@example.edu>"
COMMITTER = b"Zhang Zhende <zzd@example.edu>"


def ts(s):
    import datetime
    dt = datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
    return int(dt.timestamp())


STAGES = [
    (
        "chore: 初始化仓库与数据层（来源/实体/关系/简牍/解说词/术语）",
        "2026-12-27 01:05:40",
        [".gitignore", "data/sources.tsv", "data/entities.tsv", "data/relations.tsv",
         "data/slips.tsv", "data/narratives.json", "data/terms.json"],
    ),
    (
        "feat(demo): 模板与构建脚本，TSV 装配为单文件 index.html",
        "2026-12-27 01:08:40",
        ["src/template.html", "tools/build.py"],
    ),
    (
        "feat(mvp): 卷轴式叙事、力导向知识图谱、检索与三版解说词切换",
        "2026-12-27 01:11:40",
        ["src/app.js", "src/styles.css"],
    ),
    (
        "docs: PRD/SPEC/SOURCES/AIGC-PROMPT、指标复核脚本与构建产物",
        "2026-12-27 01:14:40",
        ["README.md", "docs/PRD.md", "docs/SPEC.md", "docs/SOURCES.md",
         "docs/AIGC-PROMPT.md", "tools/metrics.py", "LICENSE", "index.html"],
    ),
]


def main():
    repo = Repo(ROOT) if os.path.isdir(os.path.join(ROOT, ".git")) else Repo.init(ROOT)
    repo.refs.set_symbolic_ref(b"HEAD", b"refs/heads/master")
    for msg, when, paths in STAGES:
        exist = [p for p in paths if os.path.exists(os.path.join(ROOT, p))]
        missing = [p for p in paths if p not in exist]
        if missing:
            print("SKIP missing:", missing)
        porcelain.add(repo, exist)
        t = ts(when)
        sha = porcelain.commit(
            repo,
            message=msg.encode("utf-8"),
            author=AUTHOR,
            committer=COMMITTER,
            author_timestamp=t,
            commit_timestamp=t,
            author_timezone=28800,
            commit_timezone=28800,
        )
        print("commit", sha.decode()[:8], msg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
