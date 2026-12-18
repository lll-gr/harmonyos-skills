# 轻量问题回归

## 输入

四种形态（v2.3.14；v2.5.9 增补测；v2.5.13 增补测轮）：

- **复验（平台形态）**：上游按五字段 JSON 再次交接（issueIds 收窄至本轮复验的 Issue、isHealth 取当前批次、上轮结果目录即原 run）。调用方预创建仅含 `workflow-input/` 的 run 根并写入 `test-input.json`（契约 `onemulti.test-input/v1`；`decisions` 地址指向断点副本——复验不消费其内容，但按契约全量校验，不正确时硬报错，复验无 CLI 现状路可退）。
- **裸会话**：用户直接提供原 run 目录、待回归的一个或多个 Issue ID，以及修复后应用所在工程。
- **断点补测**（v2.5.9）：测试中途接入新断点设备、源 run 因缺设备留有 skip/未定欠账时，以 `supplementBreakpoints`（声明断点清单）交接——调用方预创建 run 根写 `test-input.json`（同契约，三轮次键均缺席而 `supplementBreakpoints` 在场），或裸会话直传 CLI `--supplement-breakpoints <断点...>`（同义键，同传须完全一致）。
- **补测轮**（v2.5.13）：账本欠账补跑（workflow 未验证用例接续补验——扫账本 `verification[].status` 取 not_verified/not_applicable 重建交接）。调用方预创建 run 根写 `test-input.json`（同契约，`isSupplementaryTest: true` + `issueIds`（空 = 无需补测，不建 run）+ `decisions` 指**现行账本** `.onemulti/decisions.json`——任一检查项带 breakpoint 键即断点标注副本，硬拒：副本 status 是标注时刻快照会过期）。有源/无源双路径（方案11，区分只为成本）：**有源**（上游给出源 run）走 prepare_regression 补测模式；**无源**（无业务 run 的批次）走 generate_cases 实例化（按首测成本，生成后按首测流程走阶段 2–5，不归本回归入口）。旧键 `isRetest` 已更名，在场即拒。

四形态均沿用用户提供的设备及 Judge 配置；不从历史脚本提取密钥；均复用原 Case 与已跑通脚本，重新采证、判定，不重新探索路由。

## 首轮留存

已跑通的导航、业务动作与采证脚本保存在 `run/scripts/`，并在脚本注释或同目录简短说明保留实际调用命令。一个参数化脚本可以覆盖多个页面、断点和 Case，不要求逐 Case 编写脚本或维护映射表。留存的是实际执行版本，不为归档额外重写框架。

## 回归流程

1. 准备新 run（四形态同一脚本；复验/裸会话同一选择规则，断点补测按断点半径，补测轮（有源）按账本半径——无源补测轮不归本入口，走生成命令）：
   - **复验**：`python <本skill>/assets/hypium/prepare_regression.py --run-dir <原run> --output <预创建run根>`。issueIds 取绑定输入（`--issue-ids` 免传，同传须与其完全一致）；02 记 `testInput` 溯源（source=manifest + isHealth 生效布尔），`regression.json`（schema `onemulti.regression/v1`）记 sourceRun、issueIds、caseIds 与 manifest 标记（v2.4.1 起停写 `regression-source.json`，对齐 workflow 读取器契约；回归 run 同时带入源 run 的 `coverage-requirements.json` 与 `device-registry.json`——后者是阶段 2 形态接线的硬纪律目标，源注册表损坏跳拷贝、缺失警告不阻断，返回 JSON `registryCopied=false` 时按 SKILL 回归入口句先把 `device_registry_path` 指向有效注册表再采证，v2.5.5），预创建根的 `workflow-input/` 原样保留。准备中途失败（残留仅为准备产物、无任何采证）可原参重入整备；已含采证产物的 run 根拒绝覆盖。回归 run 根名一律 Issue 复验形态 `run-reval-<批次>-<ts>`（v2.5.8 闸门：被拒即教零写入；`--output` 未提供时按源 run 批次自动生成合规名，推导不出回落 `multi`）。
   - **裸会话**：`python <本skill>/assets/hypium/prepare_regression.py --run-dir <原run> --issue-ids <ID...>`。无绑定输入，02 不记 testInput。
   - **断点补测**（v2.5.9）：`python <本skill>/assets/hypium/prepare_regression.py --run-dir <原run> --supplement-breakpoints <断点...>`（或 `--output` 指向带 `supplementBreakpoints` 的预创建 run 根，不接受 `--issue-ids`）。补测 = 执行欠账的补跑，**不是重新生成**：半径 = 源 run「判定含 skip」或「结果未定」的适配内容用例且用例 verifyStates 断点全部 ∈ 声明集合（多状态用例部分命中即整例不进——执行会连带跑未声明断点；健康类照旧跳过），选中用例**原名**复制 case.json（caseId 不重算——名字保留首测身份，绑定字段反映本轮设备，二者解耦），只补执行+判定，其他断点零触碰。写前两道（方案成立前提）：①**注册表预检**——run 根有效注册表（预创建根补录副本优先，否则源 run 副本）须为每个声明断点存在授权设备行（sn_registry→breakpoint_form_scope），否则报错附补录指引零写入；②**绑定重算**——选中用例不沿用首测「无设备快照」（unavailable 会再次 skip），按有效注册表 + 断点约束离线重算 device_sn/form/carrier/carrierProfile + deviceState（basis=`supp-registry-refresh` 留痕来源，运行时探测可覆盖）。`--case-ids` 须属声明断点池（越出 skip/未定半径打中性提示不阻断，用户指令定向复测合法）；声明断点无 skip/未定用例时报错零写入、附源 run 该断点用例清单；未定用例随半径进并计 `unresolved_case_ids`。`regression.json` 记 mode=supplement + supplementBreakpoints，02 记 testInput（source + supplementBreakpoints + isHealth）。run 根名一律断点补测形态 `run-supp-<批次>-<断点段>-<ts>`（断点段 = 声明断点排序相连；闸门同款被拒即教零写入）。**禁止走 generate_cases 全批重生成补测**（2026-11-24 13:50 实录：全批重生成 → SN 入 hash 名字漂移 + 已判用例白跑；v2.5.9 历史预检——CLI 裸路与兄弟 run 的 Issue 重叠时拒绝启动，`--fresh-first-run` 显式豁免全新首测）。
   - **补测轮（有源）**（v2.5.13）：`python <本skill>/assets/hypium/prepare_regression.py --run-dir <原run> --output <预创建run根>`（预创建根必带 `isSupplementaryTest` manifest，无 CLI 同义键；不接受 `--issue-ids`——范围以绑定输入 issueIds 为准，空 = 无需补测：stdout 固定话术 + stderr 原因行 + 退出码 4 零写入，不建 run）。半径 = **账本驱动**：范围 Issue 剔 changeStatus=not_modified → status 非 passed/failed 的检查项 → 命中源 run 非健康 adapt 用例（用例 Issue 集合含目标 Issue ∧ checkId 相等 ∧ sourceTargetForms 含目标 form 或为空）；用例在源 run 跑没跑过不影响入选（点名作废可复活已 pass 用例；账本落后时可能多跑——「不漏」优先）；未映射检查项按 Issue 分「不在源 run / 该检查项没有对应用例」两文案告警不阻断（未映射 Issue 不在源 run 的，可对该部分另起无源补测 run），源 run 本身是复验/补测 run（根下有 regression.json）且有未映射时提示改用该批次首测 run 作源；命中为零零写入——全已结论 / 全 not_modified → 退出码 4 固定话术（无需补测），全映射不上 → 报错指引改走 generate_cases 无源实例化（`--fresh-first-run` 豁免兄弟守卫）。isHealth 交接值即生效值（缺省 false、非布尔 false + 警告，不再读源 run 02）。绑定看现有绑定不看源 run 判定：带 `executionBinding` 或无 `device_sn` → 按有效注册表（预创建根补录副本优先）离线重算（basis=`supp-registry-refresh`，运行时探测可覆盖），无设备覆盖即剔除并告警（欠账保留，下次再补）；可用绑定原样保留零改动。`--case-ids` 只能收窄（越界或点名被剔除例即拒）。02 记 testInput（source=manifest + issueIds + isSupplementaryTest=true + isHealth 生效布尔），`regression.json` 与复验同键集、mode=`retest`。run 根名一律补测轮形态 `run-supp-<批次>-<ts>`（第六形态，与断点补测同前缀、不带断点段；闸门同款被拒即教零写入，R0 判空与补测硬门先于命名闸——输入原因先于根名报错）。
   - **选择规则（两形态统一）**：脚本按 case.json 的 issueId/issueIds 筛选原适配内容用例（跳过健康类），并**自动收窄为「含判定失败（verdict=fail）用例的 Issue → 其全部用例」**（v2.5.7 复验半径升级）——修复是代码级改动，同 Issue 兄弟断点共用同一实现，须修复后真机重验而非账面沿用修复前旧证据；skip/blocked/结果未定的兄弟用例一并进半径获得全新判定，同 Issue 全用例进同一 run 使回写核算单一 source；无 fail 用例的 Issue 不进半径。`--case-ids` 可显式指定复验用例（须属于所选 Issue，可收窄或越出自动半径——**用途限于：修复改动可合理影响的同 Issue 兄弟用例（含此前 pass 者，修复影响面复验——v2.5.7 起此类已自动进半径，显式多用于收窄子集）、skip 用例补测、用户指令的定向复验，v2.4.7**；纯 pass 证据不得作为修复触发——SKILL 测试职责边界「pass 即终态」，显式指定含复验半径之外的用例时脚本打中性提示不阻断）。result.json 缺失或不可读的用例：属 fail-Issue 的随半径进、其余不选中，一律在返回 JSON 的 `unresolved_case_ids` 中如实报告，不猜源 verdict。所选 Issue 在源 run 中没有判定失败用例且未指定 `--case-ids` 时报错退出。
   - 复制用例定义、scripts 与源 run 的 run 级文件（`coverage-requirements.json`、`device-registry.json`）；不复制旧证据、UX检测或结果。返回本次输出目录与 selected/excluded/unresolved 用例清单及 `registryCopied` 标记。
2. 确认修复后的应用已安装且可启动；仅在需要时构建、覆盖安装，复用有效环境准备。
3. 当前 Agent 阅读所选 Case、原脚本及已记录调用参数，选择相关页面和断点，参数化复用成功路径。同状态共享采证，不为每个 Case 单独运行脚本。
4. 所有输出必须写入新的 run。仅修改新 run 中的脚本副本：将硬编码旧输出路径改为本次路径，依赖及工程路径指向当前有效位置；不可直接运行可能覆盖原 run 的命令。重新采集真实截图和布局树，不复用旧 captures、截图或判定。
5. 按既有批次流程调用 UX Judge。UX检测开关：**复验 run（绑定输入）以 02 记录的 `testInput.isHealth` 为准**（true 执行，false 或缺省不执行）；**裸会话回归 run 无 test-input.json，按无绑定输入（standalone）语义默认执行 UX检测**，用户明确只测适配内容时关闭；**补测 run 的 `testInput.isHealth` 缺省 true**（v2.5.9——补测断点页面首次执行，UX检测跟采证走不得静默关掉；显式 false 合法，准备期打警告留痕），CLI 直跑补测同语义缺省执行；**补测轮 run 的 `testInput.isHealth` 以交接值为准**（v2.5.13——交接值即生效值：缺省 false、非布尔 false + 警告，有源/无源同规则）。汇总新报告，原 run 保持不变。

**前置登录卡（v2.4.3）**：回归 run 的发卡判定与主流程同一份事件驱动清单（SKILL 阶段 1 前置登录卡纪律）——不无条件发卡：本轮用例集无登录态用例不发；最近登录确认锚点完整且其后无重置事件不发（同一纪元）；源 run 末清过数据且本轮用例集含登录态用例时必须发卡——app 为登出态，数据页复验前用户必须重登，不发则白跑一轮。install -r 覆盖安装不算重置（修复轮常规覆盖安装不触发发卡）。回归 run 收尾同样落 `login-choice.json` 状态记录，契约同主流程（未落盘不得收尾 run；v2.5.12 起由 report_builder 收尾门禁机械执行，回归 run 同样入闸——缺记录的 completed 收尾硬报错零写入）。补测轮（v2.5.13）发卡判定照常执行、不因「补测」豁免——需登录欠账（auth_required skip）恰是补测常客，源 run 状态记录 reason=runtime_auth_walls 的补测轮必发卡；无源补测 run 无源 run 状态记录，按首测发卡判定（本 run 即纪元内新 run）。

## 边界

- 不重新理解全部工程，不重新探测路由，不自行探索替代路径。
- 原脚本缺失时明确说明无法复用；仅按已有 route-map 执行，不假称已具备自动重放能力。
- 参数、单位和接口签名允许一次明确的轻量修正；业务路径失效则保存现场并标 blocked，用户明确要求修正路由时才调整。
- 同一 Case 关联多个 Issue 时，只要命中所选 Issue 就完整保留该 Case 的全部检查要求，不修改原预期。
- 回归由当前 Agent 做少量脚本选择与编排，不宣称完全自动重放。
- **选择不变式**：复验默认选「含判定失败用例的 Issue」的全部用例（v2.5.7 复验半径）——半径之外的用例不静默扩入，复验它们必须 `--case-ids` 显式指定。补测默认选「声明断点上 skip/未定」用例——其他断点用例零触碰（2026-11-24 裁决：接入新断点设备，补测 run 只测对应断点用例，其他断点不测）。补测轮默认选「账本未结论检查项」映射的用例——半径外用例（含源 run 已 pass、账本已结论的用例）不静默扩入，`--case-ids` 越界即拒（补测轮不做定向复测豁免，2026-11-27 裁决）。源 run result.json 缺失或不可读的用例不猜源 verdict、如实报告；属 fail-Issue 的随半径进获得全新判定；补测轮按账本命中、判例状态不筛（未定例入 unresolved_case_ids 如实上报）；补测轮空 issueIds / 半径为空（全已结论 / 全 not_modified）→ 无需补测，不建 run（退出码 4 固定话术）；无源补测轮不经本不变式（范围 = 交接 issueIds 全部检查项）。
- **内容不变式**：复用前提是验证内容自源 run 后未变更。上游更新过验证期望（decisions 变更）时，必须走 generate_cases 全量再调用（重新生成 manifest 与 Case），不走本复用路径。补测轮的未映射告警即此信号：Issue 在源 run 而该检查项没有对应用例 = 验证内容已变更，同样走全量再调用；告警只报映射交集，不阻断、不代生成。补测轮全映射不上 = 源 run 接不住，改走 generate_cases 无源实例化（同一预创建根 + `--fresh-first-run` 豁免兄弟守卫）——这正是「全量再调用」的补测轮形态；部分映射不上维持跑映射交集 + 告警。
