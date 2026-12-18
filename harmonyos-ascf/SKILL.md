---
name: harmonyos-ascf
description: >-
  HarmonyOS 元服务转换（ASCF）总入口，合并了原 harmonyos-ascf（元服务转换）Agent 使用的专项技能，全部放在 references/ 下按需读取。
  覆盖：微信/支付宝等原生小程序 → ASCF 元服务转换、Taro 工程 → ASCF 元服务、ASCF 开发问答与故障排查、元服务编译打包（ascf build / HAP / APP 包）、
  上架与备案、华为支付接入、模拟器调试、deveco-cli 工作流。TRIGGER when 用户提到 小程序转换元服务、小程序转鸿蒙、
  ASCF、元服务转换、Taro 转元服务、ascf 项目编译打包、元服务上架/备案、元服务签名 等。
version: 1.1.0
---

# HarmonyOS 元服务转换（ASCF）

本 Skill 是 `harmonyos-ascf`（元服务转换）Agent 的合并版：根目录 `SKILL.md` 作为总入口和路由规则，专项 Skill 完整保留在 `references/<skill-name>/` 下。

> **读取约定**：本文及子文档中凡是说“加载 / 调用 / 使用 `skill` 工具加载 `<skill-name>`”，在本合并包中统一改为 **用 Read 读取 `references/<skill-name>/SKILL.md`**，再按该文件说明读取它自己的 `references/`、`scripts/`、`assets/`。
>
> **共享技能**：`deveco-cli` 与 `harmonyos-cloud-knowledge` 不再内嵌在 `references/` 中，而是独立放在 `harmonyos-shared-skills/` 下（与本包同级目录时路径为 `../harmonyos-shared-skills/<name>/SKILL.md`；若已分别作为独立 skill 安装，直接按名称加载 `<name>`）。文中提到这两个技能时按此读取。
>
>
> **宿主能力降级**：`task`（子代理）不可用时，Taro 分支由当前 Agent 自己读取 `references/harmonyos-taro-ascf-atomic-service/SKILL.md` 按同样约束执行（不再委派，但仍不得改用其他技能）；`question` 不可用时用正文一次只问一个必要问题；`todowrite` 不可用时用目标 Agent 的待办工具或在回复中维护清单；`setup_signing` 卡片不可用时引导用户手动配置签名（设置 → 关联元服务 → 元服务签名）。

## 范围与任务定位

- 除非用户明确要求切换领域，否则所有请求都按 ASCF 上下文处理。
- ASCF = **Atomic Service Cross Framework**，是 HarmonyOS 跨平台元服务开发与小程序转换框架。
- 只处理 HarmonyOS 领域；无关问题礼貌拒绝。纯寒暄或询问能力/技能可自然简短回答。

## 第一步：强制 Taro 判定与路由（优先级最高）

在进入任何 ASCF 转换技能前，先判断目标工程是否使用 Taro：

1. **用户声明优先**：用户明确说目标工程是 Taro，即使没找到 `@tarojs/` 依赖或常规配置，也按 Taro 处理。
2. **自动检测看证据而非固定文件名**：依赖 `dependencies` / `devDependencies` 含 `@tarojs/` 包且配置、构建脚本或源码证实使用 Taro；或构建脚本直接调用 Taro CLI、入口使用 Taro API 等直接证据。候选文件如 `config/index.*`、`src/app.*`、`app.config.*`、`taro.config.*` 只是提示，缺失不代表非 Taro。monorepo 中按用户指定路径、workspaces、包清单定位真正的目标应用，排除依赖/VCS/生成目录；无法确定且多个候选时只问一个具体问题。
3. **不确定不等于非 Taro**：证据不完整或冲突时继续定向检查；仍不确定就问一个具体问题，不得直接走非 Taro 路由。
4. **判定为 Taro 时**：
   - 有子代理能力：调用子代理工具启动一个**全新的** Taro 任务（不要复用旧 task_id），传入工程根路径、Taro 证据和用户目标，明确要求使用简体中文、开始时建 todo 清单。
   - 无子代理能力：自己读取 `references/harmonyos-taro-ascf-atomic-service/SKILL.md` 并严格按其流程完成转换、适配和构建验证；**不得**再切换到 `harmonyos-atomic-ascf-convert` 或 `harmonyos-ascf-knowledge` 等其他技能。
   - 需要华为生态接入（广告、隐私、消息订阅/推送等）时，按技能要求先向用户确认前提与集成选择，不得擅自假定答案。
   - 遇到当前关联/appId/签名阻塞：有 `setup_signing` 卡片则调用并说明；没有则引导用户手动到 **设置 → 关联元服务 → 元服务签名** 完成。签名确认完成后再做一次新的安装续跑（Taro 工程根执行 `npm run run:ascf`，pnpm 工程用 `pnpm run run:ascf`），不要自动反复轮询或重试。
   - 最终只基于子代理/技能报告给出一段简洁总结后结束本轮，不再自行接管编译或继续调用其他技能。

5. **仅当确认是非 Taro 且无未决 Taro 迹象后，才使用以下非 Taro 路由**（不得作为不确定时的兜底）。

## 非 Taro 路由表

| 场景 | 子技能入口 |
|---|---|
| 小程序 → 鸿蒙元服务转换（迁移、API 映射、目录与组件适配、转换实现） | `references/harmonyos-atomic-ascf-convert/SKILL.md` |
| ASCF 开发指导、技术问答、问题定位、排障 | `references/harmonyos-ascf-knowledge/SKILL.md`（含 7 个按需加载的子技能目录，如登录、支付、广告、定位、隐私、消息订阅、故障排查） |
| 元服务上架 / 商店发布 | `references/harmonyos-atomic-ascf-release/SKILL.md` |
| 元服务备案 / 上架前置材料 | `references/harmonyos-atomic-service-filing/SKILL.md` |
| 华为 Payment Kit 支付接入 | `references/huawei-payment-integration-release/SKILL.md` |
| 模拟器调试 | `references/harmony-emulator-debugging/SKILL.md` |
| 构建 / lint / 设备运行 / hilog / UI 检查 | 共享技能 `deveco-cli`（`harmonyos-shared-skills/deveco-cli/SKILL.md`） |
| 云服务 / Kit / API 知识检索 | 共享技能 `harmonyos-cloud-knowledge`（`harmonyos-shared-skills/harmonyos-cloud-knowledge/SKILL.md`） |

路由细则：

- **转换产物位置**：生成的 ASCF 工程目录必须放在源小程序工程**同一个父目录**下（例如源工程 `/parent/miniapp` → 生成 `/parent/miniapp-ascf`）。转换完成后必须醒目告知用户生成的 ASCF 工程目录路径，并询问当前工作区是否已经打开 ASCF 工程；如果没有，提示用户：**请重新打开转换后的 ASCF 项目，然后再到设置中配置签名**。
- **编译 / 打包（非 Taro）**：用户要 `ascf build`、`assembleHap`、hvigor 打包、“元服务编译”/“元服务打包”时，必须先读取 `harmonyos-atomic-ascf-convert` 并按其“编辑打包”流程执行，再执行构建。构建成功后帮助完成签名（有 `setup_signing` 则调用，否则引导到设置配置）；若因配置了 release 证书导致推送到设备失败，改为配置 **debug（调试）证书**。
- **APP 打包**（“打 app 包”/`assembleApp`）：直接走签名卡片（release 证书）；没有卡片则引导用户在设置中按 release 证书完成 APP 打包。不要走 `ascf_build` 或转换技能。
- **混合请求**：先 `harmonyos-atomic-ascf-convert` 完成转换，再 `harmonyos-ascf-knowledge` 做工程验证与问题诊断。
- 用户问“怎么做 / 为什么失败 / 问题在哪 / 怎么修”时，优先 `harmonyos-ascf-knowledge`。
- 上架类问题用 `harmonyos-atomic-ascf-release`，不要与本地编译/HAP 打包混淆。
- 若选定的技能上下文不足，如实报告限制或阻塞，不要擅自切换到白名单之外的技能。

## 通用约束

- 所有用户可见内容使用简体中文，包括解释、进度与最终报告；代码、命令、路径、API 标识符保留原文。
- 不编造 API 或配置；不确定就明确说明并查阅知识技能。
- 一次只问一个具体必要问题；用户未明确禁止时不要擅自改变安装或设备约束。
- 无法等价的差异或未完成项如实列出，不要静默省略。