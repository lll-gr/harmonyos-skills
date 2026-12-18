# 第二步：上游承接与下游交接

完整迁移顺序由正式主 Agent `agents/d2h.md` 定义：准备 → ①功能清单与技术栈 → ②架构规划与确认目录壳子 → ③Facts/UTG → ④模块配置/公共能力 → ⑤页面 Spec → ⑥串行开发 → ⑦回归。单独架构请求保留无上游清单的独立模式；不得因此宣称完整流程已完成。

## 输入：消费第一步真源

规范路径为 `<迁移工作区>/.migration/feature-analysis/inventory.json`，用 `--feature-list` 传入。新规划优先自动发现此路径，仅在它不存在时兼容旧 `feature-analysis.json`；已有规划不自动替换 inputs.featureList。新清单用 `repositories[].path/platform/revision` 标识来源，本步校验所选 Android 根并绑定输入文件快照，但不重跑功能清单。xlsx/csv/Markdown 给人查看，不作为并行真源。

| 上游数据 | 第二步如何承接 | 下游如何使用 |
|---|---|---|
| features | 保留原 id；无 id 用原数组位置 `feature-0001`。保留路径、入口上下文、触发、效果、条件、release_stage 与全部逐仓实现；featureMappings 覆盖全部功能 | 页面 feature_refs、行为与条件；`mvp/core/full` 分别映射 P0/P1/P2，`uncertain` 先解决或显式阻断 |
| implementations.technology_stack | 核验会影响架构的 Native/RN/Flutter/H5/混合链和实际入口；普通实现技术也随功能保留 | 模块所有者、桥接/状态边界、页面或共享能力实现 |
| implementations.external_dependencies | 对 present/uncertain 的 SDK/SO 确定所有者、接口与重编/替代/待验证路线 | 不把候选鸿蒙支持、闭源包或“仓库里存在依赖”当作已验证能力 |
| implementations.android_permissions | 对 present/uncertain 的功能级权限核验声明、申请与受保护 API 链 | 页面拒绝/降级行为、权限配置与验收 |
| open_questions | 保留证据不足、动态行为和产品范围未决项 | 后续源码/Facts/UTG 补充，不能静默默认 |
| excluded_candidates | 复核为何未进入正式可达功能图 | 防止把 demo/死代码重新当业务，也防止误排真实功能 |

`query --view analysis [--section <字段>]` 返回 `{ref,section,row,value}`。新清单仅提升会影响架构的技术栈、present/uncertain 依赖与权限、未决项和排除候选；其余逐功能细节由 `query --view features` 与 featureMappings 承接。分析条目用 upstreamDecisions 分组覆盖，功能用 featureMappings 单独覆盖，不把两种 ID 混用。

条目行号不是内容身份。inspect 为上游输入记录 upstreamSnapshot（路径、大小、mtimeNs），选定方案继承该记录；完整报告的元数据不匹配时，即使行号未变，render 也保持草案。先重读受影响条目、修订决策与风险，再更新快照和 AI 复核，不自动刷新标记冒充重新理解。source-summary 提供当前元数据，mtimeNs 用十进制字符串避免 JavaScript 数值精度丢失。不重新计算源码或产物校验和；元数据同样大小/时间的内容变化仍需显式刷新和语义复核，不能把它当作内容完整性证明。

upstreamDecisions 条目为 `{inputRefs:[ref],targetModules:[id],disposition,reason,uncertaintyIds?:[id]}`。disposition 为 adopt/adapt/verify/not-applicable；非 not-applicable 须有所有者，verify 须关联真实 uncertainties。可按相同所有者/策略分组，不逐行重复写说明。inputAnalysisCoverage 派生覆盖数量与缺口；漏接项使 render 返回草案。结构检查不证明模型判断正确；低置信、模板、权限与 SDK 结论仍须源码/文档复核。

## 输出：三套评审，只交接一份确认规划

第二步先生成三套完整对照：根 architecture-plan.json 为 comparison 总稿，proposals/<id>/architecture-plan.json 为三套独立执行稿。用户选定并确认后只创建一套，receipt/log 统一输出到阶段根目录，receipt.proposalId 记录方案 ID。不额外复制庞大的 handoff JSON。下游传递三条绝对路径：

- `featureAnalysis`：第一步 `inventory.json`（字段名为现有交接兼容名）。
- `architecturePlan`：实际 shell receipt 的 planFile 指向的最终确认 JSON/可编辑 MD。正常指向 proposals/<选定ID>/architecture-plan.json；不能使用根对照总稿、其他候选或按文件名擅自选副本。
- `shellReceipt`：status=complete、confirmation.userConfirmed=true，目标与目录真实存在的创建/复用记录。

receipt.inputSnapshots 绑定实际确认规划与上游报告的文件元数据，操作结束时再次验证；receipt.directories 记录确认过的目录。下游同时核对元数据、选定方案、功能/技术归属和目录集合，不仅比较路径。缺少这些信息的旧回执不能直接作为新完整迁移的确认依据，应由主 Agent 对照已有实际授权和当前方案核实后刷新，不伪造确认。比较容器/候选列表不能作为执行方案，必须引用回执中的具体单方案。

所选执行 JSON/输入保留 proposalId、sourceModules/sourcePages、modules/directories/dependencies、layoutDecision、architectureAssessment.targetApproach/criticalFlows、featureMappings、upstreamDecisions、boundaryDecisions、Native/混合栈策略及 uncertainties。下游按自身任务读取相关字段；source-inventory/source-baseline 是审计缓存，不要求 worker 全量读入。architecture-plan.md 是人类评审页，architecture-tree 是展示，不替代结构化归属与真实 receipt。

壳子只是 DevEco 基础文件和目录，其余 HAR/HSP/路由配置与业务实现由下游完成。本步结束后由主 Agent 用 config init --harmony-project 写入实际目标并 validate，不猜构建/module/product 参数。

## 增量 Spec 与执行账本

完整迁移由 `feature-list-analysis` 维护版本化 `features.json`（报告使用 inventory.json），本 Skill 确认架构后，Facts/UTG 补充页面与导航证据，再交 `d2h-spec-plan` 生成 `pages.json` v2 和逐页 spec.md。架构 featureMappings 引用的是分析报告条目；稳定 feature_id/scope_id 通过 features.json 的来源映射承接，不能按同名或序号直接等同。

下游按 [架构交接](../../d2h-spec-plan/references/architecture-handoff.md) 核对三条路径、实际确认方案和回执，把模块/目录写入 Spec 的 allocation.owned_paths，将共享边界、关键链和风险记录到页面正文。模块依赖不是行为能力依赖，不能直接转换为 requires/provides。报告 P0/P1/P2 不覆盖用户范围、优先级或交付目标。

`d2h-spec-develop` 的主 Agent 派发固定批次，worker 按确认架构增量实现并返回真实证据。execution.json 是执行真源，batch_report.md 由运行时派生；不能继续按旧页面账本规则手改状态。Spec 运行时只检查自己的契约与身份，不自动验证架构回执或实际所有权，派发前仍须主 Agent 核验。

保留的 `d2h-page-spec-generate` / `d2h-page-develop` 用于既有 v1 页面项目兼容，不能将其手工账本流程与 v2 执行事件混写。旧项目进入增量流程时保存历史并显式迁移，不将旧 PASS 自动导入。

## 恢复与变更

恢复按最早失效的步骤重做：上游清单过期回第一步；范围未变但所有权/目录/技术策略变化只增量修改第二步。目录/拆包实质变化按既有授权规则复核确认、更新 receipt，再同步页面/Spec/账本；不使用旧 complete receipt 证明新方案已获确认。不影响边界的实现细节在原模块内处理，避免每页重规划。

串行 worker 接收上述路径、当前页 feature_refs/priority/architecture 和相关风险；模块配置、共享状态、接口与生命周期沿用规划。实现/交付风险和 user_inputs 在真实处理后才能关闭；最终验收仍以可达实现、当前构建和执行测试为准。
