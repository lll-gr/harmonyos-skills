# Version Metadata Baseline

## 目的

为 `harmonyos-ascf-knowledge` 增加统一的版本时效性信息，减少引用过期结论的风险。

> 说明：历史 `reference/*.md` 未统一包含 frontmatter，本文件作为过渡期统一元信息入口。

## 当前基线（来自 `templates/ascf/README.md`）

- HarmonyOS 系统：`HarmonyOS 5.0.0 Release` 及以上
- DevEco Studio：`5.0.0 Release` 及以上
- HarmonyOS SDK：`5.0.0 Release SDK` 及以上
- ASCF 运行时：`1.0.6` 及以上
- ASCF Plugin：`1.0.2.200` 及以上
- ASCF Toolkit：`1.0.3-beta.0` 及以上
- 文档采样日期：`2026-04-16`

## 使用规则

1. 回答中涉及版本相关建议时，优先引用本文件 + 对应专项文档。
2. 当 `reference` 文档与本基线冲突时，以专项文档及官方最新文档为准，并在回答中提示版本差异。
3. 若用户未提供版本信息且问题疑似版本相关，必须追问最小必要版本信息：
   - DevEco 版本
   - Toolkit/Plugin 版本
   - 运行时版本
4. 后续新增文档建议逐步加入 frontmatter：
   - `last_updated`
   - `ascf_runtime_min`
   - `toolkit_min`
   - `plugin_min`

## 维护建议

- 每次模板升级后同步更新本文件。
- 每次新增排障结论时标注“验证版本范围”。
