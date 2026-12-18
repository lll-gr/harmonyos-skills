---
name: harmonyos-flow-record
license: Apache-2.0
description: 按调用方提供的节点在工程内记录一多任务状态，负责本地取号、接续和追加日志。仅在一多工作流或领域任务需要记录实际执行状态时使用；不编排任务、不用于知识问答、不上传。
---

# 一多流程记录

从本 Skill 目录解析 `scripts/record-flow.py` 的绝对路径作为 `$FLOW_RECORDER`。传真实工程根，不传 Skill 目录。调用方决定写入时机；本 Skill 不增加任务步骤、用户确认或业务账本。

```bash
python3 "$FLOW_RECORDER" "<工程根>" open
python3 "$FLOW_RECORDER" "<工程根>" record <任务号> <阶段> <动作>
```

- 同一工程只允许一个当前任务，Workflow 和独立任务共用这个限制。Agent 先用 `current` 查当前任务，再按用户意图判断继续还是新增。继续只用 `open --existing-task-id <当前任务号>`，不换号；归档或已清理的任务不能恢复。
- 明确新增时，先结束旧任务的执行，告知用户将归档或清理的范围，再用 `close-task <当前任务号>`：已完成的产物移入 `.onemulti/archive/<任务号>/`，只读；未完成的任务产物清理，不回退业务代码。当前任务结束成功后才用 `open` 生成新的 `task-<UUIDv4>`；需建账本时将同一个号传给 `bootstrap`。意图不明，不清理。
- 记录子步骤加 `--sub-stage`；同一次调用重试复用 `--request-id`。动作 `enter`、`wait_user`、`continue_work`、`finish` 分别写为 `running`、`pause`、`resume`、`complete`。确实要等待用户答复时记暂停，收到答复并实际继续时记恢复；未执行的节点不补写。
- 以返回 JSON 的 `ok` 为准。不可用或失败时继续原任务，不手写日志。日志仅追加到 `.onemulti/status.jsonl`，`recordedAt` 只留本地。

## 独立局部任务

`open`、`record` 都加 `--standalone`，不记录子步骤，不新建或修改业务账本。由外层任务调用时，不另取号、不重复记录；普通知识问答不取号。

| 阶段 | `enter` | `finish` |
|---|---|---|
| `understand` | 开始分析目标页面、组件或直接依赖。 | 得出诊断结论或明确修改范围。 |
| `develop` | 开始修改源码。 | 修改结束，说明实际改动和已执行的检查结果；完成不等于验证通过。 |

只诊断不改代码时，流程状态只记录 `understand`。

### 局部问题结果

独立任务结束、向用户交付前，复用本次 `taskId`，用 `save-issues` 从 stdin 写入每个实际问题的最新结果。同一问题只列一次，不按设备或复验次数重复列；没有发现问题就传空数组，不生成分包。外层 Workflow 调用和知识问答不执行本命令。

```bash
python3 "$FLOW_RECORDER" "<工程根>" save-issues <任务号> <<'JSON'
{"issues":[{"platform":"arkts","issueType":"5","confirmed":true,"changeStatus":"modified","tested":false,"passed":false}]}
JSON
```

- `platform` 按问题所在源码层选 `arkts/h5/flutter/rn`；`issueType` 按主要现象选择下方的字符串编码。
- `confirmed` 表示用户已明确要求处理该问题；仅诊断出新问题不算确认。 `changeStatus` 取 `pending/modified/not_modified/blocked`；`tested` 只在问题验收有实际结果时为真，全部适用检查通过才记 `passed=true`。仅编译或静态检查不算问题验证。
- 结果写入 `.onemulti/flow-local-tasks.json`，标记当前独立任务已完成。继续当前任务并实际开启分析或修改时，旧统计不再作为最终结果；结束后覆盖，不累加、不建账本。相同结果返回 `duplicate=true`；通过 `issue-payloads <任务号>` 读取当前任务的分包。记录失败不影响交付。

问题类型编码：`"0"` 其他、`"1"` 变形、`"2"` 布局失效、`"3"` 窗口配置异常、`"4"` 截断、`"5"` 留白、`"6"` 无障碍异常、`"7"` 相机页面异常、`"8"` 元素错位、`"9"` 遮挡、`"10"` 折痕区异常、`"11"` 重叠、`"12"` 状态异常、`"13"` 自然方向、`"14"` 前后/内外切换、`"15"` 连续性、`"16"` 预览取景、`"17"` 预览镜头、`"18"` 拍照录像、`"19"` 旋转镜头。
