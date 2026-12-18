---
name: harmonyos-taro-ascf-atomic-service
description: >-
  Compile a Taro React or Vue mini-program source project into a buildable HarmonyOS ASCF atomic-service project, with optional Huawei Account, Payment Kit, atomic-service linking, and other Huawei ecosystem integrations. Use when the user mentions Taro, `@tarojs/taro`, `@tarojs/plugin-platform-ascf`, `taro build --type ascf`, Taro ASCF builds, Taro atomic-service migration, Huawei Account login, or Huawei payment in a Taro project. Taro compiles source into an ASCF shell project; never run `ascf convert -i` on Taro source. Do not use this skill for native WeChat or Alipay `ascf convert` migration. `build:ascf`/`dev:ascf` local compilation does NOT require a real atomic-service app ID — the shell project may be generated with the placeholder app ID; only before `run:ascf` real-device installation require an ASCII-only absolute ASCF path, the real atomic-service app ID in `AppScope/app.json5` `bundleName`, and valid `build-profile.json5` `app.signingConfigs`, verified by re-reading the files on disk at that moment. If signing is incomplete, direct the user to HarmonyOS Developer Suite: Settings → Associate Atomic Service → Atomic Service Signing. Payment and other device-only capabilities require real-device validation. Never place private keys, certificates, order strings, or user credentials in client code, logs, or the repository.
version: 1.0.1
---

# Taro 转 ASCF 元服务与华为生态接入

## 技能目标

本技能用于 **Taro 专属链路**：由 Taro 将源码编译至 ASCF 壳工程的 `ascf/ascf_src`，再由 ASCF 构建元服务安装包。不得对 Taro 源码工程执行 `ascf convert -i`。

## 资料路由

- 修改 Taro 或 ASCF 构建配置前，阅读[转换工作流](references/conversion-workflow.md)。
- 仅在用户提出具体华为能力时，阅读[华为生态能力](references/huawei-taro-ecosystem.md)。
- 新增或审查可运行示例时，阅读[示例规范](references/examples.md)。
- 需要在自有服务端生成 Push Kit JWT 或发送服务通知时，阅读[服务端 Push JWT](references/push-jwt-server.md)。
- 出现构建、转换、登录、支付或设备错误时，阅读[排障规范](references/troubleshooting.md)。

## 执行规则

1. 从工程与 lockfile 识别实际包管理器和 Taro 版本；保持当前项目的 Taro 版本线，禁止单独升级任意 `@tarojs/*` 包。
2. ASCF 壳工程固定为 `<Taro工程根>/ascf-project`，目录名必须为 `ascf-project`，直接父目录必须为已确认的 Taro 源工程根。本版本不允许用户指定其他位置或目录名。生成或复用后按转换工作流第 2.3 节核验实际路径与唯一目标相等、产物结构及输出和脚本一致性，失败时禁止继续。完整路径不得含中文。
3. 只要下一次 Taro 构建会覆盖 `ascf/ascf_src`，就应修改 Taro 源码或配置，而不是手改生成目录。
4. `build:ascf`、`dev:ascf` 本地编译不要求真实元服务 ID，生成壳工程可用占位 appId；仅在执行 `run:ascf` 真机安装前核验真实元服务 ID 与签名配置，且必须以现场重新读取 `<ASCF工程根>/AppScope/app.json5` 的 `bundleName` 和 `<ASCF工程根>/build-profile.json5` 的 `app.signingConfigs` 为准，禁止复用本会话早前读取的值、历史报告或示例中的占位 appId。缺少签名或必须由用户在控制台完成的配置时，不得盲目重试构建。
5. 仅在用户明确要求时接入华为生态能力。密钥、商户签名、凭证交换、支付订单生成和最终交易确认必须保留在服务端。
6. 同时验证 Taro → ASCF 编译与 ASCF 构建。通过 Taro 工程根的项目脚本执行；构建安装用 `npm run run:ascf`，pnpm 工程用 `pnpm run run:ascf`。不得直接执行 `ascf build assembleHap` 或调用 `ascf_build` 代替项目脚本；进度说明也必须使用实际脚本命令。支付等仅支持设备侧的能力必须真机验证。

Taro 转换验证以及登录、支付能力的接入或修复任务默认包含真机验证：build:ascf、dev:ascf 成功后，Agent 应执行 `hdc list targets`；目标真机明确且 appId、签名就绪时，自动在 Taro 根运行 `npm run run:ascf`（pnpm 工程使用对应命令），不把装机命令交给用户自行执行。用户明确仅需代码/编译或禁止装机时除外。run:ascf 退出成功且输出确认安装成功后，立即报告“真机验证：已成功安装到真机，请在手机上运行并确认调试效果”，结束子 Agent；不继续启动应用、抓日志或等待业务操作。设备、签名或安装阻塞单独报告；不能只凭编译成功宣布安装完成，也不能把安装完成表述为业务验证成功。

## 扩展约定

新增材料应写入其职责对应的资料文件：

- 可复用命令与产物目录约定 → 转换工作流；
- 服务前置条件、API 边界、隐私与端云职责 → 华为生态能力；
- 可运行且已脱敏的代码片段 → 示例规范；
- 问题现象、证据、原因与修复动作 → 排障规范。

不得向本技能包写入厂商 API 快照、密钥、真实商户数据、证书或大段复制的官方手册。应链接权威文档，仅保留对本工作流有决策价值的指导内容。