---
name: managing-d2h-toolchain
description: 独立检查、安装或升级迁移所需的精确版本 AppGraph 与 droid2hmos CLI。
---

# 管理迁移工具链

本 Skill 是迁移流程检查和维护 AppGraph、droid2hmos 的入口。`toolchain.json` 声明精确 npm 坐标及必需的命令能力；`environment-requirements.json` 声明主机环境约束。其他 Agent/Skill 只使用通过检查的 CLI，不自行选择版本或安装。以下脚本随 Skill 一起复制，直接由 Node.js 执行。

## 检查与安装

在本 Skill 目录运行（Windows 可使用 `node.exe`）：

```sh
node scripts/manage-toolchain.mjs check
node scripts/manage-toolchain.mjs install
```

1. 首先运行 `check`。脚本读取同目录 `toolchain.json`，分别调用 `appgraph --version`、`droid2hmos --version` 和清单中声明的命令能力探针，逐项报告指定版本、实际版本及能力。全部符合时退出码为 0；缺失或不符时退出码为 1。
2. `check` 失败时运行 `install`。脚本只对缺失、版本或能力不符的工具执行 `npm install --global <精确坐标>@<精确版本>`，随后重新检查。已符合要求的工具不会重装。安装失败或安装后仍不符合要求时停止迁移并报告错误；不能静默使用其他版本。
3. 已存在的全局 npm link 默认受保护。需要替换链接时，调用方须明确要求 `node scripts/manage-toolchain.mjs install --force`；它会重新安装清单中的全部精确版本。脚本不会修改链接指向的源码目录。
4. 安装完成后再运行一次 `check`，通过后才交给 `preparing-migration-workspace`。项目级 `droid2hmos preflight` 仍由准备 Skill 执行。

首次使用本 Skill 时，要求 Node.js 22.5–24.x 和 npm 可用。工具已符合清单要求时，`check` 直接通过，`install` 不重复安装。修改依赖版本时只修改本目录的 `toolchain.json`，同步更新环境约束和测试。其他 Skill 不执行 `npm install -g`、`npm update` 或浮动版本安装。
