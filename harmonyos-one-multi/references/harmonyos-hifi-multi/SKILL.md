---
name: harmonyos-hifi-multi
description: 根据 HarmonyOS 工程现有页面和指定设计方案，生成并校验手机、折叠屏、平板的高保真 HTML 预览。适用于 ArkUI/ArkTS、WebView/H5、React Native/RNOH、Flutter 以及混合页面。用户要求多设备高保真、HTML 设计稿或 Workflow 已选批次预览时使用。
---

# HarmonyOS 一多高保真预览

当前 Agent 从工程源码还原页面，按目标方案绘制可独立打开的 HTML。可直接指定页面，也可由 Workflow 在方案设计阶段传入批次。

1. **确定输入。** 取得工程路径、页面及其宿主、预览要表达的变化和目标设备。独立调用沿用用户指定的输出位置，未指定时在工程下生成 `hifi-preview.html`。Workflow 调用沿用传入的 Issue、设备范围和输出路径，按批次交回预览供确认。
2. **读取源码。** 按下表确定渲染页面的框架。从对应文件核实导航、区块、文案、列表数据源、资源和窗口变化分支。混合页面分别记录宿主提供的空间与内容层如何布局。已有领域分析可复用，绘图前仍需核对当前源码。
3. **生成预览。** 读取[设计规范](references/hifi-design.md)及 [HTML 生成规范](references/hifi-html.md)，在每个目标窗口绘制同一页面。每项变化映射到原框架的文件、组件和实现方式。
4. **校验与交付。** 用[校验脚本](scripts/hifi_check.py)检查 HTML 结构及浏览器几何。核对各页与源码的对应关系，记录实际执行的检查，打开预览并交付 HTML 路径。批次确认和后续施工由调用方处理。

| 页面框架 | 从源码确认什么 | 实现映射举例 |
|---|---|---|
| ArkUI / ArkTS | 路由、Tabs 宿主、`build` / `@Builder`、ForEach 数据和资源。可使用本 Skill 的 [ArkTS 页面摘要脚本](scripts/hifi_facts.py) 提取 .ets 摘要 | 对应 .ets 组件的 GridRow、List.lanes、Navigation |
| WebView / H5 | Web 加载入口、前端路由、HTML 或 Vue/React 模板、全局与组件 CSS、viewport 和媒体查询。依据实际视口还原 px、rem 或百分比 | Vue 模板的卡片列表与 CSS Grid 列数，Web 容器的单独约束 |
| React Native / RNOH | 导航器中的 Screen、JSX 组件树、FlatList 数据、StyleSheet、窗口及安全区逻辑 | 对应 TSX 组件的 flex 布局、列数和窗口宽度分支 |
| Flutter | 路由、页面 Widget 树、列表数据、布局约束、MediaQuery / LayoutBuilder、主题和资源 | 对应 Dart Widget 的 Row、Expanded 或 GridDelegate |

设备资料优先复用调用方已取得的档案和窗口信息。缺少规格时按 `harmonyos-knowledge-onemulti` 查询，云端数据缺失时可使用已安装的 UI Skill 的 `references/device-matrix.md` 作为本地参考。独立调用也可使用用户指定的逻辑窗口尺寸，并在预览中注明来源。

所有框架共用 HTML 结构和几何检查。目前自动源码映射支持 ArkTS 摘要文件。H5、RN、Flutter 的文案、列表和导航按所读源码逐项核对，在 `overview` 标明核对方式。混合预览分页面记录自动映射覆盖范围。
