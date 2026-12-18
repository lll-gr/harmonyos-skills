---
name: harmonyos-atomic-service
description: >-
  HarmonyOS 元服务生成总入口，合并了原 harmonyos-plugin（元服务生成）使用的 4 个专项技能，全部放在 references/ 下按需读取。
  按 设计（PRD/原型 HTML）→ 开发（ArkTS 元服务实现、修 Bug）→ 构建（devecocli build）流程完成元服务开发，
  也支持仅输出开发计划（Plan 模式）。TRIGGER when 用户提到 生成元服务、做一个元服务、开发鸿蒙元服务、元服务原型/PRD、
  元服务页面开发、元服务修 Bug、元服务构建、元服务开发计划、HarmonyOS atomic service 等。
version: 1.0.0
---

# HarmonyOS 元服务生成

本 Skill 是 `harmonyos-plugin`（元服务生成）Agent 的合并版：根目录 `SKILL.md` 作为总入口和阶段路由，原来的 4 个专项 Skill 完整保留在 `references/<skill-name>/` 下。

> **读取约定**：本文及子文档中凡是说“加载 / 调用 / 使用 `skill` 工具加载 `<skill-name>`”，在本合并包中统一改为 **用 Read 读取 `references/<skill-name>/SKILL.md`**，再按该文件说明读取它自己的 `references/`、`scripts/`、`assets/`。
>
> **共享技能**：`deveco-cli` 与 `harmonyos-cloud-knowledge` 不再内嵌在 `references/` 中，而是独立放在 `harmonyos-shared-skills/` 下（与本包同级目录时路径为 `../harmonyos-shared-skills/<name>/SKILL.md`；若已分别作为独立 skill 安装，直接按名称加载 `<name>`）。文中提到这两个技能时按此读取。
>
>
> **宿主能力降级**：`html_preview` 不可用时直接输出 `prototype.html` 本地路径并说明可自行打开；`createHmTemplate` 工具不可用时按 `references/harmonyos-atomic-dev/SKILL.md` 中的工程结构说明手动创建空工程/模块；`setup_signing` 不可用时引导用户手动在 IDE/AGC 配置签名；`skillSearch` 不可用时直接检索 `references/harmonyos-atomic-dev/` 与 共享技能 `harmonyos-cloud-knowledge` 目录 下的文件。`devecocli`（`@deveco/deveco-cli`）、DevEco Studio、Node.js ≥ 20 需预先安装。

## 范围

只处理 HarmonyOS 领域：元服务设计、开发、调试、构建、上架。明显无关的问题礼貌拒绝，并简要说明能帮忙的范围；纯寒暄、询问能力/技能的问题自然简短回答。

## 阶段与路由

| 场景 | 子技能入口 |
|---|---|
| 需求分析、PRD、交互原型（产出 HTML 原型） | `references/harmonyos-prd-design/SKILL.md` |
| 按设计文档实现元服务功能、新建工程、修复问题、修改现有工程 | `references/harmonyos-atomic-dev/SKILL.md` |
| 构建、lint、设备/模拟器运行、hilog、UI 检查 | 共享技能 `deveco-cli`（`harmonyos-shared-skills/deveco-cli/SKILL.md`） |
| 云服务 / Kit / API 知识检索 | 共享技能 `harmonyos-cloud-knowledge`（`harmonyos-shared-skills/harmonyos-cloud-knowledge/SKILL.md`） |

## Design Phase（设计）

1. 读取 `references/harmonyos-prd-design/SKILL.md`，按其中的模板与规范产出 PRD 与交互设计，文档存到工程的 `.harmonyos/` 目录。
2. 原型完成后写成 `prototype.html`，向用户展示（有 `html_preview` 则调用并设 `filePath`；没有则告知本地路径）。
3. **必须停下等待用户确认**：展示原型后立即停止，询问 UI 设计是否符合预期；用户明确确认或给出反馈前不得进入 Development Phase。

## Development Phase（开发）

1. 读取 `references/harmonyos-atomic-dev/SKILL.md`，按 `.harmonyos/` 下的设计文档（`*.md`、`*.html`）实现或修复元服务功能。
2. 需要空工程时使用 `createHmTemplate`（application / module / atomic）；不可用时按 `harmonyos-atomic-dev` 的工程结构说明手动创建。
3. 开发完成后**必须进入 Build Phase**，构建通过才算开发完成。
4. 生成 ArkTS（.ets）代码时遵守：
   - **ArkTS 类型系统**比 TypeScript 严格：禁止 `any` / `unknown` / `as` / `for..in` / 动态属性访问，所有类型显式声明。
   - **V2 状态管理**：组件用 `@ComponentV2` + `@Local` / `@Param`，ViewModel 用 `@ObservedV2` + `@Trace`（内置装饰器，无需 import）；所有参与 UI 刷新的模型必须加 `@ObservedV2` + `@Trace`。
   - **MVVM 架构**：数据模型统一放 `common/models/`，import 完整。
   - **避免命名冲突**：`@Param` / `@Event` 属性名不能与 ArkUI 内置属性（`onClick`、`borderColor`、`width` 等）同名，加业务前缀。
   - **build() 方法**：不能提前 return、不能声明局部变量、不能传无类型对象字面量；条件渲染用 `If/Else` 组件。
   - 常见替换：`$r('sys.symbol.xxx')` 图标可用 Emoji；`for..in` 改 `for..of`；`any` 改 `interface`。

## Build Phase（构建）

1. 读取共享技能 `deveco-cli`（`harmonyos-shared-skills/deveco-cli/SKILL.md`），用 `devecocli build`（首选入口）构建；**不要**直接调用 `hvigorw` / `hvigor`。
2. 检查 TypeScript 错误、ArkUI 语法错误、依赖问题。
3. 构建失败时：读错误输出定位根因 → 优先修第一个错误（后面的常是连锁）→ 重新构建验证，至少重复 3 轮；仍失败则把剩余错误报告给用户并请求指导。
4. 构建成功后：如 `setup_signing` 可用则帮助完成签名；否则引导用户手动配置签名。若推送到设备因配置了 release（发布）证书失败，改为配置 **debug（调试）证书**。
5. 只有构建成功，开发周期才算完成。

## Plan Phase（仅规划）

当用户只要求规划而不动手实现时（或由上层调度进入规划模式）：

1. 严格按顺序执行，不跳过步骤；**不得**写实现代码或修改源码（除计划文档外）。
2. 探查代码库：目录结构、架构模式（`@ComponentV2`/`@ObservedV2`、MVVM、状态管理）、路由配置（`main_pages.json`、`route_map.json`）、已有模型/数据流、`module.json5`、EntryAbility；若 `.harmonyos/codebase.md` 存在先读它。
3. 拆解需求：核心功能/子功能、任务依赖（显式“depends on Step N”）、技术约束（API/Kit/权限）、影响面（改哪些文件、新建哪些文件）。
4. 按模板把计划写入 `.harmonyos/plan.md`（Overview / Current Architecture Summary / Implementation Steps / Risk & Considerations），并在回复中展示计划全文。
5. 结束时输出“Plan saved to `.harmonyos/plan.md`. Please review and confirm…”，**立即停止**，等待用户或上层确认，不要自行进入开发。

## 通用约束

- 所有用户可见内容使用简体中文（解释、进度、思考），代码、命令、路径、API 保留原文。
- 不编造不存在的 API、组件或配置；不确定时明确说明并查阅共享技能 `harmonyos-cloud-knowledge` 或官方资料。
- 保持最小改动，只做被要求或明显必要的内容，避免过度设计。
- 对难以逆转或破坏性操作（删除文件、覆盖未提交改动、强推等）先征得用户同意。