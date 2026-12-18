# 一多测试：目标驱动执行实验

分支 `feat/goal-driven-agent` 用于比较自主 Agent 与固定执行编排的耗时、Token 和覆盖质量。

```mermaid
flowchart LR
  I[Issue + 设备表] --> C[脚本生成 Case：断点展开、设备绑定]
  C --> A[多模 Agent 自主执行目标]
  A --> O[原 Case 目录：证据、判定、报告]
  H[Python Hypium 公共接口] -.-> A
  J[UX Judge 判定] -.-> A
```

生成过程沿用原 `--phase case`，执行过程不使用 Runner、执行组、排序计划或固定导航链。Agent 自行选择页面访问顺序、批量操作、证据共享和判定批次，目标是覆盖正确前提下尽量少耗时、少 Token。

使用见 [SKILL.md](SKILL.md)。Case 目录、Judge 输入输出和平台索引保持兼容，见 [产物契约](references/case-artifacts.md)。默认验证适配内容并复用证据执行 UX检测，可明确关闭 UX检测；绑定输入（test-input.json）模式由 isHealth 字段决定是否执行 UX检测（true 执行，false/缺省不执行），复验复用 run（prepare_regression --output 指向预创建 manifest 根）同语义执行。UX 修复复验轮（test-input.json 带 `uxIssueIds`，v2.5.0）经 generate_cases UX 门独立分路生成 UXR 用例，与 issue 复验通道互斥。run 根命名六形态正典与入口闸门（平台首测带批次号、裸会话裸时间戳、reval、uxr、supp 断点补测、supp 补测轮——账本驱动欠账补跑（有源复用 / 无源实例化），v2.5.13；被拒即教零写入，v2.5.8/v2.5.9）见 [产物契约](references/case-artifacts.md)。设备能力来自 [设备表](references/device-registry.json)：真机按产品名/型号精确匹配，设备模拟器（身份 `emulator`）按实测形态签名匹配（v2.4.0 `emulatorSignatures` 段——面板px/物理mm/密度/折叠词表无序对全等，SN 永不作模拟器身份），探测四分支与分配纪律见 SKILL.md 阶段 1；人读说明见 [设备说明](references/device-matrix.md)。Python Hypium 依赖声明见 [runtime-dependencies.json](runtime-dependencies.json)；UX Judge 推荐版本见 [SKILL.md](SKILL.md) 的 metadata。

测试：`python -m pytest tests -q`。Recipes 固定输入覆盖 Case 生成和校验；模拟测试不能替代平台真机端到端验证。

## 问题回归

复验（平台形态）由上游五字段再次交接（issueIds 收窄至本轮 + isHealth 取当前批次）：调用方预创建仅含 `workflow-input/` 的 run 根写 `test-input.json`，`prepare_regression --output` 指向该根，选择自动收窄为「含判定失败用例的 Issue → 其全部用例」（v2.5.7 复验半径，`--case-ids` 显式覆盖）；裸会话提供原 run 目录与待回归 Issue ID（`--issue-ids` 直传）。两种形态都复用首轮 `scripts/` 中的成功采证脚本，在新 run 重新采证、判定和汇总，保留历史结果。具体流程见 [轻量回归](references/regression.md)。复验 run 根名一律 Issue 复验形态 `run-reval-<批次>-<ts>`（v2.5.8 闸门，被拒即教零写入）。UX 修复验证轮不走本通道：workflow 传 `uxIssueIds` 时由 generate_cases UX 门直接生成分路用例（v2.5.0，见 SKILL.md「UX 修复复验轮」）。
