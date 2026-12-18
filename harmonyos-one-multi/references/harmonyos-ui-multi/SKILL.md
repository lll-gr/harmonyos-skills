---
name: harmonyos-ui-multi
license: Apache-2.0
metadata:
  version: v1.0.0
  created: "2026-10-30"
  updated: "2026-11-24"
description: 提供 HarmonyOS ArkUI 一多适配知识，用于分析或直接诊断、修复明确的局部布局问题，包括断点与响应式布局、导航挪移、留白或遮挡、安全区与软键盘、折展与悬停、横竖屏等。当前覆盖手机、折叠屏和平板，不覆盖 2in1/PC。工程扫描、批次 SPEC、完整验证和报告不由本 Skill 编排。
---

# HarmonyOS 一多 UI 知识与问题处理

## 适用范围

本 Skill 用于原生 ArkUI 页面、组件、导航、窗口和屏幕形态的局部诊断与修复，覆盖布局适配、安全区与键盘避让、折叠形态与折痕、方向与旋转、用户偏好适配、窗口形态六个领域。相机链路不在范围内——扫码 customScan、拍照、录像预览等使用相机的页面（含其横竖屏互搏、强制横屏、预览拉伸问题）交给 `harmonyos-camera-multi`；三方框架和 H5 DOM/CSS 也不在范围内。

当前设备范围是手机、折叠屏和平板。明确要求 2in1/PC 的任务应说明当前不支持，不得套用平板或超宽窗口方案冒充完成。

## 问题处理步骤

**本地流程记录**：独立诊断或修复具体工程时，若 `harmonyos-flow-record` 可用，按其说明记录分析、实际修改和结束时的局部问题结果。由外层流程调用时不另取号、不重复写；记录能力缺失不影响任务。

### 1. 明确意图与代码范围

用户要求分析时只输出诊断和建议；用户要求修复时，在明确文件范围内直接修改。只读取当前问题的目标页面、组件和直接依赖，确认目标形态、触发现象及已有断点、窗口和状态管理。目标不清楚且无法从源码定位时才补充询问，不扩展为全工程扫描。

### 2. 优先读取云端场景与方案

需要一多领域知识时，先从当前环境找到并读取 `harmonyos-knowledge-onemulti`，按其说明查询云端，不判断是否配置了启用标记，也不因本地已有答案而跳过查询。由工程级流程调用以发现问题时，先搜索并读取《原生 ArkTS 工程一多场景清单》，结合当前批次源码选择具体场景，再按该行的方案完整标题和选读条件读取正文；明确的局部问题可按“ArkUI＋现象＋源码线索”直接搜索方案，必要时补查清单，不扩大代码范围。

查询 Skill 不可用、请求失败、未命中匹配文章或必要内容缺失时，才使用下文的本地后备路径；哪部分缺失就补哪部分，不删除本地知识，也不默认同时读取两套正文。相同正文在本次任务中复用；服务连接失败后不逐页反复请求。

### 3. 核实根因并选择修改路径

核对已读取方案的现象、结构前提、根因与修法，以源码或已提供信息确认适用条件，不能仅凭症状套用整行修法。方案不足以完成当前实施，且文章关联了条件匹配的最佳实践时，再按完整标题读取实践；没有适用实践或云端仍缺少必要内容时，按本地后备路径补读，不把完整实践无条件替换进工程。云端与本地结论冲突时核对工程 SDK、源码和适用条件，修改范围仍受用户授权及已确认方案约束。

### 4. 最小修改与简单编译

分析任务给出已核实的根因和方案，不修改代码。修复任务只修改首个错误约束及其必要依赖，遵守下文的实施约束，再执行工程自带的简单编译。构建失败时依据诊断修正本次改动；涉及 API 不确定性时按下文核实官方文档。

资料与处理顺序：

```text
明确意图与目标源码
→ 云端清单/问题方案 → 内容不足且有适用关联时补读最佳实践
→ 云端读取不到的部分：本地场景索引 → 对应章节 → 必要 domain/案例/资产
→ 核实首个错误 → 分析建议或最小修改 → 修复后执行编译
```

## 本地后备路径

仅为云端未能提供的必要知识补读本地资料：先读取 [references/scenarios.md](references/scenarios.md)，结合现象和源码定位条目，再沿该行链接读取对应场景章节。需要原则、API、正反例或代码时，按下表及实施资料引用继续补读；不直接从历史根因资料选修法。

| 索引领域 | 根因—方案所在的场景文档 | 原则与 API 说明 |
|---|---|---|
| 布局适配 | [size-layout.md](references/scenarios/size-layout.md) | [domains/size-layout.md](domains/size-layout.md) |
| 安全区与键盘避让 | [avoid-area.md](references/scenarios/avoid-area.md) | [domains/avoid-area.md](domains/avoid-area.md) |
| 折叠形态与折痕 | [fold-form.md](references/scenarios/fold-form.md) | [domains/fold-form.md](domains/fold-form.md) |
| 方向与旋转 | [orientation.md](references/scenarios/orientation.md) | [domains/orientation.md](domains/orientation.md) |
| 用户偏好适配 | [global-adaptation.md](references/scenarios/global-adaptation.md) | [domains/global-adaptation.md](domains/global-adaptation.md) |
| 窗口形态 | [window-form.md](references/scenarios/window-form.md) | [domains/window-form.md](domains/window-form.md) |

本地后备资料按以下条件补读：

- 现有场景和分析无法满足用户目标、且用户需要进一步历史解释：再查 [root-causes.md](references/root-causes.md) 的命中行，保留原 ID，不从头通读；它不是默认入口。
- 需要正反例或可执行写法：打开场景实施资料栏指定的 `references/cases/` 文件和对应章节，不复制整个案例。
- 需要复用代码：查 [assets-catalog.md](references/assets-catalog.md)，只读取解决已核实根因的最小资产，先确认工程已有实现。
- 根因涉及增列、分栏、挪移或局部限宽：读 [layout-strategies.md](references/layout-strategies.md)，按内容语义选择结构。
- 需要核对目标设备尺寸：优先通过查询 Skill 读取对应设备档案；云端无法提供所需信息时再查 [device-matrix.md](references/device-matrix.md) 的相关行，说明本地快照或设计基线的限制，不用设备型号代替窗口断点。
- 需要确定方向策略：读 [window-rotation-policy.md](references/window-rotation-policy.md)，核对允许方向、系统旋转锁和窗口场景。

用户需要高保真预览时，使用 `harmonyos-hifi-multi`。本 Skill 提供预览所需的 ArkUI 布局和设备知识。

## 官方文档核实

先依据工程源码和 Skill 资料定位问题。只有 API 名称、签名、API Level 或系统行为不确定，现有知识未覆盖，或编译结果与知识冲突时，才使用 `devecocli docs search` 查找候选文档，并用 `devecocli docs read <documentId>` 读取命中文档全文。现象类问题优先全库检索，明确的 API 问题可限定 `--catalog harmonyos-references`。

搜索摘要只用于选择文档，不作为结论。官方文档核实事实，Skill 约束方案选择；API 可用性以工程 SDK 类型定义和实际编译为准，运行行为以设备证据为准。

## 实施约束

- 保留窄屏页面的信息顺序、交互、路由和业务状态。
- 按窗口或容器实际可用宽高决策，不用设备型号、物理分辨率或固定像素代替断点。
- 优先复用工程已有基础设施；不存在时才引入最小封装，禁止每页建一套窗口监听。
- 不把“居中限宽”当作所有宽屏页的默认方案；按内容语义在重复、挪移、分栏和必要缩进中选择。
- 不主动将 `NavigationMode.Stack` 改为 `Auto/Split`；只有用户明确要求，或工程已有分栏语义时才使用。
- 目标代码涉及 `Navigation` 时，按已读方案核查显式模式与默认模式，保留单栏或分栏的业务语义；云端依据不足时补读 `domains/size-layout.md` 的分栏要点。
- 修改或重排组件时保留既有 `.id()` 值，避免破坏 UI 自动化用例。

## 编译验证

修复任务收尾时，目标形态含折叠屏展开态、平板等非 phone 形态，或涉及 HAP/HAR/HSP 的目标设备声明时，先读 [module-device-types.md](references/module-device-types.md)，核对全部 HAP/HAR/HSP 的 `module.json5` 中 `module.deviceTypes`，不能只查入口 HAP。

修改后执行工程自带构建，优先使用：

```bash
devecocli build
```

只执行简单编译，不启动设备、不执行多模态测试，也不维护验证证据。构建通过只表示代码可编译，运行和视觉结果仍为未验证；未能执行构建时说明原因，不声称通过。
