# ASCF 真机 HAP 与关联技能

## 与本技能的关系

**huawei-payment-integration-release**（华为支付接入）说明 Payment Kit、`has.requestPayment` / `has.requestContract`、预下单与回调等，**不**展开 ASCF 工程如何打出 **HAP**、如何装机的完整命令链。

## 何时跳到 harmonyos-atomic-ascf-convert

当用户已接入华为支付，且需要在**真机**上安装元服务、验证拉起支付/签约时，应引导其使用 **`harmonyos-atomic-ascf-convert`** 技能（ASCF / 元服务构建与装机侧能力）。

在该技能中可查阅 **ASC CLI**（如 `@atomicservice/ascf-toolkit`）相关流程，典型包括：

- **`ascf build`**：按工程完成构建步骤；
- **`assembleHap`**：组装 **HAP** 包；
- 将 HAP **推送/安装到手机** 进行联调（具体子命令以该技能文档与当前 CLI 版本为准）。

## 与支付联调的注意点

- 华为支付/签约链路**必须在真机**上验证；模拟器无法替代，见本技能 `SKILL.md`「全局交互规范」中的真机调试说明。
- 构建签名、设备连接、HDC 等若有问题，以 **harmonyos-atomic-ascf-convert** 与官方 ASCF 文档为准。
