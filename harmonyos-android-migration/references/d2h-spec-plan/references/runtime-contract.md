# 执行、证据与版本修订协议

主 Agent 派发、写执行账本、录入受管证据或修订运行中计划时读取；仅起草 Spec 时无需加载。

计划字段与轮次/批次结构见 [plan-contract.md](plan-contract.md)。语义拆分、评分和归拢方法见 [planning-method.md](planning-method.md)。本参考维护执行事件和证据格式，避免在各角色流程重复定义。

程序：`<d2h-spec-plan>/scripts/spec_runtime.py`，Python 3 标准库。它校验 AI 显式计划和证据身份，不推断源码、不派发 worker，也不能替代主 Agent 的真实行为复核。

按需要定位：命令、事件、证据格式、修订与历史；只更新状态不重读整份计划方法。

## 命令

```bash
python3 <skill>/scripts/spec_runtime.py init --plan <pages.json> --features <features.json> --execution <execution.json>
python3 <skill>/scripts/spec_runtime.py derive --plan <pages.json> --features <features.json> --execution <execution.json>
python3 <skill>/scripts/spec_runtime.py event --plan <pages.json> --features <features.json> --execution <execution.json> --event <event.json> --expected-sequence <current-event-count>
python3 <skill>/scripts/spec_runtime.py render --plan <pages.json> --features <features.json> --execution <execution.json> --output <same-plan-directory/batch_report.md>
python3 <skill>/scripts/spec_runtime.py dashboard --plan <pages.json> --features <features.json> --execution <execution.json> --output <same-plan-directory/dashboard.html>
```

init 拒绝覆盖；写操作使用独占锁和序号检查，失败不覆盖已有状态；输出以临时文件原子替换。进程崩溃留下锁时，先确认无写进程再清理，不能自动抢锁。报告可重复生成；不能把报告写到输入或 Spec 文件。

dashboard 只生成派生 JSON/HTML，不改账本；可选 --baseline-features 支持原始功能范围对照。分层指标、看板草稿与交付 Review 见 [delivery-and-dashboard.md](delivery-and-dashboard.md)。导出快照不表示在线连接，CLI 可消费同一 stdout 作为快照接口。

## 事件

每个事件追加序号、时间和计划版本。event.json 可为单对象或对象数组；数组整体校验成功后才写盘，适用于同一候选批次的多 Spec 证据映射。

| type | 字段 | 约束 |
|---|---|---|
| start_batch | batch_id, spec_ids, worker, baseline, reason | ready_batches 中的批次；spec_ids 必须匹配 dispatchable_spec_ids；固定成员和独占 worker |
| start | spec_id, baseline, reason | ready 中的任务；页面模式要求属于 active_batch；每次仅一个成员 in_progress |
| implemented | spec_id, commit | 只由 in_progress 转入，暂未表示验证通过 |
| finish_batch | batch_id, reason | 窗口内无在途成员，全部领取成员实现且即时门禁通过；其余测试可 pending，不表示整个页面完成 |
| pause_batch | batch_id, reason | 先 pause/block 在途成员；释放窗口并保留逐项状态和实际成员记录 |
| round_accept | round_id, reviewer, review, evidence | 前轮已交付，所有本轮成员 individually accepted，goal_checks 的当前真实路径通过；先释放活动批次 |
| candidate | candidate | 当前集成提交或可恢复快照；先完成或暂停在途任务；默认旧证据全部 stale |
| evidence | spec_id, evidence | 已实现后，当前候选、原始文件及哈希有效 |
| accept | spec_id, reviewer, review | 当前构建、全部检查及依赖通过；主 Agent 实际行为复核 |
| regression | evidence | 当前阶段及必要前置 Spec 已 accept；页面模式各相关轮次 current_accepted；证据覆盖全部当前阶段 checks，HAP 与各 Spec 当前构建一致 |
| block | spec_id, reasons | 非空外部原因；在途工作退回 planned，保留派发记录 |
| unblock | spec_id, reason | 记录恢复依据 |
| failed / invalidate | spec_id, reason | 失败或证据失效，清空可用证据；历史仍在 events |
| repair | spec_id | 已实现但 failed/stale，单 worker 空闲；不因积压阻止修复 |
| pause | spec_id, reason | 明确处置在途工作，保留历史 |
| metrics | spec_id, metrics | 投入分类、等待、返工、elapsed_hours、first_pass、conflicts；未知为 null |

candidate 变化采用保守的全量证据失效。可以在同一候选中合并构建、安装和测试；本版本不自动推断不受影响代码，也不将旧 HAP 测试重新标成新候选通过。遗留旧代码能力通过同样的当前候选证据流程登记，不因代码已存在就默认 ready。

metrics 支持 implementation_hours、test_hours、coordination_hours、waiting_hours、rework_hours、elapsed_hours、first_pass（bool）、conflicts。时间分类需约定互斥口径，共享批次准备投入按批次分摊一次；脚本不从日志虚构活跃工时。derive 根据已记录数据输出 actual_worker_hours、effort_ratio、coordination_share、rework_share、waiting_share；缺少必要分类时为 null。总活跃投入是实现、测试、协调、返工的互斥分类之和，不把等待再加一次。

page_dispatch_metrics 根据窗口日志记录已结束/暂停窗口数、页面切换次数和平均每窗口 Spec 数。这些是执行组织指标，不是完成率，也不证明实际节省了多少时间。

## 证据格式

```json
{
  "kind": "test", "candidate": "<integration-commit-or-snapshot>",
  "command": ["droid2hmos", "test", "harmony", "/abs/android", "--runner", "python", "--test-list", "/abs/test-list.json"],
  "exit_code": 0, "timestamp": "2026-10-21T08:00:00+00:00",
  "artifact": {"path": "/abs/original-result.json", "sha256": "<file-sha256>"},
  "hap": {"path": "/abs/app.hap", "sha256": "<file-sha256>"},
  "device": "<actual-device>", "checks": ["login-basic/AUTH-01", "login-basic/AUTH-02"],
  "counts": {"executed": 2, "passed": 2, "failed": 0, "errors": 0, "skipped": 0},
  "managed_evidence": ["<actual-managedEvidence-ref>"]
}
```

build 使用 kind=build、command 前缀 droid2hmos/build/harmony，保留 candidate、exit_code、timestamp、artifact、hap。test 必须匹配已录入的当前构建/HAP。artifact 和 hap 记录实际文件字节哈希；相对路径以计划目录解析，保存后转为绝对路径。文件变动/缺失时 derive 不再视为有效证据。

计数/checks/managed_evidence 是主 Agent 从实际结果读取并核验的交接映射，校验器不会替代 Forge 原生报告解析或证明真实执行；禁止手填预测结果。相同批次可引用同一 artifact，checks 按每个 Spec 实际断言子集映射。regression 使用全阶段 checks；历史证据永久保存或归档，不覆盖原文件。

## 修订与历史

先保存旧 pages.json、features.json 和受影响 spec.md。新计划 revision 恰好加一；不变的上游沿用原版本，上游变化必须通过其 `--previous` 校验。运行中任务先明确 pause 或完成，再 pause_batch/finish_batch 释放活动窗口，禁止静默改范围或成员。

```bash
python3 <skill>/scripts/spec_runtime.py reconcile --plan <new-pages.json> --features <new-features.json> --execution <execution.json> --previous-plan <archived-pages.json> --previous-features <archived-features.json> --reason <reason> --expected-sequence <current-event-count>
```

历史保存旧计划、功能版本及任务状态。保留现存 spec_id；废弃旧增量在新计划 retired_specs 中显式登记 `{spec_id, reason}`，原状态归档，不能无说明删除。改变范围/断言/证据依据的任务重回 planned；依赖或上游语义改变时消费者的有效状态重新计算。优先级等纯偏好变化不会伪造代码变更或覆盖旧证据，但仍需要版本事件。

v1 计划不能直接传给 init/derive；先由 AI 保存旧计划、账本及证据，核验范围并编写 v2。旧评分没有新评分含义，旧 PASS 不自动导入。新 init 只用于没有 execution.json 的新基线。


## 裁剪派发上下文与分析成本

```bash
python3 <skill>/scripts/spec_runtime.py context --plan <pages.json> --features <features.json> --execution <execution.json> --batch-id <batch_id>
```

只读 stdout 输出 d2h-dispatch-context/v1，不写状态或派发任务。无活动窗口时仅允许 ready_batches；有活动窗口时仅输出该窗口固定成员。包含版本/内容哈希、candidate、事件序号、context_hash、页面 spec.md 定位、当前成员与所需能力状态；省略无关后续 Spec。领取仍须 start_batch 和 expected-sequence，执行前按实时门禁核对。上下文身份变化用于检查差异，不作为测试证据或影响范围复用证明。

metrics 新增可选 context_hours 和 repeated_analysis_hours，满足 repeated_analysis_hours ≤ context_hours ≤ implementation_hours（双方已知时校验）。两者均是既有实现工时的子集，不再加到 actual_worker_hours；相应占比用互斥总活跃工时作分母，缺失为 null。摘要提取及差异判断仍由 AI 完成，程序不自动读取源码生成可信语义摘要。

## 实际接口交接

启用 work_packet_policy=required-v1 后，提供者实现并形成当前候选，主 Agent 核对实际代码再追加事件：

```json
{
  "type": "interface",
  "spec_id": "login-basic",
  "capability": "session.basic",
  "candidate": "<current-candidate>",
  "symbols": ["SessionStore.establish(token: string): Promise<void>"],
  "summary": "已读真实代码；持久化后发布会话，失败不进入首页",
  "reviewer": "main",
  "code_files": [{"path": "/abs/harmony/SessionStore.ets", "sha256": "<actual-file-hash>"}]
}
```

spec_id 必须已 implemented，capability 属于其 provides，candidate 匹配当前；代码文件必须存在且哈希相符。程序不解析 symbols 真实性或证明文件属于调用链，主 Agent 必须复核。接口不能替代构建或即时测试；消费者须全部门禁满足才启动。事件仍通过 event 命令并携带 --expected-sequence。

derive 输出 readiness_gaps/work_packet_ready（规划开工就绪）与 missing_interfaces（提供者接口缺口）。context.members[].work_packet 含裁剪目标、源引用、目标路径、实施说明、验证层级、共享契约及有效接口；required_capabilities[].interface 只输出当前有效回执。候选变化、失效、失败、修复或相关语义修订后需重新确认，旧回执保留在事件历史。

验证分层目前只作为计划；test evidence 的 layer 省略视为 device，显式非 device 拒绝，不能将本地检查升级为设备 PASS。引入向量或 host 证据须先适配 CLI 原始报告与受管回执。旧计划未启用策略时兼容原行为，不能声称已有工作包门禁。

总览摘要与 AppGraph 通知可分别用 `dashboard --overview <overview.json> --analysis-progress <analysis.jsonl>` 读取；协议与来源检查见 [dashboard-overview.md](dashboard-overview.md)。两者不写 F/P/E，不替代当前验收。
