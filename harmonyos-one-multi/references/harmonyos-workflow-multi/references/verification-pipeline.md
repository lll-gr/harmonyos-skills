# 多模态测试后端：pipeline（默认）

仅在用户同意使用多模态测试，且本批 `testBackend=pipeline` 时读取。本文件负责接入 `multi-form-test-pipeline`；第四步必选的基础测试、范围确认、结果汇总和修复循环统一见 [验证入口](verification.md)。

Workflow 只告知当前批测试范围、读取返回结果，不向测试目录写文件，不直接调用该 Skill 的内部脚本，不接管其环境准备、用例生成、采证或判定。

## 进入条件与基础测试边界

调用前，Workflow 已按共用入口取得当前批的基础检查结果，并记录用户的多模态测试选择。基础测试不属于 pipeline 的可选开关，不因选择此后端而省略。

pipeline 内的构建、安装和启动属于运行环境准备：

- 已有与当前源码匹配的成功构建及部署时复用，不为完成准备重复构建、安装或启动。
- 源码变化、产物失效或必要定位 ID 补齐后，按该 Skill 的规则重新构建、部署并记录实际版本。
- 后端准备中的构建不能代替 Workflow 的全部适用基础检查。发生源码变化后，Workflow 核实返回的新版本及检查记录；缺失的适用基础检查由 [共用基础入口](verification.md#1-基础测试每批每轮必选) 补齐，再汇总本轮结论。
- 无可运行产物时，不执行依赖该产物的设备验证；静态检查失败是否仍可采证按共用入口处理，失败不会因多模态通过而被覆盖。

用户跳过多模态时，不调用 pipeline，不创建 run，不读取历史目录兜底。按共用入口保留设备检查未验证并进入报告，不能把“未调用”显示成“测试报告缺失”。

## 1. 告知测试范围

当前 Agent 读取 `multi-form-test-pipeline` 的 `SKILL.md`，按其说明调用测试能力；加载 Skill 不表示自动创建另一个模型或子 Agent。调用说明包含工程根、当前批次，以及已完成基础检查和可复用构建的实际情况；不为传递这些情况新增绑定 JSON 字段。

Issue 测试轮（首测与业务复验）每轮传递以下五字段 JSON，**不由 Workflow 写成文件**；UX 修复验证轮不适用本契约（见下文 [UX 规范检测](verification-ux.md)）：

```json
{
  "schema_version": "onemulti.test-input/v1",
  "issueIds": ["B01-UI-001", "B01-UI-002"],
  "decisions": ".onemulti/decisions.json",
  "routeMap": ".onemulti/output/route-map.json",
  "isHealth": true
}
```

`schema_version` 固定为上述值；两条路径相对工程根，使用本次账本及 `task.routeMap` 的实际位置。首测的 `issueIds` 是本批已修改问题，非空且不重复；不能因读取完整账本而扩展到其他问题或批次。测试侧如需保存绑定文件，由它自行处理。

`isHealth` 每轮从账本当前批次的 `uxCheck` 现值原样读取，是 UX 规范检测的唯一开关——不得沿用上轮 JSON、记忆旧值或以调用说明、历史结果、成本考量改写；字段缺失或非法时默认传 `false`。

UX 修复验证轮的输入契约与读取方式见 [UX 规范检测](verification-ux.md)。

补测轮在多模态五字段上下文上传 `isSupplementaryTest: true` 通道标记，`issueIds` 为补测目标用例所属 issue，可为空；补测只重验发起时作废置为未验证的目标用例，单轮执行、不进入修复循环、只回写本轮实际重验的用例，契约与流程见 [补测](verification-supplement.md)。

指定账本使用 schema v4。Issue 的 `pages` 是本次需验收的 1–3 个真实页面，`plannedFiles` 是修改文件清单，两者不能互相替代。检查要求读取 `issues[].verification` 的 `form/checkId/routeId/check` 及可选方向、折展条件；`status/reason` 只是上次结果，不作为本次预设结论。五字段绑定 JSON 仍使用 `onemulti.test-input/v1`，该版本号不表示账本版本。

## 2. 读取测试结果

仅在实际调用 pipeline 后，使用其返回的结果目录，不搜索“最新 run”。Workflow 使用自己的读取器：

```bash
python3 $OM/scripts/verification/test-backend.py read . --run-dir <实际返回的结果目录>
```

> **补测 run 例外**：本节通用读取习惯不适用于补测 run——业务 read 会拒绝补测轮结果目录并指向 `supplement-test-ledger.py write-back`；补测流程见 [补测](verification-supplement.md)。

ADAPT 结果只回写对应 `verification[].status/reason`，不修改检查要求。读取器先核对实际 Case 的 `routeId`、`page` 及 `pageIdentity.sourcePath` 与冻结路由的 `targetPage` 一致，再按原 `checkId`、路由、目标页、形态及 `coverageTargetIds` 关联声明的覆盖目标，覆盖按检查项聚合全部候选行（含沿用前轮的行）的贡献后与声明的全部目标比对。`checkKey` 由测试 Skill 管理，Workflow 仅保留原值，不生成、校验或限制其算法与格式；自身输入和路由摘要继续用于拒绝复用已变化的要求。输入摘要只冻结任务范围、Issue 标识与检查项标识（`form/checkId/routeId`），不冻结可二轮校准的验收文字——SPEC 文字校准后旧 run 摘要保持一致、结果仍可复用。目标页缺失、错误页面或缺少逐页覆盖均保持未验证，不凭页面名或文字相似度猜测。实际用例、执行进度、判定及截图保留在测试产物，来源与轮次保存在 evidence 的 `test_run`；UX Health 的落账见 [UX 规范检测](verification-ux.md)。

测试能力须读取当前 `pages + verification`，首测和复验保留原页面范围及检查项关联。Workflow 只读取返回结果，不生成旧输入副本或改写测试脚本。缺少关联、覆盖或产物时说明缺口并保留未验证，不从通过率倒推检查结果。

报告存在不等于运行已完成；按实际返回状态读取已完成、执行中、中断及跳过情况。中断读取已落盘结果时加 `--interrupted`，恢复后加 `--resume`，沿用已有业务轮次和证据。环境或能力缺失不伪造成 UX 失败，不用重复空跑消耗轮次。

## 3. 修复后的复验

失败诊断和业务修复交回 [共用修复循环](verification.md#业务修复循环两种方式相同)。返回第三步修改后，再进入第四步基础测试，然后调用本后端复验。

仍使用同一账本、批次及 Issue ID。`issueIds` 只列本轮需复验的失败用例所属 Issue；复验仍在 Issue 修复循环内，`isHealth` 随账本 `uxCheck` 现值照常传递。调用说明另提供失败用例 ID 和上轮实际结果目录，限定复验范围。例如第二轮只复验 `B01-UI-002`：

```json
{
  "schema_version": "onemulti.test-input/v1",
  "issueIds": ["B01-UI-002"],
  "decisions": ".onemulti/decisions.json",
  "routeMap": ".onemulti/output/route-map.json",
  "isHealth": true
}
```

读取复验结果时可加 `--round <轮次> --repair-summary "实际修改内容"`。首测为第 1 轮，业务修复后的复验进入下一轮；测试能力内部的定位、安装、采证或判定重试不另计业务轮次。这些参数只更新 Workflow 自身记录，不操作测试过程。

未参与复验的已通过项保留，不清空整批状态；已通过项不回退未验证，仅被真实失败推翻。回归如何执行由测试能力决定，Workflow 不生成回归请求文件或调用其内部脚本。达到共用循环出口后，汇总基础检查与本后端真实结果进入第五步，不重新执行测试。
