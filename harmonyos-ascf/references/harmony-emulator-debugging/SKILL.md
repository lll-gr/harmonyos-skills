---
name: harmony-emulator-debugging
description: >-
  HarmonyOS 本地模拟器调试闭环：查询、创建、后台启动和关闭模拟器，检测签名，编译 HAP 并安装启动。
  有对应命令时使用 DevEco CLI；未安装或缺少对应命令时保留 Emulator、ASCF CLI、Hvigor 与 HDC 兼容流程。
  启动后通过 hdc list targets 有界轮询确认就绪，多模拟器须明确目标。适用于模拟器查询、拉起、推包和 HAP 调试。
version: 1.3.8
---

# HarmonyOS 模拟器调试（命令行闭环）

## 技能简介

在实际 HarmonyOS / ASCF 工程根目录，完成本地模拟器调试闭环：查询实例与 HDC 设备 → 选择目标并后台启动 → 轮询确认 `deviceId` 就绪 → 检测应用签名 → 清理并编译 HAP → 读取最新 `bundleName` / `abilityName` → 安装并启动验证。

有对应能力时优先使用 DevEco CLI；缺少对应命令时保留原 Emulator、ASCF CLI、Hvigor 与定向 HDC 流程。签名未就绪时仍可尝试模拟器编译安装，但须提醒 Map Kit 等能力可能出现空白页。多设备沿用 ACP 选择、宿主卡片和 `HDC_TARGET:` 约定，不代选目标。

核心对象是本地模拟器，HDC target 通常以 `127.0.0.1:` 开头；USB 真机不走本技能默认路径。

## 命令选择与兼容边界

本技能面向本地模拟器。生成、转换 ASCF 工程仍使用原有 `ascf generate`、`ascf convert` 流程，不在本技能中重跑转换。

1. 首次操作先定位命令：Windows PowerShell 用 `Get-Command devecocli -ErrorAction SilentlyContinue`，macOS 用 `command -v devecocli`。存在时执行 `devecocli --version`，按需读取 `devecocli emulator --help`、`devecocli help build`、`devecocli help run` 及对应子命令帮助。
2. **按操作判断支持情况**：有对应子命令和必要选项时使用 DevEco CLI；未安装 CLI 或帮助明确没有所需能力时，使用 [旧版兼容流程](references/legacy-cli.md) 中对应步骤。不要因一个子命令缺失就回退全部流程。
3. CLI 已存在但因 Node、Studio/SDK、签名、许可、镜像或工程错误失败，不属于“没有对应命令”；保留原始错误并诊断，不换入口掩盖错误。
4. 不为执行本技能自动安装或升级 CLI。已有 CLI 的环境诊断和参数参考 共享技能 `deveco-cli`（`harmonyos-shared-skills/deveco-cli/SKILL.md`）；命令缺失时按本技能保留旧流程，不套用其自动安装步骤。
5. `hdc list targets` 按用户约定保留，用于启动就绪检测和宿主设备选择；共享库查询等没有等价入口的 HDC 命令也保留。

## 覆盖能力

| 操作 | 优先命令 | 没有对应能力时 |
|---|---|---|
| 查询实例 | `devecocli emulator list` | `Emulator -list` |
| 接受许可 | `devecocli emulator license accept` | Device Manager 许可交互 |
| 启动实例 | `devecocli emulator start "实例名称"`，后台执行 | 原 `Emulator -version` / `-hvd` 或 Device Manager |
| 关闭实例 | `devecocli emulator stop "名称或序列号"` | Device Manager，不猜测旧版 stop 参数 |
| 镜像与创建 | `devecocli emulator image list` / `download`、`devecocli emulator create` | Device Manager 下载、创建 |
| 清理、构建 | `devecocli build clean`、`devecocli build --modules 模块名` | 原 ASCF/Hvigor 分支与缓存清理 |
| 安装并启动工程产物 | `devecocli run --device 序列号 --skip-build` | 定向 HDC 推包、安装、启动 |
| 就绪、共享库诊断 | `hdc list targets`、`bm dump-shared` | 保留原命令 |

## 环境与工程检查

- **构建环境与设备检测**：构建前按 共享技能 `deveco-cli`（`harmonyos-shared-skills/deveco-cli/SKILL.md`） 的安装与环境检查流程确认 `devecocli` 可用；命令缺失时仍按本技能的兼容边界保留原流程。设备通过 `hdc list targets` 检查，并确认本次目标的完整 `deviceId`。
- DevEco Studio、对应 SDK 和 `hdc` 可用，当前目录是实际 HarmonyOS / ASCF 工程根，包含 `build-profile.json5`、`AppScope/app.json5` 等。
- CLI 正常发现工具链时不要求先读取 `devecoPath`；工具链发现失败或进入旧流程时，读取用户设置中的 `harmonybot.agentSettings.devEcoStudio.installPath`，无法读取再请用户提供安装根，不扫描磁盘猜路径。具体设置位置见兼容文档。
- CLI 按其 Node 要求运行；“必须用 DevEco 自带 Node”仅限旧版直接调用 `hvigorw.js`，不得用于强制 CLI 使用旧 Node。
- 读取 `bundleType`、`bundleName` 与工程结构识别元服务/ASCF，不仅凭 IDE 是否展示 `ascf/` 判断。CLI 可用时 Windows 与 macOS 统一用 `devecocli build`；旧 ASCF 版本告警仅在实际使用旧 `ascf build` 分支时适用。
- 保留 ASCF 模拟器要求：HarmonyOS 5.0.0 及以上、API 19 及以上；从实例/镜像详情核对，信息不足时不猜测满足。模拟器用于功能调试，性能及部分 Kit 能力仍需真机验证。

## 步骤 1：查询与选择模拟器

```bash
devecocli emulator list
```

查看 `Name`、`Status`、`Serial`、`Device Type`、`OS Version`。需要结构化信息时使用帮助支持的 `--format json` 或 `--details`。有实例不代表 HDC 已连接。

```text
hdc list targets
```

去掉空行和 `[Empty]`，按原约定保留 `127.0.0.1:` 开头的模拟器 target，与实例 Serial 对照，不误选 USB 真机。

- 无实例：按步骤 2 准备镜像与实例；无创建命令时使用原 Device Manager 流程。
- 已有但未启动：仅一台候选可直接选定；多台须展示名称、系统版本与状态，让用户选择。
- 目标已运行：核对其 Serial 在 HDC 列表中，记录完整字符串为 `deviceId`，不重复启动。
- 多个运行目标且用户未明确指定：沿用 ACP `question` / 权限选项、宿主 HDC 卡片或文字选择，选项对应完整 target。收到 `HDC_TARGET:<target>` 时核对当前列表后使用；取消则停止。没有这些能力时列出候选让用户选择，不臆造 `requestPermission` 工具。

宿主卡片轨道 A/B/C 与字段约定见 [兼容文档的 HDC 多设备章节](references/legacy-cli.md#legacy-hdc-selection)，设备选择与 CLI 是否安装无关。

## 步骤 2：许可、镜像与创建

### 许可

首次使用或报告 HarmonyOS 软件许可与服务协议未接受时，直接执行以下命令接受协议，无需额外查看或再次询问确认：

```bash
devecocli emulator license accept
```

`accept` 会直接接受全部模拟器许可；成功后继续镜像准备或后台启动，已接受无需重复接受。执行失败时保留原始错误并排查；缺少对应子命令时，按实际帮助或 Device Manager 完成交互。

### 镜像与实例

创建前查询镜像，不编造系统版本和设备类型：

```bash
devecocli emulator image list
devecocli emulator image list --all --format json
```

确需下载且目标明确时执行；下列版本仅为示例，替换为列表中的实际标签：

```bash
devecocli emulator image download --device-type phone --os-version "HarmonyOS 6.0.1(21)"
devecocli emulator create MyPhone --device-type phone --os-version "HarmonyOS 6.0.1(21)"
```

显式指定名称、帮助支持的小写设备类型和已下载镜像版本。含空格的名称、版本用英文引号。`--force` 会覆盖同名实例，仅用户明确要求覆盖时添加，不作为默认参数。创建后刷新列表确认配置；无对应命令时保留 Device Manager 流程。

## 步骤 3：后台启动与有界轮询

```text
devecocli emulator start "MyPhone"
```

使用查询结果中的名称或序列号；可传多个名称，但本轮只启动明确选择的目标。虽然本机帮助写作 `[names...]`，自动执行时始终显式传目标，避免交互选择。按 release 镜像实例使用此命令。

**必须后台启动并在同一轮任务中继续检查就绪**，记录进程 ID 和实际可用的输出。`Start-Process` 返回的 `Id`（或后台 PID）只表示启动进程已创建，不表示模拟器已连接。**不得在拿到 PID 后结束回合、只报告“已后台启动”或等待用户提醒才查询 HDC。** 按下列平台示例执行，名称替换为实际选择。

Windows PowerShell：

```powershell
Start-Process -FilePath (Get-Command devecocli.cmd).Source `
  -ArgumentList 'emulator start "MyPhone"' `
  -WindowStyle Hidden `
  -PassThru | Select-Object Id
```

**Windows 直接启动 `devecocli.cmd`**：使用上述已验证可继续执行 HDC 轮询的方式，不额外包装 `$env:ComSpec`，不添加 `-Wait` 或 `-RedirectStandardOutput` / `-RedirectStandardError`。PowerShell 的输出重定向可能使外层工具等待后台管道关闭，阻塞后续 HDC 调用。此示例不生成启动日志文件，不要读取或引用上一轮遗留的 `emulator-start.log` 作为本次结果。若环境检查确认需调整 Node 优先级，在启动前将本机已验证的 Node 目录加入当前 `$env:PATH` 前端；不得硬编码其他机器的 Node 路径。

macOS：

```bash
nohup devecocli emulator start "MyPhone" </dev/null >./emulator-start.log 2>&1 &
```

后台启动前完成必要许可交互，不为结束等待而杀掉仍承载模拟器的启动进程。

**启动后必须实际执行有界轮询**：启动命令返回 PID 后，下一步立即调用终端工具执行 `hdc list targets`；未确认目标就绪时，每隔 **30 秒**再次执行，默认总等待上限 **120 秒**（约在第 0、30、60、90、120 秒检查，命令耗时计入总等待时间）。等待与查询由 Agent 连续执行，不仅向用户展示命令，也不把轮询另放到无人读取结果的后台进程。

PowerShell 每次重试执行：

```powershell
Start-Sleep -Seconds 30
hdc list targets
```

macOS/bash 每次重试执行：

```bash
sleep 30
hdc list targets
```

每次读取本次查询结果，再决定是否继续等待；目标已就绪立即结束轮询并继续后续任务，不必等满 120 秒。终端工具若返回运行中会话 ID，必须继续读取该会话结果，不能将其视为查询完成。

1. 刷新 `devecocli emulator list`，取得选定实例启动后的 Serial；不把 Name 当作 HDC 序列号。
2. 目标 Serial 出现在 HDC 列表才算连接就绪；其他已运行模拟器不算本次启动成功。
3. CLI 不可用或列表没有 Serial 时，对照启动前后的 target；只有唯一可确认目标时直接使用，多候选按步骤 1 消歧。
4. 启动进程明确报错则停止并保留输出；启动命令退出码为 0 也不能替代 HDC 就绪检查。**默认最多等待 120 秒；到达 120 秒仍未检测到所选目标连接，立即终止本轮轮询和后续构建、推包、安装、启动流程。** 不延长等待、不继续重试、不重复发起 start。报告超时及最后一次 HDC 输出；仅在本次确有启动日志时读取并附上，否则说明未采集后台日志，随后结束本轮任务，不自动进入进一步排查。这里的“终止”指终止本轮任务，不自动杀掉模拟器或后台启动进程。

**本步骤完成条件**：已确认所选实例的 Serial 出现在 HDC 列表并记录为 `deviceId`，或已报告明确失败/等待超时（多候选无法消歧时按步骤 1 请求用户选择）。只有后台 PID、模拟器窗口或实例列表中的运行状态，都不足以宣布启动就绪。

旧 `Emulator -hvd` / Device Manager 启动后同样使用此轮询，替代兼容文档中“仅重试一次”的旧等待方式。

## 步骤 4：签名检查、清理与构建

在工程根读取 `build-profile.json5`，确认本次 product、可运行模块的 `name/srcPath`、target 和签名引用；不把多模块列表首项一律当作入口。

**签名粗检保留原策略**：检查 `app.signingConfigs` 是否非空、对应项是否含实际材料而非空对象/占位符、当前 product 引用是否匹配，不输出密码或私钥。模拟器调试中未就绪仍可尝试编译安装，但须醒目说明部分 Kit（如 Map Kit）可能出现空白页，建议用 `setup_signing` 或 HarmonyOS Developer Suite 的元服务签名入口补齐后重验；不承诺未签名一定安装成功。实际签名错误以日志为准。

保留本技能推包前清理策略；有 CLI 时用构建清理代替直接删除模块目录：

```bash
devecocli build clean
devecocli build --product default --modules entry --build-mode debug
```

`default`、`entry` 替换为实际 product、模块（需要时为 `module@target`）。清理失败停止。若仅 clean 不受支持，按兼容流程清理已核对的模块输出，再执行支持的 CLI build；build 不受支持时才用旧编译分支。

确认退出码为 0、日志无构建错误，并从本次输出定位更新的 HAP/HSP，核对分包依赖。不将 product 级 `.app` 当作本地安装输入，不凭旧 HAP 存在判断构建成功。`*-signed.hap` 文件名不能证明签名配置有效。

## 步骤 5：安装并启动

**每次构建、安装或启动前重读包名**：读取最新 `AppScope/app.json5 → app.bundleName`，应用本次 product 的包名覆盖；从目标模块 `module.json5` 读取 `abilities[].name` / `mainElement`。签名、关联应用或重新生成后尤其不可沿用旧值；变化时简短告知用户。

步骤 4 已成功构建匹配产物时，用 CLI 安装并启动，避免重复编译：

```text
devecocli run --product default --module entry --build-mode debug --device {deviceId} --ability {abilityName} --skip-build
```

所有示例参数替换为实际值，含空格时加引号。仅产物与本次配置、源码一致时用 `--skip-build`，否则先完成步骤 4。run 不支持 `--skip-build` 时可用受支持的完整 run。不默认添加会卸载并可能清除数据的 `--uninstall`。

CLI 缺少 run 或不能指定目标，或任务是安装用户指定的独立 HAP（当前帮助没有对应输入）时，保留 [兼容文档步骤 3](references/legacy-cli.md#legacy-install) 的定向 HDC：`aa force-stop` → 临时目录 → `file send` → `bm install` → 清理 → `aa start`。所有命令指定已确认的 deviceId；失败立即停止。Windows 本地 HAP 用带扩展名的完整路径并加引号，设备临时路径用 `/`。

仅执行单步停止、传文件、安装、启动或 CLI 未覆盖的操作时仍用对应 HDC 命令，不为替换命令额外触发构建安装；每次涉及包名的操作前仍重读。

## 步骤 6：按需关闭模拟器

用户要求关闭或任务已约定关闭时，指定本次目标。下面是两种替代写法，选一种执行：

```text
devecocli emulator stop "MyPhone"
devecocli emulator stop 127.0.0.1:5555
```

stop 必须有名称或序列号，可传多个。刷新实例与 HDC 列表验证已停止；不因构建失败自动关闭用户原本运行的模拟器。

## 保留的诊断与失败处理

- 启动失败：保留实际可用的输出、退出状态及本次日志（如有），不假定 Windows 直接启动会生成日志；许可回到步骤 2，HDC 按有界轮询检查，不循环重启。
- CLI 启动即报 Node 错误：检查实际 Node 路径与版本，不误判为命令缺失或源码编译失败。
- 构建/签名失败：修复原始错误后用同一入口重试，不绕过支持的 CLI。
- ASCF 依赖缺失：安装报 `dependent module does not exist`（如 9568305 / 95683052），且模块依赖 `com.huawei.hms.ascfruntime` 时，保留共享库检查：

```text
hdc -t {deviceId} shell bm dump-shared -n com.huawei.hms.ascfruntime
```

`bm dump -n` / `bm dump -a` 查询普通应用，不能替代共享库检查。

交付时报告实际目标名称/Serial、使用的 CLI 或兼容分支、构建产物及安装启动结果。未执行和失败的步骤明确说明，不把模拟器窗口出现等同于应用运行成功。
