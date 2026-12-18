# 主 Agent 派发与验收

仅协调派发、接收证据、合批验证或验收时读取；worker 实施细节见 [worker-workflow.md](worker-workflow.md)，无需为派发预读全部实现步骤。事件字段、证据样例与修订命令只在 d2h-spec-plan 的执行协议维护。

## 派发契约

主 Agent 首次派发或写账本时读取 [runtime-contract.md](../../d2h-spec-plan/references/runtime-contract.md) 的命令与事件章节，核验 ready_batches 后写 start_batch，固定成员清单与 worker；成员启动时再写 start 事件。派发必须包含：

- migration_root、Android/HarmonyOS/repository 绝对路径；
- pages.json、features.json、execution.json 及派发计划/功能 revision；
- 当前 milestone、round_id、轮次目标、batch_id、固定 spec_ids、页面 spec.md、当前范围及逐项 requires/provides/checks；
- 已核验的 featureAnalysis、architecturePlan、shellReceipt 绝对路径，以及本窗口主模块/目录、共享边界和风险定位；按 [架构交接](../../d2h-spec-plan/references/architecture-handoff.md) 核对后定向传递，不把架构报告行 ID 当规划 feature_id；
- HEAD、Git status、允许修改路径、共享文件唯一集成负责人；
- worker 标识、批次预算、设备、证据目录、即时检查、批次检查、验证截止点；明确未领取的同页 Spec。

示例：`Use $d2h-spec-develop. Complete only <spec_ids> in page batch <batch_id>, round <round_id>, at plan revision <revision>. Preserve the page structure; start each member only when its capability gates pass. Return per-Spec evidence and pending checks. Do not add members or edit batch_report.md.`

## 接收、验证与验收

- 新计划派发前核对 readiness_gaps/work_packet_ready，缺口定向交回规划补齐，不重复全量提取。涉及跨 Spec 状态时确认共享通道、载荷、初始化和生命周期均明确；优先检查登出/过期、重复提交及返回恢复等高风险反例。
- 能力提供者形成实际代码后，主 Agent 核对真实符号、参数/返回与错误语义，通过 [interface 事件](../../d2h-spec-plan/references/runtime-contract.md#实际接口交接) 记录当前候选和代码哈希。接口确认、当前构建和即时契约全部有效才解锁消费者；文件/候选变化或失败后重新确认，不能凭旧签名猜测调用。
- 在独占窗口内依据 ready 逐个启动成员，避免重新派发 worker 丢失页面上下文。复核源码、实现、断言覆盖和原始受管结果；按 [runtime-contract.md](../../d2h-spec-plan/references/runtime-contract.md) 的对应事件章节录入，附件清单含 SHA-256。账本脚本只能验证结构和文件身份，主 Agent 必须独立确认命令确实执行、结果和 check 映射真实。
- candidate 是集成提交或可恢复代码快照。新增代码后记录 candidate 事件（默认所有旧证据 stale）；同一候选构建安装可复用到多个相关 Spec，将相同原始批次证据按真实断言分别映射录入，不能重复声称独立运行。
- 只有当前构建和 immediate 契约通过才解锁消费者。低风险其余检查可 pending；队列数、预计测试工作量、等待年龄任一达上限时停止新实现，优先验证或修复。测试准备、失败诊断和修复不受“停止新增实现”限制。
- 失败用 failed，代码或证据变化用 invalidate；修复用 repair，外部阻塞用 block/unblock。受影响消费者即使曾验收也应重新受阻，报告不沿用旧 accepted。
- 本窗口全部成员已实现且即时门禁通过后 finish_batch 释放；低风险 batch 检查可以继续 pending。中断时先 pause 在途成员再 pause_batch，保留已完成成员，下次只领取剩余就绪项。不能以窗口结束标记整页完成。
- 全部 checks 和依赖通过后，由主 Agent独立行为复核并逐项 accept。review 说明实际结果、版本和覆盖，不能仅写“脚本通过”。有实现不代表 accepted。
- 本轮成员全部 accepted 后验证 goal_checks 对应真实路径并 round_accept，才解锁下一轮。后续候选变化保留不可变原始证据支持的历史交付，但当前通过仍需重新验证；失败或显式 invalidate 会使相关轮次重新受阻。
- 按路径和资源组织测试批次；设备安装/准备/执行期间独占。整个阶段完成前，在最终候选 HAP 上执行覆盖本阶段约定范围的完整 Python Hypium 回归，显式列出所有测试列表，保存证据并逐 Spec 映射。所有本阶段 Spec accepted、无验证债务才可宣布该里程碑完成。
- 总迁移完成另需覆盖全部约定范围；later/unassigned 或未解决差异须如实报告。必要时加载 `maintaining-migration-report` 更新实际行为映射，不降低它的证据要求。阶段内成本与缺口写执行账本，完整迁移结束或本次运行明确中止才加载 `reviewing-migration-process`。

计划语义变化调用 `d2h-spec-plan`，先明确处置在途任务、释放活动批次并保存旧版本。状态变化只追加事件、重算并重渲染。实现失败、证据缺失、用户范围取舍是不同状态，不相互替代。

## 基础完成后的再次开发

从 feature_progress.remaining_scope_ids 中选择仍属于本次交付目标的下一轮范围；延期/未分配项先交 feature-list-analysis 排期，再由 d2h-spec-plan 增加 scope_refs 对应 Spec 并 reconcile。复用同一页面、基础 Spec ID 和 requires/provides，不重复认领已完成范围。scope_tracking=false 时先显式升级清单与计划才能声明逐项全量覆盖。milestone_accepted 不能替代全清单 scope_coverage_accepted；全应用当前 HAP 回归属于全迁移完成门禁，本次范围交付须运行覆盖整个目标及必要依赖的当前 HAP 完整回归。

先核对当前交付目标与范围授权：优先采用用户明确选择，无明确选择时由上游写入默认核心范围后交接，不由 worker 临时猜选。MVP/核心/局部交付不因 remaining_scope_ids 非空就自动排期延期层，也不因范围外页面尚未完善而阻止交付；当前目标及必要依赖门禁通过后进入功能 Review，明确交付范围与全量剩余项。已授权全量则按计划继续后续阶段。执行更新后可用 spec_runtime.py dashboard 导出同一账本派生视图，原始基线与 Review 规则见 [交付与看板](../../d2h-spec-plan/references/delivery-and-dashboard.md)。


## 窗口上下文复用

派发前使用运行时 `context --batch-id` 获取当前可派发成员的裁剪快照，领取后可再次读取固定窗口。快照只含本窗口 Spec、当前状态、页面定位和所需能力，不能代替 start_batch 或解锁依赖。与上次快照比较 plan_hash、feature_hash、candidate、event_sequence；变化后重新核对相关差异，不把相同摘要当作有效测试证据。

主 Agent 以快照补齐派发契约，并传入页面共享摘要、本轮差异（相对明确 Git 基线的文件/契约变更）、必要源码定位和未决项。首次接手、摘要缺失、来源失效或共享契约变化时定向重读；版本变化本身不要求重扫所有 Facts 和页面。摘要存放原页面 spec.md，使用原计划及执行账本作为真源，不另建长期上下文账本。

同一窗口沿用同一个 worker，内部成员切换仅加载下一个 Spec 的变化和必要依赖。跨窗口复用可验证的摘要与源码定位，不假设新 worker 保留前一 worker 的记忆。不得为维持上下文而超出窗口或延后更高优先级任务。

按 Spec 记录 context_hours（实现投入中理解/准备上下文的子集）、repeated_analysis_hours（context_hours 中重复理解已有材料的子集）；共享投入在成员间仅分摊一次，未知为 null。结合 coordination_share、context_share、repeated_analysis_share 和每窗口 Spec 数复盘，重复分析偏高时先改善摘要/差异交接，再审视拆分与归拢；不根据估计值声称节省 token。
