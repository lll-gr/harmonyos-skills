# harmonyos-skills

HarmonyOS 开发 Agent Skills 合集。一条 `npx` 命令即可把全部技能安装到 Claude Code、Cursor、Codex、OpenCode、VS Code Copilot 等 AI 编码工具的 skills 目录中。

## 包含的技能

| 技能 | 版本 | 说明 |
| --- | --- | --- |
| `deveco-cli` | 1.2.3 | DevEco CLI（`devecocli`）工作流：编译与代码规范检查、SDK 兼容性扫描、构建与错误诊断、设备/模拟器管理、UI 检查、hilog 与崩溃日志、签名、文档查询等 |
| `harmonyos-android-migration` | 1.0.0 | Android → HarmonyOS 迁移总入口，含 28 个专项子技能（功能清单、架构规划、页面开发、ArkTS MVVM、资源/图标/多语言、JNI→NAPI、Hypium 测试等） |
| `harmonyos-ascf` | 1.1.0 | 元服务转换（ASCF）总入口：小程序 / Taro → ASCF 元服务、编译打包、上架备案、华为支付、模拟器调试等 |
| `harmonyos-atomic-service` | 1.0.0 | 元服务生成总入口：PRD / 原型设计 → ArkTS 元服务开发 → `devecocli build` 构建 |
| `harmonyos-cloud-knowledge` | 1.0.0 | 云侧知识库查询：通过脚本查询 HarmonyOS API、平台能力、三方库 ohpm 适配方案 |
| `harmonyos-one-multi` | 1.0.0 | 一多（多设备）适配总入口，含 12 个专项子技能：断点/响应式/安全区、折叠屏、相机、H5/Flutter/RN 适配、批量适配与真机验证等 |

每个技能都是一个包含 `SKILL.md` 的目录（可选 `references/`、`scripts/`、`assets/`），符合 Agent Skills 规范。

## 安装使用

### 方式一：直接从 GitHub 运行（无需发布 npm）

```bash
# 安装全部技能到当前项目的 .agents/skills（通用目录，Cursor / Codex / Copilot 等都能识别）
npx -y github:lll-gr/harmonyos-skills

# 安装到 Claude Code（全局，对当前用户所有项目生效）
npx -y github:lll-gr/harmonyos-skills install --global --tool claude

# 安装给 Cursor + Copilot（项目级）
npx -y github:lll-gr/harmonyos-skills install -t cursor,copilot

# 只安装某个技能
npx -y github:lll-gr/harmonyos-skills add deveco-cli

# 查看内置技能列表
npx -y github:lll-gr/harmonyos-skills list
```

### 方式二：发布到 npm 之后

```bash
npx harmonyos-skills
npx harmonyos-skills install --global --tool claude
```

## 命令与选项

```
npx harmonyos-skills [install] [技能名...] [选项]   安装技能（默认安装全部）
npx harmonyos-skills list                          列出内置技能
npx harmonyos-skills remove [技能名...] [选项]      卸载技能（不带名称则移除全部已装技能）
```

| 选项 | 说明 |
| --- | --- |
| `-g, --global` | 安装到用户主目录（全局生效）；默认安装在当前项目目录 |
| `--dir <path>` | 自定义 skills 目录，技能文件夹直接放进该目录 |
| `-t, --tool <名称>` | 目标工具，可逗号分隔或重复指定，默认 `agents`；支持 `all` 一次安装到所有工具目录 |
| `-h, --help` | 显示帮助 |
| `-v, --version` | 显示版本 |

## 各工具对应的安装目录

| `--tool` | 工具 | 项目级（默认） | 全局（`--global`） |
| --- | --- | --- | --- |
| `agents` | 通用 / 多工具共享 | `.agents/skills` | `~/.agents/skills` |
| `codex` | OpenAI Codex | `.agents/skills` | `~/.agents/skills` |
| `claude` | Claude Code | `.claude/skills` | `~/.claude/skills` |
| `cursor` | Cursor | `.cursor/skills` | `~/.cursor/skills` |
| `copilot` | GitHub Copilot (VS Code) | `.github/skills` | `~/.copilot/skills` |
| `gemini` | Gemini CLI | `.gemini/skills` | `~/.gemini/skills` |
| `opencode` | OpenCode | `.opencode/skills` | `~/.config/opencode/skills` |
| `qwen` | Qwen Code | `.qwen/skills` | `~/.qwen/skills` |

> 安装到项目后建议把 `.agents/`、`.claude/` 等目录提交进项目仓库，团队成员即可共享这些技能。
>
> 每次安装会在 skills 目录写入 `.harmonyos-skills.json`，记录已安装技能及其版本，供 `remove` 使用。

## 安装后验证

- Claude Code / Cursor / OpenCode：输入 `/` 应能看到对应技能，例如 `/deveco-cli`
- Codex / Copilot：直接描述需求，由模型根据技能 `description` 自动加载

## 仓库结构

```
harmonyos-skills/
├── bin/
│   └── harmonyos-skills.mjs      # npx 入口（零依赖，仅用 Node 内置模块）
├── package.json
├── deveco-cli/
│   └── SKILL.md
├── harmonyos-android-migration/
├── harmonyos-ascf/
├── harmonyos-atomic-service/
├── harmonyos-cloud-knowledge/
└── harmonyos-one-multi/
```

## 本地开发与发布

需要 Node.js >= 18。

```bash
# 不安装直接本地运行
node bin/harmonyos-skills.mjs list
node bin/harmonyos-skills.mjs install --dir ./tmp-skills

# 打包并检查将发布的内容
npm pack --dry-run

# 用打包产物做一次端到端验证
npm pack
npx -y ./harmonyos-skills-1.0.0.tgz install --dir ./tmp-skills

# 发布到 npm（需先 npm login）
npm publish
```

更新技能内容或 CLI 后，记得同步修改 `package.json` 的 `version` 再提交与发布。

## 新增技能

在仓库根目录新建一个 `<技能名>/SKILL.md`，并以 `---` 开头的 frontmatter 写好 `name`、`description`、`version`，即可被 CLI 自动发现。新增目录后需要把它加进 `package.json` 的 `files` 数组，发布包里才会包含它。

## License

MIT