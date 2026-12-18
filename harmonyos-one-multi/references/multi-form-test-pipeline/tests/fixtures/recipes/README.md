# Recipes 离线 Case 生成样本

原始 decisions.json 与 route-map.json 固化于 2026-10-28。devices.json 使用虚拟 SN，产品/型号映射 Mate XT2；只验证生成，不操作真实设备或调用模型。

2026-11-17 起 decisions.json 升为 v4 形状（schemaVersion=4；issue 层 page/affectedPages 删除、改必填 pages 数组，B06-UI-001 与 B07-UI-004 为双页 Issue——verification 两条 routeId 各映射一页）。verification 结构与原版一致，生成计数预期不变（expected.json 未动）。

预期 29 个 Issue、68 条 verification 展开为 68 个独立 Case：SM 21、MD 16、LG 31，全部绑定同一授权 SN。expected.json 保留生成数量与路由覆盖预期；不再维护执行组、动作、Runner 输入的旧预期。

运行 `python -m unittest discover -s tests -p test_generate_cases.py`。
