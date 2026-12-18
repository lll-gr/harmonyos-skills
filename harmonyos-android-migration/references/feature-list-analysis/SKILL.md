---
name: feature-list-analysis
description: Extract an auditable one-to-four-level user-facing feature inventory from Android, HarmonyOS, iOS, Flutter, React Native, or web source repositories, including implementation status, MVP/core/full release stage, per-feature technology stack, SDK/SO dependencies, Android permissions, confidence, and source citations. Use for code-based function discovery, navigation reconstruction, platform coverage comparison, migration planning, or Chinese Excel/JSON/Markdown checklists.
---

# 提取应用功能清单

从“用户能看到并操作什么”出发重建功能树。不要把目录树、类名列表或字符串资源列表直接当成功能清单。

## 输入与默认值

收集以下输入；只有缺失项会实质改变结果时才询问：

- 一个或多个应用代码仓路径；为每个仓指定稳定的短 ID 和展示名。
- 输出目录。
- 可选的产品变体、登录态、账号态、首次启动态或目标语言。
- 可选的参考清单。参考清单只定义粒度和命名风格，不得覆盖源码事实。

默认分析可发布的主应用变体、首次启动与回访用户两个入口上下文、最多四级路径，并输出中文名称。

由 `d2h` 完整迁移流程调用时，输出目录固定为 Android 工程同级 `<工程名>-migration/.migration/feature-analysis/`，机器事实源固定命名为 `inventory.json`；单仓 Android 输入使用稳定仓 ID `android`、平台 `android`，并在 `repositories[].revision` 记录当前提交或 `working-tree`。独立调用仍使用用户指定输出目录。

## 核心约束

1. 只收录用户可感知的页面、区域、控件、菜单、对话框、设置项和操作结果。
2. 先证明入口可达，再证明控件可见，再证明交互与结果。仅有字符串、类名、资源或测试名称不能证明功能存在。
3. 测试、文档、截图和注释只能补强源码证据，不能单独支撑“已实现”。
4. 不把后端能力、工具模块、示例目录、UI catalog、debug 页面或未接入入口的页面默认列为正式功能。
5. 不用“未搜到”直接判定“无”。只有完成同义词、路由、入口、交互、资源和调用链复核后，才标记 `absent`；否则标记 `uncertain`。
6. 不为凑齐四级而虚构中间节点。路径可以在任意一级结束。
7. 同一功能从不同父入口进入时保留不同路径；只有交互语义、目标和前置条件等价时才跨仓对齐。
8. 版本阶段按用户价值链判定，不把代码复杂度或推测的历史发布时间当作版本依据。
9. 技术栈、SDK/SO 和权限必须关联到具体功能实现；仓库级依赖、Manifest 权限或某类文件存在不能自动套用到所有功能。
10. 开闭源属性必须有许可证、源码或权威依赖元数据证据；无法证明时写 `unknown`，不要按厂商或包名猜测。

## 工作流

### 1. 建立确定性证据索引

运行扫描器；扫描器只生成检索种子，不直接决定最终功能：

```bash
python3 <skill-dir>/scripts/scan_repositories.py \
  --repo android=/abs/path/to/android-app \
  --repo harmony=/abs/path/to/harmony-app \
  --output /abs/path/to/run/evidence
```

读取 `scan-summary.json`、`candidate-files.tsv` 和 `technical-files.tsv`，再用 `rg` 定点追踪高分文件。`technical-files.tsv` 用于定位实现语言、构建依赖、原生库和权限线索；扫描结果仍只是检索种子。大仓库不要从所有业务类开始逐文件阅读。

### 2. 识别平台与正式入口

按需读取 [framework-evidence.md](references/framework-evidence.md)。逐仓确认：

- launcher/ability/application 入口和实际发布变体；
- 首次启动、未登录、已登录、无账号、有账号、深链等入口上下文；
- 主页面、导航壳、tab、drawer、toolbar 和路由宿主；
- 被 feature flag、权限、账号状态、构建 flavor 或 mock 数据控制的分支。

把 demo、preview、test、catalog、benchmark、sample 和未被正式入口引用的页面从主图隔离。

### 3. 重建可达交互图

从每个正式入口做有界遍历：

1. 解析路由声明和目标页面。
2. 解析可见文案、菜单标题、图标的 content description/无障碍标签。
3. 关联点击、手势、提交、选择、tab 切换和菜单展开回调。
4. 沿回调追到导航目标、对话框、状态变化或外部系统行为。
5. 记录控制显示/可用性的条件。
6. 对动态路由、反射、DI、服务端配置或运行时菜单保留 `uncertain`，不要猜测。

每条候选至少保留：入口上下文、父路径、用户可见名称、触发方式、目标/效果、条件、源码位置和证据类型。

### 4. 分析版本阶段与技术约束

完整读取 [technical-analysis.md](references/technical-analysis.md)，逐功能补充：

- `release_stage`：`mvp|core|full|uncertain`，并说明基于用户价值闭环的判定理由；
- 每个仓实现实际使用的 `technology_stack`，混合实现保留多个技术栈；
- `external_dependencies`：是否依赖第三方 SDK 或 SO、开闭源属性、用途、链接方式和证据；
- `android_permissions`：是否依赖 Android 权限、权限名、申请类型、触发条件、用途和证据。

依赖或权限标记为 `none` 时必须记录实际负向复核；无法排除传递依赖、动态加载、系统版本差异或插件注入时使用 `uncertain`。

### 5. 投影为一至四级功能树

完整读取 [hierarchy-rules.md](references/hierarchy-rules.md)，按用户路径而不是代码结构定级。关键规则：

- 一级是正式入口上下文中的主要可见业务表面或首个流程页面。
- 点击一级中的入口后出现的页面、菜单、弹窗或操作为二级，依次类推。
- 打开“更多”“筛选”“设置”之类的真实容器会占一级；纯代码容器不占级。
- 超过四级时，在保持用户语义的前提下折叠连续的导航壳，并在 `notes` 中记录原始完整路径。
- 并列 tab、drawer 目标、列表条目和同屏快捷操作按实际入口分别建路径。

### 6. 跨仓语义对齐

先独立完成每个仓的功能树，再对齐。不要以某一仓的目录或命名强行套另一仓。

- 名称不同但触发、目标、前置条件和效果等价：合并为同一路径。
- 页面相似但只实现 UI/mock、缺少业务效果：标记 `mock` 或 `partial`。
- 代码存在但入口不可达：标记 `unreachable`，不要写“有”。
- 仅一仓存在：另一仓在完成负向复核后标记 `absent`；证据不足则 `uncertain`。
- 产品新增功能可单独保留，不自动视为迁移错误。

### 7. 写入规范化清单

完整读取 [inventory-schema.md](references/inventory-schema.md)，先生成 `inventory.json`。每条实现状态都必须带置信度和源码证据；`absent` 必须带负向检索说明。

运行校验：

```bash
python3 <skill-dir>/scripts/validate_inventory.py \
  /abs/path/to/inventory.json
```

先修复所有 error，再逐条复核 warning。高置信“已实现”若缺少可见性与交互/路由两类独立证据，必须降级或补证据。

### 8. 生成交付物

始终交付：

- `inventory.json`：规范化事实源；
- `feature-inventory.csv`：便于脚本处理；
- `feature-inventory.md`：便于评审；
- `feature-inventory.xlsx`：面向产品和迁移评审；
- `analysis-report.md`：范围、入口上下文、未决项、排除项和质量统计。

先生成 CSV/Markdown：

```bash
python3 <skill-dir>/scripts/export_inventory.py \
  /abs/path/to/inventory.json \
  --output /abs/path/to/output
```

生成 XLSX 时使用 `Spreadsheets` 技能及其工作区依赖。把 `scripts/render_inventory_xlsx.mjs` 复制到带有 loader 提供的 `node_modules` 链接的临时目录后运行：

```bash
node render_inventory_xlsx.mjs \
  /abs/path/to/inventory.json \
  /abs/path/to/output/feature-inventory.xlsx
```

渲染并目视检查全部工作表；检查层级合并、长证据文本、状态颜色、冻结窗格和空白行。若工作区没有受支持的表格运行时，交付 JSON/CSV/Markdown 并明确说明 XLSX 阻塞原因，禁止改用未经批准的库。

CSV、Markdown 和 XLSX 中的第三方依赖列必须采用自解释字段，不得用无标签的括号顺序压缩含义。列名使用“`<仓库名>第三方 SDK/SO 依赖明细`”，单项使用如下格式：

```text
<依赖名>【依赖类型：SDK|SO 动态库；开闭源属性：开源|闭源|开源与闭源混合|待核实（仓库内证据不足）；主流程必要性：主流程必需|非主流程必需/辅助体验；链接方式：直接依赖|传递依赖|动态加载|待核实；用途：<具体用途>】
```

没有依赖时写“未发现依赖”，无法确认时写“是否依赖待确认”。禁止单独使用“未知”，必须说明待核实的字段和原因。

## 最终质量门槛

- 所有路径都从明确入口上下文可达，或被标记为 `unreachable/uncertain`。
- 每个层级名称都是用户语言，不是裸路由名、类名或资源键。
- `implemented/partial/mock` 至少有交互或路由证据；高置信项同时有可见性证据。
- 不把测试、文档、注释或未使用字符串当作唯一实现证据。
- 每个 `absent` 都有负向检索说明；无法排除动态行为时使用 `uncertain`。
- 比较模式保留各仓独立状态、置信度、证据和备注。
- 四级之外的折叠、同义词归并和产品差异都有审计说明。
- 每条功能都有版本阶段和判定理由；缺少产品定位时使用 `uncertain`。
- 每个已实现/部分实现/mock 的仓实现都有功能级技术栈证据。
- SDK/SO 依赖明确记录是否存在、开闭源属性与用途；`none` 有负向复核，无法证明开闭源时使用 `unknown`。
- 人类可读交付物中的依赖信息使用显式字段名；任何 `unknown` 都展示为“待核实（仓库内证据不足）”，不依赖字段位置或括号顺序解释。
- Android 实现逐功能说明权限依赖；Manifest 声明与运行时申请/受保护 API 调用没有混为一谈。

## 迁移规划交接

由 d2h 完整流程调用时，按 [spec-handoff.md](references/spec-handoff.md) 将 inventory.json 映射到稳定功能/范围与版本化 features.json；用户选择和当前验收状态不回写分析清单。先交架构规划确认归属，再由 d2h-spec-plan 编排增量 Spec。仅调整已有规划或看板时不强制重新扫描。
