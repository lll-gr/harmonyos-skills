# 计划产物契约

`pages.json` v2 是稳定的产物协议，不属于某个计划生产者。字段与兼容规则由公共工具维护：

```text
d2h workflow contract plan
d2h workflow contract scope
d2h workflow validate --planning-only --plan <pages.json> --features <features.json>
```

本 Skill 输出轻量 Spec 条目、依赖、轮次/批次、已知工作包约束和验收概要；详细正文与生成绑定由独立生成能力维护。新计划开启 spec_generation_policy=required-v1。生成输入输出读取 d2h workflow contract generation。规划校验不要求页面目录或 spec.md 已存在，规划方法见 [planning-method.md](planning-method.md)。调用方执行事件、派发和生成报告；规划不创建执行状态。

结构校验通过不代表源码理解、授权范围、架构归属或实际行为已通过人工复核。只使用已给定输入，不根据产物缺失猜测执行状态或强制运行特定生产技能。
