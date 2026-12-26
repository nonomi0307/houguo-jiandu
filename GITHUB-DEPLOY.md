# 部署到 GitHub（含 Pages）

本地仓库已经是一个完整的 Git 仓库（7 次提交，提交时间即真实开发时间），缺的只是 GitHub 端的账号授权。

## 方式一：一条命令（推荐，保留完整提交历史）

1. 打开 https://github.com/settings/tokens → Generate new token (classic)
2. Note 填 `houguo-jiandu`，Expiration 选 7 天，Scopes 只勾 **repo**
3. 生成后复制 `ghp_` 开头的字符串，在本目录执行：

```powershell
python tools/deploy_github.py --token ghp_你的token
```

脚本会依次完成：认证 → 建仓 `houguo-jiandu` → 按原提交顺序上传全部 7 次提交（blob → tree → commit → ref）→
把默认分支设为 `main` → 开启 Pages（源：`main` `/`）→ 轮询构建状态 → 打印仓库地址与 Pages 地址。

- 只用 Python 标准库 + dulwich，不需要安装 Git。
- 走的是 `api.github.com` 的 Git Data API，不依赖 `github.com` 的 git 传输。这一点很重要：本机所在网络的 DNS
  会把 `github.com` 解析到 57.155.223.240 并超时，而 `api.github.com` 稳定可达；实测 `github.com` 时通时断。
- Token 只在内存中使用，不落盘、不写进任何文件；用完可在设置页删除。
- 想先看看会做什么，加 `--dry-run`：只认证与建仓，不上传提交、不改 Pages。

## 方式二：本地装 Git 后手动推

```powershell
winget install --id Git.Git -e
git remote add origin https://github.com/<你的用户名>/houguo-jiandu.git
git push -u origin main
```

推送后在仓库 Settings → Pages 里把 Source 设为 `Deploy from a branch`，分支 `main`，目录 `/`。

## 方式三：不使用令牌

把仓库目录压缩包上传到 GitHub 网页（Add file → Upload files，可拖入整个文件夹），
或在「Import a repository」里导入。这种方式会丢掉 7 次提交历史，只保留一次提交，评分项“commit 轨迹”会受影响，
仅在无法生成令牌时使用。

## 部署完成后要改的两处

1. 报告封面：「GitHub 仓库地址」与「在线访问地址」两个单元格。
2. 报告 4.1「GitHub 仓库基本信息」：仓库公开地址、在线访问地址（GitHub Pages）。

仓库地址形如 `https://github.com/<用户名>/houguo-jiandu`，
在线地址形如 `https://<用户名>.github.io/houguo-jiandu/`。

> 页面是单文件 `index.html`，无需构建步骤即可被 Pages 直接托管；字体走 CDN，加载失败自动回退系统字体。
> 注意：本机网络无法访问 `*.github.io`，Pages 上线后在本机打不开，需换网络或让他人代验。
