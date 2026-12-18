---
name: preparing-migration-workspace
description: 在 Android 转 HarmonyOS 迁移开始或恢复时，通过 droid2hmos 读取状态、执行 Preflight、初始化或校验配置，并采集设备与外部环境就绪度。只负责工作区准备和能力分流；不调度分析、实现、构建、测试、回归或 Git checkpoint。
---

# 准备迁移工作区

本 Skill 只负责回答四个问题：项目和迁移工作区是否定位正确、非设备基线是否可用、设备是否可用、哪些外部条件仍阻塞特定能力。它不决定后续状态，也不把设备失败扩大为整个迁移停止。

工具安装、精确版本和升级由 `managing-d2h-toolchain` 负责。本 Skill 只消费已检查的 CLI；发现版本或能力不符时返回该 Skill 处理，不运行 npm。

只调用 `droid2hmos` 的 `status`、`preflight`、`config init/validate`、`progress init/update` 和按需的 `device check`。不要直接调用 Node/Python 脚本、Gradle、Hvigor、Hypium、ADB、HDC 或 AppGraph 分析命令，也不要在 `ohos/` 尚不存在时猜测 HarmonyOS 构建配置。

迁移产物（`.migration/`）统一位于 Android 工程父目录下的 `<工程名>-migration/.migration/`，由 CLI 创建和维护，不写入 Android 工程内部。下文所有 `.migration/...` 路径均相对该迁移工作区根目录。

## 阶段进度文件

CLI 确认迁移工作区且 `.migration/` 已存在后，立即初始化阶段进度文件：

```text
droid2hmos progress init <ANDROID_PROJECT>
```

该命令原子创建 `.migration/progress.json`；恢复迁移时若文件已存在，只校验结构并保留全部已有时间和状态，禁止覆盖重置。文件固定包含以下七个有序阶段：

1. 初始化工程（`workspace-initialization`）
2. 功能清单生成（`feature-inventory`）
3. Android 工程分析（`android-analysis`）
4. HarmonyOS 工程架构设计（`harmony-architecture`）
5. spec 设计与生成（`spec-design-generation`）
6. 代码转换（`code-conversion`）
7. 测试与交付（`testing-delivery`）

每个阶段记录 `status`、`startedAt`、`endedAt`、`completed`、`lastUpdatedAt`、`details` 和 `blockers`；顶层 `summary` 汇总总数及 `pending/in_progress/blocked/completed` 数量和当前阶段。所有时间使用带时区偏移的 ISO 8601。初始化时“初始化工程”为 `in_progress`，其余阶段为 `pending`。

本 Skill 只更新“初始化工程”阶段。Preflight 和配置准备达到 `baselineReady=true` 时执行：

```text
droid2hmos progress update <ANDROID_PROJECT> --stage workspace-initialization --status completed --details "workspace, configuration, and non-device baseline are ready"
```

若工程定位、配置或必要工具链使 `allowedNonDeviceWork=false`，将该阶段更新为 `blocked` 并用 `--blocker` 原样记录 CLI 返回的阻塞原因；设备单独不可用不阻止初始化阶段完成。后续编排者在对应阶段开始、完成或受阻时用同一 `update` 命令更新 `progress.json`，不得直接手工改写、删除阶段或伪造时间。

## 输入与事实来源

输入必须包含 Android Gradle 工程根目录。根目录应有 Gradle 标记，应用模块中应有 `AndroidManifest.xml`。

开始或恢复时先获取只读快照：

```text
droid2hmos status <ANDROID_PROJECT>
```

以 CLI 返回的 `workspace`、`allowedActions`、`completion.unmet`、Preflight 检查项、`failedChecks` 和 `retry` 为机器事实。`phase` 只解释当前现场；不得创建或编辑 `.migration/state.json`。

如果 `workspace.projectPresent=false` 且 `workspace.projectCandidates` 非空，说明传入的是包装目录。改用列出的明确候选工程，不得在包装目录初始化第二套迁移工作区或 HarmonyOS 工程。

## 首次准备

运行统一预检：

```text
droid2hmos preflight <ANDROID_PROJECT> [--sdk-path <PATH>] [--timeout-ms <MS>]
```

`preflight` 由 Kernel 选择并判定检查项，可能包含：

- Android UI 技术栈支持性；
- Git 仓库、分支、`HEAD` 和用户已有改动；
- Git、Node.js、npm、Python、JDK、DevEco 和 HarmonyOS SDK（Android SDK 探测已移除，迁移不依赖 Android 编译环境）；
- AppGraph 健康检查；
- `.migration/config.json` 初始化和校验；
- Android 基线状态；
- 已有 HarmonyOS 工程复用，或在空目标中创建工程壳；
- Preflight 自身所需的基线构建和设备检查；
- `.migration/preflight-report.json` 原子生成。

这些是 Preflight 的内部门禁，不授权本 Skill 在预检后继续调度仓库级构建、测试或分析。已有 HarmonyOS 工程不得被覆盖；只校验现有工程且不允许初始化工程壳时使用 `--no-init-harmony`。

命令失败时读取 `failedChecks`、`retry` 和对应日志：

- `retry.kind=transient/bounded`：只在返回的上限内原样重试；
- `retry.kind=external`：记录为外部阻塞项并返回具体 `remediation`，不要在环境未变化时连续重跑；
- 其他失败：返回受影响能力和补救建议，不自行推断绕过方式。

不要把 `preflight` 非零退出一概解释为“迁移不能继续”。例如 HarmonyOS 设备不可用只阻止设备测试、运行态验收和依赖设备的证据采集；当 `allowedActions` 仍允许时，源码阅读、静态分析和非设备实现可以继续。反之，工程定位、配置或必要工具链缺失可能使 `allowedNonDeviceWork=false`。最终分流必须忠实反映本次 CLI 快照。

## 配置

需要显式提供 HarmonyOS 工程路径时使用：

```text
droid2hmos config init <ANDROID_PROJECT> [--harmony-project <PATH>]
droid2hmos config validate <ANDROID_PROJECT>
```

配置中只保存能够确认的路径。不得保存或猜测 `harmonyBuild`、`harmonyTest`、module、product 或 target；HarmonyOS 参数由 CLI 从真实工程配置解析。

`androidBuild`/`androidTest` 字段仅为兼容旧工作区保留：CLI 不再提供设置入口，也不再执行这些命令（Android 构建与测试能力已移除）。

## 设备状态采集

当现有 Preflight 报告缺少当前设备状态，或调用方明确需要刷新设备状态时，可运行：

```text
droid2hmos device check harmony
```

只记录设备发现、Shell 响应、目标歧义和返回的 remediation（Android 设备检测已移除，仅支持 HarmonyOS）。多个目标、认证、签名或设备离线问题进入 `externalBlockers` 或 `capabilityBlockers`，由调用方决定何时处理。本 Skill 不因设备问题暂停并要求用户作流程选择。

## 恢复

恢复时不得重新初始化已有 `ohos/`。运行：

```text
droid2hmos status <ANDROID_PROJECT>
droid2hmos config validate <ANDROID_PROJECT>
```

仅当工具链、配置、工程壳或设备环境可能变化，或 CLI 明确要求刷新 Preflight 时，重新运行 `preflight`。不要在这里检查或创建 checkpoint，也不要补跑 `analyze`、`build`、`test` 或全量回归；这些属于调用方根据当前工作单元和状态决定的后续动作。

不得处理、覆盖、提交或删除用户已有改动。

## 结构化结果

始终返回同一就绪度结构：

```json
{
  "baselineReady": true,
  "deviceReady": false,
  "externalBlockers": [],
  "capabilityBlockers": [
    {
      "capability": "device-validation",
      "check": "harmony-device",
      "reason": "no responsive target",
      "remediation": "connect or start one HarmonyOS target"
    }
  ],
  "allowedNonDeviceWork": true,
  "allowedActions": [],
  "evidence": [".migration/preflight-report.json", ".migration/progress.json"],
  "suggestedRemediation": []
}
```

字段语义：

- `baselineReady`：工程定位、迁移配置和非设备基础能力是否足以支持 CLI 明确允许的后续工作；不能仅用 Preflight 总体退出码代替；
- `deviceReady`：当前 HarmonyOS 目标是否满足设备类工作要求；
- `externalBlockers`：需要用户、账号、签名、物理设备或外部环境变化的阻塞项；
- `capabilityBlockers`：按能力说明阻塞范围，不能写成笼统的“迁移停止”；
- `allowedNonDeviceWork`：当前是否仍可继续源码阅读、静态分析或非设备实现；
- `allowedActions`：原样返回 CLI 快照中的允许动作；
- `evidence`：本次读取或生成的状态、配置和 Preflight 报告；
- `suggestedRemediation`：CLI 给出的可执行补救，不臆造成功结论。

结构化结果的 `evidence` 必须包含本次读取或初始化的 `.migration/progress.json`。

本 Skill 不推进外部状态机、不更新迁移报告、不创建 checkpoint、不调用 `complete`，也不决定定向测试或全量回归。调用方根据上述结果决定下一步。
