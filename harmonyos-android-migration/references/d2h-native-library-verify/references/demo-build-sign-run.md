# Demo 构建 · CLI 自动签名 · 部署运行（无头环境）

本文件固化 `d2h-native-library-verify` demo 验证的**无 DevEco Studio 交互**构建/签名/运行链路。每一步都在真实环境验证过。

## 前置

- DevEco Studio 已安装（提供 hvigor 工具链 + SDK + 签名工具）
- 鸿蒙真机/模拟器已连接：`hdc list targets` 可见设备
- demo 工程已按 [demo-template.md](demo-template.md) 建好（含 `@sj/ffmpeg` 等 ohpm 依赖、验证页）

## 一、构建（hvigor headless）

DevEco 的 hvigor 插件不在 ohpm 仓库，必须用 DevEco 自带的 hvigor 入口：

```bash
export DEVECO_SDK_HOME="/Applications/DevEco-Studio.app/Contents/sdk"
node "/Applications/DevEco-Studio.app/Contents/tools/hvigor/bin/hvigorw.js" \
  --mode module -p product=default assembleHap
```

产物：`entry/build/default/outputs/default/entry-default-unsigned.hap`

## 二、CLI 自动签名（关键）

鸿蒙安装强制签名（未签名 HAP 报 `no signature file` code 9568320）。**无头复用的正确姿势**：

DevEco 自动签名材料在本机 `~/.ohos/config/<项目名>_<hash>.{cer,p12,p7b}`，**绑定 bundleName + 设备 UDID**。三要素：

| 材料字段 | 说明 |
|----------|------|
| `certpath` (.cer) / `storeFile` (.p12) | 调试证书（keyAlias 固定 `debugKey`） |
| `profile` (.p7b) | Provisioning Profile，**绑定 bundleName + 设备** |
| `keyPassword` / `storePassword` | DevEco 加密存储的密码，hvigor 本地可解密（**直接复用原文，勿改**） |

复用步骤：

1. 找本机任一已自动签名的工程（如 `ProtobufDemoOhos`）的 `build-profile.json5`，完整复制其 `signingConfigs` 数组；
2. 把该数组填入 demo 工程的 `build-profile.json5` 的 `"app.signingConfigs"`；
3. 把 demo 的 `AppScope/app.json5` 的 `bundleName` 改成与 `.p7b` profile 绑定的 bundleName（否则安装时签名校验失败）；
4. 重新 `assembleHap` → 产物变为 `entry-default-signed.hap`。

> 注意：keyPassword/storePassword 是 16 进制密文（`0000001b...` 开头），**不要试图解密或改写**，hvigor 签名任务会本地解密。

## 三、安装与启动

```bash
hdc -t <设备序列号> install -r entry/build/default/outputs/default/entry-default-signed.hap
hdc -t <设备序列号> shell aa start -a EntryAbility -b <bundleName>
```

## 四、运行采集（无 UI 交互）

让验证页在 `aboutToAppear` 自动执行全部用例（见 [demo-template.md](demo-template.md)），并把 `EntryAbility.loadContent` 直接指向验证页，则启动即触发：

```bash
hdc -t <设备> shell hilog -r          # 清空日志
hdc -t <设备> shell aa start -a EntryAbility -b <bundleName>
sleep 5
hdc -t <设备> shell "hilog -x" | grep NATIVE_VERIFY   # hilog -x 转存当前缓冲后退出
```

把采集到的日志文件交给 `verify-ohos-native.py --collect-diff` 生成 `functional_diffs[]` 草稿。

## 五、真实链路验证记录（FFmpegAndroid → @sj/ffmpeg）

- 构建 → CLI 签名 → 安装 → 启动 → 采集，全程无 DevEco Studio 交互
- 采集结果：`ffmpeg -version` = **8.0.1**、`ffprobe -version` = **8.0.1**（Android 侧基线 n6.0.1-109）→ 版本差异写入功能差异清单
