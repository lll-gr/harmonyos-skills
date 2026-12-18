# 功能规划与下游交接

## 输入与处理

默认输出 `<migration_root>/.migration/feature-planning/features.json`；无迁移根时用用户指定目录。原始 `feature-analysis.json` 保留在 `.migration/feature-analysis/`，不复制成另一份可修改分析真源。新报告交接先读 [spec-handoff.md](spec-handoff.md)。

1. 读取用户提供的输入和已有计划。Facts 的 index、unresolved 和 UTG 是范围与证据线索；需要确认可见行为时继续读取对应源码，不能把抽取结果当作运行时验证。
2. 按稳定引用识别相同功能；名称相似只作为候选。不同入口可以共享能力，但保留路径差异。若一个盘点条目对应多个规划功能或反之，通过 source_refs 显式表达映射。
3. 将用户新增需求、范围修改、里程碑、优先级、顺序分别记录。优先级为 must/normal/later，默认 normal。交付优先采用用户明确选中的范围，恢复时保留仍有效的既有用户选择；无明确选择时按默认核心功能规划。AI 为核心范围及必要依赖安排阶段，未排期或待澄清项保持 unassigned，不伪装成用户已指定阶段。
4. 保持 feature_id 稳定。重命名、排序不改变 ID；拆分或合并分配新 ID，通过 derived_from 保留来源。延后不删除功能，排除保留原因。
5. 输出 features.json，运行校验，并交付简要的功能/阶段/优先级/顺序/未决项摘要。计划模式不要求 CSV、XLSX 或额外分析文件。

用户要求“登录基本可用，首页优先”时，将基本登录和其余约定范围分别登记为稳定 scope_items；其余项明确延后；首页记录用户优先级。向下游传达最小前置切片建议，不在此创建 session.basic 或伪造登录已通过。下游负责推导和验证实际能力依赖。

## 输出契约：d2h-feature-plan/v2

```json
{
  "schema": "d2h-feature-plan/v2",
  "revision": 1,
  "sources": [
    {
      "source_id": "user-1",
      "kind": "user",
      "locator": "本轮用户需求",
      "revision": "message-1"
    }
  ],
  "milestones": [
    {
      "milestone_id": "home-skeleton",
      "title": "首页雏形",
      "acceptance": [
        "真实登录后可使用首页主导航"
      ]
    }
  ],
  "features": [
    {
      "feature_id": "feature-login",
      "title": "登录",
      "origin": "user",
      "source_refs": [
        {
          "source_id": "user-1",
          "ref": "登录基本可用"
        }
      ],
      "acceptance": [
        "合法凭据登录后进入首页；失败不建立有效会话"
      ],
      "milestone": "home-skeleton",
      "user_priority": "must",
      "scope_status": "included",
      "reason": "用户要求先打通基本登录",
      "requested_before": [],
      "derived_from": [],
      "needs_clarification": false,
      "scope_items": [
        {
          "scope_id": "login-basic",
          "description": "一个真实登录方式、必要会话与基本失败反馈",
          "status": "included",
          "milestone": "home-skeleton",
          "acceptance": [
            "合法凭据登录后进入首页；失败不建立有效会话"
          ]
        },
        {
          "scope_id": "login-other-methods",
          "description": "其他约定登录方式",
          "status": "deferred",
          "milestone": "unassigned",
          "reason": "基础路径完成后再分配轮次",
          "acceptance": [
            "约定登录方式能建立真实会话"
          ]
        }
      ]
    }
  ],
  "changes": [
    {
      "revision": 1,
      "actor": "user",
      "feature_ids": [
        "feature-login"
      ],
      "summary": "新增基本登录需求"
    }
  ],
  "open_questions": []
}
```

- sources.kind：facts / utg / inventory / source / user；locator 指向文件、目录或用户输入标识，revision 记录真实产物版本、提交或消息标识，不填推测值。
- source_refs.ref 为 JSON Pointer、稳定事实 ID、源码符号或用户原始要求。source_id 必须存在；引用存在性与是否支持结论由 AI 阅读复核，校验脚本不证明语义正确。
- origin：extracted / user / merged。extracted 至少有非 user 来源；user 至少有 user 来源；merged 两者均需。用户仅调整一个源码功能的优先级时，可保留 extracted，变更记入 changes，不伪造事实变化。
- scope_status：included / deferred / excluded。deferred 与 excluded 必须有 reason；延后功能仍保留在全量清单。scope_items 是范围的唯一真源，不维护 required_scope/deferred_scope 的平行副本。
- requested_before 表示显式用户顺序约束，不是源码能力依赖；禁止自身引用、未知 ID、环及跨里程碑约束。跨阶段先后通过 milestones 数组顺序表达；需要调整阶段时记录变更。
- features 数组只是稳定展示顺序。用户明确排序时在同阶段按顺序建立相邻 requested_before，避免下游误把默认数组顺序当强约束。
- milestone 必须引用已声明阶段或 unassigned；scope_items[].milestone 同样适用。未分配阶段的需求不得自动进入当前执行批次。
- derived_from 可引用历史 ID，保留拆分合并关系；changes 追加记录，不覆盖既有历史。每次实际修改 revision 增一，无变化保持原 revision。
- 本契约不包含实现完成状态、系统评分、worker_count 或测试通过字段，避免成为下游第二份执行账本。

校验：

```bash
python3 <skill-dir>/scripts/validate_feature_plan.py /abs/path/features.json
```

更新已有计划时追加 `--previous /abs/path/previous-features.json`，校验版本递增、变更历史前缀及旧 ID 保留。拆分合并后的旧项保留并标 excluded，reason 写明被替代关系。

## 下游交接与冲突

交接绝对文件路径、schema 和 revision。下游保存消费的版本及 feature_refs，读取 scope_items、用户优先级和顺序约束，再推导增量 Spec。自动评分只能在用户约束内排序。

若依赖与用户顺序冲突，下游反馈具体功能、证据、最小前置能力与建议；本模块根据授权修改计划并保留记录，下游不能静默改写。执行中固定派发版本，计划更新不得自动改写正在进行的任务。

下游使用 `d2h-spec-plan` 消费 features.json 的路径、revision 和内容哈希，生成 v2 增量计划，由主 Agent 调度 `d2h-spec-develop`。用户优先级不可机械换算成旧 page_score；旧 v1 计划需显式迁移并保留历史。当前实现限单实现 worker，能力即时门禁及验证队列由下游负责，不在本模块维护执行状态。

## 稳定范围项与渐进完善

- scope_items[].scope_id 在所属 feature 内唯一且稳定；重排、延期和改名不改变 ID。description、acceptance、status、milestone 描述需求与处置，不记录实现状态。status 为 included/deferred/excluded/unresolved，非 included 必须有 reason。
- 功能 milestone 是默认规划归属；v2 中每项 scope_items.milestone 决定其实际交付阶段，同一功能可跨阶段。仅状态 included、阶段已分配且功能已授权、无需澄清的项进入 Spec。
- 不能为赶基础路径删除已知范围。其余范围保留为 deferred 或 unassigned；未解决差异用 unresolved。重新排期时保持 scope_id，将对应项改为 included 并分配阶段，由下游新增增量 Spec。
- 拆分范围时给新项分配 ID，保留旧项并以 excluded/reason 说明替代关系；旧范围 ID 不得删除。AI 核对需求是否穷尽、描述和断言是否相符，脚本只保证结构与映射完整。
- 旧 v1 可继续读取，但不能宣称逐项全量覆盖。升级 v2 时先归档旧清单、计划和执行账本；由 AI 将 required_scope/deferred_scope 显式拆成 scope_items，保留 feature_id，revision 递增并记录变更，用 --previous 校验；下游同步 scope_refs 并 reconcile，旧验收不自动变成新范围的证据。

范围项描述可识别的需求，不按按钮或每个校验条件机械拆分。多个紧密关联范围项可由下游一个 Spec 的多个 scope_refs 覆盖；上游保留需求完整性，下游依据交付、依赖和风险决定 Spec 粒度，未排期范围不提前展开实现细节。

## 分层交付与看板草稿

v2 可选 delivery；进入迁移交付规划时，用户明确选择优先，无明确选择则默认核心（target=core）。由 AI 按实际路径提出完整范围映射，将本次范围及必要依赖写为 included 并安排阶段，其他范围延期并保留原因；默认核心在 delivery.reason 与 changes（actor=ai）中说明，不伪造用户选择，不改 user_priority。仅分析/导出报告不自动启动交付规划。示例结构：

```json
{"delivery":{"target":"core","customized":false,"reason":"用户选择核心实现，其他范围后续排期","scope_layers":[{"feature_id":"feature-login","scope_id":"login-basic","layer":"mvp"},{"feature_id":"feature-login","scope_id":"login-other-methods","layer":"full"}]}}
```

交付目标与最低交付层独立：用户明确选择全量交付时 target=full，但每项 layer 仍按真实路径判定，不能批量设为 full。全量盘点只决定分析覆盖，不等于选择全量交付；进入迁移交付规划时仍按用户选择或默认核心确定目标。先识别项目最小可用闭环及必要共享能力，再区分核心增强和全量长尾；不得仅凭 P0/P1/P2、user_priority、页面次序或名称自动分层。对已有多功能应用，导出前核对 MVP 累计预设非空、核心预设包含 MVP 且确有可解释范围；小应用核心与 MVP 可以相同，不为凑层数创造功能。分层尚无依据时保留未知并说明，不造一个全 full 的已完成配置。

分别检查三层累计数量、范围样例与必要依赖：依赖应在同层或更早层；无法裁决的跨层依赖保持未决，不擅自扩大授权。当前 target、scope_items 的纳入／延期状态及执行窗口不因生成最低层映射而自动改变。历史已配置错误时显式修订，保存基线及 revision/changes，再交下游 reconcile。

target/layer 为 mvp/core/full；customized 为布尔值，reason 非空。所有未排除范围必须恰好映射一层，包含延期、未决和未分配项；排除旧项可保留原映射。MVP⊆核心⊆全量按最低层累计。customized=false 时，选用并已授权/分配的范围须与目标预设累计集合完全相同；包含未决项的全量预设不能自动授权，先澄清或以 customized=true 明确保留待解决项。customized=true 时按 scope_items 实际授权，预设名称只保留为调整来源。

勾选/取消及优先级调整形成草稿，取消默认延期，明确排除另写依据。预设不覆盖手动优先级与 requested_before。修改 delivery 也递增 F revision 并追加 changes，旧清单保持兼容且不自动产生配置。首次功能基线归档至同目录 baseline-features.json，后续不覆盖。

看板草稿不是保存成功的计划。接收 d2h-scope-change-request/v1 时先核对 feature/plan hash、候选与事件序号，再解释范围、依赖及优先级；跨范围最小前置与实际业务取舍交用户，不静默扩大。先更新并校验上游，再由 spec-plan 完成修订与 reconcile；不能把用户草稿中的完成状态当成证据。详见 [交付与看板](../../d2h-spec-plan/references/delivery-and-dashboard.md)。


使用最小化/核心/全量预设（含无明确选择时的默认核心）时，交接前运行 `validate_feature_plan.py <features.json> --require-delivery`。该检查要求显式配置且三个累计预设非空，不能用“全部 full”配置充当完成分层；允许核心与 MVP 相同。不覆盖用户明确选择；结构校验不证明路径语义或依赖闭环，仍由 AI 核对。依据不足时先补齐核心范围与必要依赖，不让看板或运行时凭缺省字段自动猜选。
