# 交付目标、看板与功能 Review

按分层目标规划、响应看板草稿、查看当前进度或进行交付功能评审时读取。来源字段见上游 feature-planning 参考，执行事件及 reconcile 仍以 runtime-contract 为准。

## 用户选择与规划

MVP 是先交付项目实际需要的最小可用路径，核心在其基础上加入核心能力，全量包含全部未排除范围。三层是互斥新增集合，累计为 M、M∪C、M∪C∪F；不依赖名称、页面顺序、优先级或 round.kind 猜测。AI 结合源码提出逐范围划分。优先按用户明确选中的范围交付，恢复时保留仍有效的既有用户选择；无明确选择时默认交付核心功能。默认核心由 feature-list-analysis 根据真实路径建立，写入 delivery.target=core、具体 scope_items 与必要依赖、阶段及默认原因；spec-plan 和看板不凭配置缺失推断选用范围。已有明确全量或局部选择不被默认核心覆盖。

同一功能可以跨层。scope_items 唯一保存 included/deferred/excluded/unresolved 与 milestone，delivery.scope_layers 只补最低交付层；delivery.target/customized 描述选用预设及是否局部调整。未选范围延期并写原因，不删除或计作完成。新项目按用户选择或默认核心生成配置；旧项目缺少配置保持只读兼容，执行前由上游确认仍有效的用户选择，无明确选择才按默认核心显式修订并 reconcile，不改在途窗口。

Spec 只认领已授权且已分配阶段的范围。必要前置跨出选用范围时返回上游最小能力建议，不整页勾选。一个 Spec 负责多个范围时仍须可共同交付；未授权范围不能夹带。MVP/核心/全量不替代业务 milestones，baseline/incremental/completion 是里程碑内部执行轮次；跨层完善沿用基础 Spec 与页面身份，新增后续增量。

全量目标不改变各项的最低交付层：禁止因“全量盘点／全量交付”将全部条目置为 full。导出前核对三个累计预设的条数、代表功能和依赖闭环；MVP 需包含真实最小用户路径，核心应保留 MVP 并按产品范围增强，不能用技术优先级机械换算。小范围应用允许两个累计集合相同；依据不足时标明未完成分层，不制造空预设。

按钮预览不得把无配置或空集合当作有效范围变更。遇到空预设时保留当前草稿并说明需要修订 delivery.scope_layers；仍允许手动调整和重载。修复分层须经过上游版本修订和下游 reconcile，不直接更改执行账本或启动实现。

## 看板读模型

```bash
python3 <skill>/scripts/spec_runtime.py dashboard \
  --plan <pages.json> --features <features.json> --execution <execution.json> \
  --baseline-features <archived-baseline-features.json> \
  --output <same-plan-directory/dashboard.html>
```

stdout 为 `d2h-dashboard/v1` JSON，--output 可选，只允许计划目录 dashboard.html。baseline 可省略，此时 Review 明确显示原始基线缺失，不假装做过比较。命令只读执行账本，按当前文件与证据重新 derive；不 init、reconcile、启动 worker 或执行测试。HTML 内嵌同次快照，可直接打开，也可导入新的同 schema JSON；导出不是持续联网。

若 CLI 提供同源快照端点，可在 HTML URL 指定 `?snapshot=/api/spec-plan/snapshot`，看板每约 3 秒读取 `d2h-dashboard/v1`。该接口需由 CLI 实现并调用同一派生逻辑；此技能不新增 HTTP 服务或跨仓库执行入口。断线保留最后成功数据并标明过期；不从宿主 idle 推导任务完成。查询参数不能指定跨源数据地址。

`derive.delivery_progress` 提供 selected/full 与各层 increment/cumulative 的 accepted/total/percent/unplanned。分子只采用当前有效 scope accepted；excluded 不计入分母，deferred/unresolved/unassigned 保留在 full。零分母为 null。未配置层级时仍显示选用范围与全量，v1 无逐项追踪时两个指标为 null，不能从 Spec 数猜。

页面保持六个视图：总览、分析、功能、规格、Spec 执行、交付 Review。总览的当前执行目标来自 relevant_specs，与跨里程碑选用目标分开；实际任务来自 running/active_batch，建议来自 ready_batches。工作包、真实接口、即时门禁、验证债务和阶段回归保留独立状态。

项目摘要和分析通知通过可选 `--overview`、`--analysis-progress` 接入；代码统计、SDK/SO 处置、工具检查来源及活动动画约定见 [dashboard-overview.md](dashboard-overview.md)。

## 草稿处理

看板导出的 `d2h-scope-change-request/v1` 仅是用户修改建议，绑定 feature_hash、plan_hash、event_sequence、candidate；包含 target、scope_refs、user_priorities 与 reason。主 Agent 先核对身份，过期草稿重新合并，不覆盖最新版本。AI 可提出依赖/成本影响，不把 UI 本地预览当语义校验。

上游更新 F 并用 --previous 校验，主 Agent 重新规划必要 Spec；完成或暂停在途任务、释放窗口、归档旧 F/P/spec.md 后 reconcile，再导出视图。三文件发布和 CLI 命令回执尚需适配，不能用一个浏览器按钮直接覆写多文件。只变优先级也需保留 revision/changes，但不伪造代码变化。

## 交付功能 Review

初始 F 定稿后由主 Agent 归档 baseline-features.json，不覆盖；当前 F 中改名保持 ID，拆分/合并保留 derived_from，旧项显式 excluded。snapshot 对相同复合 ID 比较 description/acceptance，输出 added/changed/unchanged/missing-from-current；名称相似不是自动合并依据。缺少 baseline 或 v1 范围时如实显示不可比较。

自动差异、实现声明、当前有效证据、人工判断分别保存。生成的 review.items.manual_review=pending 不表示已评审。主 Agent 在 `.migration/page-specs/delivery-review.md` 记录：原始/当前 feature revision 与 hash、plan revision/hash、candidate、event sequence、逐项差异与处置、行为证据引用、评审者和时间。Review 是评审记录，不是第二执行账本；测试与 accept/round_accept/regression 仍通过 runtime。

结果至少包括按约实现、部分实现、缺失、新增待确认、变更待确认、明确延期、明确排除、未评估。拆分合并逐项解释来源关系，不能把新增行为自动计作授权范围。对未通过项提出修复或上游范围修订；不得仅改评审文字、scope_complete、排除项或分母来消除实现缺口。人工接受偏差不补造设备证据。

当前目标按用户选中范围、无明确选择时按已记录的默认核心范围判断。目标范围及必要依赖全部通过后，再核对相关轮次和最终当前 HAP 上覆盖整个目标的完整回归，宣布对应目标交付。跨里程碑目标须覆盖全部相关阶段，不能仅用最后阶段的回归代替。范围外延期/未排期项继续列入报告，不要求 scope_coverage_accepted=true、整页完整或全清单验收才能完成 MVP/核心/局部交付。

全迁移完成另要求 scope_tracking=true、scope_coverage_accepted=true、全部约定功能与相关页面完整、最终 HAP 全应用回归及差异处置。范围或候选变化后重新核验，历史评审仍保留但不自动当作当前结论；当前目标 100% 不表示全迁移完成。

启用预设（含默认核心）前由主 Agent 调用 feature-list-analysis 的 `validate_feature_plan.py <features.json> --require-delivery`；普通校验继续兼容未配置或历史全 full 的计划，供查看、修订和 reconcile 使用。该选项只验证可选集合非空与结构，不生成分层或推断用户授权。
