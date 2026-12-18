---
name: d2h-cloud-knowledge
description: >-
  D2h 迁移过程中的华为开发者云侧知识库查询技能。在 Android 转 HarmonyOS 迁移的各环节，
  根据当前正在实现的功能（平台能力、HarmonyOS API（@kit.* Kit 导入或 @ohos.* 模块）、ArkUI 组件行为、
  三方库用法）主动查询权威依据，
  提升转换质量与效率。适用于：页面 spec 生成时的能力可行性核对、页面实现前的 API 签名/参数/权限/
  错误码核对、构建与测试失败分诊中涉及的 API 行为确认、三方库（ohpm）用法与注意事项核验、
  系统能力支持范围确认。查询词从当前 Android 功能语义（类名/能力/行为）构造。
  无需注册 MCP 服务或初始化握手；先查本地缓存，未命中先搜索摘要，信息不足再取全文；
  结论以文档 title/uri 引用回 spec 与迁移报告。本地文档或其他专项 skill 能解决时不使用本技能。
version: 1.3.0
---
# 云侧知识库查询（HarmonyOS Developer Knowledge）

在 D2h 迁移过程中，当当前实现的功能涉及不确定的 HarmonyOS API、平台能力或三方库用法时，通过 Shell 用 Node.js `fetch` 直接发送 HTTP POST 查询华为开发者知识库，**无需注册 MCP 服务或执行初始化握手**。

## 目标

1. 把云侧查询绑定到**当前正在迁移的功能**：从 Android 源码证据（类名、权限、行为）构造查询词，获取权威实现依据，而不是凭印象写 API。
2. 控制成本：先查本地缓存（`kb_cache.json`），未命中先搜摘要（`content`），确实相关再取全文；单功能点预算 ≤2 次 search、≤3 篇全文。
3. 结论可追溯：以文档 `title`/`uri` 引用回页面 spec、迁移报告或失败分诊记录；同一主题查询一次、跨页面复用。

## 迁移流程中的触发时机

在 D2h 主流程的以下环节，命中即按需加载本技能（同一功能不重复查询）：

| 环节 | 触发条件 | 查什么 |
|------|----------|--------|
| 页面 spec 生成（`d2h-spec-plan`） | spec 标记了平台能力项（相机/定位/文件/通知/蓝牙/分享/Web/后台任务等） | 该能力对应 Kit/API 是否可用、是否受系统能力限制，写入 spec 依据 |
| 页面实现前（`d2h-spec-develop` 步骤 1-2） | 功能清单（F-xxx）中存在平台能力或不确定的 @kit.* Kit / @ohos.* 模块 API | API 签名、参数/返回值、所需权限、错误码、推荐用法与指南 |
| 页面实现中 | 不确定 ArkUI 组件/属性行为（如 Tabs、Swiper、手势、懒加载） | 开发指南与 FAQ 中的权威行为描述 |
| 构建失败分诊 | 编译错误指向 @kit.* / @ohos.* API 签名、类型、import 模块名 | 核对该 API 的真实签名与起始版本，避免臆造签名反复试错 |
| 测试失败分诊（`d2h-hypium-forge`） | 运行时行为与预期不符、错误码/权限弹窗原因不明 | API 行为约束、错误码含义、权限申请时序 |
| 三方库替换后核验（`native-library-substitution` 已选型） | 已确定替代库，需要确认用法 | 所选 ohpm 库的开发指南、已知限制、实践样例 |

优先级与边界（先走更合适的通道，本技能兜底权威依据）：

## 从当前功能构造查询词

查询词 = **Android 侧证据 + 期望行为 + HarmonyOS 术语**，两步走：

1. 探索（尚不知对应 API）：用「开发场景 + 想实现的行为」，可带 Android 类名提高召回，例如 `选择文件并读取内容 ContentResolver`、`后台下载续传 WorkManager`。
2. 精查（已知 Kit/模块/API/权限/错误码）：把它直接放进 query；Kit 名与 @ohos 模块名均可作精查词，官方文档两种写法都会出现，组合使用召回更好，例如 `FilePicker DocumentViewPicker`、`CameraKit @ohos.multimedia.camera photoAccessHelper 拍照`。

常用 Android → HarmonyOS 术语对照（用于构造查询词和对照检索结果，**不作为实现结论，结论以检索到的文档为准**）：

| Android 侧 | HarmonyOS 检索词 |
|------------|------------------|
| Activity / Fragment | UIAbility / Navigation |
| SharedPreferences | @ohos.data.preferences |
| ContentProvider / ContentResolver | DataShare / FilePicker |
| CameraX / Camera2 | CameraKit @ohos.multimedia.camera |
| FusedLocationProvider | LocationKit geoLocationManager |
| Notification / NotificationChannel | NotificationKit @ohos.notification |
| WebView | Web 组件 @ohos.web.webview |
| Bitmap / Canvas | PixelMap / Canvas @ohos.graphics.drawing |
| OkHttp / Retrofit | @ohos.net.http / Remote Communication Kit rcp |
| Glide / Coil | ImageKnife（ohpm） |
| WorkManager / JobScheduler | BackgroundTasksKit 后台任务 |
| RecyclerView / DiffUtil | List / Grid / LazyForEach |

## 知识缓存（跨页面复用）

维护 `.migration/knowledge/kb_cache.json`（工作缓存，非受管证据；建议随页面 ledger 一并提交以便跨会话复用）。顶层为 `topics` 对象，按功能 slug 作 key（如 `file-picker`、`camera-capture`），每个条目包含字段：

- `query`：产生该结论的查询词；`date`：查询日期。
- `conclusion`：结论摘要（API/Kit、支持范围、权限、关键约束）。
- `docs[]`：引用文档列表，每项含 `parent`、`title`、`uri`。
- `usedBy[]`：使用该结论的页面/任务 ID 列表。

规则：

- 实现前先按主题查缓存（key 用功能 slug，如 `file-picker`、`camera-capture`）；命中直接复用结论与文档引用，不重查。
- 未命中才发起云侧查询；拿到结论后立即写入缓存，并在 `usedBy` 登记当前页面/任务。
- 缓存中的结论仅是摘要；实现时仍以 `docs` 里的全文为准，摘要与全文冲突时更新缓存。

## 请求基础

- 请求地址：`https://connect-api.cloud.huawei.com/api/developerknowledge/mcp`（本技能唯一域名）
- 每次请求超时：**30 秒**。
- 固定请求头：`Content-Type: application/json`、`Accept: application/json, text/event-stream`、`sceneName: app2harmony`（D2h 应用转换场景专用标识，脚本内已内置）。

## 通用请求脚本

脚本已随本技能打包为 `skills/d2h-cloud-knowledge/kb_query.mjs`（OpenCode 安装后位于 `~/.config/opencode/skills/d2h-cloud-knowledge/kb_query.mjs`）。首次使用时复制到 `<MIGRATION_ROOT>/.migration/knowledge/` 后一直复用，不要手抄重写，也不要绕过脚本手写 curl/JSON-RPC：

- `node kb_query.mjs search "<query>"`：摘要检索（searchDocuments），输出每条结果的 `parent`（文档标识）与 `content`（摘要）。
- `node kb_query.mjs doc "<parent1,parent2>"`：读取全文（getDocumentsById），输出全文条目的 `name`/`title`/`uri`/`content`，多个 `parent` 用英文逗号分隔。
- 脚本固定 30 秒超时，自动完成请求、SSE 处理、JSON-RPC 解析、业务码校验与结构化输出；失败时输出错误摘要并以非零码退出（判定标准见「失败判定」）。

> `searchDocuments` 返回的 `parent` 形如 `kms-rag://…/10-官方资源索引#0`，末尾 `#0` 是块（chunk）标识，**属于完整文档标识的一部分，必须原样保留**。`getDocumentsById` 需要这个带 `#块号` 的完整标识才能命中。任何把 `#0` 剥离、改写或当作 URL fragment 去掉的处理都会导致查不到结果；脚本对 `parent`/`name` 不做任何改写，Agent 复制 `parent`、写回 `kb_cache.json` 的 `docs[].parent`、以及 spec/报告引用时都必须使用含 `#0` 的原值。

## 搜索文档 searchDocuments

通过脚本 `search` 模式调用，query 按「从当前功能构造查询词」组织。单个功能点最多 2 次 search（探索 1 次 + 精查 1 次）；两次仍无相关结果视为「知识库未覆盖」，改用本地文档或指南链接，不要继续换词重试。

## 读取全文 getDocumentsById

根据摘要筛选真正相关的结果，按 `parent` 去重后通过脚本 `doc` 模式获取全文（单次 ≤3 篇）。`parent` 含 `#<块号>` 片段（同一文档不同块是不同 `parent`），去重时按**完整 `parent`（含 `#0`）** 比对，不得剥离 `#0` 后合并，否则会把同一文档的不同块误并、或把完整标识改写成查不到的形态。全文条目包含 `name`、`title`、`uri`、`content`，返回顺序可能与传入顺序不同，**必须按 `name` 识别对应文档，不能依赖数组下标**。

## 解析响应与回流

响应解析（SSE 提取、JSON-RPC 解包、业务码校验）已封装在 `kb_query.mjs` 中，脚本输出即结构化结果，直接使用即可，无需再手动解析。拿到结果后按以下方式回流（让查询真正改善转换效果）：

- 实现依据：按文档核对 API 签名、权限、版本后落地 ArkTS 代码。
- spec / 迁移报告：在依据、差异（differences）或发现（discoveries）处引用文档 `title` + `uri`，让结论可复核。
- 失败分诊：在分诊记录中注明「依据 <uri>」，避免同一 API 问题反复查询。
- 更新 `kb_cache.json`（见「知识缓存」）。

## 失败判定

以下任一情况均视为调用失败，不得当作空结果继续：

- HTTP 状态非成功（非 2xx）。
- 外层 JSON-RPC 带顶层 `error` 字段。
- `result.isError: true`。
- 业务结果 `code` 非 `0` / `"0"`。

失败时输出原始错误摘要与 HTTP 状态，检查 query / names 是否合法后最多重试一次；不要循环重试同一请求。知识库持续不可用时，退回本地文档通道并在分诊/报告记录「云侧知识库不可用」，不得阻塞页面主流程。

## 典型案例：`parent` 的 `#块号` 被剥离导致查不到全文

**现象**：`search` 拿到结果后，后期按 `parent` 查 `doc` 全文总是查不到。

**实例**（NFC 知识库检索）：

```json
{
  "parent": "kms-rag://app2harmony/app2harmony/nfc相关知识/10-官方资源索引#0",
  "content": "鸿蒙侧见 鸿蒙/08-官方资源索引。"
}
```

- ✅ 正确：把 `parent` **原样**（含 `#0`）传给 `doc` 查询 → 命中。
- ❌ 错误：把 `#0` 当 URL fragment 去掉，用 `kms-rag://app2harmony/app2harmony/nfc相关知识/10-官方资源索引` 去查 → 查不到。

**根因**：`parent` 末尾的 `#0` 是块（chunk）标识，属于完整文档标识的一部分，不是可省略的 URL 锚点；`getDocumentsById` 依赖它定位到具体块。

**规避**：
1. 复制 `parent` 时**逐字保留**，不做任何 `split('#')` / `replace(/#.*$/)` / URL 规范化处理。
2. 写回 `kb_cache.json` 的 `docs[].parent`、以及 spec/报告引用的标识都用含 `#0` 的原值。
3. `kb_query.mjs` 已对 `parent`/`name` 零改写，并在 `doc` 空结果时提示核对 `#块号` 是否被剥离——命中该提示时先检查传入标识是否少了 `#块号`。

## 注意事项

- 只查询**当前功能点**所需资料，不批量拉取无关文档。
- 全文请求按 `parent` 去重，避免重复请求同一文档；缓存命中时不发起请求。
- 响应中的 `content` 为 Markdown 正文，直接引用时保留关键代码与注意事项，不要臆造摘要之外的内容。
- 本技能是只读查询，不修改任何工程文件（`.migration/knowledge/` 下的查询脚本与缓存除外）。
