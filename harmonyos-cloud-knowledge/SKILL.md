---
name: harmonyos-cloud-knowledge
description: >-
  云侧知识库查询技能。当需要确认 HarmonyOS API、平台能力或三方库适配方案时，直接通过
  Shell 调用本技能 scripts/ 目录下的固定脚本发送 HTTP POST 查询华为开发者云侧知识库获取权威依据。
  适用于核对 @ohos.* API 签名与行为、参数/返回值、权限、错误码、系统能力与元服务支持范围、
  HarmonyOS 开发指南/FAQ，以及三方库（ohpm）鸿蒙适配方案。无需注册 MCP 服务或执行初始化握手；
  只查询当前任务所需资料，先搜索摘要，信息不足时再读取相关全文。请求头 sceneName 按场景取值：
  元服务生成场景取 harmonyos-atomic，元服务转换场景取 ascf，其他场景不传该请求头。本地文档无法
  满足、需要权威依据兜底时使用本技能。
version: 1.0.0
---

# 云侧知识库查询（HarmonyOS Developer Knowledge）

需要确认 HarmonyOS API、平台能力或三方库适配方案时，通过 Shell 调用本技能自带的两个固定脚本查询华为开发者知识库，**无需注册 MCP 服务、执行初始化握手，也无需临时编写脚本**。

## 脚本位置

脚本随本技能打包，位于技能目录下，直接调用即可（不要复制到工程目录，也不要在会话中重新编写等价脚本）：

| 脚本 | 作用 | 命令 |
|------|------|------|
| `scripts/harmonyos-search-documents.mjs` | 搜索文档，返回摘要与文档标识 | `node <skill-root>/scripts/harmonyos-search-documents.mjs` |
| `scripts/harmonyos-get-documents.mjs` | 按文档标识读取全文 | `node <skill-root>/scripts/harmonyos-get-documents.mjs` |

`<skill-root>` 为包含本 `SKILL.md` 的目录解析结果（含 `SKILL.md` 与 `scripts/` 的目录）。所有脚本路径均相对于该目录，不要假设当前进程工作目录就是 skill 目录；实际调用时先确定该目录再拼接脚本名。

## 目标

1. 在不确定 API / 平台能力 / 三方库适配方案时，从云侧知识库获取权威依据。
2. 控制成本：只查询当前任务所需资料，先搜索摘要（`content`），信息不足时再读取相关全文。
3. 脚本一次完成请求、SSE/JSON 解析与格式化输出，结果直接引用结论与文档标识。

## 触发条件

以下场景应使用本技能：

- 需要核对 HarmonyOS / ArkTS API 的签名、参数、返回值、权限、错误码或行为。
- 需要确认某个 Kit / 模块 / API 是否支持元服务（元服务 API）或系统能力范围。
- 需要三方库（ohpm）的鸿蒙适配方案或开发指南 / FAQ / 实践样例。
- 已知 Kit、模块、API、权限或错误码时，将其加入 query 提高检索精度。

边界（以下场景不使用本技能，或先走更合适的通道）：

- 原生 HarmonyOS 工程本地文档查询 → `deveco-cli docs`。
- ASCF 元服务专项知识（登录 / 定位 / 广告 / 隐私 / 消息推送等）→ `harmonyos-ascf-knowledge` 及其子技能。
- 本地资料能确定答案时，不发起云侧查询；仅当本地资料缺失或需要权威依据兜底时使用。

## 使用流程

### 第一步：搜索文档

组织 query 时按以下优先级（实测对检索精度影响很大）：

1. **优先使用 API/组件名等精确标识作为 query**，如 `has.datePicker`、`has.setClipboardData`、`components-picker`、`apis-interaction`——单关键词一搜即中，命中率最高。
2. 不确定 API 名称时，再用「`开发场景 + 想实现的行为`」探索，如 `选择文件并读取内容`。
3. **避免在 query 里叠加过多中文长句**（如 `ASCF datePicker 时间选择器 替代方案`），多词中文 query 易返回空结果；必要时把已知 Kit/API 名与少量关键词组合。

`sceneName` 规则见下节，绝大多数场景**不传 `--scene-name`**：

```bash
# 默认（不带 sceneName，推荐）
node <skill-root>/scripts/harmonyos-search-documents.mjs has.datePicker
node <skill-root>/scripts/harmonyos-search-documents.mjs "FilePicker DocumentViewPicker"

# 仅元服务生成/转换场景带 sceneName
node <skill-root>/scripts/harmonyos-search-documents.mjs "选择文件并读取内容" --scene-name harmonyos-atomic
node <skill-root>/scripts/harmonyos-search-documents.mjs "小程序转ASCF 适配" --scene-name ascf
```

**Shell 引号注意**：query 含空格时用双引号包裹（如上例）；但**不要在 cmd/PowerShell 下对中文+空格组合加引号**——引号会被原样传入变成 `""query""` 导致无结果。query 是单个中文词或 API 名时，直接裸写不带引号最稳妥。

输出格式：每条结果一行 `N. identifier: <文档标识>`，随后是 `summary: <摘要>`。`identifier`（即接口返回的 `parent`）是读取全文的文档标识。

### 第二步：读取全文

根据摘要筛选真正相关的结果，按文档标识去重后传给 getDocuments 脚本（单次最多 10 个，去重后保留顺序）：

```bash
# 直接传标识符
node <skill-root>/scripts/harmonyos-get-documents.mjs <identifier> [<identifier>...]

# 或 --names 逗号分隔
node <skill-root>/scripts/harmonyos-get-documents.mjs --names <identifier>,<identifier>

# 或将搜索结果管道给 getDocuments（search 脚本输出含 "identifier: xxx" 行，可直接管道）
node <skill-root>/scripts/harmonyos-search-documents.mjs "<query>" | node <skill-root>/scripts/harmonyos-get-documents.mjs --stdin
```

全文输出格式：每条文档 `N. <name>`、`- title: <标题>`、`- url: <uri>` 与空行后的正文。**必须按 `name` 识别对应文档，不能依赖数组下标**（返回顺序可能与请求顺序不同）。

### sceneName 按当前 agent 确定

`sceneName` 是可选的搜索过滤请求头。**绝大多数场景不传**；仅元服务生成/转换场景按表取值：

| 场景 | agent | sceneName |
|------|-------|-----------|
| 元服务生成（ASCF 元服务应用开发） | `harmonyos-atomic` 等元服务生成 agent | `harmonyos-atomic` |
| 元服务转换（小程序/Taro 转 ASCF） | `harmonyos-ascf`、`harmonyos-taro-ascf`、`harmonyos-atomic-ascf-convert` | `ascf` |

取值规则：

- **元服务生成场景**传 `--scene-name harmonyos-atomic`（agent 为 `harmonyos-atomic` 等元服务生成 agent）。
- **元服务转换场景**传 `--scene-name ascf`（agent 为 `harmonyos-ascf`、`harmonyos-taro-ascf`、`harmonyos-atomic-ascf-convert` 等元服务转换 agent）。
- **其他所有场景不传**。
- `sceneName` 仅作用于搜索请求（searchDocuments），全文读取不受影响。

## 失败判定

脚本对以下情况会直接报错并以非 0 退出码结束，不得当作空结果继续：

- HTTP 状态非成功（非 2xx）。
- 外层 JSON-RPC 带顶层 `error` 字段。
- `result.isError: true`。
- 业务结果 `code` 非 `0` / `"0"`。
- 请求超时（默认 30 秒，可用 `--timeout <秒>` 调整）。

失败时依据脚本错误信息检查 query / 文档标识是否合法后最多重试一次；不要循环重试同一请求。

## 注意事项

- 只查询当前任务所需资料，不批量拉取无关文档。
- 全文请求按文档标识去重，避免重复请求同一文档。
- 响应中的 `content` 为 Markdown 正文，直接引用时保留关键代码与注意事项，不要臆造摘要之外的内容。
- 本技能是只读查询，不修改任何工程文件。
- 如需原始 JSON（管道/程序处理），加 `--json` 输出原始响应。
