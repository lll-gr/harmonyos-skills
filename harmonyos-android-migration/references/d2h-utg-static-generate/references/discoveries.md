# 独立 AI 修补契约

```json
{
  "schema_version": "d2h-utg-discoveries/v1",
  "input_fingerprint": "复制 review-worklist.json 的指纹",
  "operations": [
    {
      "kind": "edge",
      "op": "add",
      "id": "ai:settings-about",
      "reason": "导航封装导致 AppGraph 漏掉调用关系",
      "evidence": "app/src/main/java/Settings.kt:42",
      "value": {
        "id": "ai:settings-about",
        "source": "现有来源节点ID",
        "target": "现有目标节点ID",
        "mechanism": "compose-navigate",
        "trigger": "app/src/main/java/Settings.kt:42",
        "confidence": 0.9,
        "args": {"action": "tap", "selector": {"text": "关于"}, "label_source": "string"},
        "guard": null
      }
    }
  ],
  "unresolved": []
}
```

`kind=node|edge` 支持 `add|replace|exclude`。replace 是完整对象替换，不是字段补丁，必须保持目标 id。node 使用现有 UTG facts 节点契约，包括 `declared_at`、`kind`、`label`；有证据时补 `expected`、`required_state`。edge 使用上述字段。id 不得采用可能碰撞的页面显示名称。

入口纠错使用 `kind=graph, op=replace, id=root, value=<页面ID>`，并提供入口源码证据。

每项必须有非空 reason 和真实项目相对 file:line evidence。脚本验证位置存在，不代表自动证明语义；Agent 必须核对该行和上下文确实支持结论。同一对象只能有一个操作；重复新增、目标不存在、悬空边及输入图/源码指纹不一致会失败。排除节点时必须显式处理关联边，不隐式删除导航。

结果统一标记 `ai-source-review` 和 `static-only`，审计保存在图元数据的 discovery_audit（含原对象）。不会修改 AppGraph 输入。未知运行时目标保留 unresolved；登录等条件使用真实证据，不以置信度代替证据。

已核验解决的工作清单项可写入顶层 `resolved_findings` 数组，每项包含清单中的 `id`、`reason`、`evidence`。脚本验证引用和证据后从最终 unresolved 中移除，并保留解决记录；基础清单仍保持原样。不要把仍需运行时验证的问题标记已解决。
