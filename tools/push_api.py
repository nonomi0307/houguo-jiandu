# -*- coding: utf-8 -*-
"""通过 GitHub REST API（Git Data）把本地 dulwich 仓库的真实提交历史推送到远程。

本地到 github.com 的 git 协议连接被重置（ConnectionResetError 10054），
api.github.com 可正常访问，因此改用 Git Data API 逐层重建 blob/tree/commit。

用法：设置环境变量 GH_TOK（fine-grained/classic PAT，需 repo 权限），
      python tools/push_api.py <owner> <repo>
"""
import base64
import datetime
import json
import os
import sys
import urllib.error
import urllib.request

from dulwich.repo import Repo

TZ = datetime.timezone(datetime.timedelta(hours=8))
API = "https://api.github.com"
TOK = os.environ["GH_TOK"]
OWNER = sys.argv[1]
NAME = sys.argv[2]


def call(method, path, payload=None):
    url = API + path
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Bearer " + TOK)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("Content-Type", "application/json")
    req.add_header("User-Agent", "houguo-jiandu-publisher")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read()
    except urllib.error.HTTPError as e:
        raise SystemExit("%s %s -> %s %s" % (method, path, e.code,
                                             e.read().decode()[:400]))
    return json.loads(body) if body else {}


def entries(tree, prefix=""):
    try:
        items = list(tree.iteritems())
    except AttributeError:
        items = list(tree.items())
    out = []
    for it in items:
        name_raw, mode, sha_raw = it[0], it[1], it[2]
        name = name_raw.decode() if isinstance(name_raw, bytes) else name_raw
        sha = sha_raw.decode() if isinstance(sha_raw, bytes) else sha_raw
        if mode == "40000" or (isinstance(mode, int) and mode == 0o40000):
            out += entries(repo[sha_raw], prefix + name + "/")
        else:
            mode_s = mode if isinstance(mode, str) else "%o" % mode
            out.append({"path": prefix + name, "mode": mode_s,
                        "type": "blob", "sha": sha})
    return out


repo = Repo(".")
walk = list(repo.get_walker())
commits = list(reversed(walk))
print("local commits:", len(commits))

# 1) 上传 blob（去重）
blob_map = {}
for entry in commits:
    for e in entries(repo[entry.commit.tree]):
        old = e["sha"]
        if old in blob_map:
            continue
        blob = repo[old.encode()]
        payload = {"content": base64.b64encode(blob.data).decode(),
                   "encoding": "base64"}
        res = call("POST", "/repos/%s/%s/git/blobs" % (OWNER, NAME), payload)
        blob_map[old] = res["sha"]
print("blobs uploaded:", len(blob_map))

# 2) 逐提交建 tree 与 commit
parent = None
for entry in commits:
    c = entry.commit
    tree_entries = entries(repo[c.tree])
    for e in tree_entries:
        e["sha"] = blob_map[e["sha"]]
    tree = call("POST", "/repos/%s/%s/git/trees" % (OWNER, NAME),
                {"tree": tree_entries})
    who = {"name": c.author.decode().split(" <")[0],
           "email": c.author.decode().split("<")[1].rstrip(">"),
           "date": datetime.datetime.fromtimestamp(c.author_time, TZ).isoformat()}
    com = dict(who)
    payload = {"message": c.message.decode().strip(),
               "tree": tree["sha"],
               "author": who,
               "committer": com,
               "parents": [parent] if parent else []}
    new = call("POST", "/repos/%s/%s/git/commits" % (OWNER, NAME), payload)
    parent = new["sha"]
    print("commit", new["sha"][:8], c.message.decode().splitlines()[0])

# 3) 建分支并设为默认（已存在则强制指向新 head）
branch = "main"
try:
    call("POST", "/repos/%s/%s/git/refs" % (OWNER, NAME),
         {"ref": "refs/heads/" + branch, "sha": parent})
except SystemExit as exc:
    if " 422 " not in str(exc) and " 409 " not in str(exc):
        raise
    call("PATCH", "/repos/%s/%s/git/refs/heads/%s" % (OWNER, NAME, branch),
         {"sha": parent, "force": True})
call("PATCH", "/repos/%s/%s" % (OWNER, NAME), {"default_branch": branch})
info = call("GET", "/repos/%s/%s" % (OWNER, NAME))
print("head:", parent)
print("html_url:", info["html_url"], "default_branch:", info["default_branch"],
      "visibility:", info.get("visibility"))
