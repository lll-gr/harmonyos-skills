# 补测（第四步接续轮）

第四步循环结束（批次 `completed`）或任务收口后，用户要求补测某些页面、用例或欠账时，按本文件接续。

**前置条件**：补测依附账本——`$OM/decisions.json` 存在且账本中含检查项。账本缺失或无可补验用例时不进入后续环节，按 §1.2 话术提示并停止，由用户确认处理方式。

补测的定位（与复验不同）：

- 只执行**一轮测试**，不进入修复循环；发现的失败如实判定、如实呈现。用户要求修复时按 [接续与新任务](task-ledger.md#接续与新任务) 的复验路径另行发起（届时进入业务修复循环、消耗轮次）
- 发起时将目标检查项作废置为未验证；回写只更新本轮实际重验的用例
- 不新增验收范围与检查项——用例有无以账本（decisions 的检查项）为准，run 产物不作为判断依据

`pipeline` 与 `builtin` 两种后端语义统一，差别仅在执行与回写手段：pipeline 经补测 run 采证、由 `supplement-test-ledger.py write-back` 回写；builtin 按内置说明直接采证、经现行 `put-verification` 逐项回写。各节以【通用】【pipeline】【builtin】标注适用范围。

业务复验（修复循环内）与 UX 修复验证轮不适用本文件，见 [Pipeline 接入](verification-pipeline.md#3-修复后的复验) 与 [UX 规范检测](verification-ux.md#ux-修复验证轮)。

## 0. 场景路由【通用】

```text
用户提出补测页面、用例或欠账
→ 0 账本预检：`$OM/decisions.json` 不存在 → 话术 B 提示并停止（§1.2）；存在且含检查项才继续
→ 1 圈定目标（§1.1：先 plan 只读，不急着作废）
   ├─ 指定页面 → 该页面全部用例（含 passed/failed——点名页面即整页重验）
   ├─ 指定用例 → 对应用例（无论原状态）
   ├─ 指定批次 → 该批次非 pass/fail 用例（批次为范围维度，限本批）
   ├─ 指定断点 → 该断点下非 pass/fail 用例（断点仅作圈定过滤，交接仍传所属 issues）
   └─ 未指定 → 账本中全部非 pass/fail 用例（`not_applicable` 一并作废重测），跨批次逐批闭环
→ 2 预检分支：
   ├─ 目标检查项不存在 / 无可补验项 → 话术 A 提示并停止（§1.2）
   ├─ 上次明确跳过多模态（`multimodal_declined_by_user` 且批次未写 testBackend/uxCheck）
   │   → 先重出 [确认测试范围](verification.md#确认测试范围) 同一选项卡；仍跳过则保持未验证并停止，
   │     选择多模态并写入 `batch.testBackend/uxCheck` 后才允许 invalidate
   ├─ 路由不可达 / 关联缺失 → 先处置（§1.3），就绪后回到路由
   └─ uxIssues 未闭环 → UX 修复验证轮；failed 修复 → 业务复验（均不在本文件）
→ 3 连接门 + 设备模型重检（§2）
→ 4 执行单轮补测（§3）
   ├─ pipeline → 补测 run 由测试侧按 §3 契约执行产生（Workflow 不创建 run、不定义创建方式）
   └─ builtin → 按内置说明对作废检查项采证判定（无交接上下文）
→ 5 回写：只更新本轮实际重验的用例 status/reason（§4）
→ 6 更新测试报告（§5）
```

- 范围未点名时按默认规则直接圈定（账本中全部非 pass/fail 用例）；默认规则即确认依据，不发补测范围询问卡
- **跨批次逐批完整闭环**：每个批次独立走 §0 步骤 1–6（圈定→预检→连接门→执行→回写→报告），本批回写并更新报告后才进入下一批的 `invalidate`；**禁止跨批提前作废**——中断时只有当前批停在"中废态"，按该批清单 `restore` 回滚即可，不让多批欠账同挂。全部批次处理完后统一刷新汇总
- **隔离边界**：各批独立的 manifest（作废清单）、run 根、用例、证据、判定、回写与报告，互不污染。允许批间共享的只有**准备步骤**——连接门（§2）、设备探测与注册表副本、判定模型确认、构建与装机等环境准备一次完成、不逐批重复；这些步骤无判定产出，不破坏隔离。run 根创建与用例生成属执行侧内部事务，按 §3 由测试侧组织，Workflow 不规定其批量或时序
- 作废顺序维持"圈定即作废"：补测被拒或中止时，用 `restore` 按作废清单回滚（§1.1），不要让账本停在无主的中废态
- **允许的询问仅两类**：§1.2 话术 A/B（提示并停止）与 §0 预检的多模态重新确认选项卡；除此之外不产生询问卡，任何收尾场景都不询问"是否修复"

## 1. 范围圈定与作废【通用】

### 1.1 五种入口的作废范围

| 入口 | 作废范围（置 `not_verified`） | `issueIds` |
|---|---|---|
| 指定页面 | 该页面**全部用例**（含 passed/failed——点名页面即整页重验） | 该页所属 issues |
| 指定用例 | 对应用例（无论原状态） | 其所属 issue |
| 指定批次 | 该批次**非 pass/fail** 用例（批次为范围维度，语义同未指定、限本批） | 这些用例所属 issues，无则为空 |
| 指定断点 | 该断点下非 pass/fail 用例 | 记录所属 issues（`breakpoint` 仅作圈定过滤，不进交接 JSON） |
| 未指定 | 账本中全部**非 pass/fail** 用例（`not_verified` 保持、`not_applicable` 一并作废重测） | 记录这些用例所属 issues，无则为空 |

- **作废动作**：经补测账本程序将目标检查项置 `not_verified`
  - `reason` 注明"重验作废（原状态 X）"——显式作废、只陈述事实，文案风格与业务轮一致（不携带补测概念）
  - 原结论可从既有报告与 evidence 追溯
- **用例判断以账本为准**（预检只读账本 `issues[].verification[]`）：
  - 目标检查项存在与否看账本；run 中的用例是测试执行时生成的实例，不作为判断依据
  - 未指定页面/用例时，非 pass/fail 用例（`passed/failed` 已有结论）不作废、不重测
- **曾跳过多模态的批次可作为补测目标，但不得直接发起 run**：检查项 `not_verified`、reason=`multimodal_declined_by_user` 且批次未写 `testBackend/uxCheck` 时，`plan` 标出 `multimodalReconfirmRequired`，需先按 [确认测试范围](verification.md#确认测试范围) 重出同一选项卡：
  - 仍跳过 → 保持未验证并停止
  - 选择多模态并写入 `batch.testBackend/uxCheck` 后，才允许 `invalidate`/补测
  - 已有有效 `testBackend/uxCheck` 的批次不重复确认

断点↔形态映射（用户点名断点时圈定检查项用）：

| 目标断点 | `verification[]` 匹配条目 |
|---|---|
| `sm` | `form=phone`；或 `form=foldable` 且 `foldState=folded` |
| `md` | `form=foldable`（`expanded`）；或 `form=tablet` 且 `orientation=portrait` |
| `lg` | `form=tablet`（未声明 orientation 或 `landscape`） |

`xl` 等账本形态枚举外的断点圈定结果为空，按 §1.2 话术 A（无可补验项）处理。

**补测账本程序** `$OM/scripts/verification/supplement-test-ledger.py`（查找与作废两模式通用，回写仅 pipeline，见 §4.2）：

```bash
python3 $OM/scripts/verification/supplement-test-ledger.py plan . --page <页面>          # 圈定目标（只读，两模式通用）
python3 $OM/scripts/verification/supplement-test-ledger.py invalidate . --page <页面>    # 作废并生成作废清单（两模式通用）
python3 $OM/scripts/verification/supplement-test-ledger.py write-back . --manifest <清单> --run-dir <补测run> --round <补测轮次>   # 回写（仅 pipeline）
python3 $OM/scripts/verification/supplement-test-ledger.py restore . --manifest <清单>   # 回滚作废（仅清单内目标，见下）
```

- `plan`/`invalidate` 支持 `--page`、`--issue-id`、`--breakpoint` 三种点名（互斥），都不传即未指定全量欠账；`--batch-id` 为批次范围维度（缺省取 `task.currentBatch`），可与点名叠加或单独使用，跨批次时逐批显式指定
- `--breakpoint` 仅作圈定过滤维度，不进入交接 JSON
- `invalidate` 输出作废清单（`$OM/evidence/tmp/supplement-test-<批次>-<时间>.json`），记录各目标的原状态与原因；同秒多次作废自动加序号不互相覆盖
- `write-back` 凭清单只回写本轮作废且重验的检查项；**回写成功后清单标记 writtenBack（幂等）**——重复 write-back 与 restore 均被拒绝，同一结果目录二次回写也会被 evidence 查重拦截
- `restore` 按作废清单回滚各目标的原状态与原因，用于**作废后补测被拒或用户中止**的场合（补测已回写的清单会拒绝 restore，防止冲掉重验结果）；恢复后重新走本流程即可
- 注意：检查项不带页面维度，点名页面/用例按其所属 **Issue** 圈定——跨页 Issue 的其他页面检查项会一并进入作废/重验范围

### 1.2 提示话术（照用）

**话术 A——无可补验项（未指定且无非 pass/fail 用例，或圈定结果为空）：**

> 账本中没有待补测的用例（相关用例均已判定，或仅有路由/关联缺口需先处置）。若要补测已有结论的用例请点名页面或用例；若要验证新的验收要求，需回到方案确认环节扩展范围（不属于补测）。请确认后续处理方式。

**话术 B——账本缺失（`$OM/decisions.json` 不存在）：**

> 当前工程没有 `.onemulti` 任务账本（`decisions.json` 不存在），没有可接续的批次与用例，无法按补测处理。若账本在其他工程，请提供路径后重新发起补测；若按新任务从头执行（重新扫描、建账与确认），请明确说明。请确认后续处理方式。

- 话术 B 场景在答复前不初始化账本、不清理任何产物；用户选择新任务时按 [任务账本](task-ledger.md#接续与新任务) 的新任务路径执行。
- 兜底询问只列话术中的正式路径，不自创"无 SPEC 直接验证/体检"类非标通道（云测试须用户明确要求才触发）。

### 1.3 不能直接补验的未验证（前置处置）

- **路由不可达**：无路由即无用例可跑，先补路由（route-map 重扫或问题重分析）；路由补齐后回到本文件路由。
- **关联缺失**：先处置 SPEC 校准或路由对齐，再补验；补跑不会修复关联本身。
- 处置期间相关项保持 `not_verified` 原状，不伪装通过、不删减。

## 2. 连接门与环境重检【通用】

对应接续定位"重新检查当前代码证据、模型和设备"（[接续与新任务](task-ledger.md#接续与新任务)）。两门顺序执行，任一不过即停：

| 门 | 校验 | 不过时 |
|---|---|---|
| ① 源码/构建一致性 | 当前源码 vs 上次采证时的构建版本，影响面按问题文件与批次依赖 | 有变化即按各模式运行环境准备规则重建安装后再补测，并在补测计划中注明源码已变化 |
| ② 版本握手 | workflow `.onemulti/scripts` 与测试 Skill 兼容位 | 先更新流程资源再接续，不在运行中途报产物校验错 |

- **`completed` 不回退**：补测期间批次保持 `completed`。
- **基础检查**：源码未变复用既有基础记录；源码有变化按门 ① 处理，不以旧构建连新源码。
- **设备与模型**：
  - 重新探测设备能力并补录注册表副本：授权设备行须覆盖重验用例的形态与设备态；断点补测形态有注册表硬预检，补测轮对无设备覆盖用例为**软剔除**——结果 JSON 的 `droppedNoDeviceCaseIds/unmappedChecks/skippedNotModifiedIssueIds` 须向用户呈报，这些欠账保持 `not_verified`
  - 确认判定模型可用
- 逐批处理时批次定位优先用 `--batch-id` 显式指定（缺省为 `task.currentBatch`），不依赖切换全局 `currentBatch` 的时序；`set-task` 仅用于需要变更任务游标的场合。

## 3. 轮次与执行【通用；交接仅 pipeline】

- **轮次轴**：补测只执行**一轮**，不占修复循环轮次预算（`round` 1..5 只计业务轮），但沿既有展示轮次轴递增：
  - 取号：`round = 该批展示轮次轴既有最大值 + 1`（业务轮看 `data.displayRound`，旧记录回退 `round`；补测轮看 `supplementTestRound/displayRound`）
  - 已有 5 个业务轮时补测为展示**第 6 轮**，再次补测顺延第 7 轮，依此类推；同一目标重复补测轮号顺延（已判定的目标不再重测，只补剩余欠账）
  - 补测占号后，后续业务复验的业务轮次仍按 1..5 计数，其展示轮次由读取器另记 `data.displayRound` 沿同一轴顺延，**不与既往补测轮同号**
  - 补测内部的定位、安装、重采、重判不另计轮次
- **测试模式沿用批次既有有效值**：已有有效 `batch.testBackend`/`batch.uxCheck` 时不变，不重新发起测试范围确认、不切换后端；上次明确跳过多模态（字段未写）时，补测前必须完成 §0/§1.1 的重新确认并写入字段，否则 `invalidate`/`write-back` 拒绝，防止把用户已跳过的多模态静默打开。
- **执行手段【pipeline】**：补测 run 由测试侧按交接契约执行产生，**Workflow 不创建 run、不定义创建方式**，也不规定测试侧内部的用例生成与采证手段；run 产物就绪后按 §4.2 经 write-back 回写。
- **执行手段【builtin】**：按 [内置多模态测试](verification-builtin.md) 现行说明对作废检查项直接采证，不新增检查项、不改变检查项范围，不传递任何交接上下文。

### 交接契约（pipeline）：在现行契约上叠加补测增量

交接 JSON 沿用 [Pipeline 接入](verification-pipeline.md#1-告知测试范围) 的五字段契约（`schema_version`/`decisions`/`routeMap`/`isHealth` 及其取值规则不在本文件重复），补测只叠加两处增量：

- **`isSupplementaryTest: true`**——补测通道标记：pipeline 据此进入补测模式，按 `issueIds` 重读账本与 route-map，为发起时作废置为未验证的目标用例生成并执行用例，不依赖任何历史 run；与复验（重验含失败用例 Issue 的全部用例、进入修复循环）区分。`isSupplementaryTest` 与 `batchId/uxIssueIds` 互斥。
- **`issueIds`**——补测目标用例所属 issueId，按作废清单如实登记；目标用例无所属 issue 时传 `[]`。

## 4. 回写与结果隔离

### 4.1 回写语义【通用】

**回写矩阵 = 只更新本轮实际重验的检查项**：

| 情形 | 回写动作 |
|---|---|
| 有本轮结果行 | `status/reason` 按业务轮同款逻辑写回（判定结果与结果原因，不追加轮次标记——轮次归属由 evidence 记录，报告不区分补测概念） |
| 无结果行且原状态明确（点名重验的 `passed/failed`） | 恢复原状态与原原因——补测不允许在未实际重验时改变既有结论 |
| 无结果行且原状态未明确（`not_applicable/not_verified`） | 保持 `not_verified`（诚实欠账口径，不恢复）——此时批次结论可能降级为 `not_run`，属预期行为，须在回写输出与报告呈现 `testConclusionPrevious` 如实告知 |

- **作废集之外零改动**：既有 `passed/failed/not_applicable`（未被点名作废的）与未实跑项一律不动，不存在整批重建。
- **回写语义两模式统一、手段不同**：pipeline 经 `write-back` 子命令回写；builtin 经现行 `put-verification` 逐项回写。
- 写回 `failed` 的用例，后续修复与复验按 [业务修复循环](verification.md#业务修复循环两种方式相同) 正常发起。
- 批次定位按返回产物或显式参数，不依赖切换全局 `currentBatch` 的时序。

### 4.2 回写手段【pipeline】

```bash
python3 $OM/scripts/verification/supplement-test-ledger.py write-back . --manifest <作废清单> --run-dir <supp run> --round <补测轮次>
```

- **轮次**：`--round` 缺省由程序自动按 §3 轮次轴取号；显式传入时校验必须与推导一致——不允许缺省折叠或跳号。
- **幂等**：回写成功后作废清单标记 `writtenBack`（记录回写轮次）；重复 `write-back`、对已回写清单 `restore`、同一结果目录二次回写均被拒绝。
- **evidence 登记**：test_run（`isSupplementaryTest=true`、`data.supplementTestRound` 与 `data.displayRound` 同取补测轮次），时间序追加；补测记录不进业务轮池。
- **报告呈现**：判定历史中补测轮与业务轮同形显示"第 N 轮"（N 取 `displayRound`，旧记录回退 `round/supplementTestRound`），报告不出现补测字样；轮次统计与修复预算只计业务轮（`round` 1..5）。
- **UX 落账**（`uxCheck=true` 时，由 `sync_ux_issues_supplement_test` 实现）：
  - UX 检测由补测采证执行（`isHealth=true`），脚本在回写阶段从 run 产物聚合发现
  - 页面无条目时新建条目（issueId 按本批现有序号顺延）；同页已有条目按断点合并，不产生重复条目，其余条目不动
  - 本轮无失败/无 UX 结果时不改账——不移除、不标通过，不产生假闭环
  - 落账条目随补测报告的"UX 规范检测"节自动展示，按 [UX 规范检测](verification-ux.md) 既有生命周期处置

### 4.3 回写手段【builtin】

- 经现行 `put-verification` 对本轮实际重验的检查项逐项回写 `form/checkId/status/reason`（只写重验项，与 §4.1 语义一致）。
- builtin 无 UX 检测（`uxCheck` 仅 pipeline 生效），无 UX 同步。

## 5. 更新报告【通用】

- 补测完成后**更新测试报告**，与业务复验更新批次报告为**同一逻辑**，不额外注明补测概念：
  - 重渲染批次报告；实际重验的用例已回写账本，账本与报告一致，判定历史沿展示轮次轴自动并入补测轮行
  - 范围跨批次时全部处理完后重生成汇总
- **testConclusion 重算**：由程序按现行口径写回批次 `testConclusion`
  - 只统计本批 `issues[].verification`：任一 `failed` → `failed`；存在 `not_verified` → `not_run`；其余 → `passed`
  - `uxIssues` 不参与；无需再经 `transition-batch` 手工重判
- 判定明细与截图的数据源为 evidence 补测轮记录与采证产物。
- 设备善后（注册表副本、屏幕超时等）由实际执行的多模态后端负责。

**收尾纪律**：补测回写并更新报告后即收尾，不发起任何处置询问：

- **报告经预览交付**——收尾时调用当前环境提供的 HTML 预览能力交付页面；没有预览工具或调用失败时，明确说明并提供文件路径，不得只在对话中复述结论；
- **不提供修复询问**——补测发现的 `failed` 如实呈报（含 `testConclusionPrevious`），问题只体现在报告与判定明细中，收尾文字不出现"是否修复"；修复只在用户主动要求后按 [接续与新任务](task-ledger.md#接续与新任务) 的复验路径发起；
- **不变更已确认范围**——作废与补测对象以用户已确认的范围为准，执行中不因预判结果（如同根必失败、节省判定轮次）缩减、跳过或重新询问；
- **收尾后唯一的后续确认**是批次报告的继续确认（或用户主动发起的新请求），不自造处置分叉选项。
