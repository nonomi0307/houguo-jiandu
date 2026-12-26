# 部署到 GitHub（含 Pages）

本地仓库已经是一个完整的 Git 仓库（6 次提交，提交时间即真实开发时间），缺的只是 GitHub 端的账号授权。
下面两条路选一条，任选其一都只需一两分钟。

## 方式一：一条命令（推荐，保留完整提交历史）

1. 打开 https://github.com/settings/tokens → Generate new token (classic)
2. Note 填 `houguo-jiandu`，Expiration 选 7 天，Scopes 只勾 **repo**
3. 生成后复制 `ghp_` 开头的字符串，在本目录执行：

```powershell
python tools/deploy_github.py --token ghp_你的token
```

脚本会依次完成：认证 → 建仓 `houguo-jiandu` → 推送 `master` 全部分支历史 → 开启 Pages（源：master `/`）→
轮询 Pages 构建状态 → 打印仓库地址与在线地址。

- 只用 Python 标准库 + dulwich，不需要安装 Git。
- Token 只在内存中使用，不落盘、不写进任何文件；用完可在设置页删除。
- 想先看看会做什么，加 `--dry-run`：只认证与建仓，不推送、不改 Pages。

## 方式二：本地装 Git 后手动推

```powershell
winget install --id Git.Git -e
git remote add origin https://github.com/<你的用户名>/houguo-jiandu.git
git push -u origin master
```

推送后在仓库 Settings → Pages 里把 Source 设为 `Deploy from a branch`，分支 `master`，目录 `/`。

## 部署完成后要改的两处

1. 报告封面：「GitHub 仓库地址」与「在线访问地址」两个单元格。
2. 报告 4.1「GitHub 仓库基本信息」：仓库公开地址、在线访问地址（GitHub Pages）。

仓库地址形如 `https://github.com/<用户名>/houguo-jiandu`，
在线地址形如 `https://<用户名>.github.io/houguo-jiandu/`。

> 页面是单文件 `index.html`，无需构建步骤即可被 Pages 直接托管；字体走 CDN，加载失败自动回退系统字体。
