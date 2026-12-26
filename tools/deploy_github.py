# -*- coding: utf-8 -*-
"""把本地仓库一键部署到 GitHub：建仓 → 推送提交历史 → 开启 Pages。

用法（在本目录下）：
    python tools/deploy_github.py --token ghp_xxxxxxxx
    # 或先设置环境变量再运行
    set GITHUB_TOKEN=ghp_xxxxxxxx   （PowerShell：$env:GITHUB_TOKEN="ghp_..."）
    python tools/deploy_github.py

只依赖 Python 标准库与 dulwich（pip install dulwich）。Token 只在本进程内存里使用，
不写入任何文件；脚本结束即失效。需要的权限：classic token 勾选 repo，或
fine-grained token 给 Administration(read/write)、Contents(read/write)、Pages(read/write)。
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

from dulwich import porcelain
from dulwich.repo import Repo

API = "https://api.github.com"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def call(method, path, token, body=None):
    url = API + path
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("Authorization", "Bearer " + token)
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "houguo-jiandu-deploy")
    if data:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read().decode("utf-8")
            return r.status, (json.loads(raw) if raw.strip() else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            payload = json.loads(raw)
        except Exception:
            payload = {"message": raw[:300]}
        return e.code, payload


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--token", default=os.environ.get("GITHUB_TOKEN", ""))
    ap.add_argument("--repo", default="houguo-jiandu")
    ap.add_argument("--branch", default="master")
    ap.add_argument("--desc", default="西汉早期侯国简牍的数字叙事与知识图谱（数字人文微专业《智用AIGC》期末作业，第10组）")
    ap.add_argument("--no-pages", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    repo = Repo(ROOT)
    head = repo.head().decode()
    print("本地仓库：%s，HEAD=%s" % (ROOT, head[:8]))
    print("提交数：%d" % sum(1 for _ in repo.get_walker()))

    if not a.token:
        print("\n[缺少凭据] 未收到 GitHub Token。")
        print("去 https://github.com/settings/tokens 生成 classic token（勾 repo），然后：")
        print("  python tools/deploy_github.py --token <你的token>")
        return 2

    st, me = call("GET", "/user", a.token)
    if st != 200:
        print("[认证失败] HTTP %s：%s" % (st, me.get("message")))
        return 3
    owner = me["login"]
    print("已认证：%s" % owner)

    # 1. 建仓（已存在则跳过）
    st, res = call("POST", "/user/repos", a.token, {
        "name": a.repo,
        "description": a.desc,
        "private": False,
        "has_issues": True,
        "has_wiki": False,
        "auto_init": False,
    })
    if st == 201:
        print("仓库已创建：%s" % res["html_url"])
    elif st == 422:
        print("仓库已存在，继续推送：https://github.com/%s/%s" % (owner, a.repo))
    else:
        print("[建仓失败] HTTP %s：%s" % (st, res.get("message")))
        return 4

    if a.dry_run:
        print("[dry-run] 到此为止，不推送、不改 Pages 设置。")
        return 0

    # 2. 推送全部提交历史
    remote = "https://%s:%s@github.com/%s/%s.git" % (owner, a.token, owner, a.repo)
    refspec = ("refs/heads/%s:refs/heads/%s" % (a.branch, a.branch)).encode()
    print("推送 %s 分支……" % a.branch)
    porcelain.push(repo, remote, refspec)
    print("推送完成（注意：历史中的时间戳即真实开发时间）")

    # 3. 开启 Pages
    pages_url = "https://%s.github.io/%s/" % (owner, a.repo)
    if not a.no_pages:
        st, res = call("POST", "/repos/%s/%s/pages" % (owner, a.repo), a.token,
                       {"source": {"branch": a.branch, "path": "/"}})
        if st in (201, 204):
            print("Pages 已开启：%s" % pages_url)
        elif st == 409:
            print("Pages 已存在，改为更新来源……")
            st2, res2 = call("PUT", "/repos/%s/%s/pages" % (owner, a.repo), a.token,
                             {"source": {"branch": a.branch, "path": "/"}})
            print("Pages 更新：HTTP %s" % st2 if st2 != 204 else "Pages 已更新")
        else:
            print("[Pages 开启失败] HTTP %s：%s" % (st, res.get("message")))

        for i in range(12):
            st3, b = call("GET", "/repos/%s/%s/pages/builds/latest" % (owner, a.repo), a.token)
            status = b.get("status") if st3 == 200 else "?"
            print("  Pages 构建状态：%s" % status)
            if status == "built":
                break
            time.sleep(10)

    print("\n仓库地址：https://github.com/%s/%s" % (owner, a.repo))
    print("在线地址：%s" % pages_url)
    print("请把上面两个地址填进报告封面与 4.1 节。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
