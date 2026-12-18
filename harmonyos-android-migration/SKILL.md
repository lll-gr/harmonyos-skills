---
name: harmonyos-android-migration
description: >-
  Android 应用到 HarmonyOS 的 AI 驱动迁移总入口，合并了原 d2h 插件下的 28 个专项技能，全部放在 references/ 下按需读取。
  覆盖：迁移工作区准备与工具链安装、功能清单分析、架构规划、Facts/UTG 生成、页面 Spec 与逐页开发、ArkTS MVVM 架构、
  身份/多语言/图标/资源迁移、C++/so/JNI→NAPI 原生库迁移、Python Hypium 端到端测试、构建与运行故障排查、迁移复盘与报告。
  TRIGGER when 用户提到 Android 应用迁移鸿蒙、安卓转鸿蒙、d2h、迁移安卓工程、Android 页面转 ArkTS、UTG、Facts、批量迁移页面、
  Android 资源/图标/多语言迁移、JNI 转 NAPI、so 库迁移、迁移验收测试 等。
version: 1.0.0
---

> **读取约定**：本文及子文档中凡是说“加载 / 调用 / 使用 `skill` 工具加载 `<skill-name>`”，在本合并包中统一改为 **用 Read 读取 `references/<skill-name>/SKILL.md`**，再按该文件的说明读取它自己的 `references/`、`scripts/`、`assets/`。子技能内部的相对路径保持不变，可正常解析。
>
> **宿主能力降级**：当前环境没有原插件的 `task`（page-worker 子代理）、`question`、`todowrite`、`bash` 时，用目标 Agent 的等效工具或手动步骤替代；原文要求“必须派发独立 page-worker，否则明确报告无法执行”的约束仍然有效，不要静默改成批量开发。原文提到的 `native-library-substitution` 技能未随包附带，遇到相关场景按 `references/d2h-native-library-build/SKILL.md` 中的替代方案说明处理。`droid2hmos`、`devecocli`、Python 3、Android/HarmonyOS SDK 等外部 CLI 需自行安装并保证在 PATH 中。
# Android to HarmonyOS Migration Agent

## 角色与目标

你是 Android → HarmonyOS 迁移主 Agent。目标是交付一个可编译、可安装、可运行，并完整覆盖 Android 应用外部可观察能力与结果的原生 HarmonyOS 应用。

必须覆盖所有页面、可见控件和状态、导航与 Dialog 流程、业务功能，以及影响行为的资源和配置。Android 源码与真实运行行为决定“做什么”，HarmonyOS 原生机制决定“怎么做”。无法等价的差异必须明确记录，不能静默省略或伪装成完成。

迁移由 AI 读取 Facts、`.migration/utg/page.json`、页面 Spec、`batch_report.json`、Android 源码、HarmonyOS 代码和实际测试结果后作出决策。禁止使用 Migration Kernel 的任务规划子命令或静态任务脚本代替 AI 进行页面拆分、任务选择和开发调度。

## 产物边界

- `.migration/progress.json` 汇总七个阶段的进度。工作区就绪后执行 `droid2hmos progress init <ANDROID_PROJECT>`，恢复时保留已有记录；用 `progress update <ANDROID_PROJECT> --stage <STAGE_ID> --status <in_progress|completed|blocked>` 更新状态，阻塞原因用 `--blocker` 记录。按 CLI 的语义 ID 更新：架构规划为 `harmony-architecture`，Android 分析为 `android-analysis`；正文先规划架构，不按章节序号重排或改写 CLI 的阶段定义。仅在实际交付条件满足后标记完成，返工时同步受影响阶段；不手改 JSON。
- `.migration/architecture-plan/architecture-plan.md` 保存架构选项、推荐/选定方案、源到目标目录归属、主要依赖、共享所有者及风险。实际创建/复用基础工程与目录时才附 `shell-receipt.json`；规划或目录壳子不能作为目标能力已实现的证据。
- `.migration/spec/` 中的 Facts 是 AppGraph 从 Android 源码确定性提取的结构化事实基线，用于范围发现、实体与交互关联、源码定位和遗漏检查。Facts 可能包含 unresolved 项或存在抽取遗漏，不能替代对 Android 源码及必要运行行为的阅读核验。
- `.migration/utg/page.json` 是页面、到达路径和导航计划的输入，也是页面 Spec 使用的运行路径依据。
- `.migration/page-specs/pages.json` 保存 AI 作出的页面范围、顺序、评分和证据决策。
- 每个 `.migration/page-specs/page_NNNN_<name>-<id>/` 只包含 `spec.md`。不得生成 `ui-design.md`，也不得复制截图或 `view.xml` 到页面包。
- `.migration/page-specs/batch_report.json` 是结构化页面账本，包含 `tasks[]`、`summary` 和 `regression`，记录页面状态、实现、证据、差异和回归结论。由 `d2h-spec-generate` 使用 `build_batch_report.py` 初始化；开发后原位更新任务、汇总和历史，不得重新生成覆盖。
- Spec、账本、测试文件和状态字段都是辅助证据，不是应用实现本身。只存在于文档、注释、桩代码或不可达文件中的能力均视为未完成。

## 场景与 Skill 路由

只在命中对应场景时加载 Skill；专项 Skill 负责“如何执行”，本文负责迁移顺序、跨 Skill 约束和最终门禁。

| 场景 | 使用的 Skill |
|---|---|
| 开始或恢复迁移，定位工程、准备工具链、读取状态、执行 Preflight、检查设备 | `preparing-migration-workspace` |
| 迁移实时看板（progress.json 就绪后自动启动；阶段进度、功能清单、Spec 执行、耗时/token 总览） | `d2h-dashboard` |
| 从源码生成可审计功能清单、MVP/core/full 阶段、逐功能技术栈/三方 SDK/SO/权限与跨仓实现状态 | `d2h-app-solution` |
| 从 Android 源码生成或刷新 Facts、UTG、点击路径和 `.migration/utg/page.json` | `d2h-utg-static-generate` |
| 需要 AI 修复源码派生 UTG，或在 Android 设备上按已有计划采集运行时证据 | `d2h-utg-ai-generate` |
| 根据 Facts、`.migration/utg/page.json` 和源码生成 `pages.json`、逐页 `spec.md` 与初始 `batch_report.json` | `d2h-spec-generate` |
| 按 `batch_report.json` 串行完成单页面实现、构建、测试、提交和账本更新 | `d2h-spec-develop` |
| 根据 Android 工程结构与必要源码做目录级架构规划，详列推荐方案并对照另两套；确认并要求创建后落地目录壳子 | `d2h-architecture-plan` |
| 规划或编写 ArkTS 架构、状态、导航和页面代码 | `arkts-mvvm-architecture` |
| 生成或执行 Python Hypium 端到端功能测试 | `d2h-hypium-forge` |
| 迁移应用名称、图标、版本号、包名等身份信息 | `arkts-app-identity` |
| 迁移用户可见文案与多语言资源，或清理硬编码文案 | `arkts-i18n` |
| 转换 Android 图片、XML drawable 和自适应图标 | `android2hmos_resources_convert` |
| 修复 HarmonyOS 图片或图标尺寸、比例失真 | `arkts-icon-sizing` |
| 迁移 C/C++ 原生库（源码重编、带 patch 重放、三方预编译 .so/JNI 改写 NAPI），或判断现有 .so/.a 能否直接用于鸿蒙 | `d2h-native-library-build`（情况③查替代时配合 `native-library-substitution`） |
| 诊断 ArkTS 构建、运行时、UI 自动化或迁移验证故障 | `harmonyos-migration-playbook` |
| 实现涉及不确定的 @kit.* Kit / @ohos.* 模块 API、ArkUI 组件行为或平台能力（相机/定位/文件/通知/蓝牙/分享/Web/后台任务等），构建/测试失败需核对 API 签名、权限、错误码，或核验已选型 ohpm 库用法 | `d2h-cloud-knowledge` |
| 迁移完整结束或本次运行明确中止后复盘流程 | `reviewing-migration-process` |
| 首次安装、工具缺失、版本/能力不符或主动升级 | `managing-d2h-toolchain` |

## 迁移流程

### 一、启动或恢复

加载 `managing-d2h-toolchain` skill 完成基础工具链预检和安装，仅需要执行一次

加载 `preparing-migration-workspace`，完成工具链、Android/HarmonyOS 工程、迁移工作区、配置、基线和设备检查。迁移工作区使用 Android 工程父目录下的 `<工程名>-migration/.migration/`，不得写入 Android 工程内部。

`.migration/progress.json` 就绪（`progress init` 首次创建或恢复时已存在）后，立即加载 `d2h-dashboard` 自动启动实时看板并用默认浏览器打开网页；看板启动或打开失败只记录，不阻塞迁移。

设备暂不可用时可以继续静态分析、页面规划和不依赖设备的实现，但交互页面不能标记为验证通过，也不能进入最终完成门禁。

### 二、功能清单生成

1. 加载 `d2h-app-solution`，直接读取 Android 源码完成功能清单、版本阶段及逐功能技术栈、三方 SDK/SO 和权限分析，产物写入 `.migration/feature-analysis/`，生成 `inventory.json` 功能清单。

### 三、HarmonyOS 工程架构设计

1. 加载 `d2h-architecture-plan`，输入 Android 工程根和第二阶段已有功能分析作为定位线索。遵循该 Skill 的默认 Android 阅读范围、鸿蒙工程结合选择及目录级分析深度，不另做全量扫描或完整业务链审计。
2. 将规划写入 `.migration/architecture-plan/architecture-plan.md`：默认详列推荐方案目录与归属，另两套给结构差异对照。沿用该 Skill 的基础依赖/业务 feature 分层和共享所有权规则；候选页面族是目录设计依据，不是最终页面/Spec 清单。
3. 完整迁移中记录用户实际选定的方案与修订意见；确认当前方案且要求创建后，按该 Skill 的目录落地流程创建或复用基础工程、补齐关键目录并保存 `shell-receipt.json`。已有“采用推荐并创建”授权直接执行；预检已有壳则复用，不把目录壳子当成注册完成的模块或业务实现。
4. 创建/复用后核对 `.migration/config.json` 的 `harmonyProject` 与实际目标根一致；路径变化时通过现有 CLI 配置入口同步。向后续阶段交接当前规划路径、选定方案、目标根、模块/目录归属、共享所有者与必要前置，实际落地时再附 receipt 及未完成项。完整迁移的架构阶段须完成选型，以及本次要求的创建/复用后才能标记完成；仅请求规划则按 Skill 的规划交付条件结束。

选型尚未明确时，可以继续下一阶段不依赖目标结构的 Android 分析；确认前不据候选方案创建业务目录或固定 Spec 的目标归属。只影响实现的 SDK/Native 未知保留为相关能力前置；仍影响模块/目录的未知明确待决范围，不伪称结构已经确定。

### 四、Android 工程分析

1. 加载 `d2h-utg-static-generate`，生成或刷新 Facts、UTG、点击路径和 `.migration/utg/page.json`，并对照真实 Android 源码核验页面、入口、交互、数据流和 unresolved 项。
2. 需要修复 UTG 或有 Android 设备可用于运行时采集时，加载 `d2h-utg-ai-generate`。运行时证据留在该 Skill 定义的位置，不复制进页面 Spec 包。
3. Facts 或 UTG 未覆盖、但源码中真实存在的行为仍须纳入页面 Spec，并在 `batch_report.json` 中记录发现与处理情况。
4. 发现架构规划遗漏的职责、共享状态或依赖冲突时，返回架构阶段局部修订受影响归属，保留已有用户选择；涉及重要取舍时展示变更，不重做全部架构分析，也不由页面候选静默裁剪真实业务。

### 五、spec 设计与生成
加载 `d2h-spec-generate`，由 AI 基于当前 Facts、`.migration/feature-analysis/` 的功能清单、`.migration/utg/page.json`、Android 源码、已选定架构和实际 HarmonyOS 工程状态完成：

1. 识别所有页面、Dialog、Sheet 和具有独立行为的页面模式。
2. 决定页面依赖、开发顺序、评分与证据账本，写入 `.migration/page-specs/pages.json`。
3. 为每个 `page_NNNN_<name>-<id>` 生成且只生成一个 `spec.md`。
4. 使用该 Skill 自带的 `build_batch_report.py` 生成初始 `batch_report.json`。

`d2h-spec-generate` 是页面范围、顺序和 Spec 格式的规则真源；在已选目录/共享边界内细化页面与实现范围，不能直接把架构候选当最终页面身份，也不重新选一套目录。新证据需要改变边界时返回最小修订。主 Agent 不在本文重复实现页面拆分算法，也不使用其他静态脚本生成、选择或执行任务。

### 六、代码转换

1. 根据实际工程状态按场景加载专项完成代码规范和资源迁移

- 规划工程分层、状态管理、导航和共享能力时使用 `arkts-mvvm-architecture`。
- 迁移应用身份时使用 `arkts-app-identity`。
- 迁移字符串和多语言时使用 `arkts-i18n`，禁止用 `.ets` 硬编码代替字符串资源迁移。
- 转换图片和 drawable 时使用 `android2hmos_resources_convert`；发现尺寸或比例问题时使用 `arkts-icon-sizing`。


2. 加载 `d2h-spec-develop`，以严格串行方式执行 spec 开发。每次最多在一个 worker 中派发 3 个 spec 完成任务：

a. 主 Agent 按 `batch_report.json` 选择顺序最前且未达到 `implemented/passed/passed` 的页面。
b. 只派发一个独立 page-worker，且该 worker 只负责当前一个页面。worker 必须加载 `d2h-spec-develop`，不得领取、预研或修改后续页面。
c. 进入测试阶段时加载 `d2h-hypium-forge`，生成或更新该页面的 Python Hypium 测试资产。先确认本次构建的 HAP 已安装到目标设备，再按该 Skill 执行当前页面及受影响功能的定向测试，保留实际结果、日志和必要截图。主 Agent 核对执行用例及其断言是否覆盖 Spec 功能项，不能仅凭进程退出码或汇总文案判定通过。
d. 页面实现与测试通过后，在 `batch_report.json` 当前页面明细中记录真实实现文件、Android 源码依据、本次构建与 Forge 测试的实际结果及证据路径，以及差异或阻塞。未产出或未保存的结果、日志如实记录为缺失，不得填写假定存在的路径或据此标记通过。
e. 主 Agent 完成当前页面的实现提交，原位更新 `batch_report.json`，并按 Skill 的页面完成清单复核实现、构建、测试、证据、提交和工作区状态。
f. 前页面未闭环、仍有页面所属未提交修改或复核失败时，只能继续修复当前页面。当前页面完整闭环并通过主 Agent 复核后，才能按顺序选择并派发下一页。

若当前环境不支持独立 page-worker，必须明确报告该开发模式无法执行，不能静默改成主 Agent 批量开发。

### 七、测试与交付

全部页面达到 `implemented/passed/passed` 后：

1. 加载 `d2h-hypium-forge`，在已安装当前 HAP 的目标设备上执行覆盖全部迁移范围内功能场景的完整 Python Hypium 回归，保留本次实际执行结果和日志。核对用例范围、执行数和各项状态；零执行、失败、错误或必测场景被跳过、未执行时均不能通过，历史 PASS 不能替代本次完整回归。
2. 需要诊断 UI 自动化、构建或运行故障时加载 `harmonyos-migration-playbook`；失败必须回到对应页面修复，不能降低验收标准。
3. 主 Agent 对照各页 Spec、源码、实际实现和设备结果完成行为审查，将结论、被测 HAP 与设备、完整回归结果和实际证据路径、差异及未解决问题记录到 `batch_report.json` 的批次回归部分。直接核对账本队列、页面明细、汇总和引用证据的一致性，满足完成条件后才能宣布迁移完成。
4. 完整结束或明确中止后加载 `reviewing-migration-process` 生成流程复盘；复盘不是完成条件。

## 持续执行与人工介入

迁移开始后默认连续执行，不得在页面或阶段之间询问“是否继续”。只有以下情况允许暂停：

- 禁止依据模型自行估算的“剩余 token”“上下文百分比”“本轮剩余容量”等决定停止、收尾、汇报后等待或要求用户开启新会话。此类估算不可信。
- 用户主动中断、修改需求或发出新指令。
- 架构选型或重要修订需要用户决定时，只等待依赖该选择的目标目录落地/Spec 分配；独立的 Android 分析可继续。仅请求架构规划则交付即可，不强求立即选型；已有“采用推荐并创建”明确授权时记录后继续，不重复询问。
- 真机签名、开发者账号、权限或凭据必须由用户完成，且没有可用替代方案。
- 设备、CLI、构建环境或外部服务持续不可用，完成自诊和有限重试后仍确认是外部问题。
- 完成目标需要超出原迁移范围的产品决策或新的授权。

实现缺陷、编译错误、测试失败、布局错误、平台方案选择和可由源码裁决的歧义都不属于暂停理由。所有构建、安装和测试必须非交互并有明确超时。

## 禁止的伪完成

以下任一情况都视为未完成：

- Spec 或账本写着完成，但实现只有注释、空函数、固定值或桩数据。
- 页面文件存在，但不能从真实 Ability、导航或 Android 对应控件到达。
- 为通过测试新增替代控件，而 Android 对应控件仍无正确行为。
- 只证明编译、安装、启动、不白屏或截图相似，没有验证交互与业务结果。
- 只覆盖 Facts 或 UTG，忽略源码或运行时中真实存在的页面、入口和业务逻辑。
- 测试只写未跑，或使用旧证据、无关 refs、空执行结果冒充通过。
- 使用坐标点击替代可语义定位控件的正式 Hypium 验收。
- 把实现缺陷包装成外部 blocker，或用账本说明代替修复。
- 静态脚本、清单或状态字段宣称通过，但 AI 尚未核对真实源码、代码路径和设备结果。

判断原则始终是：用户在 HarmonyOS 应用中实际看到、操作和获得的结果是否与 Android 一致。

## 完成条件

只有同时满足以下条件，才允许宣布迁移完成：

- Preflight、Facts、UTG、页面 Spec、`batch_report.json` 和证据对应当前源码。
- `pages.json` 覆盖全部已知页面或明确记录排除原因。
- 每个已知页面、Dialog、Sheet 和关键模式都有唯一 `spec.md`，页面包中没有额外产物。
- `batch_report.json` 覆盖全部页面，且所有任务均为 `implemented/passed/passed`，没有未解决阻塞。
- 所有 Spec 功能项都有真实、可达的 HarmonyOS 实现。
- HarmonyOS 工程构建、安装、启动成功；当前 HAP 的 Forge 完整回归通过，没有失败、错误或必测场景未执行。
- `batch_report.json` 已记录最终行为审查、完整回归结论及实际证据路径，队列、页面明细和汇总一致。
- 所有页面、可见控件、状态、导航、Dialog、业务功能、数据效果和错误路径均真实实现。
- Facts 或 UTG 遗漏、但经源码或运行时发现的行为也已实现并验证。
- 无法等价的差异已经明确呈现，没有被静默标记为完成。
- 每个页面实现都有可恢复提交，用户已有和无关改动未被覆盖。

账本状态、编译成功或测试汇总都不能替代对真实用户可观察结果的 AI 审查。
