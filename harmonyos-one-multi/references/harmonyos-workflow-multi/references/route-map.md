# 可执行路由表格式

`$OM/output/route-map.json` 是第一步生成、第四步消费的唯一可执行路由输入。模型必须按本文生成合法 JSON；不得用 Mermaid、Markdown 表格或自然语言路径替代。图形只可由该 JSON 派生用于人工查看，不参与测试。

## 生成方式

### 局部分析路径

用户明确指定单个页面、组件或文件，且分析其直接依赖后确认不需要继续发现其他页面时，不运行 `project-scan.py`。读取目标页、承载它的容器或注册表、直接入口、直接出口和公共依赖，由模型直接生成局部 `route-map.json`。该文件只覆盖本次目标对应页面的可达路径，不要求补齐工程内其他页面的路由链路。

```text
目标页面 → 入口容器与直接跳转 → 核实用户动作 → route-map.json
```

### 原生工程扫描路径

原生 ArkTS 涉及多个页面、模块、公共能力或全工程，或者范围仍需发现时，无论最终生成几个批次，都执行扫描；不按最终批次数判断：

```bash
python3 $OM/scripts/project-scan.py . --json
```

`project-scan.py` 一次遍历并向 stdout 输出 `pages / nodes / edges / unresolved / orphanRoutes`，不生成第二个正式扫描文件。模型结合源码核实候选页面、Tabs、动态变量、ViewModel 调用归属、按钮动作和条件分支后，直接生成唯一的 `$OM/output/route-map.json`：

1. 静态可确定且已核实的节点和边写入 `routes[].steps`。
2. 同一目标存在多个入口或条件分支时拆成多个 `routeId`。
3. 无法核实的动态目标写入 `unresolved`，不得猜测或用坐标直达。
4. 最终 `routes` 覆盖全部批次，每条路径都能从应用入口顺序执行到 `targetPage`。

### H5、RN、Flutter 路径

按 [框架接入](framework-workflow.md) 从实际页面、导航或功能入口直接整理路径，不强制执行 `project-scan.py`，也不要求全工程路由图。该 JSON 只是本次批次验证的访问说明，不是框架路由配置。

- `targetPage` 使用任务根相对的真实源码路径，如 `web/src/pages/Login.vue`、`rn/src/screens/Home.tsx`、`flutter/lib/pages/cart.dart`；多仓目录约定见框架接入。
- `launch.target` 写实际宿主启动目标或已确认的 Web 入口 URL，`desc` 说明加载方式；不得为 H5/RN/Flutter 虚构 `entry/EntryAbility`。
- 后续步骤保留统一动作；`text/id/type` 指当前操作工具实际可定位的目标。源码中的 DOM id、RN testID、Flutter Key 不保证设备工具能找到，必须核实；不支持时记录缺口，不把宿主容器当成内部目标页。
- 每批记录需要验证的目标页面；有可执行入口时写已核实步骤。缺宿主或运行入口时按下文记录不可执行原因，不能为了建立批次虚构 `launch`。

## 顶层结构

```json
{
  "schemaVersion": 1,
  "routes": [],
  "unresolved": []
}
```

- `schemaVersion`：固定为 `1`。
- `routes`：本次验证的目标路径数组，至少一项；已核实入口填写步骤，暂不可执行则填写原因。
- `unresolved`：仍无法确定的动态路径；没有时写空数组，不得把猜测写进 `routes`。

## 路径结构

一个 `routeId` 只表示一条从应用入口到目标页面的线性路径。路径可包含任意数量的步骤；存在分支或多个入口时拆成多个 `routeId`。

```json
{
  "routeId": "R-B02-NEWS-DETAIL",
  "batchId": "B02",
  "targetPage": "feature/news/src/main/ets/pages/NewsDetail.ets",
  "steps": [
    {
      "stepId": "S01",
      "action": "launch",
      "desc": "启动应用，进入首页入口 Index",
      "target": "entry/EntryAbility",
      "expectPage": "Index"
    },
    {
      "stepId": "S02",
      "action": "tap",
      "desc": "点击底部“首页”页签",
      "locator": { "by": "text", "value": "首页" },
      "expectPage": "HomePage"
    },
    {
      "stepId": "S03",
      "action": "swipe",
      "desc": "在首页向上滑动，找到新闻区域的“更多”入口",
      "direction": "up",
      "distance": "medium"
    },
    {
      "stepId": "S04",
      "action": "tap",
      "desc": "点击新闻区域的“更多”，进入新闻列表",
      "locator": { "by": "text", "value": "更多" },
      "expectPage": "NewsListPage"
    },
    {
      "stepId": "S05",
      "action": "tap",
      "desc": "点击新闻列表第二项，进入详情页",
      "locator": { "by": "type", "value": "List/ListItem[1]" },
      "expectPage": "NewsDetail"
    }
  ]
}
```

字段要求：

| 字段 | 要求 |
|---|---|
| `routeId` | 全文件唯一，推荐 `R-<batchId>-<语义名>` |
| `batchId` | 必须命中 `decisions.json.batches[].batchId` |
| `targetPage` | 工程相对源码路径，必须属于对应批次 |
| `steps` | 可执行路径为非空有序数组；暂不可执行时为空，并填写 `unavailableReason` |
| `unavailableReason` | 仅暂不可执行路径填写的非空原因；与非空 `steps` 互斥，不是通过状态 |
| `stepId` | 当前路径内唯一，使用 `S01`、`S02` 递增 |
| `action` | 仅使用 `launch / tap / swipe / input / back / wait` |
| `desc` | 必填非空字符串，放在 `action` 后，用简短中文说明具体动作和操作对象 |
| `expectPage` | 页面跳转后填写，用于中途失败定位；不发生跳转时可省略 |

`desc` 必须与动作参数一致，只用于说明动作；执行仍按 `action` 及其参数，不以描述替代定位器或页面断言。

暂未提供宿主、启动入口或必要访问条件时，可记录真实目标文件及原因，使源码分析、SPEC 和施工继续进行：

```json
{
  "routeId": "R-B01-CART",
  "batchId": "B01",
  "targetPage": "flutter/lib/pages/cart.dart",
  "steps": [],
  "unavailableReason": "仅提供 Flutter 包源码，未提供可运行的 HarmonyOS 宿主"
}
```

这不是可执行路径。第四步不启动该路径、不把空步骤当作成功，相应计划项标记 `not_verified` 并保留原因。补齐入口后回到方案阶段更新路径并重新冻结，才能执行对应验证；不可执行原因不要求生成第二份问题清单。

## 定位器锚点

`tap` / `input` 的 `locator.by = text` 只允许锚定**静态文案**：源码中以字面量出现、运行期不变的字符串（页签名、固定按钮、栏目标题、对话框选项）。由运行数据派生的文本——列表项内容、用户生成内容、接口或 Mock 数据经数据绑定展示的字段——不得作为 text 定位值：此类内容的取值与顺序不受路由控制，以其为锚点的路径随数据变化失效。

路径需要经过列表项到达目标页时，按以下顺序处理：

1. 沿数据流核实列表的**展示顺序**（排序、过滤、分组逻辑以源码为准）；数据数组的下标顺序不构成展示顺序的证据。
2. 展示顺序已核实且稳定时，`locator` 使用结构锚点（`by: type`，取布局树中可唯一定位的组件路径，如 `List/ListItem[1]`）或已核实的稳定 id；`desc` 描述操作意图（如“点击列表第二项进入详情页”），不写入具体数据值。
3. 展示顺序无法核实或列表内容运行期可变时，改用不依赖数据内容的稳定入口（固定按钮、搜索直达）到达目标页；无稳定入口时，该路径记入 `unresolved` 或填写 `unavailableReason`，不得以数据数组的任一元素内容作为定位值。

结构锚点与 id 的可执行性按消费工具的定位能力核实，沿用本文 H5/RN/Flutter 路径的既有要求：不支持时记录缺口，不为建立路径虚构定位值。

动作参数：

- `launch`：必须有 `target`。
- `tap`：必须有 `locator`；`locator.by` 仅使用 `text / id / type`，`value` 不得为空。
- `swipe`：必须有 `direction`，仅使用 `up / down / left / right`；`distance` 可用 `short / medium / long`。
- `input`：必须有 `locator` 和字符串 `value`。
- `back`：不需要额外参数，可填写 `expectPage`。
- `wait`：必须有正整数 `timeoutMs`，只用于等待确定的页面或状态就绪，不得替代断言。

## 与验证计划关联

路由表不保存 `checks`。第二步生成 SPEC 时，在每个 `verification` 项中引用已有 `routeId`，明确验收目标页的访问路径：

```json
{
  "form": "foldable",
  "orientation": "portrait",
  "foldState": "expanded",
  "checkId": "detail-two-column",
  "routeId": "R-B02-NEWS-DETAIL",
  "check": "展开态新闻详情位于左栏，相关推荐位于右栏，两栏同时可见且无截断",
  "status": "not_verified",
  "reason": "尚未执行"
}
```

`builtin` 职责为：

```text
route-map.json：routeId → 如何到达页面
decisions.json：issueId + form + checkId → 使用哪个 routeId、检查什么
evidence/index.json：实际步骤、证据和结果
```

同一路径可被多个验证项复用，但 `routeId` 的 `targetPage` 必须属于该 Issue 的 `pages`，且路由与 Issue 属于同一批次。Issue 只声明 1–3 个去重的真实运行页面；`pages` 的每个成员至少有一条验收项到达，验收路由目标集合必须与 `pages` 集合一致。只比较验收项和页面数量、仅处于同一批次、或在路线中途经过页面，都不算完整覆盖。

`verification` 不重复保存页面字段。测试目标由 `routeId → targetPage` 精确解析，生成的 Case 页面身份必须与该目标一致；不同页面分别组织用例和结果。选择多模态后每页至少一个用例，全部确认检查仍须覆盖；缺设备或不可达时保留未验证及原因。仅基础测试保留逐页验收要求，不强制生成设备用例。没有页面导航需求的构建或静态检查不写入 `verification`，也不虚构 `routeId`。

`pipeline` 的实际用例也通过 `routeId` 引用已核实路径，不改写路由文件；执行与回写规则集中在第四步的 [验证入口](verification.md)。

## 未解析项

```json
{
  "source": "feature/news/src/main/ets/viewmodel/NewsVM.ets:86",
  "target": "动态变量 routeName",
  "reason": "无法静态确定目标页面"
}
```

`unresolved` 只记录事实，不参与自动执行。若某个已确认验证项只能依赖未解析路径，该项必须记为 `not_verified`，不得改用坐标直达或临时猜测路径。

## 生成与执行规则

1. `routes` 必须覆盖全部批次；每个 `targetPage`、`batchId` 和步骤都要来自工程事实，定位锚点符合[定位器锚点](#定位器锚点)规则——数据数组的元素内容不构成工程事实。缺运行条件用 `unavailableReason` 表达，不要求补齐全工程路由。
2. 禁止保留 `TODO`、`TBD`、`待规划`或空定位器；无法确认的内容写入 `unresolved`。
3. `builtin` 第四步按 `verification.routeId` 查找并逐步执行路径；不可执行项记为未验证，带 `expectPage` 的步骤先确认页面，失败时停止该路径并记录 `routeId + stepId + expected + actual`。`pipeline` 按实际用例的访问步骤执行与记录。
4. 测试只读取已通过校验且哈希已冻结的 `route-map.json`，不得在第四步重新生成、修改或搜索替代路由文件。
