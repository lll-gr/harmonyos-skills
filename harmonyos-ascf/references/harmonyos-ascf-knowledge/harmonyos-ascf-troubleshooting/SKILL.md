---
name: harmonyos-ascf-troubleshooting
description: >-
  Sub-skill：ASCF 通用排障编排。用于构建失败、运行白屏、DevEco 调试失败、
  Toolkit/Plugin/CLI 报错等场景。仅由 harmonyos-ascf-knowledge 主技能按路由加载。
---

# Skill: harmonyos-ascf-troubleshooting

本技能是 `harmonyos-ascf-knowledge` 的子技能，负责统一排障步骤与输出结构；最终事实结论仍以 `reference/*.md` 为准。

## 触发信号

- 用户提供明确报错文本、错误码或堆栈
- 关键词：构建失败、编译失败、运行白屏、调试失败、安装失败、热重载失效、`ReferenceError`、`is not defined`、点击无响应、事件绑定失效
- 工具链关键词：DevEco、Toolkit、Plugin、`ascf` CLI、`build-profile`

## 必读顺序

1. `reference/TROUBLESHOOTING_INDEX.md`
2. `reference/INDEX.md`
3. 报错对应专项文档（至少 1 个）
4. 若涉及页面事件、按钮点击、运行时 `ReferenceError`，补读：
   - `reference/常用事件使用方式.md`
   - `reference/button.md`
   - `reference/Page.md`
5. 若涉及版本差异，补读 `reference/VERSION_METADATA.md`

## 排障步骤（固定顺序）

1. 环境核对：DevEco / 运行时 / Toolkit / Plugin
2. 配置核对：`app.json`、页面配置、`module.json5`、权限
3. 代码核对：API 参数、生命周期时机、兼容写法
   - 若报错是 `Uncaught ReferenceError: xxx is not defined`，先读出对应页面的 `.hxml` 和 `.js`
   - 先核对 HXML 里绑定的方法名与 JS `Page({ ... })` 中的方法名是否逐字一致
   - 再核对事件绑定语法是否与本地 reference 一致；按钮点击优先按 `bindtap="handler"` 检查，不直接套 DOM 的 `onclick`
4. 工具链核对：CLI 命令、convert/build/install 流程
5. 验证闭环：重新构建 + 运行验证 + 关键日志确认

## 输出要求（合并回主技能）

- 结论：明确根因或候选根因范围
- 操作步骤：3-5 条可执行动作
- 注意事项：版本差异、潜在副作用、回滚方案（若有）
