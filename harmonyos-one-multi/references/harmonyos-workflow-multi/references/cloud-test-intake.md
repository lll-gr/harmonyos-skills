# 云测试结果接入契约

云测试黑盒检测作为问题发现方式之一，只有用户主动明确要求执行云测试，或主动明确要求使用已有云测试结果发现问题时才进入本契约。提及、讨论或否定云测试，以及已有数据目录或文档中的云测试说明，均不触发；不主动推荐、询问是否使用云测试，也不默认补充云测试。

Workflow 负责在已授权范围内调用或复用云测试能力并消费结果；云测试任务的提交、排队、取消、状态查询、数据下载与目录写入默认由接入方/插件负责，Workflow 不接管其内部执行；无接入方且环境已配置云测试 MCP 时，按 [执行方式](#执行方式) 的 MCP 编排执行。用户仅要求复用结果时不重新提交任务。当前云测试仅支持全量 UX 检测；用户明确要求局部云测试时，先说明限制并确认是否扩大范围，不自行扩展。

本文定义结果目录、报告生成和云测试问题到 Issue 的映射；发现方式的串行顺序、与代码分析归并及接续遵循 [问题发现契约](problem-discovery.md)。不因能力不可用或数据未就绪而伪造结果、自动切换方式。

## 执行方式

云测试执行方式按环境判定，同一任务只走一条提交路径：

| 场景 | 执行方式 |
|---|---|
| 接入方在线（插件环境） | 用户经接入方提交云测试，数据由接入方落盘；Workflow 不接管提交，仅消费落盘数据。 |
| 无接入方，且环境提供云测试 MCP 工具（`cloudtest_*`） | 用户明确要求执行云测试时，由 Workflow 按 [MCP 编排](#mcp-编排独立执行) 执行。 |
| 两者皆不可用 | 如实说明能力缺口；不伪造结果、不静默切换发现方式。 |

接入方已提交或已产生数据的任务不经 MCP 重复提测；用户已指定用接入方提交时不改用 MCP，反之亦然。MCP 未接入或凭据缺失时按 [注册与凭据](#注册与凭据模型执行) 由模型完成配置，不转为让用户手工注册；配置后 `cloudtest_check_auth` 仍失败（如 apikey 失效）时向用户说明缺口，不伪造结果。

### MCP 编排（独立执行）

按以下顺序调用云测试 MCP 工具，每步读取实际返回，失败如实上报并停止后续步骤：

1. **凭据检查**：`cloudtest_check_auth`。
2. **上传签名包**：必须使用 **Release 构建 + 发布证书签名**的包，debug 签名包会被云端拒绝（错误码 211），不得上传 debug 包后再补救。用户已有符合要求的包时直接使用；只有 debug 包或未明确构建形态时，先按 Release 构建并签名再上传（如 `devecocli build --build-mode release`）。

   构建前**预检签名配置**：`build-profile.json5` 的 signingConfigs 存在且 keystore/profile/cert 路径真实存在、`AppScope/app.json5` 的 `bundleName` 与发布 Profile 中的包名一致、证书为发布证书。缺材料或配置不一致时列出缺口请用户补齐，不盲目执行构建；签名阶段构建失败按材料缺失、包名不一致、证书或 Profile 过期分类报告并给出修复指引，不反复重试同一失败。

   路径未知时向用户索取，不虚构。`cloudtest_upload_app` 返回 `appId`、`geApiLevel`、`deviceKinds`；未返回时以应用列表中最新上传的记录补齐并核实。
3. **选择设备**：`cloudtest_list_devices`（传 geApiLevel）后，先把**全部可用机型**按形态分组展示给用户（型号、`hosVersion`、API Level、空闲数、预计等待），再在清单基础上给出推荐组合（默认对齐 `task.targetForms`，deviceKind：0 手机 / 1 平板 / 15 折叠屏 / 19 三折叠 / 21 阔折叠），请用户**选择或自行指定**，不预选、不默认、不超时替答。目标形态无可用分组时如实说明，不擅自替换设备。
4. **创建任务**：`cloudtest_create_task`，`taskName` 用 `skill_cloud_test_<时间戳后8位>`，检测时长固定 60 分钟；返回 `taskGroupId`。
5. **轮询状态**：`cloudtest_task_status`，间隔递增（5 → 10 → 15 分钟）；每次查询向用户报告实质进度（`processedTestTaskCount/taskCount`、statusLabel、已耗时——UX 检测约 60 分钟）。**完成判定用返回的 `completed` 字段**（终态：status 3=测试完成 / 4=测试失败 / 5=已终止 / 6=创建失败，或任务已归档），不要等任务从任务列表消失——终态任务仍保留在列表中。**测试失败（含部分设备执行失败）同样进入下载步骤**，报告是否可下载由下载器按云端实际返回判定。

   **等待窗口约 90 分钟，窗口内未完成时转异步交接，不无限挂起**：输出 taskGroupId 与当前状态，说明可在任意后续会话凭该 ID 幂等续查与下载，会话不阻塞。等待期间可做不依赖云测试结果的准备工作（页面路由核实、批次规划、账本初始化、L1/L2 基础测试），不提前生成缺陷清单或施工。用户可随时中止（`cloudtest_terminate_task`）。
6. **下载报告**：`cloudtest_download_report`（传 taskGroupId 与工程根），按下方目录契约落盘——零问题任务只落 `overview.json`；有问题时按 `resultLevel=1` 与 `2` 分别查询未通过项与警告项并合并写入 `problems.json`，再下载各设备问题详情。此后生成报告、检查测试障碍、归并适配清单。
7. **用户中止**：`cloudtest_terminate_task`，说明已终止与已产生的数据范围。

MCP server 随 skill 分发；注册与凭据由模型完成，规则见下节。

### 注册与凭据（模型执行）

云测试 MCP 未接入时由模型完成配置，用户只需提供一次 apikey：

1. **密钥**：约定路径 `<用户目录>/cloudtest-apikey.txt`（如 `C:\Users\<用户>\cloudtest-apikey.txt` 或 `~/cloudtest-apikey.txt`），文件只放密钥本身，不写入工程目录、不进 Git。**默认由用户从云测试控制台复制 apikey 后自行写入该文件**，模型提供路径与格式说明，不引导用户把密钥粘贴到对话框（密钥会进入会话记录）。文件已存在时直接使用；未提供时只询问一次。用户已粘贴到对话框的，由模型写入该文件，并提示密钥已进入会话记录、建议到控制台轮换。
2. **注册**：模型识别当前 agent 环境，在其 MCP 配置中新增/更新 `cloudtest` server（stdio，命令 `python3 .onemulti/mcp/src/server.py`，Windows 用 `python`；环境变量 `HM_CLOUDTEST_AUTH_MODE=apikey`、`HM_CLOUDTEST_API_KEY=@<密钥路径>`），**保留既有配置不动**：

   | 环境 | 写入位置与格式 |
   |---|---|
   | opencode | 工程根 `opencode.jsonc` → `mcp.servers.cloudtest`；保存后自动加载 |
   | Claude Code | 工程根 `.mcp.json` → `mcpServers.cloudtest` |
   | Cursor | 工程 `.cursor/mcp.json` → `mcpServers.cloudtest` |
   | Codex CLI | `~/.codex/config.toml` → `[mcp_servers.cloudtest]` |
   | Gemini CLI | `~/.gemini/settings.json` → `mcpServers.cloudtest` |

   其他环境按该环境的 MCP 注册格式写入；无法自动注册的环境给出手动片段（见 [mcp/README.md](../mcp/README.md)），由用户执行一次。需重载才生效的环境提示用户重载一次；注册完成后直接继续凭据检查与后续编排。
3. **复用与失效**：密钥与注册均已存在时不再询问，直接进入编排。`cloudtest_check_auth` 失败（401 等）说明密钥失效，引导用户重新获取并更新密钥文件。

## 数据目录契约

云测试结果按任务组落盘（接入方或 MCP 的 `cloudtest_download_report` 均按此契约写入），目录位于 `<工程根>/.onemulti/cloud-test/`：

```text
.onemulti/cloud-test/
└─ <taskGroupId>/                  ← 云测试任务组ID，每次提测天然唯一
   ├─ overview.json                ← 测试结果总览
   ├─ problems.json                ← 问题总览
   ├─ detail-<taskId>.json         ← 问题详情（每设备/子任务一个）
   ├─ xpath-<taskId>.json          ← 子任务 xpath 定位数据（可选）
   └─ screenshots/                 ← 由 cloud-report.py 生成（证据截图，按 taskId 分目录）
```

- `overview.json` 为测试结果总览裸数据（`{categoryResults, analysisSummary}`），必需；`problems.json` 为问题总览裸数组（`ProblemItem[]`），含未通过项与警告项（`ruleLevel`：`"1"`=未通过、`"2"`=警告），零问题（全部通过）时可以不落盘，以总览 `overallAnalysis.errorRuleNum` 与 `waringRuleNum` 均为 0 判定；`detail-<taskId>.json` 为问题详情裸数据，有问题时按设备/子任务落盘。三者均兼容 `{code, msg, data}` 外壳与 MCP 包装格式（`result.structuredContent`、`result.content[0].text`），`cloud-report.py` 自动解包取业务数据。
- `xpath-<taskId>.json` 为子任务 xpath 定位数据（检测前后页面、问题组件类型与像素坐标、到达轨迹），可选：缺失不阻断任何步骤，`cloud-xpath.py` 检测不到即跳过，页面定位回退规则推断。`xpath-summary.md` 是 `cloud-xpath.py` 生成的派生摘要，不属于接口数据。
- 回归重测产生新 `taskGroupId`，落在平级新目录，互不覆盖。
- 缺少必要文件时视为数据未就绪，明确告知用户并等待云测试路径补齐，不猜测补值。仅在用户已要求执行云测试的范围内经接入方或 MCP 获取结果；只要求复用报告时说明缺失，不改为新提测。数据落盘后从当前步骤接续。

## 使用流程

1. **检查授权与数据**：已满足本契约触发条件、当前发现顺序轮到云测试后，数据尚未落盘时按 [执行方式](#执行方式) 判定路径——接入方在线则等待接入方落盘，独立模式则完成 MCP 编排的提交与下载步骤——再检查 `.onemulti/cloud-test/`。用户已指定任务组时直接核实并使用；未指定且有多个可选任务组时，只询问一次选择，再继续依赖该答复的步骤。仅一个时说明来源后使用，但目录存在本身不构成云测试授权。
2. **生成报告**：

   ```bash
   python3 $OM/scripts/cloud-report.py $OM/cloud-test/<taskGroupId>/
   ```

   输出 `$OM/output/cloud-test-report-<taskGroupId>.html`；证据截图（问题总览 `errorPositions` 关联的截图）下载到 `<taskGroupId>/screenshots/<taskId>/`（位置号仅在单个子任务内唯一，按 taskId 分目录互不覆盖）。生成后按 [报告规则](reporting.md) 调用当前环境提供的 HTML 预览能力将报告交付给用户；没有预览工具或调用失败时明确说明并提供文件路径，不得只在对话中复述结论。截图下载失败在页面中显示占位，不阻断流程。
3. **生成定位摘要（仅有 xpath 数据时）**：

   ```bash
   python3 $OM/scripts/cloud-xpath.py $OM/cloud-test/<taskGroupId>/
   ```

   目录含 `xpath-<taskId>.json` 时生成 `xpath-summary.md`：按「问题规则（不建 Issue 规则直接标注并跳过定位）→ 命中页面全集（跨设备去重）→ 设备 → 页面线索（已反查源码路径）→ 问题组件（类型+像素坐标+折/展状态，邻近聚类）→ 到达轨迹（含 bounds；无文本回传时标注屏幕序位）」裁剪的模型向摘要，供页面定位与 SPEC/decisions 写入使用。无 xpath 文件时脚本直接跳过并说明，按规则推断定位。摘要中"未关联"的证据位置是 xpath 数据缺口，如实保留，不猜测补值；组件 `id` 跨设备不稳定，不得作为跨设备合并键。
4. **检查测试障碍**：先区分测试障碍与适配问题。测试障碍是测试本身未跑通（登录失败、未进入目标页面、设备执行异常等），不是应用适配缺陷，不建 Issue。判定依据：
   - `overview.analysisSummary.overallAnalysis.failedCategories` 非空 → 仅表示存在失败规则（含警告级），**不视为类别未完成，不记障碍**；类别是否完成以 executeStatus 为准。
   - `overview.analysisSummary.deviceTestResult.failedDeviceModels` 非空 → 对应设备测试失败，记录为障碍。
   - `categoryResults[].executeStatus ≠ 3` → 该类别未完成，记录为障碍。
   - `detail` 中 `errorCode` 非空且无 `errorPositions`（即执行异常但无具体规则位置）→ 记录为障碍。

   障碍记入 `decisions.summary`，说明受影响类别、设备和原因，供报告提示未完成的测试范围；不建 Issue，不进入施工或验证计划。云测试不提供页面级覆盖清单，未覆盖范围的说明仅限障碍与设备维度。已有适配问题不受障碍影响，照常进入下一步。**结论与云端口径一致：仅未通过项（`overallAnalysis.errorRuleNum > 0`）判未通过；只有警告项时视为通过**，警告项仍进入问题明细与适配清单。
5. **归并适配清单**：完成页面定位后，先与本批现有问题核对；同问题补充证据并保留原 ID 和首次来源，只有新问题才按下方映射创建 Issue。完成本次约定的发现顺序，形成统一 SPEC，再确认并进入修改、验证与报告。

## 云测试问题 → Issue 映射

### 不建 Issue 的规则

| 规则号 | 检测项 | 不建原因 |
|---|---|---|
| `7.1.1.5.5` | 无损耗动效 | 依赖视频证据，无 xpath 定位数据 |
| `7.1.1.5.6` | 转场时长 | 依赖视频证据，无 xpath 定位数据 |
| `7.1.1.4.3` | 应用图标 | 检测对象为应用级图标，与页面遍历无关 |
| `7.1.1.3.1` | 系统手势冲突 | 系统手势区域交互冲突，非页面适配问题 |
| `7.1.2.7.3` | 元服务退出无拦截 | 元服务退出行为，与页面遍历无关 |

命中上述规则的云测试条目不建 Issue，不进入页面定位与待定位记录，也不进入 SPEC 与验证计划；云测试报告仍如实展示原始命中，不据此改写云测试结论。忽略事实记入 `decisions.summary`（说明规则号与原因），供报告与审计追溯。**过滤键使用 `ruleNumber`**：useCase 命名在不同接口间不稳定（实测问题总览与 xpath 明细对同一规则的 useCase 命名不一致），按 useCase 过滤会误伤。清单精确到规则号，不按规则类别推广；新增规则先按"是否有定位数据、是否页面适配问题"判定，再修订本表。

| Issue 字段 | 取值来源 |
|---|---|
| `issueId` | 新问题为 `<batchId>-CT-<序号>`；已存在同问题时沿用原 ID，不为第二来源另建一条 |
| `batchId` / `pages` | 页面定位结果（见下）；`pages` 为同批次内 1–3 个去重的**代表性验收页面**——从同根因的命中页面中选取覆盖形态与场景差异的验收子集，不是命中全集；全部命中清单写入 evidence 与 SPEC 展示内容（见下），不得丢弃。xpath 摘要反查出的源码路径直接作为候选，仍须源码核实后写入 |
| `domain` | 按映射表初判，未命中时 `global-adaptation` 并在 SPEC 中标注待领域确认 |
| `targetForms` | 按 detail `deviceInfo` 映射为 `phone / foldable / tablet`；方向与折展条件写入对应 `verification`，不拼接为设备类型 |
| `problem` | `useCaseCn` + `ruleNumber` + 规则现象摘要（中文，面向开发者） |
| `source` | 云测试首次发现的新问题为 `cloud_test`；补充已有问题时保留首次来源 |
| `rootCause` / `proposal` | 由领域 Skill 分析页面代码补充，云测试数据不提供根因 |
| `plannedFiles` | 源码归因后计划修改的文件，包括页面及必要的组件、工具等；不将文件清单当成验收页面清单 |
| `verification` | 由领域知识按页面生成，与代码分析 Issue 同等要求；每个 `pages` 成员至少一项，路由目标须准确命中对应页面 |

同一云测试问题在多台设备命中同一规则时，可依据 `ProblemItem.errorTask` 的聚合线索核对页面、触发条件与现象；有 xpath 摘要时优先以「页面 + 组件类型 + 相对位置」核对是否同一问题（组件 `id` 与绝对坐标跨设备不稳定，不作合并键）。跨设备合并与并入本批已有 Issue 的共同前提是**源码归因后根因一致**：核对线索只用于发现候选，不构成合并依据。确认同问题后合并为一条 Issue，`targetForms` 汇总各设备形态。相同规则名或同一页面本身不足以认定重复。

**同类多页面命中**：云测试常在同一规则下扫描出大量同类命中（如导航条避让、挖孔区遮挡），多由一处公共组件导致。先完成源码归因，再**按根因分组，一组一条 Issue**，不得按规则号或命中数量直接分组：

- 同一根因（一处公共组件）：一条 Issue。`plannedFiles` 指向该组件；`pages` 从命中页面中选本批次内 1–3 个代表性验收页面，覆盖形态与场景差异。命中页面跨批次时按批次拆分 Issue，共用代码只修改一次——修改与 `changedFiles` 落在公共组件所在批次，其余批次只声明各自的验收子集（批次页面归属见 [任务账本](task-ledger.md)）。
- 根因不同不得合并：同一规则在不同页面的命中，源码归因到不同组件时必须分开建 Issue，不得因规则相同或现象相似并入根因不同的问题（反例：详情页底部操作栏的导航条命中被并入首页页签问题，两者根因不同）。
- 无法确认是否同根因时分开建 Issue：拆散的条目可后续合并，错误归并同时污染根因、修法与验收，不可逆。

无论合并与否，每个命中（设备、页面、组件类型与坐标、折/展态、证据位置）都保留在 evidence 与 SPEC 展示内容中；未进入 `pages` 的命中页面不丢弃、不视为已验收，只是不作为验收入口。

`ruleDesc`、`ruleUrl`、证据截图本地路径、`errorCode`、出错截图位置、**全部命中清单（含未进入 `pages` 的命中页面）**，以及 xpath 定位摘要（页面线索、组件类型与坐标、折/展状态、到达轨迹，附 `xpath-summary.md` 路径）写入 SPEC 展示内容与 evidence，不进入账本字段。

**计划路径与实际现象**：Issue 与 SPEC 中的路径信息区分两类：计划路径是 `verification.routeId` 引用的 route-map 步骤，属验收安排；实际现象是云测试轨迹与证据截图记录的操作。描述实际现象时不得引用 route-map 步骤中的数据性内容充当实际操作对象。到达轨迹未回传文本时，实际点击的数据条目记为“内容身份未核实，屏幕序位第 N 项”——序位依据轨迹的结构下标与 bounds（见摘要“到达轨迹”行），结合源码展示顺序可推导身份，推导依据须写入 evidence；轨迹文本存在且与路由定位值不一致时，如实记录差异，供第四步修正路由参考。数据级差异不推翻页面归属，但须显式记录，不得以路由文案替代或静默对齐。

### domain 映射表（初版，按云测试 useCase）

| 云测试 useCase | 中文名 | domain |
|---|---|---|
| `NAVIGATION_BAR` | 导航栏 | `avoid-area` |
| `UX_APP_ICON_CHECKER` | 图标 | `size-layout` |
| 其他/未命中 | — | `global-adaptation`（SPEC 中标注待领域确认） |

## 页面定位

云测试为黑盒检测，不提供代码位置。有 xpath 数据时优先依据定位摘要定位，缺失时按规则推断回退：

1. **xpath 定位（首选，`xpath-summary.md` 存在时）**：摘要提供每个问题的检测前后页面（已反查为工程源码路径）、问题组件（类型+像素坐标+折/展状态）与到达轨迹。Agent 按页面线索加载对应源码，结合组件类型与坐标收敛到具体组件。注意：组件坐标是设备物理像素，跨设备不可直接比对；"页面线索"是检测前后状态，以源码核实为准，不直接当作结论；未命中路由表的页面名（含系统页面）按名称在工程内检索或排除。
2. **规则推断（回退，无 xpath 数据时）**：Agent 依据问题规则语义、证据截图与 `route-map.json` 页面清单给出候选页面及理由；
3. 加载命中的领域 Skill 分析候选页面代码，收敛判断；该源码阅读用于云测试问题归因，不自动启用额外的全量代码发现；
4. Agent 自行定位到最终页面，不交由用户确认；无法定位的问题不建 Issue，记录到 `decisions`（summary 说明规则号、现象与"待定位"），供报告提示，不得猜测绑定页面。

## 修复后复测

云测试复测能力（修复后重新提测验证规则通过）：接入方路径由接入方后续提供；独立模式可经 MCP 重新上传修复后的签名包并再次提测（新 taskGroupId，落平级新目录，互不覆盖）。无论何种方式，云测试报告均作为补充证据展示；当前验证仍按第四步既有 `testBackend` 执行，云测试报告不替代验证计划。
