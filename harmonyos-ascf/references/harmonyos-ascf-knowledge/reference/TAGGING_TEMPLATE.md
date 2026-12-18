# Tagging Template

## 目的

给 Agent/脚本提供统一的“文档路径 -> 标签数组”输出模板，便于后续自动化接入。

## 输入

- `doc_path`: 文档相对路径（例如 `reference/账号.md`）
- `resolver`: 固定使用 `reference/doc-tagging.json`
- `inventory`: 固定使用 `reference/DOC_INVENTORY.txt`

## 解析顺序

1. 加载 `doc-tagging.json` 的 `defaults`
2. 根据 `rules` 的 `contains_any` 匹配 `doc_path`（文件名+路径文本）
3. 应用 `manual_overrides`（若命中）
4. 去重并保持稳定顺序

## 输出 JSON 模板

```json
{
  "doc_path": "reference/xxx.md",
  "tags": ["ascf", "reference", "knowledge-base"],
  "matched_rules": [
    {
      "contains_any": ["示例关键词1", "示例关键词2"],
      "add_tags": ["tag-a", "tag-b"]
    }
  ],
  "manual_override_applied": false
}
```

## 示例

### 示例 1

输入：`reference/has-login接口运行报错.md`

预期输出：

```json
{
  "doc_path": "reference/has-login接口运行报错.md",
  "tags": ["ascf", "reference", "knowledge-base", "troubleshooting", "error", "account", "auth"],
  "matched_rules": [
    {
      "contains_any": ["报错", "错误", "失败", "异常"],
      "add_tags": ["troubleshooting", "error"]
    },
    {
      "contains_any": ["账号", "login", "openID", "unionID", "getPhoneNumber"],
      "add_tags": ["account", "auth"]
    }
  ],
  "manual_override_applied": true
}
```

### 示例 2

输入：`reference/分包异步化.md`

预期输出：

```json
{
  "doc_path": "reference/分包异步化.md",
  "tags": ["ascf", "reference", "knowledge-base", "migration", "convert"],
  "matched_rules": [
    {
      "contains_any": ["转换", "迁移", "uniapp", "小程序"],
      "add_tags": ["migration", "convert"]
    }
  ],
  "manual_override_applied": false
}
```
