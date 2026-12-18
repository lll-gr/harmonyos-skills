---
name: deveco-cli
description: >-
  面向原生 HarmonyOS 和 ASCF 元服务项目的 DevEco CLI 工作流。用于编译与代码规范检查、SDK 兼容性扫描、构建与清理、CI/CD
  构建验证、构建错误诊断、应用安装与增量运行、设备和模拟器管理、UI 检查与交互、hilog 与崩溃日志采集、
  调试签名、本地 HarmonyOS 文档查询，以及项目创建。
  当用户要求检查应用或元服务能否编译、打包发布、推包到设备或运行时使用。命令入口为 devecocli。
  HBuilderX uni-app 打包仍由 build_package 承担。
version: 1.2.3
---

# DevEco CLI

将 `devecocli` 作为原生 HarmonyOS 和 ASCF 元服务项目工作流的首选命令行入口。它统一调度 DevEco Studio 的构建、包管理和设备工具链；对本技能覆盖的工作流，不要绕过它直接调用 `hvigorw`、`ohpm` 或 `hdc`。除非命令显式接受项目路径，否则请在项目根目录下运行命令。

## 边界

以下规则的优先级高于本技能中的所有命令示例：

- 对于 ASCF 项目的构建或打包操作，也使用 `devecocli build`、`devecocli build clean`、`devecocli run` 等命令，分别完成构建、清理以及构建安装运行；在已准备好的 ASCF 工程根目录执行。
- 对于 HBuilderX uni-app 的构建或打包操作，使用宿主 `build_package` 工具。不要通过 `devecocli build`、`devecocli run`、原始 `hvigorw`，或通过 shell 调用 HBuilderX CLI 来绕过它。
- 不要用原始 `hvigorw` 命令替换失败的 `devecocli` 命令。应诊断 CLI、环境、项目、签名或设备错误。

## 安装

在会话中首次执行 DevEco CLI 操作之前，先检查命令是否可用：

```bash
devecocli update
```

如果命令缺失，安装当前 npm 发布版本并在继续之前完成验证：

```bash
npm install @deveco/deveco-cli@latest
devecocli --version
```

前置条件：

- Windows 或 macOS。
- Node.js 20 或更高版本。npm 包元数据虽然允许 Node.js 18，但当前依赖可能使用 Node 20 才支持的正则表达式 `v` 标志。
- 已安装受支持的 DevEco Studio；推荐使用 DevEco Studio 6.1.0 或更高版本。

安装属于显式 shell 操作，仍需遵循宿主权限流程。如果安装或验证失败，报告相关 npm 输出，并诊断网络访问、Node.js 版本、npm 全局前缀权限，以及 npm 全局二进制目录是否在 `PATH` 中。不要从扩展中静默安装，也不要回退到原始 `hvigorw`。

若 `devecocli --version` 在 `string-width` 等依赖中报 `Invalid regular expression flags`，并显示 Node.js 18，则是 CLI 包装脚本解析到了过旧的 Node，而不是项目或 lint 错误。先用 `node --version` 和系统的命令定位功能检查实际 Node；确保 Node 20 及以上的目录排在 DevEco Studio 的 `tools/node/bin` 前面，再重试原命令。不要由 agent 擅自升级或替换用户的 Node 安装。

## 操作前检查

1. 确认当前工作目录是预期的 HarmonyOS 项目根目录。
2. 判断任务是原生 HarmonyOS、ASCF 还是 HBuilderX uni-app，并应用上述边界规则。
3. 在首次 CLI 操作之前，每会话运行一次以下环境自检：

   ```bash
   node --version
   devecocli --version
   ```

4. 当命令涉及多个模块、product、设备或模拟器实例时，先检查可选项；当目标无法明确选定时应询问用户。
5. 诊断失败时保留完整的命令输出。

宿主通常会根据 DevEco Studio 配置注入 SDK 和工具链路径。仅当 CLI 报告 SDK 或 Studio 发现失败时，才检查 `DEVECO_SDK_HOME`、`DEVECO_CLI_STUDIO_PATH` 和 `PATH`；不要仅因某个可选环境变量为空就拒绝构建。

- 需要显式指定 DevEco Studio 时设置 `DEVECO_CLI_STUDIO_PATH`。
- 仅使用 Command Line Tools 运行 lint 时设置 `DEVECO_CLI_CLT_PATH`；不要假设 CLI 会从 `PATH` 自动发现 CLT。
- 需要查看 CLI 调用的底层命令时，临时设置 `DEVECO_CLI_DEBUG=1`，但不要在日志中泄露凭据或签名材料。

当某个选项不确定时，使用对应命令的帮助：

```bash
devecocli --help
devecocli help build
devecocli help run
devecocli help check
devecocli help ui
devecocli help emulator
```

## 构建

以 debug 模式构建默认 product：

```bash
devecocli build
```

在项目需要时选择构建模式、product 或模块：

```bash
devecocli build --build-mode release
devecocli build --product oversea
devecocli build --modules entry library
devecocli build --modules library@phone
devecocli build --product oversea --modules entry --build-mode release
```

- product 构建可生成 `.app` 包。
- 模块构建可按模块类型生成 `.hap`、`.hsp` 或 `.har` 产物。
- 所选模块的依赖会被自动解析并构建。

清理构建产物：

```bash
devecocli build clean
```

不要将自动清理作为构建错误的首选应对方式。先阅读原始错误，仅当陈旧产物或缓存是可能原因时才清理。

### 编译检查

当用户要求语法检查、编译检查、验证构建或确认应用或元服务能否编译时，不要只做源码人工审查。对原生 HarmonyOS 或 ASCF 元服务项目执行一次真实构建：

```bash
devecocli build
```

如果任务要求验证整个 product 的模块集成或 `.app` 打包，则显式构建 product：

```bash
devecocli build --product default
```

按以下标准判定结果：

1. 进程退出码为 0。
2. 输出中没有被忽略的构建错误。
3. 任务要求产物时，确认本次构建生成或更新了预期的 `.app`、`.hap`、`.hsp` 或 `.har` 文件。

产物通常位于项目或模块的 `build/` 目录，但具体子路径由 DevEco Studio、Hvigor 和工程配置决定。应从命令输出定位产物，或在相关 `build/` 目录中查找本次更新的文件，不要硬编码唯一输出路径。报告实际执行的命令、退出状态和关键错误；不要用人工语法审查冒充成功构建。

### CI/CD

- 显式传入 CI 所需的 `--product`、`--modules` 和 `--build-mode`，不要依赖交互选择或含糊推断。
- 将非零退出码视为流水线失败，并保留完整构建日志和产物路径。
- 在独立的环境准备步骤安装并验证 CLI；不要在每次构建中无条件升级。
- 发布构建仍需使用工程规定的签名配置和凭据管理，不要在日志中输出密钥、密码或证书私密信息。

## 代码检查

代码规范检查与真实构建是互补步骤。用户要求“语法检查”或“代码检查”时，优先运行 lint；用户要求“能否编译”或“验证构建”时，必须继续执行前述真实构建。

```bash
devecocli check lint
devecocli check lint entry/src/main/ets --format json --output-path ./build/lint-report.json
```

- 默认 lint、`--fix`、`--incremental`、`--product`、`--config-path` 和 `--limit` 需要 DevEco Studio 6.0.0 及以上版本。
- 显式使用 `--format` 或 `--output-path` 需要 DevEco Studio 6.1.0 及以上版本；CLT 模式需要兼容版本的 Command Line Tools。
- `--fix` 会修改源码，只在用户要求修复且已检查工作区状态时使用。CI 中优先输出机器可读报告，不自动修复。

扫描两个 SDK 版本之间的 API 变化时，先查询 CLI 支持的版本，再选择工程、模块或文件范围：

```bash
devecocli check compat versions --format json
devecocli check compat --source-version SOURCE_VERSION --target-version TARGET_VERSION
devecocli check compat --modules entry --source-version SOURCE_VERSION --target-version TARGET_VERSION --output-path ./build/compat-report --format json
```

- source 和 target 必须来自 `check compat versions`，且 target 高于 source。
- 文件扫描仅传入 CLI 支持的 `.ets`、`.c` 或 `.cpp` 文件；文件参数与 `--modules` 二选一。
- 在 zsh 中引用版本值。输出为 CSV 时必须设置 `--output-path`。

## 运行

构建、安装并启动单一已连接目标上的单一可运行模块：

```bash
devecocli run
```

按需明确模块、目标、product、构建模式或 ability：

```bash
devecocli run --module entry --device 127.0.0.1:5555
devecocli run --product oversea --module entry --ability EntryAbility
devecocli run --build-mode release
devecocli run --uninstall
```

仅当已存在匹配且最新的构建产物时才使用 `--skip-build`：

```bash
devecocli run --module entry --device 127.0.0.1:5555 --skip-build
```

当连接了多台设备时，先调用 `devecocli device list` 并让用户选择，而不是猜测目标。

运行前可从工程配置确认必要信息：

- 从 `AppScope/app.json5` 读取 `bundleName`。
- 从模块的 `module.json5` 读取 `module.name`、`module.type`、`abilities[].name` 和 `mainElement`。
- 从 `build-profile.json5` 读取可用的 product、buildMode、模块与 target 配置。

> **硬性约束：`bundleName` 每次使用前必须重新读取。** 每次 `devecocli run`（构建、安装、启动）以及其他涉及 `bundleName` 的推包 / 卸载 / 启动操作前，**必须**从工程内最新的 `AppScope/app.json5` 重新读取一次 `bundleName`（`--uninstall`、`aa start` 等同样适用），**禁止**沿用本会话早先读取或上一轮构建缓存的旧值——工程包名可能中途被修改（如重新生成工程、换 product）。若工程存在多 product（`build-profile.json5 → app.products[]` 配置了非空 `bundleName`），须以当前 product 覆盖后的值为准。
>
> **签名与关联应用是最易踩坑的改包名场景**：完成或更新签名（含 `setup_signing` 工具、`devecocli signature generate`、HarmonyOS Developer Suite「关联应用 / 元服务」等任何入口）**可能改写 `AppScope/app.json5` 中的 `bundleName`**（签名证书 / Profile 绑定的是云端应用，其包名可能与工程旧包名不同）。因此**每次签名或关联应用之后、打包或启动之前**，必须重新读取一次 `bundleName`，用重读到的最新值执行后续构建、安装、启动与日志过滤命令；若与签名前的值不一致，以重读值为准并向用户说明包名已更新。

`run` 面向可运行模块生成的 `.hap` / `.hsp`，不要把 product 级 `.app` 当成本地推包输入。真机通常需要与设备和应用一致的有效签名。遇到签名不一致且用户允许清除已有应用数据时，可执行：

```bash
devecocli run --uninstall
```

`--uninstall` 会先卸载已有应用，可能清除应用数据；不要把它作为所有安装失败的默认重试参数。

### 增量部署

完成过一次全量 `devecocli run` 后，可在频繁迭代时使用快速增量部署：

```bash
# 将本轮改动的源码相对路径逐行写入 .hvigor/changes.txt
devecocli run --apply changes.txt
```

- 清单参数必须是 `.hvigor/` 下的纯文件名，内容为本轮改动文件路径；空行和 `#` 注释可忽略。
- 需要 DevEco Studio 6.1.1 及以上版本，并依赖全量 run 生成的 `<module>/build/config/buildConfig.json`。
- 增量失败、缓存不存在、资源或 native 变更无法应用时，回退到完整 `devecocli run`。

热重载适合单模块 ArkTS 非状态代码的短反馈循环，但它会启动必须显式清理的后台 watch 会话：

```bash
# 后台启动，并等待 watch session active
devecocli run --module entry --hotreload
devecocli run --module entry --hotreload-apply changes.txt
# 结束时先终止后台进程，再停止 daemon
devecocli run --hotreload stop
```

不要对 `@State` 等状态声明、资源、native 文件或非目标 feature/HSP 模块改动承诺热重载；这些情况执行完整 run。失败时读取后台输出和 `.hvigor/hotreload-watch.log`，不要循环重启 watch。

## 设备

列出已连接的物理设备和正在运行的模拟器：

```bash
devecocli device list
```

查看全部目标或某个选定目标：

```bash
devecocli device view
devecocli device view --target 127.0.0.1:5555
devecocli device view --target "My Device Name"
```

后续的 `run` 和 `log` 操作使用 CLI 返回的精确序列号或名称。

## UI 检查与交互

先确定唯一设备，再用窗口和布局命令获取可操作节点。优先用节点 ID 操作，只有节点没有稳定 ID 时才使用坐标。

```bash
devecocli ui window list --device Phone --format json
devecocli ui layout --device Phone --mode simplified --format json
devecocli ui screenshot --device Phone --path ./build/screenshots/home.png
devecocli ui click --device Phone --id submit_button
devecocli ui text TEXT --device Phone --id search_box
```

- `layout` 默认只包含屏幕可见区域。`simplified` 折叠无语义容器；结构诊断时改用 `--mode full`。
- `--window` 仅与节点 ID 查询或操作配合使用；窗口 ID 来自 `ui window list`。
- 坐标与 `--id` 互斥。多设备时始终传 `--device`。
- 截图目标必须是可写目录或尚不存在的 PNG 路径；不要静默覆盖已有截图。
- 精确手势使用 `swipe`、`fling` 或 `drag`；常规滚动优先使用 `ui dircfling <up|down|left|right>`。
- 双击和长按分别使用 `doubleclick`、`longclick`。执行坐标手势前先读取布局和截图，避免盲目操作。

## 模拟器

列出、启动和停止本地模拟器实例：

```bash
devecocli emulator list
devecocli emulator start Phone
devecocli emulator start Phone1 Phone2
devecocli emulator stop Phone
devecocli emulator stop 127.0.0.1:5555
```

创建或删除实例、下载镜像前先列出现有资源并确认精确名称、设备类型和 OS 版本。下载可能长时间运行，删除和 `--force` 覆盖只在用户明确要求时执行：

```bash
devecocli emulator image list --all --format json
devecocli emulator image download --device-type phone --os-version <version>
devecocli emulator create MyPhone --device-type phone --os-version <version>
devecocli emulator delete MyPhone
```

DevEco Studio 6.1.0 及以上支持实例和镜像管理。Emulator 7.0 及以上还支持 `rotate`、`fold`、`battery`、`geolocation`、`sensor` 和 `scene` 等场景控制。折叠状态依赖实际设备类型，先用 `emulator list` 确认；截图统一使用 `devecocli ui screenshot`。

如果使用模拟器需要接受许可，先让用户查阅再接受：

```bash
devecocli emulator license view
devecocli emulator license accept
```

仅在明确请求时移除模拟器镜像，并使用精确的设备类型和 OS 版本：

```bash
devecocli emulator image remove --device-type phone --os-version "HarmonyOS 6.0.1(21)"
```

## 日志

读取最近的错误日志或崩溃日志：

```bash
devecocli log --level E
devecocli log --crash --bundle-name com.example.app
devecocli log --tail 100 --from 5m --to 2m
```

按需按目标、bundle 或关键字过滤：

```bash
devecocli log --device 127.0.0.1:5555 --level W --keyword Init
devecocli log --follow --bundle-name com.example.app
```

`--follow` 为长运行命令。仅当需要实时日志时使用，不要与 `--to` 组合，并在采集到所需证据后停止。

## 本地文档

在猜测 HarmonyOS API 或行为之前，优先使用本地文档查询：

```bash
devecocli docs catalog
devecocli docs search Row Column --format json
devecocli docs search List --catalog harmonyos-guides --limit 10
devecocli docs read harmonyos-guides/application-models/arkts-page-start-overview
```

将 `docs search` 返回的文档 ID 作为 `docs read` 的输入。总结相关结果，而不是倾倒无关文档。

## 认证与调试签名

仅当用户明确要求生成或更新调试签名时执行此流程。登录会打开浏览器并访问华为开发者服务，签名生成会创建本地材料、注册设备并修改 `build-profile.json5`：

```bash
devecocli auth status
devecocli auth login
devecocli auth team list
devecocli signature generate --product default
```

- 执行前确认项目、product、团队账号和目标设备。`--force` 会覆盖或重新生成材料，只在明确授权后使用。
- 不读取、打印或提交 `~/.ohos/config/` 下的私钥、密码和签名材料。
- 登录失效时重新登录；权限、证书数量或 profile 数量受限时报告服务端错误，不循环生成。
- 用户要求退出账号时执行 `devecocli auth logout`。
- **签名生成或更新完成后，`build-profile.json5` 被改写的同时 `AppScope/app.json5` 的 `bundleName` 也可能被改写**。签名成功后必须重新读取 `bundleName`（见「运行」一节的硬性约束），再执行构建、安装、启动；**禁止**沿用签名前读取的旧包名去 `aa start` / `bm uninstall` / 过滤日志，否则会出现「启动的包名与实际安装包名不一致」。

## Agent 集成

本宿主已经内置并授权本 Skill，不要为了当前会话再次运行 `devecocli init --skill`，也不要自行修改宿主的 MCP/LSP 配置。只有用户明确要求为外部 Agent 或项目配置能力时才使用：

```bash
devecocli init --skill --agent opencode
devecocli init --mcp --agent opencode --project ./MyApp
devecocli skills list --long
devecocli skills find <keyword>
```

- `init --skill` 与 `init --mcp` 是互斥模式；`--force` 可能覆盖已有配置，使用前先检查目标。
- `skills add/remove` 会改变其他 Agent 或项目中的 Skill 安装，只在用户指定目标和 Skill 后执行。
- `serve mcp`、`serve lsp` 是长期服务命令，通常由配置启动，不要在普通任务中直接前台运行。
- MCP/LSP 未就绪时先等待初始化；修复工程配置后才能 restart，且只重试一次，不要用重启掩盖工程、SDK 或同步错误。

## 创建项目

仅当用户明确请求创建新的 HarmonyOS 应用时才创建项目：

```bash
devecocli create --app-name MyApp
devecocli create --project-path ./MyApp --app-name MyApp --bundle-name com.example.myapp --api-level 21
```

在向已存在且非空的目录创建项目之前先确认目标位置。受支持的模板为 Empty Ability；不要声称生成了其他模板。

## 失败处理

- 命令缺失：按"安装"流程执行，验证后重试原 `devecocli` 命令一次。
- 环境发现失败：验证 DevEco Studio 与 Node.js 前置条件；保留 CLI 诊断信息。
- CLI 在启动阶段报告无效正则标志：确认实际解析到的 Node 版本和 PATH 顺序；使用已有的 Node 20 及以上运行 CLI，不要把它误判为源码 lint 失败。
- lint 失败：按文件和规则定位问题；仅在用户允许时使用 `--fix`，修复后重新 lint 并执行真实构建。
- SDK 兼容扫描失败：先验证版本目录、扫描范围和输出格式，不要猜测版本字符串。
- Product 或 build mode 不存在：检查项目级和模块级 `build-profile.json5` 中的定义，并改用实际存在的名称。
- 没有 entry 模块或存在多个 entry 模块：构建时用 `--modules`、运行时用 `--module` 显式指定，不要猜测。
- 没有活动设备或连接了多台设备：先列出设备，再使用 `--device` 指定用户选择的目标。
- 模块依赖失败：检查相关 `oh-package.json5` 和模块依赖声明，不要直接改用 `ohpm` 绕过 CLI。
- 签名失败：检查项目签名配置；只有确认是已安装应用签名不一致且用户接受数据清除时才使用 `run --uninstall`。
- UI 操作失败：重新获取设备、窗口和可见布局；节点不在可见区域时先滚动，不要反复点击旧坐标。
- 增量部署或热重载失败：检查全量构建缓存和 watch 日志，然后执行一次完整 run；不要循环重启 daemon。
- 构建或运行失败：先修复报告的根因再重试；不要循环执行相同命令。
- HBuilderX uni-app 构建：使用"边界"中要求的宿主 `build_package` 工具。
