# 设备能力索引

数据源：[device-registry.json](device-registry.json)。脚本按产品名或型号匹配，未匹配时不推导断点；设备表表示能力，实际切换仍须由执行 Agent 调用 Python Hypium 读回确认。

| 产品名 | 型号 | 类型 | 断点 |
| --- | --- | --- | --- |
| HUAWEI Mate X8 | SKY-AL00 | foldable | sm, md |
| HUAWEI Mate X7 |  | foldable | sm, md |
| HUAWEI Mate X5 | ALT-AL10 | foldable | sm, md |
| HUAWEI Pura X Max | HOP-AL00 | foldable | sm, md, lg |
| HUAWEI Mate XT2 | LAP-AL10 | foldable | sm, md, lg |
| HUAWEI MatePad Pro | XYAO-W00 | tablet | md, lg |
| HUAWEI Mate XT |  | foldable | sm, md, lg |
| HUAWEI Mate XTs |  | foldable | sm, md, lg |

每个断点的折叠、旋转和进入参数见 JSON 的 breakpoint_models；底层控制参数也保存在该表，供 python-hypium 执行。新增机型先补表，再通过 device_capabilities.py 验证映射。

分配原则：优先集中断点到少量设备，三折优先，其次阔折、双折和平板；最终分配以脚本回执为准，不由 Agent 覆盖。
