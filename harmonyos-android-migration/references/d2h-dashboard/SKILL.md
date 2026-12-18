---
name: d2h-dashboard
description: 迁移实时看板：启动本地看板服务器实时查看整个转换流程。progress.json 就绪后由主 Agent 自动启动并打开网页；用户要求“看板”“dashboard”“查看迁移进度/转换流程”“实时看板”时亦触发。本 Skill 只负责启动/复用/停止服务器并把 URL 交给用户，看板能力由 npm 包 d2h-dashboard 决定。
---

# 迁移实时看板（d2h-dashboard）

服务器与前端全部由 npm 包 `d2h-dashboard` 提供，本 Skill 不内嵌资产，`npx` 一条命令完整启动（服务器 + 前端同进程）：

```bash
npx --yes d2h-dashboard@latest --dataDir <项目>/.migration [--port 8080] [--host 127.0.0.1]
```

- `--dataDir` 必填，指向迁移工作区 `.migration`；`--port` 默认 8080，占用自动 +1 重试至 8090；`--host` 默认 `127.0.0.1`。
- 启动链：npx 拉包并执行 bin → `node …/server/serve.mjs` 常驻，同时托管前端与 `/api/data/*`。
- 成功后 stdout 固定两行，实际 URL 以第二行为准：`[dashboard] dataDir=<绝对路径>`、`[dashboard] http://<host>:<实际端口>`。
- 健康检查：`GET /api/data/manifest` 返回 200 且 `root` 等于传入 dataDir（绝对路径规范化比较）。

## 自动启动（迁移会话内）

- `.migration/progress.json` 出现（`progress init` 后）或恢复会话已存在 → 自动启动看板并用默认浏览器打开 URL，不等用户请求；每轮会话执行一次，复用实例不重复启动、不重复打开。
- 启动或打开失败只记录不阻塞迁移，下次阶段更新重试一次。

## 后台启动与打开浏览器

常驻进程必须后台启动（非交互、明确超时）：

```bash
# bash
nohup npx --yes d2h-dashboard@latest --dataDir "$DATA_DIR" > /tmp/d2h-dashboard.log 2>&1 &
```

```powershell
# Windows PowerShell 5.1：npx 必须用 npx.cmd（npx.ps1 被执行策略拦截）；
# 重定向交给脱离的 cmd，禁止 Start-Process -RedirectStandardOutput——会卡死会话（已实测）
$log = "$env:TEMP\d2h-dashboard.log"
$arg = "/c npx.cmd --yes d2h-dashboard@latest --dataDir `"$dataDir`" > `"$log`" 2> `"$log.err`""
Start-Process -FilePath cmd.exe -ArgumentList $arg -WindowStyle Hidden | Out-Null
Start-Sleep -Seconds 2; Get-Content $log -ErrorAction SilentlyContinue
```

打开浏览器（Windows 必须 `cmd /c start`，`Start-Process "http://…"` 静默不弹窗，已实测）：

```powershell
cmd /c start "" "http://127.0.0.1:<port>"     # Windows
```

```bash
open "http://…"        # macOS
xdg-open "http://…"    # Linux
```

## 复用与停止

- **复用**：启动前探测 8080–8090 `GET /api/data/manifest`（1s 超时），`root` == 目标 dataDir 且 `GET /` 返回 200 才复用该 URL；仅 root 匹配但 `GET /` 非 200 属损坏实例（如资产被删/版本切换残留），按停止规则杀掉后重新启动。root 不匹配跳过（其他流程的服务器）。服务器常驻，会话结束不回收，残留进程属预期。
- **停止**：仅用户显式要求（「关闭看板」「关闭 XX 项目看板」）才执行，且必须 root 归属校验通过：Windows `Get-NetTCPConnection -LocalPort <port> -State Listen | ForEach-Object { Stop-Process -Id $_.OwningProcess }`（杀 node 真实 PID，cmd 包装 PID 无效）；bash `kill <pid>`。未找到 → 报告未在运行；root 不匹配 → 跳过并说明属于其他流程。
