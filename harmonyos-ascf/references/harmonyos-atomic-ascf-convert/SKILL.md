---
name: harmonyos-atomic-ascf-convert
description: >-
  使用 @atomicservice/ascf-toolkit（ASCF CLI）的 `ascf generate`、`ascf convert` 生成并转换工程，使用 DevEco CLI 的 `devecocli build clean`、`devecocli build` 构建，使用 `devecocli run` 构建安装运行；将微信、支付宝等原生小程序迁移为鸿蒙 ASCF 元服务工程；Taro 源码工程及其生成的 ASCF 工程必须优先调用 harmonyos-taro-ascf-atomic-service，本技能不承载 Taro 转换流程；解析 `__ascfConvertReport` 处理不兼容 API；在 ASCF 工程根完成闭环验证与工作区/DevEco 集成。**命中**：用户讨论或排错「元服务/ASCF 编译、编译失败、编译报错、构建、打包、出 HAP、hap、hap包、assemble、hvigor/DevEco 构建 ASCF、命令行编译、CLI 编译、推送真机前的 build、devecocli build 报错、devecocli run 失败」等与**ASCF Toolkit 链路**相关的编译打包——即使未明说 convert，只要工程上下文是小程序转的 ASCF / 已有 `ascf/`，优先本 skill。适用：迁移到元服务、跑 convert/build、对照转换报告修代码、AscfToolkit 配置、与 DevEco 联用。**编译前**：须在 **ASCF 工程根**检测 **`build-profile.json5` → `app.signingConfigs`** 是否已为**有效应用签名**；未就绪须**醒目**引导 插件**HarmonyOS Developer Suite**「应用签名」补全后再执行 **`devecocli build`**（**禁止**静默跳过检测）。ASCF 工程**完整绝对路径不得含中文**（CLI 限制）。**转换链路须醒目提示元服务备案**（[元服务备案](https://developer.huawei.com/consumer/cn/doc/atomic-guides/atomic-service-filing)），并联 `@harmonyos-atomic-service-filing` 备材料。
version: 1.3.12
---

# Atomic ASCF Convert（小程序转ASCF元服务技能）

## 工程类型分流（执行前先判断）

本技能负责微信、支付宝等原生小程序的 ASCF Toolkit 转换、报告适配与构建。**Taro 工程由独立技能 `harmonyos-taro-ascf-atomic-service` 负责，优先级高于本技能的通用 ASCF 构建命中规则。**

1. 检查用户指定源工程的 `package.json` 与构建配置，结合 `@tarojs/taro`、`@tarojs/cli`、`@tarojs/plugin-platform-ascf` 等依赖识别 Taro；不要仅凭通用的 `config/index.ts` 文件名判断。
2. 确认属于 Taro 源码工程，或已有 ASCF 工程由 Taro 构建生成时，必须调用并阅读 [harmonyos-taro-ascf-atomic-service](../harmonyos-taro-ascf-atomic-service/SKILL.md)，由该技能接管转换、构建、排障及华为生态能力接入。即使 Taro 输出目录包含微信/支付宝小程序特征，仍按 Taro 路由。
3. 完成路由后，不继续套用本技能的 `ascf convert` 或转换产物修改流程；不得对 Taro 源码执行 `ascf convert -i`，不得将 Taro 生成的 `ascf/ascf_src` 当作业务源码修复。具体执行步骤仅维护在独立技能中。
4. 若独立技能无法通过技能工具加载，读取上方相对路径的 `SKILL.md`；若文件也不可用，说明缺失并请求恢复该技能，不回退为原生小程序转换。

## 编译与打包意图路由

完成上面的工程类型分流后，若当前上下文已确认是本技能负责的非 Taro ASCF 工程，用户说「帮我编译」「帮我构建」「构建打包」「打包」「生成 HAP」即进入**阶段三：编译、打包与手机调试**，无需用户再次指定 ASCF、DevEco CLI 或阶段编号。

- **仅编译 / 构建 / 打包**：直接阅读阶段三和 共享技能 `deveco-cli`（`harmonyos-shared-skills/deveco-cli/SKILL.md`），完成环境、工程路径和签名检查后，通过终端命令工具执行 `devecocli build`。不重新执行阶段一的 `generate` / `convert`，也不因用户未要求转换而绕过本技能。用户未要求安装或运行时，完成构建与产物核对即结束，不进入设备操作。
- **工程根定位**：使用用户指定或当前工作区中已确认的 ASCF 工程根，核对 `AppScope/app.json5`、`build-profile.json5`、`hvigorfile.ts` 与 `ascf/`；该目录等同于下文的 `-o`。已有工程无需提供历史转换命令。存在多个候选且上下文不能确定时先确认目标，不能在小程序源目录或 `ascf/ascf_src` 中构建。
- **工具选择**：本流程禁止调用旧 `ascf_build` 工具或执行 `ascf build`，首次构建、修复后重试和清理均适用。`ascf_build` 不是 `devecocli build` 的工具别名；即使底层都调用 Hvigor，也不能互相替代。DevEco CLI 缺失或执行失败时，按 `deveco-cli` 技能诊断并保留原始错误，不回退到旧构建入口。

## 技能简介

为开发者提供一套可直接执行的接入路径：把**小程序**（**微信、支付宝**等原生小程序平台；Taro 工程按上文分流至独立技能）转为 **ASCF 元服务**工程；转换产物中的 **`__ascfConvertReport`** 列出不兼容 API 与适配线索，**应优先结合官方/接口文档**再改代码——避免脱离文档「硬改」。**对 Agent 而言**：用户说「转成 ASCF / 帮我转 ASCF」等意图时，**默认交付物不是「只跑完 convert」**，而是**持续执行**至 **报告驱动适配 + 在 `-o` 工程根 `devecocli build` 编译通过**（或当前环境确实无法继续，例如缺权限、用户明确只要 convert）；装机与真机验证在用户需要时再续接。流程还覆盖编译打包、可选推送到已连接真机并联调，形成**从转换到可构建（及可选真机）**的闭环。在已确认是 **ASCF 元服务工程**的上下文中，可按当前模块与端能力约束，给出可编译、可落地的端侧示例代码。

当用户的目标不仅是“ASCF 元服务转换”，还包括**上架元服务**（发布/上架到元服务相关渠道）时，应**主动提醒**：请提前按 `@harmonyos-atomic-service-filing` 技能中的清单完成**备案/上架前置准备**（如主体与资质、类目与内容合规、隐私与权限材料、必要的资料与截图等）。这些事项往往有审核与时间窗口，建议在 `ascf convert` 之前就并行推进，避免转换完成后卡在上架流程。**转换场景下须醒目提醒用户关注元服务备案**（官方说明：[元服务备案](https://developer.huawei.com/consumer/cn/doc/atomic-guides/atomic-service-filing)），并联动 `@harmonyos-atomic-service-filing` SKILL 及时准备**备案材料**

**覆盖能力：**

- **工程转换**：将**小程序工程**（微信/支付宝等）转为**鸿蒙元服务（ASCF）**工程（先用 **`ascf generate`** 在目标根生成壳工程，再 **`ascf convert`** 产出/合并 **`ascf/`**，见下文「标准工作流」阶段一）。
- **报告驱动适配**：解析 **`__ascfConvertReport`** 中的条目，根据接口文档（如存在）按条目改代码或替换不兼容接口。
- **构建与真机调试**：在 **ASCF 工程根**执行 **`devecocli build`** 做编译验证（**编译前须按 `build-profile.json5` 检测应用签名**，见下文）；Agent 默认同轮持续至编过或遇阻塞；将 **HAP** 安装到已连接设备并按用户意图续接联调。

**支持的小程序平台：**

- **微信小程序**：典型特征 `app.json`、`project.config.json`、`miniprogramRoot` 等
- **支付宝小程序**：典型特征 `app.json`、`mini.project.json` 等
- 其他遵循类似小程序规范的平台（以 `ascf convert` 实际支持为准）

> **Taro 例外**：Taro 是框架源码工程，典型特征为 `package.json` 中存在 `@tarojs/taro`、`@tarojs/cli` 或 `@tarojs/plugin-platform-ascf` 等依赖，以及 `config/index.js`、`config/index.ts`、`src/app.tsx` / `src/app.vue` 等工程结构；不属于上述 `ascf convert` 输入平台。命中 Taro 特征时，按上文工程类型分流，必须调用 [harmonyos-taro-ascf-atomic-service](../harmonyos-taro-ascf-atomic-service/SKILL.md)。

## 使用场景摘要

1. **一次性迁移**：已有小程序仓库，要在本地生成可打开的 ASCF 工程并继续开发。
2. **迭代迁移**：每次改完小程序侧逻辑后重新 `convert`，再根据报告处理新增不兼容项。
3. **闭环验证**：转换 → 报告清零或接受范围 → DevEco 打开工程 → 命令行或 IDE 构建 → 真机安装验证。
4. **Agent 协作**：由 Agent 在 **`ascf convert` 成功后不中断**，根据 **`__ascfConvertReport`**（如 `index.html`）逐项修改 `ascf_src` 及关联配置，并**主动执行 `devecocli build`** 做编译验证、按报错迭代修复，直至构建通过或遇须用户介入的阻塞（签名、设备、**HarmonyOS Developer Suite 插件**内「应用签名」等须用户本人点击完成的步骤等）。

## 构建入口

`ascf generate`、`ascf convert` 的生成和转换流程保持不变。转换完成后，在 `-o` 指向的 ASCF 工程根执行 `devecocli build`；需要清理时先执行 `devecocli build clean`。需要安装 HAP 时，按工程实际模块使用 `--modules <模块名>` 选择模块构建，并核对本次生成的 signed HAP；不要将 product 级 `.app` 用于 HDC 安装。构建环境、product、模块和构建模式参数参照 共享技能 `deveco-cli`（`harmonyos-shared-skills/deveco-cli/SKILL.md`）。调用模拟器调试等辅助技能时，ASCF 编译也遵循本节入口，设备选择和定向 HDC 安装仍按本文流程执行。

## 环境前提（必须先满足）

1. **DevEco Studio** 可正常启动（用于打开工程、调试与部分图形化能力）。
2. 小程序工程根目录（微信/支付宝等平台）已执行 **`npm install`**（依赖完整，便于转换与后续构建）。
3. 全局安装 ASCF CLI：**`npm install @atomicservice/ascf-toolkit -g`**，终端中可执行 **`ascf`**。
4. **应用签名（编译前检测，硬性）**：**在每一次执行 `devecocli build` / `devecocli build clean` / `devecocli run --device {deviceId}`（或等价 DevEco CLI 编译）之前**，Agent **必须**在 **`-o` 工程根**读取 **`build-profile.json5` → `app.signingConfigs`**，判断是否为**可用的应用签名配置**（例如非空、当前工程实际参与构建的签名项已含证书 / Profile 或工具链要求的 `material` / `storeFile` 等字段且引用有效；**以工程实际结构与后续 `devecocli build` 报错为准**）。**若未检测到有效配置**：须在对话中 **醒目说明**，优先使用 \`setup_signing\` 工具帮助用户完成签名配置；若工具不可用，再引导用户在 **HarmonyOS Developer Suite 插件**（见下条）右上角 **「设置 —— 关联元服务 —— 元服务签名」** 完成调试证书签名（**勿**说成或暗示为 DevEco Studio 内置菜单），**原则上应先完成签名配置再执行编译**；**禁止**对缺签名情况不做提醒就执行 **`devecocli build`**。**向真机推送 / 安装 HAP**（如 **`devecocli run --device {deviceId}`**、`hdc install`）**同样必须有效签名**；亦可按官方规范**手动签名**（证书、`build-profile.json5` 等与团队一致）。
5. **HarmonyOS Developer Suite 插件（术语约定，必读）**：本技能中凡出现 **「设置 —— 关联元服务 —— 元服务签名」**、**「插件右上角」**、**「签名」**，均特指 **HarmonyOS Developer Suite 插件**内的配置与能力，**不是** DevEco Studio 的插件或同名菜单；引导用户时**必须写清 HarmonyOS Developer Suite**，避免 Agent 或用户误去 DevEco 内寻找。
6. **构建环境与设备检测**：构建前按 共享技能 `deveco-cli`（`harmonyos-shared-skills/deveco-cli/SKILL.md`） 的安装与环境检查流程确认 `devecocli` 可用。安装前用 `hdc list targets` 确认目标；多设备时先让用户选择并保存完整 `deviceId`，`devecocli run` 必须传入 `--device {deviceId}`。

若 `ascf` 不可用，先检查 Node/npm 版本与全局安装路径（PATH）。

## 标准工作流

小程序转换成 **ASCF 元服务**时，按下面阶段逐项核对。**Agent 须连贯执行阶段二（报告与适配）与阶段三的 `devecocli build` 验证**，勿将「转换完成」等同于任务结束。**具体命令、可复制示例与场景化清单**见 [examples.md](examples.md)；**CLI 语义、配置文件信息、官方文档链接与排错**见 [reference.md](reference.md)。

### 阶段一：源工程与目标 ASCF 工程

**根目录约定（必读）**：`-i` 仅为**小程序源工程**；`ascf convert` 完成后，**后续所有 IDE 编辑、报告适配、终端 `cd`、以及阶段三的编译 / 打包 / 装机命令，一律以 `-o` 的 ASCF 工程根为「当前工程」**——**不要**在仅打开小程序仓库、或未把 **`-o`** 与当前编辑上下文对齐的情况下，误以为仍在「原工程」里改代码或执行 `devecocli build`。**将 `-o` 加入编辑器工作区**见**阶段二第 5 步**：该步为**用户在当前 IDE 上手动完成**添加到工作区的操作指引；**不要**依赖 Agent 通过通用 IDE CLI「自动加入工作区」（跨环境不可靠）。
**路径字符集（必读）**：当前 **ASCF CLI** 对**工程所在完整路径**（从盘符/根到 ASCF 工程根的**每一级父目录名**）存在限制：**路径中不得出现中文字符**（及同类易触发工具链路径编码问题的字符）；否则 **`ascf generate` / `ascf convert` / `devecocli build` / `devecocli run --device {deviceId}`** 等命令行步骤**极易直接失败**。准备 **`-o` / `<ASCF工程根>`** 时即应选用**纯英文/ASCII 路径**（例如 `D:\work\myapp-ascf`）；若用户既有路径已含中文，须在执行任何 ASCF 工程编译类命令**之前**醒目说明原因并引导将工程迁到不含中文的路径（复制或重建壳工程后再 `convert`），**勿**在已知中文路径下反复尝试 **`devecocli build`** / **`devecocli run --device {deviceId}`** 并误判为业务或签名问题。

1. **确认源工程为小程序**  
   核对平台特征文件：
   - **微信小程序**：`app.json`、`project.config.json`（或 `project.private.config.json`）、`miniprogramRoot` 等
   - **支付宝小程序**：`app.json`、`mini.project.json` 等  
   若小程序根**不是** Git 仓库根，**`-i` 必须指向**含 `app.json` 的那一层真实根目录。

2. **新建 / 准备目标 ASCF 工程根（`ascf convert` 前不可省略）**  
   在小程序所在**父目录**准备 ASCF 工程根目录（常用命名：`<小程序目录名>-ascf`），该目录即后续 **`ascf generate`** 与 **`ascf convert -o`** 的同一目标路径。  
   在 **CMD**（或 **PowerShell**）中执行 **`ascf generate`** 在该路径生成标准 ASCF 壳工程（**勿**再依赖复制技能包内 `references/ascf-empty-project`）。**`<ASCF工程根>` 的完整绝对路径不得含中文字符**（与上文「路径字符集」一致）；占位符替换为实际目录前应先核对整条路径。  
   **参数说明**如下表；**下表及紧随其后的 `cmd` 示例为本技能采用的默认写法**（Agent 可复制该命令行，仅替换末尾 `<ASCF工程根>` 为实际路径）。其中 **`--appId`**、**`--deviceTypes`** 的默认值与示例命令一致；正式元服务/上架前须将 **`--appId`** 换为真实元服务ID(纯数字组成)，并按需调整 **`--deviceTypes`**（如 `tablet`、`phone,tablet`）。未列出的行为以 **`ascf generate --help`** 为准。**命令行最后一个参数**为 ASCF 工程根目录（`<ASCF工程根>` 为占位符）。  

   | 参数 | 取值 / 示例 | 含义 |
   |------|----------------|------|
   | `--tid` | 默认 `HelloASCF`；亦可用 `ASCFDemos` 等 | 模板 id |
   | `--appId` | **默认** `1111111111111111111`（占位）；上线前改为真实元服务 id | 元服务 appId |
   | `--appName` | 默认 `x`；按实际填写 | 元服务名称 |
   | `--appDesc` | 默认 `x`；按实际填写 | 元服务描述 |
   | `--appNameEn` | 默认 `x`；按实际填写 | 元服务英文名称 |
   | `--appDescEn` | 默认 `x`；按实际填写 | 元服务英文描述 |
   | `--deviceTypes` | **默认** `phone`；亦可 `tablet`、`phone,tablet` | 设备类型 |

   ```cmd
   ascf generate --tid HelloASCF --appId 1111111111111111111 --appName x --appDesc x --appNameEn x --appDescEn x --deviceTypes phone <ASCF工程根>
   ```

   `generate` 完成后，在 **`<ASCF工程根>`** 应能看到壳工程特征（至少含 **`AppScope/app.json5`**、根目录 **`hvigorfile.ts`**，以及 **`ascf/`** 等）。若缺失则说明路径错或 CLI 报错未处理。**禁止**在未通过 `generate`（或用户明确提供的**已可用 ASCF 壳工程**）准备的目录上直接执行 `convert`。端到端示例见 [examples.md](examples.md#example-weixindemo-to-weixindemo-ascf)。

3. **执行小程序 → ASCF 转换**  
   使用 **`ascf convert -i <小程序根> -o <ASCF 工程根>`**，勿混淆 **`-i`**（小程序）与 **`-o`**（上一步 `generate` 得到的 ASCF 根）。  
   **`ascf/` 目录约定**：`generate` 会在工程根下生成一份初始 **`ascf/`**；`convert` 的产物应以**小程序转换结果**为准。若 `convert` 未完整覆盖壳工程里旧的 **`ascf/`**（或出现结构不一致），在**已备份**前提下，用 **`convert` 完成后得到的 `ascf/` 整目录替换**工程根下原有的 **`ascf/`**，再核对 `ascf/ascf_src` 与 `__ascfConvertReport` 等。转换完成后，`-o` 下应存在符合预期的 **`ascf/`**（含 `ascf_src`、报告等）。

4. **ASCF 转换工程检验（必做）**  
   在 `<ASCF 工程根>`（即 `-o` 目录）下同时满足两类“落盘结果”，才算目录准备与转换闭环完成：  
   - **壳工程已由 `generate` 就绪**：至少含 `AppScope/app.json5`、根目录 `hvigorfile.ts`（与 CLI 版本一致即可）。  
   - **转换产物已就位**：`ascf/` 下为 **`convert` 结果**（含 `ascf_src` 与 `__ascfConvertReport` 等）；若做过整目录替换，以替换后的 `ascf/` 为准。  
   - **配置文件快速核对（`app.json` / `tabBar`）**：打开 **`ascf/ascf_src/app.json`**，若根级存在 **`tabBar`** 且其中**未**配置 **`color`**，应补上一项 **`"color": "#999999"`**（未选中态标签文字色常用缺省值），再进入阶段二/三；字段含义与是否必填以官方 ASCF `app.json` 说明及 [reference.md](reference.md#ascf-app-json) 为准。  

   至此，**开发与构建的权威根目录**已从「小程序 `-i`」切换到本 **ASCF 工程根**；进入阶段二后，默认所有「打开工程 / 改文件 / 跑命令」均指该目录。

### 阶段二：工程导入、转换报告与接口适配

> **阶段划分**：**阶段一**负责 `generate` / `convert` 与落盘检验（**不依赖**用户是否已打开 IDE）。**阶段二**首项「工程导入」= **用户在本机**把 **`-o`** 加入 **Cursor / VS Code / trae** 工作区打开该根目录——**仅为操作指引与提醒**。Agent 在用户已提供 **`-o` 绝对路径`** 时仍可通过终端 `cd`、直读文件继续 **`devecocli build`** 与部分报告处理，但**强烈建议**在交付说明中**醒目提示**用户先手动完成第 5 步，避免只在小程序仓库里找 **`ascf_src`** 或改错路径。

5. **将 ASCF 工程加入 IDE 工作区（须用户手动；操作指引）**  
   当 **`ascf generate` / `ascf convert` 已在终端跑完**且阶段一第 4 步检验通过时，请**自行**在本机使用的编辑器 / IDE 中完成「工程导入」：  
   - **Cursor / VS Code / trae**：菜单 **文件 → 将文件夹添加到工作区…**（或等价入口），选中 **`-o` 的 ASCF 工程根目录**（即与 `ascf convert -o` 一致的路径）。  
   - **DevEco Studio**：**文件 → 打开…**（或欢迎页「打开项目」），选择同一 **`-o`** 根目录。  
   **Agent 交付话术（建议原样或等价提醒）**：「**转换已完成**；请先将 **ASCF 工程根（`-o`）** **手动**添加到当前编辑器工作区（或用 DevEco 打开该文件夹），再继续查看 **`__ascfConvertReport`**、对照修改 **`ascf_src`**。」  
   **注意**：若工作区里**仍只有**小程序 **`-i` 仓库**而未包含 **`-o`**，极易在源码树中找不到 **`ascf/ascf_src`** 或在错误目录改文件；完成第 5 步后，阶段二、三的浏览与修改均以 **`-o` 为根**（小程序源仅作再次 `convert` 时的输入）。

6. **报告驱动，文档先于改码**  
   在 IDE 工作区中，打开 **`ascf/ascf_src/__ascfConvertReport/index.html`**（可用浏览器或 IDE 内置预览），按条目在 **`ascf_src`** 及关联配置中处理不兼容 API / 语法 / 组件；**先查阅官方或接口文档**再落笔改代码。重新执行 `convert` 前做好**备份**，并清楚**覆盖范围**。  
   **（给 Agent）快速抓报告**：可先读同源数据 **`ascf/ascf_src/__ascfConvertReport/js/data.js`**（内嵌一份 `transforms` 等信息的 JSON；工程内相对路径**统一写正斜杠**，与 macOS / Windows 无关）。本技能附带脚本 **[scripts/summarize-ascf-convert-report.mjs](scripts/summarize-ascf-convert-report.mjs)**：对 **ASCF 工程根（`-o`）** 或 **`data.js` 绝对路径**运行，默认只列出 **`status === 3`** 的待关注文件（与常见报告分类一致；若 CLI 升级后枚举变化，以 UI 为准），可用 `--all-status` / `--status=N` / `--json` 调整。  
   **终端里传入的 `-o` / `data.js`（跨系统）**：路径**始终用双引号**包起来（尤其含空格时）；**Windows 与 macOS 均推荐 `盘符:/目录/...` 形式（正斜杠）**，`node` 与本脚本所用 `path`/`fs` 均正确识别。**勿**在未加引号、未转义时把 `\` 直接贴在命令里（cmd / PowerShell 对 `\` 处理不同，易截断或被当转义）。在含本 skill 的仓库根执行（将 `"<ASCF_ROOT>"` 换成用户 **`-o` 的绝对路径**，例如 macOS：`"/Users/me/my-ascf"`，Windows：`"C:/Users/me/my-ascf"`）：  
   `node skills/harmonyos-atomic-ascf-convert/scripts/summarize-ascf-convert-report.mjs "<ASCF_ROOT>"`  
   `node skills/harmonyos-atomic-ascf-convert/scripts/summarize-ascf-convert-report.mjs --json "<ASCF_ROOT>"`  
   若无法引用仓库内脚本，可用同等思路对 `data.js` 做「从首 `{` 至末 `}` 截取后 `JSON.parse`」，再遍历 `transforms` 中目标 `status` 的 `components`（`name` / `attrs` / `doc`）；读文件时同样用 **Node `fs` + 上述引号规则** 传入绝对路径，勿混用未转义反斜杠。

7. **转换与报告处理完成后：签名配置核对（与编译前检测一致）**  
   在 **`devecocli build` 之前**（阶段三会再次强调），在 **ASCF 工程根**（`-o`）打开 **`build-profile.json5`**，核对 **`app.signingConfigs`** 是否已为**可用的应用签名配置**（判定标准与环境前提第 4 条一致）。**若不可用**：优先使用 \`setup_signing\` 工具帮助用户完成签名配置；若工具不可用，再**醒目提醒**用户在 **HarmonyOS Developer Suite 插件**「**设置 —— 关联元服务 —— 元服务签名**」完成调试证书签名（**勿**引导为 DevEco 内同名路径），**再进入编译**；装机前仍须按阶段三第 9～10 步核对 **`bundleName`** 与 **`signingConfigs`**。

### 阶段三：编译、打包与手机调试

**入口约束**：仅编译 / 构建打包请求按上文「编译与打包意图路由」直接进入本阶段；已有 ASCF 工程根即下文 `-o`。必须优先通过终端命令工具执行 DevEco CLI，兜底方案调用 `ascf_build`，不以 `ascf build` 替代。

以下步骤中的 **`devecocli build`**、**`devecocli build clean`**、**`devecocli run --device {deviceId}`**、以及所核对的 **`AppScope/app.json5`** / **`build-profile.json5`**，均指 **阶段一 `-o` 新建并已 `convert` 的 ASCF 工程根**下的文件与终端工作目录；**不要**在小程序 **`-i`** 根目录执行这些命令或查找上述配置文件。

**编译前签名检测（策略硬性，与路径检测并列）**：在执行 **`devecocli build`**、**`devecocli build clean`**、**`devecocli run --device {deviceId}`**（或同等 DevEco CLI 编译/装机命令）**之前**，Agent **必须**在 **ASCF 工程根**读取 **`build-profile.json5`**，按 **环境前提第 4 条**检查 **`app.signingConfigs`** 是否已为**可用的应用签名配置**。**若未检测到有效配置**：须优先使用 \`setup_signing\` 工具帮助用户完成签名配置；若工具不可用，再在回复中给出 **HarmonyOS Developer Suite**插件「**设置 —— 关联元服务 —— 元服务签名**」指引并说明**应先完成签名再编译**；**禁止**缄口不响直接 **`devecocli build`**。若检测通过但 **`devecocli build`** 仍报签名类错误，以 **CLI 原文**迭代（补 Profile、路径、口令等）。

**编译前路径检测（反馈限制，硬性）**：在执行 **`devecocli build`**、**`devecocli build clean`**、**`devecocli run --device {deviceId}`** 或任何等同的 **DevEco CLI 编译 / 装机**步骤**之前**，Agent **必须**根据当前将使用的 **ASCF 工程根绝对路径**（含所有上级目录名）判断是否含**中文字符**（实现上可检测是否含常见表意文字 Unicode 区间，如 `\u4E00`–`\u9FFF` 等，与工具实际报错以 CLI 为准）。**若路径含中文**：**不得**直接执行上述命令并假装是代码或签名问题；须向用户**醒目告警**——说明当前 ASCF CLI 对路径的限制、命令行**几乎必然失败**，并给出可执行Remediation：**将工程整目录迁移或复制到不含中文的全英文路径**，在该新根下重新确认 `generate`/`convert` 状态（必要时在新路径重新 **`ascf generate`** + **`ascf convert`**）后再执行 **`devecocli build`** / **`devecocli run --device {deviceId}`**。

**`bundleName` 实时重读（硬性）**：**每一次**执行推包 / 编译 / 装机 / 启动（`devecocli build`、`devecocli build clean`、`devecocli run --device {deviceId}`、`hdc file send`、`bm install`、`aa force-stop`、`aa start` 等）等涉及 **`bundleName`** 的操作**之前**，Agent **必须**在 **ASCF 工程根**（`-o`）**重新读取一次最新的 `AppScope/app.json5` → `app.bundleName`**（顺带核对 `bundleType` 与第 9 步的 `signingConfigs`），**禁止**沿用本轮会话早先读取的值、上下文记忆或上一轮构建时缓存的旧值——工程可能在会话中途被用户或工具链改过包名（如重新 `ascf generate`、换元服务 ID、修正占位符、**重新签名或关联元服务**）。**签名是最易踩坑的场景**：`setup_signing` 工具或 HarmonyOS Developer Suite「关联元服务」在完成 / 更新签名时，会按证书 / Profile 所绑定云端元服务的包名**改写 `app.json5` 中的 `bundleName`**（与工程旧包名不同），因此**签名成功后、再次 `devecocli build` 与装机前必须重读**，禁止沿用签名前读到的包名去 `devecocli run --device {deviceId}` / `aa start`。若重读值与先前使用值不一致，以**本次重读结果**为准执行后续命令，并向用户简短说明包名已变化。**同一会话内多次编译 / 装机也须每次重读**，不得以「刚核对过」为由跳过。

8. **编译 / 打包验证（Agent 默认须做）**  
   **须已按上文完成「编译前签名检测」**（缺签名时须已对用户 **醒目提醒** 并引导 **HarmonyOS Developer Suite** 完成调试证书签名，**原则上**签名就绪后再编）。在 **ASCF 工程根**下执行 **`devecocli build`**（或文档等价命令）验证工程能否编过；**不要**在仅完成 `convert` 或报告未处理时即结束任务。若 **`devecocli build`** 报签名或 Profile 类错误，以 **CLI 输出**为准继续排查（常与 **`build-profile.json5`、`signingConfigs`** 不一致有关）。

9. **推送到真机 / 安装 HAP 之前**  
   在 **ASCF 工程根**下执行 **`devecocli run --device {deviceId}`** 或使用 **`hdc install`** 等**装机**步骤前，须已在**该 ASCF 工程**侧完成应用签名；签名方式**首选推荐**为使用 \`setup_signing\` 工具直接完成调试证书签名；若工具不可用，再引导用户在 **HarmonyOS Developer Suite 插件**右上角进入 **「设置 —— 关联元服务 —— 元服务签名」** 完成调试证书签名（**勿**与 DevEco Studio 内签名入口混为一谈）。并**重新读取**（路径均相对 **ASCF 工程根**，勿沿用早先读取的旧值；**签名 / 关联元服务刚完成时尤其必须重读**——签名会按证书所绑定元服务的包名改写 `app.json5` 的 `bundleName`，沿用签名前旧值会导致安装 / 启动的包名与实际不一致）：
   - **`AppScope/app.json5`**：`bundleName` 为 **`com.atomicservice.<元服务ID>`**，且 **`<元服务ID>` 为数字串**（非模板占位符）； 
   - **`build-profile.json5`**：**`app.signingConfigs`** 不得为空数组，须含实际签名配置，且与 DevEco 自动/手动签名一致。

10. **连接设备与装机**  
    用 **`hdc list targets`** 确认设备，去掉空行与 `[Empty]` 后分组：以 **`127.0.0.1:`** 开头的行为**模拟器候选**，其余行为**真机候选**。优先按真机候选数处理：
    - **0 台真机、至少 1 台模拟器**：不得停止，也不得把模拟器当作真机执行 `devecocli run --device {deviceId}`；必须联动 **[`harmony-emulator-debugging`](../harmony-emulator-debugging/SKILL.md)**，将当前 ASCF 工程根交给该 Skill，完整执行其中的模拟器选择、ASCF 编包、定向推包、安装和启动流程。若有多台模拟器，由该 Skill 使用 ACP `question` 完成消歧，本 Skill 不重复实现或代选。
    - **真机与模拟器均为 0 台**：停止装机并说明当前没有已连接的 HDC 设备，主动提示用户链接真机设备到本地；若用户指定说启动本地模拟器，再联动 `harmony-emulator-debugging` 按其 Emulator CLI 流程检测或拉起。
    - **1 台真机**：保存该真机的完整 target 为 `deviceId`，可在 **ASCF 工程根**（`-o`）执行 **`devecocli build clean`** 后执行 **`devecocli run --device {deviceId}`**。
    - **2 台及以上真机（硬性）**：必须调用 **ACP `question` tool_call** 展示全部真机候选并让用户单选，**禁止 Agent 代选，也禁止只发普通文字问题代替可用的 `question` 工具**。`questions` 中只需一题，`header` 可写「选择真机」；每个 `options[]` 项用完整 target 作为 `label`，并在 `description` 说明将向该设备安装 HAP。用户选择后，将返回项对应的完整 target 记为本轮装机的 **`deviceId`**，后续所有 HDC 命令均须使用 **`hdc -t {deviceId}`**，不得重新猜测、截断或切换设备。用户取消选择则停止装机；仅在宿主确实没有 `question` 工具时，才退化为列出编号和完整 target、等待用户下一条消息明确选择。

    **多真机时禁止执行未指定 `--device` 的 `devecocli run`**。本流程保留定向 HDC 安装：在 **ASCF 工程根**执行 **`devecocli build clean`**、**`devecocli build`** 只生成 signed HAP，再按 [examples.md「场景 5」](examples.md#ascf-device-install) 的定向 HDC 流程**重新读取** `bundleName`（含 `aa start` 前，见阶段三「`bundleName` 实时重读」）、`abilityName`、定位 `hapPath`，并使用已保存的 **`deviceId`** 推包、安装、启动。任一步失败即停止并返回原始输出。**装机**依赖第 8 步；仅验证编译时勿与装机流程混用。

**速览清单**（详尽版见 [examples.md](examples.md)）：小程序根已 `npm install` → **`ascf generate`** 已在 `-o` 生成壳工程 → **`ascf convert`** 路径正确且 **`ascf/`** 以转换结果为准（必要时整目录替换）→ **用户已手动将 `-o`（ASCF 根）加入编辑器工作区或 DevEco 打开该目录** → 已打开报告并依文档适配 → **`build-profile.json5`：编译前已检测 `app.signingConfigs` 有效**；否则先 **HarmonyOS Developer Suite**「应用签名」→ **ASCF 工程完整绝对路径无中文字符**（否则先迁英文路径再 build）→ 在 **ASCF 工程根**执行 **`devecocli build` 直至编过** →（若装机）**每次操作前已重读最新 `bundleName` / `signingConfigs`** → 仅模拟器时联动 `harmony-emulator-debugging`；单真机 **`devecocli run --device {deviceId}`**；多真机经 ACP `question` 选定 `deviceId` 后执行 **`devecocli build` + `hdc -t {deviceId}`**。

## Agent 行为约束

### 待办清单（todo-list）展示（面向用户，硬性）

上文「标准工作流」按 **阶段一 / 阶段二 / 阶段三** 组织，供 Agent **内部**理解与连贯执行；**不要**把该分阶段编号原样暴露给用户。

在**流式返回**中带 **todo-list / 待办清单**时：

- 待办条目使用**连续阿拉伯数字**：`1.`、`2.`、`3.` …，每条一句话说明**具体动作**（如「执行 `ascf convert`」「处理转换报告阻塞项」「在 ASCF 工程根执行 `devecocli build`」）。
- **签名校验与元服务备案须合并为一条待办（硬性）**：**不得**将「核对 / 补全应用签名」（`build-profile.json5` → `app.signingConfigs`、**HarmonyOS Developer Suite**「应用签名」）与「元服务备案 / 准备备案材料」（[元服务备案](https://developer.huawei.com/consumer/cn/doc/atomic-guides/atomic-service-filing)，联动 `@harmonyos-atomic-service-filing`）拆成两条独立待办。须**合并为同一事项**，例如：「核对 `build-profile.json5` 应用签名并在 HarmonyOS Developer Suite 补全；并行关注[元服务备案](https://developer.huawei.com/consumer/cn/doc/atomic-guides/atomic-service-filing)并准备材料」。**原因**：用户常卡在签名而忽略备案提醒；合并后签名与备案同屏可见，避免只完成编译链路却漏掉上架前置。**执行上**：Agent 仍须在编译前按环境前提第 4 条做签名检测；备案可在 `ascf convert` 前后并行推进，但**待办清单中必须与签名校验同框呈现**。
- **禁止**在待办标题或条目中写 **「阶段一」「阶段二」「阶段三」**，也**禁止**嵌套编号，例如「阶段一、1」「阶段一 2」「阶段二-3」等——用户易误解为两套编号或重复步骤。
- 正文说明若需区分步骤顺序，用「先…再…」或上述 **1、2、3** 待办即可；内部分阶段术语仅出现在本 SKILL 与 Agent 推理中，**不写入用户可见的待办清单**。

## Agent 执行要点

- **禁止「只 convert 就停」（硬性）**：用户表达 **转成 ASCF / 小程序转元服务 / 帮我转 ASCF** 等且未**明确限定**「仅执行 convert、不要改代码、不要 build」时，**`ascf convert` 成功落盘后任务未结束**。须**自动延续**同一轮对话中的工作：**在交付说明中醒目提醒用户完成阶段二第 5 步**（手动将 **`-o`** 加入工作区或 DevEco 打开）；在用户已给出 **`-o` 路径`** 的前提下，依据 **`ascf/ascf_src/__ascfConvertReport`**（及文档）在 **`ascf_src`** 处理不兼容项 → 在 **ASCF 工程根**执行 **`devecocli build`** 并**根据编译输出迭代修复**，直至 **`devecocli build` 通过**或遇到仅用户侧可解的阻塞（如必须在 **HarmonyOS Developer Suite 插件**内完成签名、无设备却要求 `devecocli run --device {deviceId}`）。遇阻塞时**简短说明原因 + 给出用户侧一步操作**，不要静默结束在 convert。**不要**假装已通过 IDE CLI 替用户完成「加入工作区」。
- **空壳准备（最易漏步）**：只要用户意图包含 **小程序 → ASCF 转换**（`ascf convert`），**必须先**在 `-o` 用 **`ascf generate ... <ASCF工程根>`** 生成合法壳工程，再执行 `convert`。**不要**凭记忆手写壳工程、**不要**在未 `generate`（且无用户提供的可用壳工程）的空白目录上直接 `convert`。若用户已有完整 ASCF 工程路径，按其指定目录作为 `-o` 并可跳过 `generate`。`generate` 后快速核对 **`-o`/AppScope/app.json5** 与 **`-o`/hvigorfile.ts`** 存在；`convert` 后确认 **`ascf/`** 为转换产物（必要时**备份后**用 convert 产出的 **`ascf/`** 替换 generate 留下的同名目录）。  
- **流水线闭环后禁止回卷转换（硬性）**：用户目标是 **小程序 → ASCF 转换 → 编译 → 真机运行** 时，**`ascf generate` / `ascf convert` → 报告适配 → `devecocli build` 验证（默认同轮须做；用户明确只要 convert 时方可跳过）→（若装机）签名 → `devecocli run --device {deviceId}` / `hdc install`** 视为**同一轮顺序任务**。一旦**已成功编译并安装到手机、真机侧已验证可运行**，该轮交付**即告结束**；**禁止**因上下文压缩、摘要或「误以为未做过」而**再次执行** `ascf generate`、`ascf convert`，或为了「再走一遍流程」而删除/覆盖 **`ascf/`** 与转换产物。**仅当用户明确重新提出**要做新一轮 ASCF 转换（例如换源小程序、清空重来、指定要再 `convert`）时，方可重新走转换。若不确定当前工程是否已转过，**先核对**目标 ASCF 根下是否已有 **`ascf/`** 与 **`ascf/ascf_src/__ascfConvertReport`**，再决定下一动作是**改业务/修编译/重装 HAP**，而不是重转。
- **路径与工作区**：`-i` 是否为小程序根；`-o` 是否为已 `generate`（或用户给定）的 ASCF 根。**`convert` 完成后**，终端默认 **`cd`** 与 **`devecocli build` / `devecocli run --device {deviceId}`**、核对 `AppScope` / `build-profile.json5` 均针对 **`-o`**，**勿**在小程序 `-i` 下执行构建或当作主工程。**IDE 侧**：**阶段二第 5 步**须由**用户手动**将 **`-o`** 加入工作区或单独打开；Agent **不依赖** IDE CLI 自动完成该步，但须在 **`convert` 成功后**明确提醒用户去执行。
- **路径不得含中文（硬性）**：在 **`devecocli build`**、**`devecocli run --device {deviceId}`** 等编译/装机前**必须先检测** ASCF 工程根**完整绝对路径**是否含中文字符；含中文则**醒目告警**并引导用户迁到英文路径（见阶段三「编译前路径检测」），**禁止**在已知中文路径下重复执行 CLI 编译后误判根因。
- **编译前应用签名检测（硬性）**：在 **`devecocli build`** / **`devecocli run --device {deviceId}`** 等编译或装机命令**之前**，**必须**在 **`-o`** 读 **`build-profile.json5` → `app.signingConfigs`**，按 **环境前提第 4 条**判断签名是否就绪；**未就绪须醒目提醒 HarmonyOS Developer Suite「应用签名」并说明应先补签名再编**，**禁止**静默跳过。
- **`bundleName` 实时重读（硬性）**：每次推包 / 编译 / 装机 / 启动等涉及 **`bundleName`** 的操作**前**，**必须**在 **`-o`** **重新读取**最新的 **`AppScope/app.json5` → `app.bundleName`**，**禁止**沿用会话早先读取或上一轮构建缓存的旧值；重读值与先前不一致时以**本次重读**为准并简短告知用户（见阶段三「`bundleName` 实时重读」）。**签名 / 关联元服务刚完成时尤其必须重读**：签名会按证书所绑定元服务的包名改写 `bundleName`，签名后打包 / 装机 / 启动前禁止沿用旧包名。
- **构建环境与设备检测**：确认 `devecocli` 可用；安装前枚举设备，多设备时先由用户选择并保存完整 `deviceId`，再执行带 `--device {deviceId}` 的 `devecocli run` 或定向 HDC 安装。
- **`devecocli build` 失败勿换道编译（硬性）**：本技能闭环中，**ASCF 工程根**下的 **`devecocli build`** / **`devecocli run --device {deviceId}`** 已是约定的**命令行编译与装机验证入口**。**禁止**在 **`devecocli build` 已失败或仍失败**时，为「试能否编过」而改走 **`npm run …`**、`pnpm`/`yarn` 脚本、**直接调用 `hvigor`/`ohpm`** 等绕过 **DevEco CLI 的平行编译路径**；此类尝试易与元服务/ASCF 官方链路脱节，且易误导用户。**允许**的后续动作仅限：**依据 `devecocli build` 原始报错**在 **`ascf_src`/报告指向处/有据配置**做修改后，**在同一 ASCF 工程根再次执行 `devecocli build`**（或用户明确要求下的等价 `devecocli` 子命令）。若报错已表明须用户在 **HarmonyOS Developer Suite 插件**、签名材料或**设备**侧处理，或 Agent 无工程内合法修改路径，则**整理原因与可复现信息交还用户并终止**本轮自动化编译，**勿**堆叠无关 CLI 重试。
- **报告**：优先 `index.html` 阻塞项与建议；禁止无报告乱改接口。  
- **签名**：阶段二末（第 7 步）做一次 **`signingConfigs` 核对**，若无有效配置，优先使用 \`setup_signing\` 工具完成调试证书签名；若工具不可用，再引导用户在 **HarmonyOS Developer Suite**「**设置 —— 关联元服务 —— 元服务签名**」完成调试证书签名（**勿**写成 DevEco 插件）。装机前仍按阶段三第 9 步核对 **`bundleName`** 与 **`signingConfigs`**。
- **闭环**：转换（阶段一）→ **提醒用户手动完成阶段二第 5 步**（`-o` 加入工作区 / DevEco 打开）→ 报告+文档驱动修改 → **编译前签名检测 + HarmonyOS Developer Suite 补签名（必要时）**（环境前提第 4、5 条）→ **`devecocli build` 直至编过（默认必做）** → 仅模拟器时联动 `harmony-emulator-debugging`；单真机可用 **`devecocli run --device {deviceId}`**；多真机必须经 ACP **`question`** 选定并保存 `deviceId`，再以 **`devecocli build` + `hdc -t {deviceId}`** 定向安装 → 设备验证；失败保留 CLI 与 IDE 构建日志。
- **配置文件**：**不得**在没有明确依据（官方文档、团队规范、`__ascfConvertReport`、或用户逐条授权）的情况下批量修改 ASCF 壳工程配置；详见下文「ASCF 工程配置文件与 Agent 边界」。  
- **权威细节**：[reference.md](reference.md) 与华为官方文档。

## ASCF 工程配置文件与 Agent 边界

`ascf convert` 会在目标 ASCF 壳工程上生成或合并 **`ascf/`**、以及一系列 **HarmonyOS / hvigor / 模块** 配置。Agent 若「凭感觉」改这些文件，容易造成 **bundleName / 签名 / 模块名 / 依赖** 与工具链不一致，表现为本地能改坏、重装模板才能恢复。**本节的用途是约束修改范围 + 为后续「可机读规范」留挂钩**（你补充具体规则后，落在 `scripts/` 与 `ascf-config-spec.json` 中）。

### ASCF 元服务工程结构

先对齐 **目录职责**，再区分「可改业务」与「勿动／勿占用」：

| 路径 | 含义与约定 |
|------|------------|
| **`AppScope/app.json5`** | **HarmonyOS 应用级**元服务全局配置（如 `bundleName` 等），与 **`ascf/ascf_src/app.json` 不是同一文件**。改法以官方 / DevEco 为准；勿把小程序页的 `pages` / `window` 写进该文件。 |
| **`ascf/ascf_src/app.json`** | **ASCF 业务侧**全局配置（`pages`、`window`、`tabBar`、分包等，类小程序 `app.json`）。**字段说明、类型、版本依赖与修改注意**：见 [reference.md — ASCF app.json 配置参考](reference.md#ascf-app-json)。 |
| **页面 JSON**（例：`ascf/ascf_src/pages/user.json`） | 与页面 `user.hxml` 等**同名**的 `.json`：仅作用于**该页**的导航栏、背景、下拉刷新、`usingComponents` 等；**`disableScroll` 仅在此处有效，不可写在 `app.json`**。详见 [reference.md — 页面 JSON 配置](reference.md#ascf-page-json)。 |
| **项目 JSON**（编译配置） | 配置 **ASCF 编译工具行为**，与 `app.json` / 页面 JSON 不同；文件名与字段以官方为准。详见 [reference.md — ASCF 项目 JSON 配置](reference.md#ascf-project-json)。 |
| **`entry/`** | **HarmonyOS 工程模块**，最终编译为元服务 **HAP**。 |
| **`entry/src/main/resources/rawfile/`** | ASCF **主包**编译后的资源**输出目录**；由构建生成/覆盖，**请勿占用**（勿将业务资源长期固定放在此目录，以免与产物冲突或被覆盖）。 |
| **`ascf/ascf_src/`** | **ASCF 框架与业务源码**目录（小程序转换后的主要开发区域之一）。 |
| **`ascf/ascf_src/ext.json`** | 元服务**三方平台扩展配置**；可配置 **`ext`** 等属性，运行时通过 **`has.getExtConfig`** / **`has.getExtConfigSync`** 获取。无文档或用户明确需求时，**不要随意改结构或删键**。 |
| **`ascf/ascf_build/`** | ASCF 源码**编译过程目录**，会生成元服务**子包**与编译中间产物，**请勿占用**（勿当作业务资源目录使用）。 |

### 默认策略

1. **优先改业务与报告指向处**：首选 **`ascf/ascf_src/`** 下业务代码，以及 **`__ascfConvertReport`** 明确要求调整的文件/接口；**`ext.json`** 仅在需要扩展配置且理由明确时按文档最小改动。不要为「优化结构」去动壳工程根配置。  
2. **ASCF工程配置慎重修改**：下列路径类别在无明确要求或文档指导时，**禁止**随意重写、格式化、合并字段或改版本号：  
   - **应用与包**：`AppScope/app.json5`（元服务全局配置）、各层 `module.json5`、`build-profile.json5`（根与 `entry/`）  
   - **构建与依赖**：`hvigorfile.ts`、`hvigor/hvigor-config.json5`、`oh-package.json5`（根与模块）、锁文件（若团队要求不动则不动）  
3. 修改后应在 **ASCF 工程根**下通过 **`devecocli build`**（或团队等价流程）验证编译结果。

### `scripts/` 校验入口

技能包内 **`scripts/`** 提供 **声明式 spec + 静态校验**（不依赖 `ascf` 进程），适合 **本地或 CI** 在改配置后跑一遍：

- **`ascf-config-spec.example.json`**：示例规范；复制为同目录 **`ascf-config-spec.json`**（可只放在业务仓库，不必提交技能包）。内含 `protectedPaths`、`reservedOutputDirs`、**`rules`**。  
- **`rules`（version 1）**：由脚本识别的 `type` 包括：`forbiddenRootKeysInFile`（如禁止在 `ascf/ascf_src/app.json` 根级写 `disableScroll`）、`resolveAliasStarSuffix`、`strictJsonParse`；详见 **`validate-ascf-config.mjs` 文件头注释**。可按 reference.md / 团队约定追加规则项。  
- **仅校验能按严格 JSON 解析的文件**；`.json5` 等需另扩解析器或人工把关。  
- **`validate-ascf-config.mjs`**：`node scripts/validate-ascf-config.mjs <ASCF工程根>`，失败时非零退出码。  
- **`validate_ascf_config.py`**：与上语义对齐，`python scripts/validate_ascf_config.py <ASCF工程根>`。  

Agent **在修改 `app.json` / 页面 JSON / 项目 JSON 或壳工程配置之后**，若工程侧存在 `ascf-config-spec.json`，应建议运行上述脚本之一做回归；**脚本不能替代 `devecocli build`**，只拦「已写明的静态矛盾」。

## 硬性安全红线

- 应用签名私钥、证书（如 `.p12` / `.cer`）、密钥库口令、Profile/Provision 文件路径与内容，**不得**写入公共 Git 仓库，避免把真实路径与口令提交远端。
- 小程序与元服务侧采集的用户标识、手机号、openid 等，须遵守产品与平台隐私合规；**不得**为排错而要求用户把真实用户明细写入技能仓库或公开报告。
- 勿将含敏感信息的日志原文写入本技能仓库。
- 面向用户的最终输出中，**不得**出现“参考了哪个 skill / 哪个 `.md` 文件/路径”的表述（避免显得不专业）；如需引用依据，仅给出**官方文档链接**或**用户工程中的具体文件路径**与可复现步骤。

## 更多材料

- **场景、命令、执行清单与风险**：[examples.md](examples.md)  
- **官方入口、CLI 说明与故障排查**：[reference.md](reference.md)  
- **官方ASCF开发指南**： [ascf-development-guide](https://developer.huawei.com/consumer/cn/doc/atomic-ascf/ascf-development-guide)
