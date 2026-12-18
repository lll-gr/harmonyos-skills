# 自足工作包、共享状态与实际接口

创建或细化当前轮次、处理开工缺口、设计跨 Spec 状态流时读取。计划字段归 pages.json；接口回执归 execution.json。context 裁剪输出，不另建可编辑工单真源。

## 开工就绪

新计划使用 `work_packet_policy: "required-v1"`。每个 Spec 提供：

```json
{
  "implementation_brief": {
    "behavior_notes": ["输入、状态转移、结果与必要失败路径"],
    "invariants": ["本次行为不能破坏的约束"],
    "known_pitfalls": ["从源码或实际失败确认的风险"],
    "open_questions": []
  },
  "testing": {
    "layers": [{"check_id": "login/basic", "layer": "device", "reason": "真实鉴权与导航"}]
  }
}
```

behavior_notes 非空；其余三个数组必须存在，无适用内容经核对后写 []。open_questions 只放阻止可靠实现的未决问题，非阻塞背景放 behavior_notes。testing.layers 唯一且完整覆盖本 Spec 的 checks；layer 为 static/logic/integration/device，reason 非空。可暂存不完整计划，但 derive.readiness_gaps 阻止相关成员进入窗口，不能夹带进同页批次。

工作包复用 scope、evidence_refs、owned_paths、requires/provides 和 checks。AI 按任务补齐 UI 入口与路由参数、数据表/键/副作用、逻辑模块及目标文件；纯后台/算法能力不虚构页面。源码仍是行为细节依据，摘要用于定位与交接。远期延期需求不提前写大工单。

## 跨 Spec 共享状态

仅在多个 Spec 实际共享状态时写顶层 shared_contracts，不为每个功能强建基础设施。

```json
{
  "state_id": "session",
  "capability": "session.basic",
  "producer_spec_id": "login-basic",
  "consumer_spec_ids": ["home-basic"],
  "channel": "SessionStore 单一状态通道",
  "payload": "令牌、用户标识及匿名/有效/过期状态",
  "initialization": "登录成功持久化；首页订阅并读取快照",
  "lifecycle": "注销或过期清空并通知消费者",
  "checks": ["login/persist-session", "home/observe-session"]
}
```

producer 提供指定 capability，每个 consumer 必须 requires 它；checks 包含每个参与 Spec 的实际检查，不得越界。channel/payload/initialization/lifecycle 缺失时参与者不能开工。登录和首页 UI 都存在不能证明状态已传递；必须明确谁写、谁读、何时生效及失效，并用消费者断言覆盖状态变化。

## 真实接口交接

提供者实现并形成当前候选后，主 Agent 阅读代码核对实际导出符号、参数/返回及错误语义，以 interface 事件记录代码文件及哈希、symbols、summary、reviewer。运行时确认由调用方按公共 `d2h workflow contract execution` 执行；本 Skill 不记录事件。这不是预先编造的签名，也不是运行证据。提供者只有接口回执有效、当前构建和即时契约测试有效，才解锁消费者。

candidate 或接口文件变化、failed/invalidate/repair 会撤销接口有效性。context 不交接过期接口；共享契约或工作包语义通过 reconcile 修订并重置相关成员，保留历史。程序检查文件身份，不解析符号真实性或证明实际调用关系，主 Agent 负责语义核验。

## 分层验证与定向修复

分层是选择验证成本的计划，不改变通过标准。当前正式 test evidence 仍只支持受管 Python 设备执行；静态检查、算法向量和服务探针可前置发现问题，但尚无 CLI 证据适配，不能用于正式 PASS。鉴权、启动、共享契约和其他高风险行为仍即时验证，低风险成员按窗口合批。

只修复并重跑失败的准备步骤，避免重新提取已完成需求；同一候选可共享构建安装和真实结果。主 Agent 对高风险且缺证据的行为优先检查反例，如失效令牌、重复提交、返回后状态丢失，不为每项重复启动多轮主观评审。候选变化仍保守撤销旧验证，影响范围复用需后续 CLI 协同。

## 与完整 Spec 的关系

implementation_brief 是结构化计划/派发摘要，不替代详细行为、操作、证据与逐 check 断言。规划先提供已核验的概要及缺口；生成方按公共 `d2h workflow contract generation` 展开正文，缺少实施字段时提出修订建议。新策略额外核对逐成员生成绑定，但 readiness_gaps 仍不验证 Markdown 语义；AI/人工须审查。worker 根据固定 spec_id 补读详细文档，不根据摘要猜测。
