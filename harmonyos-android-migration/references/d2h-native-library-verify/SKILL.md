---
name: d2h-native-library-verify
description: Android 功能场景 → 鸿蒙 so/a 能力验证（按功能，从 so/a 导出符号检测能力，非 .d.ts 声明）。从 Android 源码提取功能场景（或消费 analyse 产出的 feature-manifest.json），用 llvm-nm 提取鸿蒙 so/a 的导出符号（.so 动态符号 / .a 全局符号），据此检测真实能力（avcodec/avformat/ff_libx264_encoder/ff_rtmp_protocol/FFAudioPlayer/OpenSSL/LAME 等）——有符号才判有能力，不编造；对每个功能场景判定可实现/部分实现/无法实现，NAPI 可基于真实符号自己写桥接，生成可编译运行的鸿蒙测试 demo（Hypium 断言用例）；连真机时自动触发「真机验证门禁」（准备 demo → 编译 → 签名 → 安装 → 运行 → 采集证据），报告三态标注（✅通过 / ❌失败 / ⚠未真机验证）。当用户要求「验证鸿蒙 so 能不能满足 Android 功能」「无头文件/index 文件校验 so 能力」「JNI 转 NAPI」「生成能力验证报告/鸿蒙测试 demo」时触发。
---

# Android 功能场景 → 鸿蒙 so/a 能力验证（按功能，从 so 导出符号检测能力）

## 核心理念

不按 Android 每个 JNI API 做 1:1 映射，也不依赖 `.d.ts` 声明文件（声明可能和实际 so 不符）。
能力判定的唯一依据是 **so/a 的导出符号表**——这是"事实"，不是声明、不是 AI 编造。

```
Android 用 so/a 实现的功能（7 个场景）
  → 用 llvm-nm 提取鸿蒙 so/a 导出符号（.so 动态符号 / .a 全局符号）
    → 从符号检测真实能力（avcodec_/avformat_/ff_libx264_encoder/ff_rtmp_protocol/FFAudioPlayer/OpenSSL…）
      → 能力 ⊆ 功能所需（requires）? → 可实现/部分实现/无法实现
        ├─ 能实现 → NAPI 可基于真实符号自己写桥接 → 生成 Hypium demo
        └─ 不能实现 → 真正无法实现（so 未导出对应符号）
  → 连真机 → 自动触发「真机验证门禁」（编译+安装+运行+采集 14 个用例）
```

## 用法

```bash
# 能力验证 + NAPI 方案 + demo 测试用例（--dts 仅作参考，可选）
python3 scripts/verify-ohos-native.py --android <工程> --ohos <so或.a> \
    --manifest <feature-manifest.json>

# 连真机时自动触发真机验证门禁（无需 --device，自动 hdc list targets 检测）
python3 scripts/verify-ohos-native.py --android <工程> --ohos <so> \
    --manifest <manifest.json> --media-source <带media图标的工程>

# 显式指定设备 + demo 工程
python3 scripts/verify-ohos-native.py ... --device <序列号> --demo <demo工程> --media-source <工程>
```

`--ohos` 可传单个文件或目录；目录会收集 `.so` 和 `.a`。

## 能力检测（核心）

用 `llvm-nm`（DevEco SDK 自带，`find_elf_nm()` 自动定位）提取导出符号：

| 库类型 | 命令 | 提取什么 |
|---|---|---|
| `.so` | `llvm-nm -D --defined-only --extern-only` | 动态导出符号（.dynsym） |
| `.a` | `llvm-nm --defined-only` | 全局定义符号（类型大写 T/D/B/R；ar 归档无动态符号表） |

`CAPABILITY_RULES`（31 项）定义「能力名 → 符号名正则」。命中任一符号即证明 so/a 真实具备该能力：

```
FFmpeg：avcodec_* avformat_* avfilter_* swscale_* swresample_* avio_*
编码器：H.264(ff_libx264_encoder/x264_*)  AAC(ff_aac_encoder/faacEnc)  AV1(ff_libaom/libaom)  MP3(lame_*)
协议/封装：RTMP RTSP HTTP FLV MP4 MPEG-TS HLS
NAPI：FFAudioPlayer FFAudioWriter FFAbortSignal FFmpeg
OpenSSL：AES RSA X509 TLS/SSL EVP SHA BN CRYPTO ossl
其他：AMR zlib libcurl
```

实测（FFmpegAndroid）：`libffmpeg.so` 26753 符号→31 项能力；`libx264.a`→H.264；`libfaac.a`→AAC。

## 判定模型

每个功能场景在 `FEATURE_PLANS` 里声明 `requires`（所需能力），由 `judge_feature()` 用检测到的能力比对：

- **可实现**：requires 全部命中 so 导出符号
- **部分实现**：部分命中（如 VideoPlayer 滤镜命中、视频渲染未命中）
- **无法实现**：requires 全不命中（如「视频播放/渲染」「音频采样回调」so 未导出对应符号）

**不编造**：`视频播放/渲染`、`音频采样回调` 等能力不在 `CAPABILITY_RULES`（so 确实无此符号），检测不到就诚实判「无法实现」。plan 里的 NAPI 名用 `verify_plan_napi()` 验证对应能力是否被符号证实——`✓ 符号证实` 才可写桥接，`✗ 未证实` 不能编造。

## 真机验证门禁（连真机自动触发）

静态判定是「推断」，真机验证才是「证据」。verify 脚本自动 `hdc list targets` 检测设备——**连真机就自动触发真机验证门禁**，不连就诚实标注「未真机验证」。

门禁三态（报告顶部卡片 + `summary["真机验证门禁"]`）：

| 状态 | 条件 | 卡片 |
|---|---|---|
| ✅ 通过 | 设备连接 + 全部用例通过 | 绿色 `14/14 真机验证通过` |
| ❌ 失败 | 设备连接 + 有用例失败 | 红色 `N/14 真机验证失败` |
| ⚠ 未验证 | 无设备连接 | 黄色 `— 未真机验证` |

自动编排链路（`device-verify.py`）：

```
① 准备 demo 工程（复制模板 + 补 media 图标 + 生成测试 wav + 集成测试用例 + 替换待测 so）
② ohpm install @sj/ffmpeg
③ hvigorw 编译 app + ohosTest（模板自带签名材料，自动签名）
④ hdc install 两个 HAP
⑤ aa test 运行 Hypium 用例
⑥ hilog 采集 NATIVE_TEST → run.log → 回填报告（期望 vs 真实结果）
```

## 产出

- `capability-report.html/json` — 能力验证报告（so 符号→能力清单 + 功能判定 + 方案 + 真机验证门禁状态）
- `napi-plans/*.md` — 每功能场景一份 NAPI 实现方案（含 so 符号验证标记）
- `demo-tests/FFmpegVerify.test.ets` — 按功能场景组织的 Hypium 测试用例（文件产物断言）
- `verify-evidence/run.log` — 真机运行日志（`[NATIVE_TEST]` 格式，供门禁判定）


## 参考文件

- [scripts/verify-ohos-native.py](scripts/verify-ohos-native.py) — 主脚本（能力检测 + 判定 + demo 生成 + 真机验证门禁编排）
- [scripts/device-verify.py](scripts/device-verify.py) — 真机验证编排（准备 demo → 编译 → 安装 → 运行 → 采集）
- [scripts/native_common.py](scripts/native_common.py) — 共享模块（工具发现 + 能力检测 + demangle + 前缀聚类）
- [references/demo-project-template/](references/demo-project-template/) — demo 工程完整模板
- [references/demo-build-sign-run.md](references/demo-build-sign-run.md) — 构建签名运行流程
- [references/hypium-test-template.md](references/hypium-test-template.md) — Hypium 用例模板
- [references/demo-template.md](references/demo-template.md) — demo 生成规范
