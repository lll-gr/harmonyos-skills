# 一多适配任务与问题账本

`$OM/decisions.json` 保存任务范围、SPEC、施工及验证状态。两种测试方式都使用外层 Issue 的 `verification`：第二步确定检查要求，每轮测试只刷新 `status/reason`。截图、日志、判定明细和执行进度保留在原始产物，来源与轮次记录在 evidence，不复制进 Issue。

详细 SPEC 写入账本后，按 [SPEC HTML 交付](spec-delivery.md) 渲染给开发者查看。HTML 只读，不新增 Schema 字段或确认记录，不替代本账本，也不触发测试或状态同步。

## 顶层结构

首次安装由 `scripts/install-to-project.py` 创建 `task=null` 的 schema v4 空账本。新任务在路由图和
批次计划就绪后，默认通过 `task-ledger.py bootstrap` 一次性写入 task、decisions 和 batches；
命令先在内存中完成 Schema、路径、批次引用和 route-map 校验，成功后才写账本及与 `taskId` 对齐的
空 `$OM/evidence/index.json`。不要先用 `init` 写入指向尚不存在批次的 `currentBatch`。`init` 仅保留
给不具备完整计划的低层增量流程使用。

任务号统一为 `task-<UUIDv4>`。本地流程记录已为任务取号时，`bootstrap` 输入的 `task.taskId` 使用该值；记录器不可用或取号失败时省略该字段，由账本生成。接续沿用原有有效任务号，不执行第二次初始化；不兼容旧日期格式。以下编号仅为示例。

最终落盘结构示例：

```json
{
  "schemaVersion": 4,
  "task": {
    "taskId": "task-203d309a-4ca7-4f02-8ae7-bda7f06268cd",
    "scope": ["entry/src/main/ets/pages/order/"],
    "targetForms": ["tablet", "foldable"],
    "confirmationMode": "batch",
    "routeMap": "output/route-map.json",
    "status": "planning",
    "currentBatch": "B01"
  },
  "decisions": [],
  "batches": [{
    "batchId": "B01",
    "pages": ["entry/src/main/ets/pages/order/Index.ets"],
    "dependencies": [],
    "predecessors": [],
    "domains": ["size-layout"],
    "risk": "low",
    "status": "pending",
    "specConfirmed": false,
    "hifiRequired": false,
    "testBackend": "pipeline",
    "testConclusion": "not_run"
  }],
  "issues": []
}
```

顶层对象职责如下：

| 对象 | 职责 |
|---|---|
| `task` | 记录本次范围、目标形态、确认模式、路由图、整体状态和当前批次 |
| `decisions` | 保存用户确认与无法交互时的假设，不承担施工状态 |
| `batches` | 保存批次范围、高保真要求、依赖、顺序、风险和执行状态 |
| `issues` | 保存问题清单型 SPEC、施工状态和当前验证结果 |

证据索引独立保存为 `$OM/evidence/index.json`。账本不保存 evidence 元数据、证据 ID 汇总、执行时间、命令输出、截图路径、归因过程或轮次记录。

`task.confirmationMode` 只取 `batch / aggregate`，在第一步工程分析完成、批次计划展示后由用户选择：`batch` 表示第二步先生成当前批详细 SPEC、渲染本批 SPEC HTML 及所要求的高保真；`aggregate` 表示先生成全部批次详细 SPEC，渲染各批 SPEC HTML 与完整聚合页，完成所有要求的批次高保真，再统一确认。已明确选择时沿用，不重复询问；否则等待答复并更新字段后才进入第二步，不把账本默认值当成用户确认。批次模式问题不得与高保真/施工问题同时发出，按 [SKILL.md](../SKILL.md#1-工程范围与批次规划) 的串行交互约定执行。它只控制方案生成和确认时机，不取消批次间的用户继续确认；两种模式都必须按依赖顺序完成“当前批修改 → 验证 → 批次报告 → 用户明确同意继续”后再开始下一批。单批任务使用 `batch`，无需询问模式。

`task.targetForms` 必须反映本次实际设备范围。用户只说“一多适配”而未限定设备时，默认写入 `phone / foldable / tablet`；用户明确只要求其中一种或两种时，只写明确范围，不自动追加其他设备。模块安装能力再按 UI 领域 Skill 的 `references/module-device-types.md` 映射（加载该 Skill 后读取，`.onemulti` 内不安装该文件），不能把 `targetForms` 直接等同于固定的 `deviceTypes` 数组。

## 决策与路由图

`decisions` 只保存会影响后续页面或批次的范围、设备解释和结构选择。普通 SPEC 确认只更新
`batches[].specConfirmed`；仅当确认内容形成可复用选择时，才写入稳定 `decisionId`、`scope`、
`summary`、`by=user|assumed`、`reason` 和 `createdAt`；`scope`、`conflictsWith` 有内容才写。
不重复描述 `task.scope/targetForms/confirmationMode` 或批次确认状态；构建日志放 evidence，
问题描述放 Issue，访问路径放 route-map。只有额外约束、设备解释或结构取舍才写决策。

问题发现方式和执行顺序按 [问题发现契约](problem-discovery.md) 使用稳定决策记录，`summary` 写明方式、顺序与作用范围；明确的用户要求记为 `by=user`，默认代码分析可按实际情况记为 `by=assumed`。`cloud_test` 只接受用户主动明确要求，不能从关键词、现有目录或默认值推断授权。两种方式顺序执行，发现进度与原始证据留在 evidence，不新增 task 字段或独立状态文件。

所有新计划都先按 `$OM/references/route-map.md` 生成 `$OM/output/route-map.json`。局部分析由 AI 生成目标页面的可达路径；原生 ArkTS 工程扫描运行一次 `project-scan.py` 后核实候选页面和动态边。H5、RN、Flutter 按 [框架接入](framework-workflow.md) 分析、分批并直接整理本次验证路径，不强制原生扫描或全量路由图。`task.routeMap` 保存相对 `$OM` 的路径，`put-batch` 必须通过
`--route-map` 校验 JSON 结构、步骤及批次覆盖。已经由用户提供并冻结验证计划的恢复任务可复用工程内既有
路由输入，不重做范围、批次或 `verification`。

安装到目标工程时，路由文件固定放在 `<工程根>/.onemulti/output/route-map.json`，账本固定保存
`"routeMap": "output/route-map.json"`。`put-batch --route-map` 必须指向该文件；校验器按
`route-map.md` 检查 schemaVersion、路径、步骤、目标页面和批次覆盖。

## 批次和问题

批次至少记录 `batchId`、`pages`、`dependencies`、`risk`、`status` 和 `specConfirmed`。公共组件批必须排在依赖页面之前，不能把尚未确认的后续批次作为当前批的前置条件。

`batch.testBackend` 取 `builtin / pipeline`；`batch.uxCheck` 是 UX 规范检测开关，仅 `pipeline` 生效（写入时机与限制见 [验证入口](verification.md#确认测试范围)，语义见 [UX 规范检测](verification-ux.md)）。

新批次按测试配置确定，缺省 `pipeline`；已有批次未设置时从配置补齐。设置后以批次字段为准，修改配置不改变该批来源；切换通过 `transition-batch` 更新该字段，并按新方式调用和读取结果，不混用测试结果。

`batches[].pages` 是页面归属的唯一来源，同一页面只属于一个批次；Issue 的 `pages` 只声明本问题在该批次内的修复与验收子集，不改变页面归属。相关公共依赖去重写入该批的 `dependencies`，供验证源码变更检查使用。不再维护顶层 `pages`。

`batches[].hifiRequired` 是布尔值，默认 `false`；用户要求或选择高保真时，将对应批次设为 `true`，全部需要则全部设为 `true`。它只记录交付要求，不代表已生成或已确认；任务级不重复保存。生成与设备覆盖按 [高保真流程契约](hifi-delivery.md)，设备范围复用 `task.targetForms`。可用 `transition-batch` 单独更新 `{"batch":{"hifiRequired":true}}`，无需改变批次状态。

每个 Issue 使用以下三个字段区分改动与验收范围：

| 字段 | 职责 |
|---|---|
| `plannedFiles` | 计划修改的源码文件，可以是页面、公共组件、工具类、ViewModel、HTML 等 |
| `pages` | 本问题明确纳入修复与验收的 1–3 个实际运行页面；必须去重且全部属于本批次 |
| `verification` | 每个页面的具体检查、访问路由与当前结果 |

`pages` 必须根据源码调用关系和问题范围确定，不能从已生成的验收项反推；组件和工具文件不作为独立测试页面。超过 3 个页面时按业务和独立修复边界拆分 Issue，共用代码只修改一次。`plannedFiles` 数量不要求与页面或验收项数量相等。账本只接受 schema v4；Issue 旧字段 `page`、`affectedPages` 被拒绝，不提供旧版迁移或兼容输入。

每个问题只保存一份 `verification`。检查要求随 SPEC 确认后保留，初始 `status=not_verified`、`reason=尚未执行`；测试后更新同一项的结果。两种测试方式使用相同结构，例如：

```json
{
  "issueId": "B01-UI-003",
  "batchId": "B01",
  "issueType": "5",
  "platform": "arkts",
  "pages": ["entry/src/main/ets/pages/order/Index.ets"],
  "component": "OrderSummary",
  "domain": "size-layout",
  "targetForms": ["tablet"],
  "problem": "窗口达到 md 后摘要区仍为单列，右侧出现大面积空白",
  "source": "task_analysis",
  "rootCause": "根容器固定宽度且没有断点分栏",
  "proposal": "复用现有 GridRow，在 md 及以上切换为 8/4 分栏",
  "plannedFiles": ["entry/src/main/ets/pages/order/Index.ets"],
  "verification": [
    {
      "form": "tablet",
      "orientation": "landscape",
      "checkId": "layout-md-split",
      "routeId": "R-B01-ORDER-SUMMARY",
      "check": "md+ 摘要区为 8/4 分栏且无截断",
      "status": "passed",
      "reason": null
    }
  ],
  "changeStatus": "modified",
  "changedFiles": ["entry/src/main/ets/pages/order/Index.ets"],
  "changeSummary": "摘要区在 md+ 使用右侧 GridCol"
}
```

例如一个公共弹窗修复涉及首页和个人页：`pages` 明确列出这两个页面，`plannedFiles` 可只包含公共弹窗组件；至少两条验收项分别引用到达首页和个人页的路由，不能用两条首页检查代替个人页检查。

Issue 只维护一组施工状态：

| 状态 | 允许值 | 说明 |
|---|---|---|
| `changeStatus` | `pending / modified / not_modified / blocked` | 是否实际修改及原因 |

`source` 只取 `baseline / task_analysis / execution_found / batch_regression / cloud_test`，记录首次发现来源；代码分析方式名 `code_analysis` 对应字段值 `task_analysis`，不是新增枚举。`baseline` 表示适配前已存在，不表示本次范围外；`cloud_test` 表示问题首次由云测试 UX 检测发现。同一问题被另一方式再次发现时，保留已有 ID 与 `source`，将补充证据关联该 Issue，不另建重复问题或把 `source` 改为数组。已纳入 SPEC 的问题统一处理，不按来源另列“历史问题”。具体归因写入 evidence，不另存 `introducedByBatch`。

每个 Issue 保存 `targetForms` 字符串数组，记录问题涉及的设备范围（如 `phone / foldable / tablet`）。任务设备及高保真覆盖读取 `task.targetForms`，设备范围不决定布局策略。

可选字段 `component/changedFiles/changeSummary/notChangedReason/deferredRegressions` 有内容才写；省略与空值含义相同。`verification` 只维护一份，不再另建计划、结果或外部测试镜像字段；`passed` 的 `reason=null` 不省略。

`verification[]` 字段：

| 字段 | 含义及更新规则 |
|---|---|
| `form/checkId` | 检查项唯一键，首测与复验保持一致 |
| `routeId/check` | 已确认的访问路径与验收要求；目标页面从路由表的 `targetPage` 解析，测试回写不修改 |
| `orientation/foldState` | 可选的方向、折展条件，随 SPEC 确认 |
| `status/reason` | 当前验证状态与原因，每轮刷新；历轮证据另存 |

`form` 只写 `phone / foldable / tablet`，不拼接方向、折展状态或断点。`orientation` 仅接受 `portrait / landscape`；`foldState` 使用 `folded / expanded / half / full`。除下述平板方向约定外，未指定的条件不补默认值，不新增 `breakpoint`。不同方向或折展状态需独立验收时使用不同 `checkId`。设备范围不决定布局策略，`routeId` 必须属于同批次且到达该 Issue 的 `pages` 成员。不同页面使用独立 `checkId`，不在 `verification` 再添加 `page` 或 `pages` 字段。

`form: tablet`：未声明 `orientation` 默认横屏 **lg**，声明 `portrait` 为竖屏 **md**；`check` 只描述对应场景的判断点。双档验收用两条不同 `checkId` 的条目。

`form: phone`：对应 **sm**。

`form: foldable`：`folded` 为 **sm**；`expanded` 恒为 **md**，不区分横竖屏。

首测、复验始终传同一份外层 Issue，不生成另一份问题输入。`builtin` 直接更新检查结果；`pipeline` 读取实际 ADAPT 结果后按明确的原检查项关联回写。一个检查对应多个实际用例时聚合其结果；同时核对 `routeId`、路由目标页面与原检查项标识，缺少关联或逐页覆盖则保持未验证并提示，不按文字相似度匹配，不用实际用例替换已确认要求。UX Health 不回写 `issues[].verification`，开启 `uxCheck` 时按页记入可选顶层键 `uxIssues`（字段结构与处理见 [UX 规范检测](verification-ux.md)）。

生成时先保证逐页覆盖，再合并同页可一起验收的检查：

- `pages` 中每个页面至少对应一条 `verification`；路由目标页集合必须与 `pages` 集合一致，不能只比较验收项数量。两项都到达首页不能覆盖同时声明的个人页。
- 每页还需覆盖该页本次修改涉及的代表断点（新布局分支档与基线回归档），不能因另一页已验证同款修法而省略；仅当该档位两页布局由同一段代码渲染且页面上下文（固定区、滚动容器、嵌套结构）不影响判定时才可跨页代替，并在该 Issue 的 `proposal` 中写明由哪一页代替验证哪一档。
- 选择多模态后，每页至少生成一个用例，并覆盖全部已确认验收项；路由途经某页不算已验证该页。无法到达或缺少设备时保留该页的未验证记录，不能删掉页面以凑覆盖。仅基础测试保留逐页验收要求，不强制生成设备用例。
- 同一页面、形态和路由下可一起验收的布局与基础点击合并，`check` 写清各判断点；有一项失败则整项失败，不能只通过其中一部分。
- 每条 `check` 只断言本条目方向内、与本次修复直接相关的断点——其他档的断言（如“sm/md 不变”）归对应档条目，未验证的断点不写，不以旧断言冒充结论。
- 只为本次改动涉及的不同布局分支、设备能力或独立失败风险增加计划，不将任务设备列表与通用检查项做全组合，也不把 L1/L2 已覆盖的检查重复列为设备用例。
- 折展连续性、短窗口或断点边界仅在与问题有关时保留；需要独立判定或复验的检查仍分开。共享截图或操作可关联多个 Issue，无需为凑覆盖率重复执行。

设备矩阵、通用回归建议和报告模板不得新增计划项；已确认、执行过的计划不得为了减少统计数而删改。后续需调整时回到 SPEC 确认，不重写既有证据。

`deferredRegressions` 记录第四步发现的跨批次潜在影响。每项只含 `page / batchId / reason / suggestedCheck`；目标页面必须属于其他批次。该字段不生成验证计划、结果或证据，不参与批次结论。

`builtin` 方式选择一台典型设备并在各批次复用。若 `verification` 包含直板机基线，而选定设备为
折叠屏，可在同一设备的折叠态执行该计划项；结果仍按原计划键写回，实际设备、折叠态及判定方法
只记录到 evidence，不能把计划描述改成“折叠屏基线”。

`status` 只取 `not_verified / passed / failed / not_applicable`，分别表示未验证、通过、业务失败、跳过。`passed` 的 `reason=null`，其余状态必须填写具体原因。业务失败优先于未验证；全部跳过记 `not_applicable`；适用项全通过才通过。登录受阻、未执行、文件损坏或缺少证据不算业务失败，也不能沿用旧通过。执行中、结束或中断从测试运行产物及 evidence 的 `test_run` 来源记录读取，不再复制到 Issue。

报告、修复、续跑按 `batch.testBackend` 选择测试来源，但都刷新同一份 `verification`。切换方式后重新记录当前结果，不混用旧通过；历轮证据保留。问题级验证结论由这些检查实时聚合；全部声明页面的适用检查通过才通过，不另存一份状态。`not_modified` 直接派生为跳过，不填已执行结果。

`not_modified` 或 `blocked` 必须填写 `notChangedReason`；`failed` 或 `not_verified` 必须说明失败/缺失原因。能明确归因到本批修改且可在确认范围内修复的问题继续验证修复循环；达到停止条件后，遗留问题再转人工，不因首轮失败直接结束。

### 问题类型

新增 Issue 入账时，按主要问题现象填写一个 `issueType`，值为字符串（如 `"5"` 留白）。它是问题分类，不替代表示知识领域的 `domain`；不能匹配具体类型时才用 `"0"`。已有 Issue 缺少该字段时不强制补录。

新 Issue 同时填写 `platform`：`arkts / h5 / flutter / rn`。按问题所在源码层填写；例如 H5 页面问题写 `h5`，仅 ArkTS WebView 容器的问题写 `arkts`。

| 编码 | 类型 | 编码 | 类型 |
|---|---|---|---|
| 0 | 其他 | 10 | 折痕区异常 |
| 1 | 变形 | 11 | 重叠 |
| 2 | 布局失效 | 12 | 状态异常 |
| 3 | 窗口配置异常 | 13 | 自然方向 |
| 4 | 截断 | 14 | 前后/内外切换 |
| 5 | 留白 | 15 | 连续性 |
| 6 | 无障碍异常 | 16 | 预览取景 |
| 7 | 相机页面异常 | 17 | 预览镜头 |
| 8 | 元素错位 | 18 | 拍照录像 |
| 9 | 遮挡 | 19 | 旋转镜头 |

## 任务、批次与证据状态

| 字段和值 | 含义 |
|---|---|
| `task.status`: `planning / executing / completed` | 由脚本根据全部批次状态自动聚合，Agent 不直接写入 |
| `batch.status=pending` | 批次已建立，正在生成 SPEC 或等待整批确认 |
| `batch.status=executing` | 整批已确认，正在施工、验证或生成报告 |
| `batch.status=completed` | 本批报告已生成，批次正常结束 |
| `batch.status=stopped` | 本批被跳过、阻塞或提前终止 |
| `batch.testConclusion`: `not_run / passed / failed` | 与执行进度分开保存的测试结论 |

执行状态和测试结论分开：批次执行完但存在失败项时，`status=completed`、`testConclusion=failed`。任务测试结论不落盘，需要时由全部批次实时聚合。

`task.status` 的聚合规则只有三条：没有批次或全部批次为 `pending` 时是 `planning`；只要任务已开始且仍有批次未终止，就是 `executing`；全部批次均为 `completed/stopped` 时是 `completed`。这里的 `completed` 仅表示任务流程已经收口，不代表测试通过；被停止的范围和失败结论仍从批次及报告读取。`bootstrap`、`put-batch` 和 `transition-batch` 会自动刷新该字段，`set-task` 不接受 `status`。

`$OM/evidence/index.json` 使用 schema v3。条目保存 `evidenceId/type/round/links` 及 `data` 或 `path`。`round` 只接受 `1..5`（所属业务轮次）或 `null`（不属于任何轮次的事实记录，如适配前构建基线），不存在第 0 轮。`builtin` L3 沿用精确检查项关联；`pipeline` 登记 run 来源，Workflow 将关联的 ADAPT 状态回写到 `verification`，原始用例、判定和截图仍留在测试 run；前轮记录不因当前结果覆盖而删除。UX 修复验证轮的 run 来源与 UX 证据（截图、验证结果）登记在可选顶层字段 `uxEntries`，与 Issue 侧 `entries` 分池保存、`evidenceId` 跨两池全局唯一；分池与轮次隔离语义见 [UX 规范检测](verification-ux.md)。

同一执行事实只保存一次：环境和命令结果写入索引条目，轮次过程写入索引；报告只做汇总，不复制完整日志或逐步操作记录。

`builtin` 聚合规则：

- 问题闭环：`modified + passed`，或填写 `notChangedReason` 后由账本派生的 `not_modified + not_applicable`；`not_modified` 不生成验证结果和证据；
- 页面完成：该页全部适用问题闭环，且目标形态覆盖完成；
- 批次完成：问题都进入终态；只有最终构建通过且无 `failed/not_verified/blocked` 必处理问题时，测试结论才通过（必处理问题只统计 `issues`，`uxIssues` 不参与测试结论，见 [UX 规范检测](verification-ux.md)）；
- 任务完成：全部计划批次进入终态；任一批次测试未通过，任务测试结论未通过。

`pipeline` 验证统计与候选结论来自本次返回的全部用例和原始结果，并结合已有施工检查；用例与检测项分开计数，跳过单列。批次完成仍表示流程结束，不改写原始判定或审计提示。

`task-ledger.py validate` 只校验 Schema、字段取值、页面/批次/问题引用和路由关联；`validate-state.py`
用于按需排查证据索引、计划结果对应关系和已登记文件。两者不判断当前应该处于哪个流程阶段，
也不阻止 Agent 按本 Skill 更新状态。Issue 的 `pages` 必须是本批次中 1–3 个去重的实际页面，
每个验证路由必须实际到达其中一个页面，且每个页面至少有一条验收路由。恰好命中批次页面清单的
`plannedFiles/changedFiles` 也必须属于该批次。`pending → executing → completed`、
终止时进入 `stopped` 等顺序属于 Skill 流程规则，由 Agent 按五步执行。

批次状态与确认由 Agent 按用户意图维护；验证入口、证据写回、补充回归和报告刷新不因 `completed` 或未处于 `executing` 而拒绝执行。

## 页面记录

扫描的类型、模块和候选信号只用于分析与分批，不复制进账本。批次页面归属及依赖统一记录在 `batches`，Issue 的 `pages` 声明本问题的验收子集；页面进度由关联 Issue 汇总，不另存页面状态。

页面路径不限定 `.ets`，三方页面沿用真实 `.vue/.tsx/.dart` 等文件。多根工程的路径相对已确认任务根，源码根关联约定保存在 `decisions`，无需新增框架状态。调整页面时用 `put-batch` 更新对应批次，不覆盖未分析的其他批次。

重扫发现页面消失或移动时先核实，再同步调整相关批次、Issue 和路由；不自动删除已有验证记录。验证前按问题文件及批次依赖核对源码变化，不能复用不匹配的旧证据。

## 写入顺序与恢复

1. 继承用户范围，识别框架并加载本阶段相关领域知识，分析源码结构、页面、路由和公共依赖，核实设备支持与构建基线；完成这些工作后生成 `$OM/output/route-map.json` 和有依据的 `batches`，通过 `bootstrap` 一次性写入 task、决策和批次。本步不生成具体 `issues` 或修法。
2. 展示批次计划；多批任务尚未明确生成范围时，只询问先生成第一批详细 SPEC，或先生成全部批次详细 SPEC；收到答复并更新 `task.confirmationMode` 后才进入下一步，不同时询问高保真或施工。已有明确选择或仅单批时不重复询问。
3. 进入第二步后，按已确定的发现顺序逐个执行，结合领域知识定位、核实并归并问题，写入同一套 `issues`，不按来源生成重复 SPEC。完成本次确认范围约定的发现方式后，按 [SPEC HTML 交付](spec-delivery.md) 生成并展示当前批或全部批次的方案页面；按要求更新 `hifiRequired` 并交付所需高保真，再进入原有单一确认入口。确认后将本次覆盖批次的 `specConfirmed` 写为 `true`，仅当前批进入 `executing`。`aggregate` 统一确认后，不为未变更的后续批次重复确认 SPEC，仍保留批次报告后的继续确认。
4. 每组修改后立即写 `changeStatus`、实际文件和摘要。发现新问题或追加发现方式时，按问题发现契约增量归并；若改变范围、方案或验收要求，先更新账本中的受影响 SPEC 与确认状态，重新渲染 SPEC HTML 及受影响高保真并重新确认，不直接追加后自动施工。仅补充证据且方案未变时不重复确认。
5. 第四步按 [验证入口](verification.md) 执行所选方式；pipeline 仅告知测试范围并读取返回结果，结束、中断及恢复时同步已有产物，保留每轮实际修复与复验来源。
6. 修复循环结束后写回最终结果和遗留原因，失败或未验证不阻断收尾；不创建或搬运临时 evidence 会话文件。
7. 通过 `render-report.py` 校验输入并生成或刷新 `$OM/adaptation-report-<batchId>.html`；生成成功后才将批次写为 `completed` 并展示 HTML 预览。只有用户明确同意继续，才切换 `task.currentBatch`。
8. 全部批次进入 `completed/stopped` 后，从最新账本生成 `$OM/adaptation-summary.html`，即使只有一个批次也生成；完成后保留账本、证据和报告，供后续查询或继续处理。

两次写入均采用“同目录临时文件 → JSON 解析与关联校验 → 原子替换”：先完成 evidence 索引，再写账本结论。任一步失败都保留上一个有效版本及临时文件。恢复任务时从 `task.currentBatch`、`batch.status`、`changeStatus` 和 evidence 索引继续，不重复施工已通过项。

写入命令和报告脚本自带校验，无需每次额外执行；需要排查数据问题时可运行：

```bash
python3 $OM/scripts/validate-state.py .               # 排查账本、索引及已登记文件
```

校验器检查 Schema、字段取值、计划与结果关联、证据引用和文件存在性，不要求测试全部通过。Agent 不直接
拼接局部 JSON 后覆盖整个文件；所有写入采用同目录临时文件，经写入命令校验后再原子替换。数据写入失败时
保留原文件并停止本次写入。

## 接续与新任务

同一工程只允许一个当前任务。Agent 结合原范围、Issue 和用户意图判断继续当前任务还是新增：

- **延续任务**：保留原产物，用 `set-task` 定位相关 `currentBatch`，通过 `transition-batch` 将待处理批次改为 `executing`、`testConclusion=not_run`，脚本同步刷新 `task.status`。方案需调整时改为 `pending`、`specConfirmed=false`，回到第二步确认。仅补测则保留 SPEC 与施工结果，从第四步[验证入口](verification.md)选择的方式重新检查当前代码证据、模型和设备；结束后刷新批次及汇总报告。
- **新任务**：先结束旧任务的执行，告知将处理的产物。优先用公共记录器的 `current` 和 `close-task <当前任务号>`，结束旧任务后才生成新号、路由与新账本。旧任务未完成则清理产物；已完成则移入 `.onemulti/archive/<任务号>/`，只读且不能恢复。不要回退业务代码。
- 仅查询不修改状态；意图不明确时先询问，不能猜测后删除。

```bash
python3 $OM/scripts/task-ledger.py reset $OM/decisions.json --task-id <当前任务号>
```

公共记录器不可用时才用上面的 `reset`，仅处理指定的当前 Workflow 账本。保留运行资源、验证配置、Git 元数据、锁文件和已有归档；不能用它绕过独立任务占用或修改归档。不清理工程其他目录。

## 账本命令

所有常规账本更新使用 `$OM/scripts/task-ledger.py`；复杂输入临时写入 `$OM/evidence/tmp/` 并通过
`--input` 传入，也可用 `--input -` 从标准输入读取。`$OM/output/` 只存正式产物，禁止保存
`issues*.json`、`issue-*.json` 等账本副本或状态补丁；问题输入成功写入后立即删除：

新任务优先只执行一次标准初始化：

```bash
python3 $OM/scripts/task-ledger.py bootstrap $OM/decisions.json \
  --input bootstrap.json --route-map $OM/output/route-map.json
```

恢复或增量更新既有任务时使用下列命令：

```bash
python3 $OM/scripts/task-ledger.py validate $OM/decisions.json
python3 $OM/scripts/task-ledger.py put-decision $OM/decisions.json --input decision.json
python3 $OM/scripts/task-ledger.py put-batch $OM/decisions.json --input batches.json \
  --route-map $OM/output/route-map.json
python3 $OM/scripts/task-ledger.py put-issues $OM/decisions.json --batch-id B01 \
  --input $OM/evidence/tmp/issues.json
python3 $OM/scripts/task-ledger.py transition-issue $OM/decisions.json B01-UI-001 \
  --input $OM/evidence/tmp/issue-patch.json
python3 $OM/scripts/task-ledger.py add-deferred-regression $OM/decisions.json B01-UI-001 \
  --input $OM/evidence/tmp/deferred-regression.json
python3 $OM/scripts/task-ledger.py put-verification $OM/decisions.json B01-UI-001 --input result.json
```

每个接受 `--input` 的子命令都在 `--help` 末尾提供“可复制 JSON 示例”，包括完整包装键、必填字段和
状态更新主路径。先复制示例再替换业务值，不再通过搜索脚本源码猜测输入结构。

`put-verification` 只接受 `form/checkId/status/reason`，用于 `builtin`。`pipeline` 使用 `test-backend.py` 从产物同步，不让模型手工填写测试结果。截图和判定明细不写入账本。

## 非交互模式

无法向用户确认时，只处理明确范围，必要选择通过 `put-decision` 写入 `decisions` 且 `by=assumed`。结构方案可以采用影响最小、可逆且沿用现有工程的选项，但不能把 `assumed` 写成 `user`。无法完成真实形态验证时，问题保持 `not_verified`，任务结论为未通过。当前批报告生成后如果无法获取用户明确的继续确认，必须停止，不得通过 `by=assumed`、汇总 SPEC 确认或任务自动化要求替代批次间确认。
