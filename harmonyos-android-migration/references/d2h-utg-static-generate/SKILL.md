---
name: d2h-utg-static-generate
description: 迁移主流程的 Android 静态分析入口，在 Skill 内调用 droid2hmos/AppGraph CLI 生成只读 Facts，再复用应用图生成 UTG、点击路径和采集计划，以源码证据驱动 AI 补充纠错并输出离线 utg.html。也支持独立 UTG 分析；不操作设备或修改应用源码。
---

# AppGraph 驱动的静态 UTG

这是迁移流程的默认静态分析入口。主 Agent 加载本 Skill 并提供 Android 源码目录、迁移工作区，由本 Skill 调用分析 CLI；主流程不另行触发分析。AppGraph 提供工具生成的确定性事实，生成后保持只读；UTG 和 AI 发现属于消费方派生产物，不把 AI 结论注入 AppGraph 或 `.migration/spec/facts/`。

所需 AppGraph 和 droid2hmos 能力由 `managing-d2h-toolchain` 的清单统一检查和准备；本 Skill 不声明版本，也不安装或升级 CLI。

## 迁移主流程入口

进入本 Skill 前，主 Agent 已完成工程配置及当前阶段所需的准备检查。迁移工作区为 `<源码父目录>/<源码目录名>-migration/.migration/`，已有现场时沿用其实际路径。

1. 在本 Skill 内执行受管分析，检查退出码及返回结果；失败时报告并停止依赖该结果的步骤：

   ```bash
   droid2hmos analyze android <android-source>
   ```

2. 确认本次生成的 `<migration-workspace>/spec/index.json`、`spec/facts/`（含 `facts/native-libs.json` 原生库分片）和 `appgraph/app-graph.json` 存在，核对源码与分析结果。复用这份 AppGraph，不再执行第二次 `appgraph build`：

   ```bash
   python <skill>/scripts/generate.py --project-root <android-source> --workspace <migration-workspace>/utg --appgraph <migration-workspace>/appgraph/app-graph.json
   ```

3. 按下文完成源码核验、独立 AI 修补和统一重建。已有 UTG 工作区需显式使用 `--force`；源码或 AppGraph 变化时重新核验旧修补，不能沿用过期指纹。
4. 将 Facts 位置、受管分析结果、UTG 产物及未解析项交回主 Agent，由主 Agent 接续报告初始化与 Task Plan。`facts/native-libs.json` 的 `present`/`usageCase`/`libraries`/`loadCalls` 原样转交（其处置归 `d2h-native-library-build`，本 Skill 不做 ELF/符号深检）。UTG discoveries 不替代 Kernel 的 correction/review，也不替代受管分析证据。

Android 分析不运行 Gradle、不启用 `--resolve-dependencies`，不需要 APK 或 Android 设备。已有图缺失时报告分析产物不完整，不在主流程模式中静默切换到独立建图。

## 独立 UTG 输入与运行

要求 Python 3.9+、已有的 `appgraph` CLI，以及真实 Android 源码目录。默认工作区为 `<源码父目录>/<源码目录名>-migration/.migration/utg/`；已有迁移现场时显式传入其 UTG 目录。

```bash
python <skill>/scripts/generate.py --project-root <android-source> --workspace <utg-workspace>
# 使用显式选定的已有 AppGraph，跳过 build：
python <skill>/scripts/generate.py --project-root <android-source> --workspace <utg-workspace> --appgraph <app-graph.json>
```

独立模式未提供现有图时执行 `appgraph build --platform android --out ...`；只生成 UTG，不替代迁移主流程所需的受管 Facts 分析。不启用 Gradle 依赖解析，不安装或升级 CLI。分析失败必须报告，不能静默改为纯 AI 建图。当前仅接受 Android AppGraph schemaVersion 1。

## 静态投影与核验

脚本优先消费 AppGraph 的 `interactionGraph`，保留页面身份、粗细图别名、控件使用上下文、导航调用点和调用链证据；没有该字段时兼容旧版图。候选节点、歧义归属、无源码行号和未解析目标进入 `review-worklist.json`，不会猜测目标或选择首个页面。

多个已确认启动页面使用不可采集的逻辑入口节点，各入口保持独立边。只有 Manifest 明确提供的启动组件才生成 `start-activity` 操作；缺少启动参数时路径不可执行。宿主关系不直接视为进入关系，只有有证据的初始路由才能生成 `navhost-start`。

返回、弹层关闭和外部 Intent 保留在图元数据的 `boundary_transitions` 及对齐表中：未确定实际目标页面时不建立猜测的页间边。外部 Intent 的实际处理应用仍由运行时解析，不代表已确认浏览器或设备行为。Compose testTag 仅为静态选择器候选，未证明设备树中的可执行映射时不直接转为 ADB resource-id。

读取 `appgraph-utg-facts.json` 和核验清单，结合源码全面检查路由注册、封装函数、方法引用、弹窗、返回、入口和状态条件。不能仅检查脚本已列出的缺口。核验已有导航的触发位置和归属；判断到达条件及实际可执行选择器时读取资源与源码。自然语言操作提示不能作为运行时选择器。

`review-worklist.json` 的 `navigation_candidates` 保留 AppGraph 导航候选两端、路由键和证据；`navigation_review` 显示导航待核验数量。必须逐条以源码处置导航候选（确认新增、修正或排除），并扫描候选之外的封装调用与方法引用。用 `resolved_findings` 关闭已处置的导航告警，保留排除理由与源码行；`navigation_review.status=pending` 时只可称为基础投影或未完成的源码核验，不可报告完整静态 UTG 识别率。导航已核验不意味着所有到达条件和设备选择器已确认。

可复用弹层组件的定义不等同于可进入的独立页面。检查各调用位置与显示条件；同一组件在多个宿主页面使用时，为有证据的调用实例建立独立节点与宿主边，并排除孤立的通用组件投影。不要仅因类型名包含 `Screen` 就接受页面身份；先确认它不是主题枚举、网络状态等数据值。

按 [修补契约](references/discoveries.md) 写入 `discoveries.json`。有明确证据时自动修补，不要求逐条用户确认；不确定的保留 `unresolved`，不编造反向边或运行时确认。无有效入口时先补充有证据的入口再重建；不要伪造根节点。

```bash
python <skill>/scripts/generate.py --project-root <android-source> --workspace <utg-workspace> --appgraph <app-graph.json> --discoveries <utg-workspace>/discoveries.json --force
```

`--force` 仅用于本次已选定工作区的派生产物重建。源码或输入图发生变化时旧修补被拒绝；重新生成基础图并重新核验修补，不能只更改指纹绕过检查。

## 交付和下游

输出 `appgraph-utg-facts.json`、`review-worklist.json`、`discoveries.json`、`utg-facts.json`、`utg.json`、`click_paths.json`、`page.json`、`generation-report.json`、`utg.html`。新契约输入还输出 `appgraph-utg-alignment.json`，记录基础来源映射、未投影对象、修补审计及最终节点边身份。复用相邻 `d2h-utg-ai-generate/scripts/` 的规范化、路径、采集计划和可视化代码，两项 Skill 必须一起安装。

HTML 离线展示图、来源、源码证据、修补前对象和未解析项。`static-only` 不代表设备可达；缺少到达规则或路径操作选择器的页面标记 `capture=false`。按清单继续源码核验，而不是为了提高数量猜测条件。

需要设备采集时交给 `d2h-utg-ai-generate` 的已有计划采集入口，传入本工作区的 `page.json`，不要再次建图。报告基础/修补节点边数量、采集不可执行原因、未解析入口或关系及绝对输出路径。
