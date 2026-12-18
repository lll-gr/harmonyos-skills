# 云测试 MCP server

供 skill 独立使用（无接入方）时，由 agent 通过 MCP 完成云测试全流程：

```
上传签名包(.app/.hap) → 查询云真机 → 创建 UX 检测任务 → 轮询状态 → 下载报告（按 skill 目录契约落盘）
```

## 配置

| 环境变量 | 必填 | 说明 |
|---|---|---|
| `HM_CLOUDTEST_API_KEY` | 是（apikey 模式） | 云测试控制台申请的 apikey；支持 `@文件路径` 引用（如 `@C:\Users\me\cloudtest-apikey.txt`），避免密钥进配置文件 |
| `HM_CLOUDTEST_BASE_URL` | 否 | 默认 `https://connect-api.cloud.huawei.com`，镜像环境可覆盖 |
| `HM_CLOUDTEST_AUTH_MODE` | 否 | `apikey`（默认，请求头 `X-API-Key`）或 `oauth2-static`（兼容对照用，需 `HM_CLOUDTEST_OAUTH2_TOKEN` 等） |
| `HM_CLOUDTEST_GRAY_FLAG` | 否 | 默认 `0`。`x-gray-flag` 会把请求路由到灰度环境并导致 "app is not exist"，除非明确要灰度路由否则不要开启 |

## 安装与注册

本 MCP server 随 skill 分发，安装 skill 时一并进入 `<工程>/.onemulti/mcp/`（`python3 scripts/install-to-project.py <工程根>`）。

注册由模型自动完成：检测到云测试 MCP 未接入时，模型识别当前 agent 环境并写入对应配置——opencode 合并工程 `opencode.jsonc` 的 `mcp.servers.cloudtest`，Claude Code 写工程 `.mcp.json`，Cursor 写 `.cursor/mcp.json`，Codex CLI 写 `~/.codex/config.toml`，Gemini CLI 写 `~/.gemini/settings.json`（均保留既有配置）。密钥路径固定为 `<用户目录>/cloudtest-apikey.txt`。用户只需提供一次 apikey；后续执行云测试时密钥与注册均已就绪，直接继续。密钥文件只放密钥本身，不写入工程目录。

需要手动注册时，用工程相对路径：

**OpenCode**（工程 `opencode.json`）：

```jsonc
{
  "mcp": {
    "servers": {
      "cloudtest": {
        "type": "local",
        "command": ["python3", ".onemulti/mcp/src/server.py"],
        "environment": {
          "HM_CLOUDTEST_API_KEY": "@C:/Users/<you>/cloudtest-apikey.txt"
        }
      }
    }
  }
}
```

**Claude Code**（工程 `.mcp.json`，相对路径基于工程根）：

```jsonc
{
  "mcpServers": {
    "cloudtest": {
      "command": "python3",
      "args": [".onemulti/mcp/src/server.py"],
      "env": { "HM_CLOUDTEST_API_KEY": "@C:/Users/<you>/cloudtest-apikey.txt" }
    }
  }
}
```

**Cursor**（`.cursor/mcp.json`）、**Codex CLI**（`~/.codex/config.toml` `[mcp_servers.cloudtest]`）、**Gemini CLI**（`settings.json` `mcpServers`）等同构：command + args + env。

未安装到工程时也可直接用 skill 源目录路径注册（`python3 <skill目录>/mcp/src/server.py`）。

## 工具

| 工具 | 说明 |
|---|---|
| `cloudtest_check_auth` | 校验凭据与连通性（apikey 模式会探测应用列表接口） |
| `cloudtest_upload_app` | 上传签名包并等待解析；返回 objectId、packageName，尽力返回 appId/geApiLevel/deviceKinds |
| `cloudtest_list_apps` | 分页查询已上传应用包 |
| `cloudtest_list_devices` | 查询可用云真机分组并缓存；`deviceKind`：**0=手机 1=平板 15=折叠屏 19=三折叠 21=阔折叠** |
| `cloudtest_create_task` | 创建 UX 检测任务（固定 category=24/taskType=28/thirdClass=Tool，时长固定 60 分钟）；需先 list_devices；返回 taskGroupId |
| `cloudtest_task_status` | 查询状态；**完成判定用返回的 `completed` 字段**（status 3=已完成/4=已终止/已归档），不要等任务从列表消失 |
| `cloudtest_download_report` | 下载报告并落盘 `<projectRoot>/.onemulti/cloud-test/<taskGroupId>/`；**零问题（全部通过）只落 overview.json**；有问题时按 resultLevel=1（未通过）与 2（警告）分别查询并合并写入同一 problems.json，再下载各设备问题详情，供 skill 的 cloud-report.py 消费 |
| `cloudtest_terminate_task` | 终止任务 |

## 接口行为说明

1. 鉴权用 `X-API-Key` 头。
2. `x-gray-flag` 会路由灰度环境：createTask 带它报 "app is not exist"，只读接口带它返回空数据。默认不携带。
3. UX 检测任务耗时约 60 分钟（timeSpan=60）；`task_status` + `download_report` 按 taskGroupId 幂等，可断点续查。
4. 任务状态：`status` 1=排队中 2=测试中 3=测试完成 4=测试失败 5=已终止 6=创建失败 8=终止中，终态为 {3,4,5,6}；`resultStatus` 1=通过 2=不通过 3=执行失败。终态任务仍保留在任务列表中，完成判定看 status 而非列表移除。**测试失败/部分设备执行失败时报告数据仍可下载**。

## 安全

- apikey 由用户自行写入密钥文件，不经对话框提交（避免进入会话记录）；模型只读取密钥文件路径。
- apikey 经环境变量或独立文件注入，不写入仓库、不写入工程目录。
- 密钥已进入会话记录或泄露时，立即在云测试控制台轮换。
