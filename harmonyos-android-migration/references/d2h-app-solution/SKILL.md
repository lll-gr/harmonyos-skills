---
name: d2h-app-solution
description: Extract an auditable inventory.json containing a one-to-four-level user-facing feature inventory from Android, HarmonyOS, iOS, Flutter, React Native, or web source repositories, including whether each feature should be developed, implementation status, MVP/core/full release stage, per-feature technology stack, SDK/SO dependencies, Android permissions, confidence, and source citations. Use for code-based function discovery, navigation reconstruction, platform coverage comparison, or migration planning.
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

运行扫描器；扫描器只生成检索种子，不直接决定最终功能。扫描结果必须写入系统临时工作目录，不能写入 `inventory.json` 所在交付目录：

```bash
EVIDENCE_DIR="$(mktemp -d)"
python3 <skill-dir>/scripts/scan_repositories.py \
  --repo android=/abs/path/to/android-app \
  --repo harmony=/abs/path/to/harmony-app \
  --output "$EVIDENCE_DIR"
```

读取临时目录中的 `scan-summary.json`、`candidate-files.tsv` 和 `technical-files.tsv`，再用 `rg` 定点追踪高分文件。`technical-files.tsv` 用于定位实现语言、构建依赖、原生库和权限线索；扫描结果仍只是检索种子。大仓库不要从所有业务类开始逐文件阅读。完成 `inventory.json` 校验后清理该临时目录；交付目录最终只能包含 `inventory.json`。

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

唯一交付物是 `inventory.json`，不得生成 `feature-inventory.md`、`feature-inventory.csv`、XLSX、分析报告或其他派生清单。完整读取 [inventory-schema.md](references/inventory-schema.md) 后按下列格式写入；详细字段枚举、证据约束和最小示例以该规范为准：

```json
{
  "schema_version": "1.2",
  "title": "应用功能清单",
  "language": "zh-CN",
  "max_depth": 4,
  "repositories": [
    {
      "id": "android",
      "label": "Android",
      "path": "/absolute/repository/path",
      "platform": "android",
      "revision": "git commit or working-tree"
    }
  ],
  "features": [
    {
      "entry_context": "returning_user",
      "path": ["一级功能", "二级功能"],
      "kind": "action",
      "trigger": "用户如何触发",
      "effect": "用户看到的结果",
      "conditions": [],
      "should_develop": true,
      "release_stage": "mvp",
      "release_rationale": "版本阶段判定依据",
      "capability_key": "optional.stable_key",
      "notes": "",
      "implementations": {
        "android": {
          "status": "uncertain",
          "confidence": "low",
          "technology_stack": [],
          "technology_evidence": [],
          "external_dependencies": {
            "status": "uncertain",
            "items": [],
            "negative_searches": [],
            "notes": ""
          },
          "android_permissions": {
            "status": "uncertain",
            "items": [],
            "negative_searches": [],
            "notes": ""
          },
          "evidence": [],
          "negative_searches": [],
          "notes": ""
        }
      }
    }
  ],
  "open_questions": [],
  "excluded_candidates": []
}
```

`features[].should_develop` 是必填布尔值：`true` 表示纳入 HarmonyOS 开发范围，`false` 表示明确不开发。它不表示任一源码仓是否已经实现；已有实现仍由 `implementations.<repo_id>.status` 表达。源码中发现且属于正式产品范围的功能默认写 `true`；只有用户明确排除时才能写 `false`，并在 `notes` 记录排除依据。不得根据实现难度、平台差异、依赖缺失或模型判断擅自写 `false`。

每条实现状态都必须带置信度和源码证据；`absent` 必须带负向检索说明。

运行校验：

```bash
python3 <skill-dir>/scripts/validate_inventory.py \
  /abs/path/to/inventory.json
```

先修复所有 error，再逐条复核 warning。高置信“已实现”若缺少可见性与交互/路由两类独立证据，必须降级或补证据。

## 最终质量门槛

- 所有路径都从明确入口上下文可达，或被标记为 `unreachable/uncertain`。
- 每个层级名称都是用户语言，不是裸路由名、类名或资源键。
- `implemented/partial/mock` 至少有交互或路由证据；高置信项同时有可见性证据。
- 不把测试、文档、注释或未使用字符串当作唯一实现证据。
- 每个 `absent` 都有负向检索说明；无法排除动态行为时使用 `uncertain`。
- 比较模式保留各仓独立状态、置信度、证据和备注。
- 四级之外的折叠、同义词归并和产品差异都有审计说明。
- 每条功能都有布尔型 `should_develop`；未获用户明确排除的正式功能不得标记为 `false`。
- 每条功能都有版本阶段和判定理由；缺少产品定位时使用 `uncertain`。
- 每个已实现/部分实现/mock 的仓实现都有功能级技术栈证据。
- SDK/SO 依赖明确记录是否存在、开闭源属性与用途；`none` 有负向复核，无法证明开闭源时使用 `unknown`。
- Android 实现逐功能说明权限依赖；Manifest 声明与运行时申请/受保护 API 调用没有混为一谈。


功能清单是独立分析产物，只用 `should_develop` 记录用户明确的开发范围选择。开发轮次、执行进度和验收状态仍由调用方维护；本 Skill 不创建执行计划或运行状态。返回 `inventory.json` 路径、来源、未决项及需要补充的信息即可。
