# -*- coding: utf-8 -*-
"""把本地仓库一键部署到 GitHub：建仓 → 上传 7 次真实提交 → 开启 Pages。

为什么不用 git push：本机所在网络对 github.com 的解析常被劫持（返回 57.155.223.240
后超时），而 api.github.com 稳定可达。因此改为调用 GitHub 的 Git Data API
（blob → tree → commit → ref）逐个提交上传，效果等价于 push，并保留原始提交信息、
提交时间与作者。

用法（在本目录下）：
    python tools/deploy_github.py --token ghp_xxxxxxxx
    # 或先设置环境变量
    $env:GITHUB_TOKEN="ghp_xxxxxxxx"; python tools/deploy_github.py

只会用到 Python 标准库与 dulwich（python -m pip install dulwich）。令牌只在进程内存
中使用，不写入任何文件。权限：classic token 勾选 repo 即可。
"""
import argparse
import base64
import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.request

from dulwich.repo import Repo

API = "https://api.github.com"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESC = ("西汉早期侯国简牍的数字叙事与知识图谱（数字人文微专业《智用AIGC》期末作业，第10组）："
        "沅陵虎溪山《计簿》《阎昭》《食方》五卷卷轴叙事、四张主题子图 + 总图、"
        "摹录／释文／今译三栏对照、三种受众 AIGC 解说词与风格指标对比")
TOPICS = ["digital-humanities", "knowledge-graph", "han-dynasty", "bamboo-slips",
          "aigc", "static-site", "data-journalism"]


def call(method, path, token=None, body=None, timeout=60):
    req = urllib.request.Request(API + path,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 method=method)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "houguo-jiandu-deploy")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    if body is not None:
        req.add_header("Content-Type", "application/json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read().decode("utf-8")
            return r.status, (json.loads(raw) if raw.strip() else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            payload = json.loads(raw)
        except Exception:
            payload = {"message": raw[:300]}
        return e.code, payload
    except Exception as e:            # 连接层失败（DNS 劫持、超时）
        return 0, {"message": "%s: %s" % (type(e).__name__, e)}


def iso(ts, tz=28800):
    tzinfo = datetime.timezone(datetime.timedelta(seconds=tz))
    return datetime.datetime.fromtimestamp(ts, tzinfo).isoformat()


def collect_history(repo):
    """按时间正序返回 [(commit, {path: bytes})]，内容取自本地对象库。"""
    store = repo.object_store
    out = []
    for entry in repo.get_walker():
        c = entry.commit
        files = {}

        def walk(tree, prefix=""):
            for name, mode, sha in tree.iteritems():
                obj = store[sha]
                p = prefix + (name.decode() if isinstance(name, bytes) else name)
                if obj.type_name == b"tree":
                    walk(obj, p + "/")
                elif obj.type_name == b"blob":
                    files[p] = obj.data

        walk(store[c.tree])
        out.append((c, files))
    out.sort(key=lambda x: x[0].commit_time)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--token", default=os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or "")
    ap.add_argument("--repo", default="houguo-jiandu")
    ap.add_argument("--branch", default="main")
    ap.add_argument("--desc", default=DESC)
    ap.add_argument("--no-pages", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    repo = Repo(ROOT)
    history = collect_history(repo)
    print("本地仓库：%s" % ROOT)
    print("HEAD=%s，提交数=%d" % (repo.head().decode()[:8], len(history)))
    for c, files in history:
        print("  %s  %s  (%d 个文件)" % (
            datetime.datetime.fromtimestamp(c.commit_time).strftime("%Y-%m-%d %H:%M"),
            c.id.decode()[:8], len(files)))

    if not a.token:
        print("\n[缺少凭据] 未收到 GitHub 令牌，无法建仓。")
        print("生成方式：https://github.com/settings/tokens → Generate new token (classic)")
        print("          Note 填 houguo-jiandu，Expiration 选 7 days，Scopes 只勾 repo")
        print("然后执行：python tools/deploy_github.py --token ghp_你的令牌")
        return 2

    st, me = call("GET", "/user", a.token)
    if st != 200:
        print("[认证失败] HTTP %s：%s" % (st, me.get("message")))
        return 3
    owner = me["login"]
    print("\n已认证：%s" % owner)

    st, res = call("POST", "/user/repos", a.token, {
        "name": a.repo, "description": a.desc, "private": False,
        "has_issues": True, "has_wiki": False, "auto_init": False})
    if st == 201:
        print("仓库已创建：%s" % res["html_url"])
    elif st == 422:
        print("仓库已存在，继续写入：https://github.com/%s/%s" % (owner, a.repo))
    else:
        print("[建仓失败] HTTP %s：%s" % (st, res.get("message")))
        return 4

    if a.dry_run:
        print("[dry-run] 到此为止，不上传提交、不改 Pages。")
        return 0

    full = "%s/%s" % (owner, a.repo)
    cache, parent = {}, None
    for idx, (c, files) in enumerate(history, 1):
        items = []
        for path in sorted(files):
            data = files[path]
            key = (path, len(data), hash(data))
            if key not in cache:
                st, blob = call("POST", "/git/blobs", a.token,
                                {"content": base64.b64encode(data).decode(), "encoding": "base64"})
                if st not in (200, 201):
                    print("[blob 失败] %s HTTP %s：%s" % (path, st, blob.get("message")))
                    return 5
                cache[key] = blob["sha"]
            items.append({"path": path, "mode": "100644", "type": "blob", "sha": cache[key]})
        st, tree = call("POST", "/git/trees", a.token, {"tree": items})
        if st not in (200, 201):
            print("[tree 失败] HTTP %s：%s" % (st, tree.get("message")))
            return 5
        raw = c.author.decode("utf-8", "replace")
        name, _, email = raw.partition(" <")
        who = {"name": name.strip(), "email": email.rstrip(">"), "date": iso(c.commit_time)}
        payload = {"message": c.message.decode("utf-8", "replace"),
                   "tree": tree["sha"], "author": who, "committer": who}
        if parent:
            payload["parents"] = [parent]
        st, cm = call("POST", "/git/commits", a.token, payload)
        if st not in (200, 201):
            print("[commit 失败] HTTP %s：%s" % (st, cm.get("message")))
            return 5
        parent = cm["sha"]
        print("  已上传 %d/%d  %s  %s" % (
            idx, len(history), parent[:8], c.message.decode("utf-8", "replace").splitlines()[0]))

    st, _ = call("GET", "/repos/%s/git/ref/heads/%s" % (full, a.branch), a.token)
    if st == 200:
        st, _ = call("PATCH", "/repos/%s/git/refs/heads/%s" % (full, a.branch), a.token,
                     {"sha": parent, "force": True})
    else:
        st, _ = call("POST", "/repos/%s/git/refs" % full, a.token,
                     {"ref": "refs/heads/" + a.branch, "sha": parent})
    if st not in (200, 201):
        print("[分支更新失败] HTTP %s" % st)
        return 6

    call("PATCH", "/repos/%s" % full, a.token,
         {"default_branch": a.branch, "description": a.desc, "homepage": ""})
    call("PUT", "/repos/%s/topics" % full, a.token, {"names": TOPICS})

    pages_url = "https://%s.github.io/%s/" % (owner, a.repo)
    if not a.no_pages:
        st, res = call("POST", "/repos/%s/pages" % full, a.token,
                       {"source": {"branch": a.branch, "path": "/"}})
        if st == 201:
            print("Pages 已开启：%s" % pages_url)
        elif st in (204, 409):
            st2, _ = call("PUT", "/repos/%s/pages" % full, a.token,
                          {"source": {"branch": a.branch, "path": "/"}})
            print("Pages 已存在，已更新来源（HTTP %s）" % st2)
        else:
            print("[Pages 开启失败] HTTP %s：%s" % (st, res.get("message")))
        for _ in range(12):
            st3, b = call("GET", "/repos/%s/pages/builds/latest" % full, a.token)
            status = b.get("status", "?") if st3 == 200 else "HTTP %s" % st3
            print("  Pages 构建：%s" % status)
            if status == "built":
                break
            time.sleep(10)

    print("\n仓库地址：https://github.com/%s" % full)
    print("提交历史：https://github.com/%s/commits/%s" % (full, a.branch))
    print("Pages 地址：%s" % pages_url)
    print("下一步：把上面两个地址填回报告封面与 4.1 节。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
