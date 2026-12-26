# 部署记录：从本地仓库到 GitHub Pages

## 现在的状态（已完成）

| 项目 | 值 |
| --- | --- |
| 仓库 | https://github.com/nonomi0307/houguo-jiandu |
| 默认分支 | `main`（8 次提交，作者、提交信息、提交时间与本地一致） |
| 在线地址 | https://nonomi0307.github.io/houguo-jiandu/ |
| Pages 来源 | `main` 分支 `/`（根目录），构建类型 legacy，无需构建步骤 |
| 备用地址 | doubao-html 托管（见 README 顶部） |
| 可见性 | Public |

## 为什么不用 `git push`

本机没有 `git.exe`，且所在网络对 `github.com` 的处理不稳定，实测三种结果交替出现：

1. DNS 把 `github.com` 解析到非常规地址后连接超时（`ConnectTimeout`）；
2. TCP 443 可连通（`Test-NetConnection` 为 True），但 `POST /git-receive-pack` 被重置（`ConnectionResetError 10054`）；
3. `https://api.github.com` 稳定返回 200，`https://github.com/<owner>/<repo>.git/info/refs?service=git-receive-pack` 返回 401（能连通，但不能传数据）。

系统未设代理（`ProxyEnable=0`），因此不是本地代理配置问题。结论：`github.com` 的 git 传输通道不可用，`api.github.com` 可用。

## 实际采用的办法

用 GitHub REST 的 **Git Data API** 逐个提交上传，效果等价于 `git push`，且保留原始提交信息、作者与时间：

```
blob（POST /git/blobs）→ tree（POST /git/trees）→ commit（POST /git/commits）→ ref（POST /git/refs）
```

脚本：`tools/push_api.py`（读本地 dulwich 仓库，按提交顺序重放）。

```powershell
$env:GH_TOK="ghp_xxx"        # classic token，只需 repo 权限
python tools/push_api.py nonomi0307 houguo-jiandu
```

一键式脚本 `tools/deploy_github.py` 覆盖同一流程，并额外负责建仓、设置简介与 topics、开启 Pages、轮询构建状态：

```powershell
python tools/deploy_github.py --token ghp_xxx
python tools/deploy_github.py --dry-run        # 只看会做什么
```

## 踩过的三个坑

1. **空仓库不能直接建 blob**：对空仓库 `POST /git/blobs` 返回 `409 Git Repository is empty.`。解决：先用 Contents API 往默认分支写一个种子文件（如 `.seed`）产生首个提交，之后再走 Git Data API；新分支建立后该种子提交成为不可达对象，不进入历史。
2. **date 必须带时区**：`2026-12-27T01:05:40` 被判 `is not a valid date-time`，须写成 `2026-12-27T01:05:40+08:00`。
3. **tree 的 sha 必须是已存在的 blob**：随便填会得到 `tree.sha ... is not a valid blob`；commit 引用未创建的 tree 则报 `Tree SHA does not exist`。顺序不能串。

## 后续更新流程

改完数据或文档后：

```powershell
python tools/build.py                 # 重新生成 index.html
python tools/push_api.py nonomi0307 houguo-jiandu   # 追加提交并推送
```

Pages 会自动重建（通常 30–60 秒）。

## 已知访问限制

`*.github.io` 在本机所在网络无法直连（`urlopen` 报 WinError 10060），但 GitHub 侧 Pages 构建状态为 `built`。换网络或他人代验即可正常打开；本机可用 doubao-html 备用地址或本地 `python -m http.server 8000` 预览。
