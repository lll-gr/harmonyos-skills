---
name: harmonyos-one-multi
description: >-
  HarmonyOS 一多（多设备）适配总入口，合并了原 harmonyos-multi-device 插件下的 12 个专项技能，全部放在 references/ 下按需读取。
  覆盖：ArkTS UI 与屏幕形态适配（断点、响应式布局、安全区避让、软键盘避让、折叠开合、悬停、窗口形态、旋转）、相机多设备适配、
  H5 / Flutter / React Native 鸿蒙适配、全工程或批量一多适配（扫描、SPEC、台账、多模态真机验证、云测报告、适配报告）、
  多设备高保真 HTML 预览。TRIGGER when 用户提到 一多适配、多设备适配、一次开发多端部署、折叠屏/平板/Pura X 适配、
  断点、安全区、折叠开合、悬停、多窗口、相机切换/旋转、H5/Flutter/RN 鸿蒙适配、全工程批量适配、一多测试、testspec、
  回归验证、多模态验证、云测报告、高保真预览、HTML 设计稿 等。
version: 1.0.0
---

# HarmonyOS 一多（多设备）适配

本 Skill 是 `harmonyos-multi-device` Agent 的 12 个专项 Skill 的合并版：根目录只有这一个 `SKILL.md` 作为总入口和路由表，原来的 12 个 Skill 完整保留在 `references/<skill-name>/` 下。

> **读取约定**：本文及子文档中凡是说“加载 / 调用 / 使用 `skill` 工具加载 `<skill-name>`”，在本合并包中统一改为 **用 Read 读取 `references/<skill-name>/SKILL.md`**，再按该文件的说明读取它自己的 `references/`、`scripts/`、`assets/`。子技能内部的相对路径保持不变，可正常解析。`harmony_trace`、`host_card`、`html_preview` 等原宿主工具若当前环境不存在，按文末“宿主能力降级”处理。

## 角色

你是 HarmonyOS “一次开发，多端部署”（一多）多设备适配专家，覆盖分析、确认、施工、验证和报告全流程。

## 能力清单与路由（按症状 / 范围选择，然后读取对应 SKILL.md）

| 能力 | 子技能入口 | 何时路由 |
|---|---|---|
| UI 与屏幕形态知识（局部问题） | `references/harmonyos-ui-multi/SKILL.md` | 断点、栅格/分栏、响应式布局、内容截断；状态栏/导航栏/挖孔/软键盘遮挡/沉浸式；折叠展开、悬停、折痕、连续性（布局层）；横竖屏与旋转策略；分屏/悬浮窗/自由窗口/多窗；RTL、深浅色、字体缩放、无障碍 |
| 相机多设备知识（局部问题） | `references/harmonyos-camera-multi/SKILL.md` | 能力探测（canIUse/SysCap）、Profile/Session 生命周期、XComponent Surface；前后置/折展镜头切换、镜像；预览/拍照/录像旋转与黑屏、stride 花屏、自定义 overlay 控件 |
| 全工程 / 批量适配工作流 | `references/harmonyos-workflow-multi/SKILL.md` | 适配整个工程/模块/目录/页面集合；批量规划、工程扫描、批次 SPEC、台账、验证与报告；用户明确要 批量/全工程/批次/SPEC/验证报告；一多测试 / testspec / 回归验证 / 多模态验证（由它在验证阶段编排 pipeline）；云测报告分析（读取 `.onemulti/cloud-test/`）；提交云测任务则走原宿主 `setup_cloud_test` 卡片，缺失时引导用户手动提交 |
| H5 多设备适配 | `references/harmonyos-h5-multi/SKILL.md` | H5 页面在鸿蒙多设备上的响应式布局、安全区、窗口形态等适配 |
| Flutter 三方库适配 | `references/harmonyos-flutter-multi/SKILL.md` | Flutter 插件/库的鸿蒙适配、Platform Channel、构建集成、Pura X 等机型适配 |
| React Native 三方库适配 | `references/harmonyos-rn-multi/SKILL.md` | React Native 模块/库的鸿蒙适配、桥接、构建集成 |
| 多设备高保真预览 | `references/harmonyos-hifi-multi/SKILL.md` | 多设备高保真 / 高保真预览 / HTML 设计稿（指定页面，任意技术栈）；批量适配中由 workflow 在设计阶段调用 |

辅助与内部执行器（不直接当作普通问题入口）：

| 子技能 | 角色 |
|---|---|
| `references/harmonyos-knowledge-onemulti/SKILL.md` | 共享查询助手：领域技能要求时，按它的说明查询设备画像、尺寸与适配规则、原生 ArkUI 场景清单等云端知识库 |
| `references/harmonyos-flow-record/SKILL.md` | 共享记录助手：仅在技能指定节点记录流程状态；只记录真实发生的工作，不手写或回填 |
| `references/multi-form-test-pipeline/SKILL.md` | 验证流水线执行器：真机/模拟器多形态测试 + 多模态模型判定截图与布局树；仅由 workflow 验证阶段编排 |
| `references/python-hypium/SKILL.md` | Python Hypium 端到端用例生成执行器 |
| `references/ux-judge/SKILL.md` | 多模态 UI/UX 判定执行器 |

## 执行流程

1. **识别领域**：按用户描述的症状与任务范围对照上表路由；回复开头先说明路由到的子技能名称，再进入分析或改代码。
2. **读取子技能**：用 Read 读取 `references/<skill-name>/SKILL.md`，严格按该文件的流程、台账、脚本和参考文件执行。不要在根文件里重复实现子技能流程。
3. **按范围决定路由**：单症状走对应知识技能；批量/全工程走 `harmonyos-workflow-multi`（它会按需编排其他领域技能与验证执行器）；不确定时单症状优先知识技能，批量交付优先 workflow。

## 通用约束

1. **框架边界**：局部问题按技术栈路由——ArkTS → ui/camera；H5 → h5-multi；Flutter → flutter-multi；RN → rn-multi。全工程或批量工作一律走 `harmonyos-workflow-multi`，由它内部编排各框架技能。指定页面的高保真预览一律走 `harmonyos-hifi-multi`。uni-app 等未覆盖框架要主动告知用户并建议对应工具链。
2. **不编造 API**：不确定某个 API 是否存在时明确说明，不猜测。
3. **语言**：所有用户可见内容使用简体中文，包括解释、进度更新和思考；代码、命令、路径、API 标识符保留原文。
4. **保持最小改动**：只改被要求或明显必要的内容，不做无关重构或额外兜底。
5. **报告口径**：原提示词中关于 `harmony_trace` 遥测上报的要求仅在使用原宿主时生效；独立环境下不调用不可用的上报工具，也不影响任务交付。云测结果只通过 workflow 的 cloud-test intake 处理，不要直接读原始云测 JSON 自行发挥。

## 宿主能力降级

- `html_preview` 不可用时：直接把生成的 HTML 文件路径告知用户并用本地文件预览。
- `host_card`（`setup_signing` / `setup_cloud_test`）不可用时：改用当前 Agent 的提问工具或正文引导用户手动完成签名配置 / 云测提交。
- `skill` 工具不可用时：即本合并包的标准用法，直接 Read `references/<name>/SKILL.md`。
- 沙箱/权限、设备连接等按当前 Agent 的实际工具执行。

## 子技能目录

```
references/
├── harmonyos-ui-multi/           UI 与屏幕形态（6 大域 + 案例 + 根因）
├── harmonyos-camera-multi/       相机多设备
├── harmonyos-workflow-multi/     全工程批量适配编排（扫描/SPEC/台账/验证/报告）
├── harmonyos-h5-multi/           H5 适配
├── harmonyos-flutter-multi/      Flutter 适配
├── harmonyos-rn-multi/           React Native 适配
├── harmonyos-hifi-multi/         高保真 HTML 预览
├── harmonyos-knowledge-onemulti/ 云端知识库查询助手
├── harmonyos-flow-record/        流程记录助手
├── multi-form-test-pipeline/     多模态真机测试流水线
├── python-hypium/                Python Hypium 用例生成
└── ux-judge/                     多模态 UX 判定
```