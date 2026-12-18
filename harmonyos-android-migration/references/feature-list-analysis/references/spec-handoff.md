# 功能清单到版本化规划、Spec 与看板

正式分析产物为 `.migration/feature-analysis/inventory.json`（schema_version=1.1），按本 Skill 的证据和清单协议生成、校验。迁移决策独立写 `.migration/feature-planning/features.json`（d2h-feature-plan/v2）；CSV/Markdown/XLSX 用于阅读，不回读为执行真源。

## 首次交接

1. 运行 validate_inventory.py，AI 核对仓库 path/platform/revision、入口、逐功能技术证据和未决项；校验通过不证明源码新鲜或行为已验收。用户要求跳过扫描时复用有来源的材料，来源缺口保留为未决，不伪造证据。
2. 按 [feature-planning.md](feature-planning.md) 将清单条目映射为稳定 feature_id/scope_id。sources 增加 kind=inventory、inventory.json 的绝对 locator 和 revision=`sha256:<原文件字节哈希>`；每条 `/features/N` 至少被一条规划功能 source_refs 引用。允许归并或分拆，但延期/排除/未决也有明确去向，不把数组位置用作长期业务 ID。
3. inventory 的 path/entry_context/trigger/effect/conditions 提供行为线索，implementations 提供逐仓实现及技术证据；这些实现状态不等于当前迁移候选已经验收。release_stage 与理由提供分层建议，不自动覆盖用户选择、user_priority、delivery 或阶段授权；uncertain 保留为开工/范围缺口，不能当默认 full 或 PASS。
4. 优先采用用户明确选择并保留仍有效的旧选择。无明确选择时依据真实最小价值闭环建立默认核心范围及必要依赖，写 scope_items、delivery.target=core、层级与默认原因，不冒充逐项授权；超出明确范围的取舍交用户。
5. 校验版本化功能计划，完整迁移先交 `d2h-architecture-plan` 确认架构，再将功能版本和架构交接交 `d2h-spec-plan`。架构 featureMappings 的清单行引用通过上述 JSON Pointer 映射到稳定规划 ID；不能按名称或序号猜测。Spec checks 和当前候选证据继续沿 scope_refs 关联。

```bash
python3 <skill>/scripts/validate_feature_plan.py <migration-root>/.migration/feature-planning/features.json
```

绑定校验读取原始清单、验证字节哈希及完整行覆盖，拒绝未知引用、遗漏条目或已变化来源；不证明业务判断正确，也不授权开发。

## 恢复与兼容

- 保留 feature_id/scope_id、用户意图、revision/changes 和原始基线；来源重排、路径变更或内容修改后显式核对映射、递增版本，通过 --previous 校验，再由 Spec 规划保存历史并 reconcile，不能覆盖执行账本。
- 旧 feature-analysis.json 继续只读兼容 `/feature_list/N` 与 fingerprint/stack.json 协议；新项目不生成旧报告。接入新 inventory 时显式替换来源绑定，保留旧需求和 ID，不将两个行索引直接等同。
- 仅修订现有规划/看板不强制扫描。新功能、排除或未决须保留来源和去向；源码证据不足时不将用户要求写成 extracted 事实。

## 看板

```bash
python3 <spec-plan>/scripts/spec_runtime.py dashboard \
  --plan <pages.json> --features <features.json> --execution <execution.json> \
  --feature-analysis <migration-root>/.migration/feature-analysis/inventory.json \
  --output <same-plan-directory>/dashboard.html
```

参数名保持兼容，接收新 inventory 或旧报告。看板只读投影清单行为、阶段、技术证据和规划关联；保存原始清单及字节身份，引用仍使用原 `/features/N`。总览进度来自版本化功能计划及 Spec 证据，不以清单行数或逐仓 implemented 状态代替验收。

技术栈和 SDK/SO 来自逐功能实现，依赖处置默认待确认，不声明已有鸿蒙产物。代码量/工具状态仅由实际 --overview 来源补充；新 inventory 不使用旧 stack.json 指纹协议，不用空数组或缺少字段声称已全面检查。未决项保留出处，不复制凭据值。旧报告继续校验同目录 stack.json 的指纹，缺失统计保持未采集。

## 轮次评估

功能规划交接稳定范围、用户顺序、交付目标、实现/技术证据及未决项。由 `d2h-spec-plan` 评估轮次目标、最小前置、暂缓去向、成本与验收；扩大授权或改变用户意图返回上游修订，授权范围内的轮次组织不重做清单。见 [轮次范围评估](../../d2h-spec-plan/references/round-scope-assessment.md)。
