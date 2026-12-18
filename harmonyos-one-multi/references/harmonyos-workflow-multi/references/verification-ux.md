# UX 规范检测（第四步可选项）

`batch.testBackend=pipeline` 且 `batch.uxCheck=true` 时，多模态测试叠加执行 UX 规范检测（Health）。`builtin` 无 UX 检测；UX 检测结果不参与批次通过统计与 `testConclusion`。

UX 通道完整生命周期，各环节按顺序见对应小节：

```text
第四步选择开启（transition-batch 写入 testBackend=pipeline + uxCheck=true）
→ Issue 修复循环内：每轮 read 按检测结果落账 uxIssues（记录问题，最新覆盖）
   （不参与轮次判断与轮次证据）
→ Issue 循环结束：读取 uxIssues 最终状态 → 表格展示全部问题 → 仅文字提示询问是否修复（不调用询问选项卡）
   ├─ 无未闭环条目或未开启 uxCheck：不询问，直接进入第五步报告
   ├─ 跳过：uxIssues 保留现状进入报告
    └─ 修复：进入独立 UX 修复循环（最多 3 轮，证据记入 uxEntries）
       → 修复验证轮只回写验证结果
       → 复验全通过即闭环（条目保留，语义见修复验证轮），仍有失败可继续
→ 报告按 uxIssues 渲染"UX 规范检测"节（Issue 侧统计与结论不受 UX 轮影响）
```

## 开关与传递

- 开关来源是第四步用户选择的测试范围选项，各选项对 `testBackend`/`uxCheck` 的写入见 [验证入口](verification.md#确认测试范围)；`uxCheck=true` 即开启 UX 规范检测，仅 pipeline 生效。
- 每轮调用 pipeline 时随范围 JSON 传递 `isHealth`，取值与校验规则见 [Pipeline 接入](verification-pipeline.md#1-告知测试范围)。

## 检测结果落账（uxIssues）

Issue 修复循环（最多 5 轮）中，每轮 pipeline 调用带 `isHealth`（随 `uxCheck` 现值）。每轮 `test-backend.py read` 读取结果时，读取器按**检测结果落账**同步到账本 `uxIssues`——这是 **issue 修复循环内**条目的唯一创建入口（补测轮的落账见 [补测](verification-supplement.md#4-回写与结果隔离)），逐轮最新覆盖，不存在"循环结束后一次性收集"：

- 同页条目用本轮最新内容覆盖 `problem/rootCause/targetForms/verification`：issue 循环期间业务代码每轮在变，条目反映**最后一轮检测快照**。`rootCause` 在此阶段始终是检测原文（AI 细化只发生在 UX 修复阶段，见修复验证轮）。
- `issueId/changeStatus/proposal/domain` 保留既有值，修复状态与 AI 方案不回退；条目创建时 `changeStatus=pending`。
- `verification` 按本轮实际检出重建：通过的用例出列、新失败入列、全通过则条目移除。检测用例由本轮证据集生成、不保证跨轮稳定，因此不能像外层 Issue 那样冻结 `checkId` 只更新 `status/reason`——否则不复测的失败项会永远停在 failed，条目无法闭环。
- **无可用路由的页面不计入 uxIssues**（仅告警暴露路由缺口）：没有可执行路由的发现无法构成可修复、可验证的条目，不产生空 `verification` 的残缺记录；路由补齐后下一轮检测自动落账。
- 本轮该页全部通过时移除对应条目；本轮无失败但未全通过（未验证等）时保持条目原状。
- UX 问题不参与轮次判断与循环出口条件；issue 修复轮不登记 UX 证据（不写 `evidence/index.json`）。
- 同轮重读幂等：uxIssues 按页 upsert，重复读取不产生重复条目。
- `uxIssues` 的创建与轮次回写全部由读取器完成，不手工编辑 `decisions.json`。
- 补测轮的 UX 落账规则（新建+同页按断点合并）见 [补测](verification-supplement.md#4-回写与结果隔离)；本轮无失败时既有条目一律不动。

条目格式与 `issues` 一致，仅以下字段差异（凡合并 fail 用例的 issues 明细，`advisory=true` 的建议项一律舍弃、不计入——建议项不构成失败）：

| 字段 | 取值 | 说明 |
|---|---|---|
| `issueId` | `<批次>-UX-三位序号`（如 `B01-UX-001`） | 全局不重复 |
| `batchId` | 对应批次 | 同 issues |
| `pages` | `[page]` | 单页面数组；page 取用例 `page` 字段，缺省回退 `pageIdentity.sourcePath`，再按 `routeId` 从 route-map 解析 `targetPage` |
| `component` | 不需要 | UX 检测是整页级 |
| `domain` | 不需要 | 修复阶段由领域分析填充 |
| `targetForms` | 本轮失败用例的形态集合 | 经 `healthEvidenceSet.sourceCaseIds` 断点映射（sm→phone / md→foldable / lg→tablet），无断点回退 case.json 的 form，再回退用例行 form |
| `problem` | fail 用例 issues 中 `type` 合并 | |
| `source` | `ux_health` | 固定 |
| `rootCause` | fail 用例 issues 中 `description` 合并 | 检测轮随检出刷新，`put-ux-issues` 细化后由修复验证轮保持（修复轮不重写问题字段） |
| `proposal` | 空 | 修复阶段由 AI 分析填写 |
| `plannedFiles` | `[page]` | 只有页面值 |
| `changedFiles` | 不设 | pending 态无实际修改 |
| `changeStatus` | `pending` | 创建即未修复；修复回写后才为 `modified` |
| `changeSummary` | 不需要 | |
| `verification` | 数组 | 见下表 |

`verification[]` 字段：

| 字段 | 取值 |
|---|---|
| `form` | 通过 case.json 的 `healthEvidenceSet.sourceCaseIds` 首值断点映射（sm→phone / md→foldable / lg→tablet），无断点回退 case.json 的 form 字段，再回退用例行 form |
| `checkId` | 03 报告对应用例的 id |
| `routeId` | 通过 page 查 route-map 找到 |
| `check` | 该用例检测项名称（itemName）合并，供报告展示检查内容 |
| `status` | 检测落账为 `failed`（条目仅由失败用例生成）；UX 修复验证轮按复验结果回写 `failed/not_verified/passed`（无报告/未执行记 not_verified，通过项保留在列） |
| `reason` | 失败明细 description 合并，无失败明细时为固定提示；not_verified 时为用例未执行原因 |

## Issue 循环结束后的展示与询问

外层 Issue 修复循环结束后（所选范围通过或完成第 5 轮，见 [验证入口](verification.md#业务修复循环两种方式相同)），若本批开启了 `uxCheck`：

1. **读取最终状态**：直接读取 `uxIssues`——各轮已自动落账，同一页面即为最后一轮结果，无需另行收集。
2. **表格展示全部问题**：存在未闭环条目（`verification` 含 `failed` 或 `not_verified`）时，先以 Markdown 表格向用户展示本批全部 UX 检测问题，每行一个条目，列为 issueId、页面、问题与根因（problem/rootCause，过长可截断）、涉及形态、失败检查数、未验证检查数；复验未执行的条目在未验证列体现。有截图证据时在表格之后附最后轮检测截图并注明 issueId。
3. **文字提示询问**：无未闭环条目或未开启 `uxCheck` 时不询问，直接进入报告。表格与提示文字在同一条消息发出；仅以文字提示，不调用询问选项卡，提示文字照用（条目数与 issueId 列表按实际替换）：

> 本批 UX 规范检测发现 N 个未闭环问题（<issueId 列表>，明细见上表）。可回复“修复”，处理全部未闭环条目；回复“跳过”，保留现状直接进入批次报告；也可以只回复要修复的 issueId，仅修复指定条目。

4. **等待与分支处理**：发出询问后停止执行、等待用户答复，不得以默认值、预选项或超时代替答复。答复经 `put-decision` 记录（`by=user`，稳定 decisionId 如 `D-ux-handling-<batchId>`），按语义归入修复或跳过并如实写入 `decisions[].summary`，随后分支：

- **跳过**：不进入修复循环，`uxIssues` 保留当前状态，直接进入第五步批次报告。
- **修复，未限定条目**：修复条目为全部未闭环条目，进入下方 UX 修复循环。
- **修复，限定部分 issueId**：修复轮输入仅含指定的未闭环条目，其余未闭环条目保留现状进入报告。

修复授权一次覆盖本批 UX 修复循环的全部轮次，轮间复验仍有失败继续修复时不再重复询问；不把沉默或后续其他答复当成对本询问的回应。

## UX 修复循环

UX 修复与外层 Issue 修复循环完全隔离，**最多 3 轮**，每轮参考 issue 修复回填方式：

```text
uxIssues 中 verification 含 failed/not_verified 的未闭环条目
  ├─ 定位锚：problem/rootCause + 关联用例截图
  ├─ 文件锚：plannedFiles（页面源码）
  ↓
领域 Skill 分析 → put-ux-issues 填写/更新 rootCause、proposal
  ↓
修复代码 → transition-issue 回写 changeStatus/changedFiles/changeSummary
  ↓
UX 修复验证 → 读取结果 → 只回写 verification（复验全量重建、含通过项；无报告记 not_verified）
   → 修复生效即条目闭环：verification 全为 passed，条目保留在账本
```

UX 修复验证的输入与读取方式见下节。

## UX 修复验证轮

UX 修复后调用 pipeline 验证时，输入 JSON 不传 `issueIds` 与 `isHealth`，改传 `uxIssueIds`：

```json
{
  "schema_version": "onemulti.test-input/v1",
  "uxIssueIds": ["B01-UX-001"],
  "decisions": ".onemulti/decisions.json",
  "routeMap": ".onemulti/output/route-map.json"
}
```

`uxIssueIds` 只传本批**未闭环**条目的 id：即 `verification` 含 `failed` 或 `not_verified` 的条目；复验全通过的闭环条目不计入修复输入。`begin --ux-repair` 按同一规则过滤，条目不足时直接拒绝。

Workflow 侧使用 `test-backend.py begin/read --ux-repair --round <1..3>` 登记与读取。`--ux-repair` 给本轮打 `uxRepair` 标记，该轮只同步 uxIssues 与 UX 证据，不刷新外层 Issue 的 `verification`——由同步分支保证，其结果无 ADAPT 用例，按外层口径刷新会把已通过结果洗成未验证。

**轮次与证据隔离**：UX 修复验证轮的 `test_run` 来源记录与 UX 证据登记在 `evidence/index.json` 的 `uxEntries` 字段（与 Issue 侧 `entries` 分池保存、内容互不交叉），轮次计数互不挤占——Issue 侧 latest run、批次统计与报告结论只读 `entries`，UX 空壳 run（如设备缺失未执行）不会把已通过的外层 Issue 洗成未验证。`begin` 为每条 test_run 记录写入跨池全局递增的 `seq`，恢复/报告重放时据此选 UX 通道最新轮，避免旧检测轮冲掉修复轮的回写状态。

**该轮与"检测结果落账"是两种不同的落账逻辑**：检测轮是**记录问题**（最新覆盖 problem/rootCause/targetForms/verification，条目唯一创建入口）；修复验证轮是**验证已记录的问题并回写验证结果**：

- 只更新既有条目的 `verification`：按本轮复验结果全量重建（本轮不适用项除外）——失败标 `failed`、未执行标 `not_verified`、通过标 `passed`（通过项保留在列，展示修复生效的检查）；不冻结检查项只改 `status/reason` 的原因见[检测结果落账](#检测结果落账uxissues)中 checkId 不跨轮稳定的说明。
- **复验全通过即闭环，但条目不移除**：修复轮回写的是验证结果，条目由检测轮的"未闭环工作清单"转为"记录"——保留在 `uxIssues` 供报告展示"检出→修复→复验通过"的完整轨迹。检测轮"通过出列、全通过移除"的工作清单语义只属于检测轮（issue 循环内条目反映最新检测快照），不适用于修复轮。闭环判定只看 `verification` 是否仍含 `failed/not_verified`；闭环条目不再进入后续修复轮输入与修复询问。
- **本轮无该页可读结果时既有用例降级 `not_verified`，不保留检测轮 `failed`**：进入 pipeline 验证后没有对应报告（环境受阻、用例 unavailable、读取失败）时，待检验条目的既有 `verification` 条目改记 `not_verified` 并注明"复验无对应测试报告"——复验未执行不等于问题仍在，未验证才是当前真实状态；降级后的条目仍是未闭环，补齐设备或报告后可再次进入修复轮。
- **不新建条目、不刷新 `problem/rootCause/targetForms`**：它们是检测轮记录的问题与修复定位锚；`rootCause` 经 `put-ux-issues` 细化后由本规则天然保持，不被检测原文覆盖。

UX 证据写入 `uxEntries` 字段，分两类：截图（`type=test_run`，`evidenceId` 按轮次+用例+序号确定性生成）**仅修复验证轮登记**；验证结果（`type=verification_result`，确定性 ID）**每轮同步后按最新覆盖重建**——检测轮覆盖 `verification` 键后旧记录须同步重建，防止证据链接悬空。两类格式与 issue 侧同构。证据链接键必须命中 uxIssue `verification` 中实际存在的键，截图路径必须位于 `.onemulti/output/` 的 run 产物内。同轮重读按确定性 ID 去重、幂等；验证结果记录每轮按在册条目与 verification 全量重建——检测轮移除条目后其记录随之清空，修复轮条目保留、记录随复验结果翻新；截图证据保留历史，不随最新覆盖或条目移除删除。

## 方法与校验

UX 通道各动作的入口与对应校验，禁止项均由脚本强制，不依赖口头约定：

| 动作 | 方法 | 校验/保证 |
|---|---|---|
| 写入测试模式选择 | `task-ledger.py transition-batch <ledger> <bid> --input {"batch":{"testBackend":"pipeline","uxCheck":true}}` | `bootstrap`/`put-batch` 输入携带 `testBackend/uxCheck` 即被命令入口拒绝；`begin` 登记时解析回填批次字段 |
| UX 发现落账 uxIssues | `test-backend.py read . --run-dir <run>`（含 issue 修复轮，读取器自动同步） | 不手工编辑 `uxIssues`；落盘前经 UX 结构校验（persist 屏障） |
| UX 修复阶段更新根因方案 | `task-ledger.py put-ux-issues <ledger> [--batch-id <bid>] --input ux-issues.json` | 只允许更新在册条目的 `domain/rootCause/proposal`，不能新建；白名单外字段或非法值整体拒绝，写入即做 UX 结构校验 |
| UX 修复回写施工状态 | `task-ledger.py transition-issue <ledger> <uxIssueId> --input issue-patch.json` | 只允许 `changeStatus/changedFiles/changeSummary/notChangedReason`；uxIssueId 与外层 Issue 同入口定位（验证专用入口不接受 uxIssueId） |
| UX 修复验证轮 | `test-backend.py begin/read/collect . --ux-repair --round <1..3> [--run-dir <run>] [--finished/--interrupted]` | 仅 pipeline、轮次 1..3、账本须已有本批 uxIssue；该轮不刷新外层 `verification`，来源记录与证据写入 `uxEntries`（与 `entries` 分池、计数隔离）；无报告时条目用例回写 `not_verified`。`watch` 仅监控 Issue 轮，UX 复验轮用 read 读取 |
| 排查校验 | `python3 $OM/scripts/validate-state.py .` 或 `task-ledger.py validate <ledger>` | 与 issue 同构的结构校验（`validate_ux_issues`）：条目字段、`source=ux_health`、verification 结构与路由到达（routeId 存在、批次匹配、命中声明页面、不可执行路径不得 passed）；UX 证据链接键与截图路径（`output/` run 产物）一并核验 |
