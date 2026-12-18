---
name: multi-form-test-pipeline
description: 用于 HarmonyOS 应用的一多适配验证与问题回归。根据 decisions.json 中的全部或指定 Issue，结合 route-map 和实际连接设备，完成跨设备形态、断点的页面操作、截图与布局树采集，调用 UX Judge 验证问题，并可复用证据执行 UX检测，输出用例结果与报告。支持基于历史 run 复用采证脚本进行回归。
metadata:
  execution_flow: agent-goal-v1
  health_mode: post-adapt-evidence-cases
  ux_judgment: external
  ux_judgment_default_ref: v2.2.3-config-supported
  hypium_execution: external
  hypium_default_ref: main
  navigation_mode: multimodal
  version: 2.5.13
---

# 目标驱动的一多测试

## 最高目标

**以最少时间、最少 Token，准确完成指定问题的验证，留下完整、可信的证据和结果。**

取舍顺序：**验证正确、覆盖完整、证据可信 → 减少时间与 Token**。不以漏测、弱化要求或伪造通过换取速度。

## 输入与职责

输入为工程 `.onemulti/decisions.json`、`.onemulti/output/route-map.json`、包名、可选设备 SN、python-hypium 与 ux-judge 目录。测试流程的 decisions 实际输入是**断点标注副本**（`.onemulti/decisions.breakpoint.json`，由标注步骤从工程 `decisions.json` 确定性生成，原文件零改动；见 [断点标注 SOP](references/breakpoint-annotation-sop.md)）。判定配置唯一事实源为**兄弟目录 ux-judge 根 config.yaml**，本 skill 不存储、不拷贝（阶段一自检即校验它）。可指定 issueIds，未指定测试全部 Issue。

- **本 Skill 脚本**：生成 Case、探测设备、展开断点、绑定 SN、复用证据生成 UX检测、汇总报告。
- **当前 Agent**：按 route-map 编排导航和用例内动作，轻量消歧并采证；自主组织临时脚本，不自建通用框架。
- **python-hypium**：提供设备操作与采证接口；型号和断点策略由本 Skill 负责，需要设备表时传入现有表。
- **UX Judge**：根据检查要求判定截图与布局树，保存原始请求、响应及结果。**适配内容与UX检测均直接使用其结果，不作失败复核或改判。**

**回归入口**：复验与回归统一先按 [轻量回归](references/regression.md) 准备新 run，跳过下面的 Case 生成命令；复用原 Case 与已跑通脚本，重新采证、判定，不重新探索路由。prepare_regression 把源 run 的 `device-registry.json` 带入新 run 根（下方阶段 2 硬纪律的接线目标，v2.5.5）；返回 JSON 的 `registryCopied=false`（旧源 run/注册表损坏）或存量回归 run 无副本时，采证前先把 `device_registry_path` 指向有效注册表（源 run 外的补录副本或仓库 `references/device-registry.json`）再开工。四种形态：**平台复验**（上游按五字段再次交接，上轮结果目录即原 run）——调用方预创建仅含 `workflow-input/` 的 run 根并写入 `test-input.json`（issueIds 收窄至本轮复验、isHealth 取当前批次），执行 `python <本skill>/assets/hypium/prepare_regression.py --run-dir <原run> --output <该 run 根>`，issueIds 免传，选择自动收窄为「含判定失败（verdict=fail）用例的 Issue → 其全部用例」（v2.5.7 复验半径升级：同 Issue 兄弟断点共用同一实现，须修复后真机重验而非账面沿用旧证据；skip/blocked/结果未定兄弟一并进半径获得全新判定；无 fail 用例的 Issue 不进半径），02 记 `testInput`（source=manifest），UX检测按绑定输入语义执行；**裸会话**（用户直接给原 run 目录及待回归 Issue ID）——`... --run-dir <原run> --issue-ids <ID...>`，无绑定输入（standalone）语义默认执行 UX检测；**断点补测**（v2.5.9，测试中途接入新断点设备——源 run 因缺设备留 skip/未定欠账时）——`... --run-dir <原run> --supplement-breakpoints <断点...>`，或预创建 run 根 `test-input.json` 带 `supplementBreakpoints`（同义键，同传须完全一致）：补测 = 执行欠账的补跑，**不是重新生成**——半径 = 源 run「判定含 skip」或「结果未定」的 adapt 用例且用例 verifyStates 断点全部 ∈ 声明集合（多状态用例部分命中即整例不进，健康类照旧跳过），选中用例**原名**复制 case.json（caseId 不重算——名字保留首测身份，绑定字段反映本轮设备，二者解耦），只补执行+判定；run 只含声明断点用例，其他断点零触碰。写前两道（方案成立前提）：①注册表预检——run 根有效注册表（预创建根补录副本优先，否则源 run 副本）须为每个声明断点存在授权设备行（sn_registry→breakpoint_form_scope），否则报错附补录指引零写入；②绑定重算——选中用例不沿用首测「无设备快照」（unavailable 会再次 skip），按有效注册表 + 断点约束离线重算 device_sn/form/carrier/carrierProfile + deviceState（basis=`supp-registry-refresh` 留痕来源，运行时探测可覆盖）。isHealth 补测缺省 true（补测断点页面首次执行，UX检测跟采证走不得静默关掉；显式 false 合法，打警告留痕）。声明断点无 skip/未定用例 → 报错零写入、附源 run 该断点用例清单。**禁止走 generate_cases 全批重生成补测**（2026-11-24 13:50 实录：全批重生成 → SN 入 hash 名字漂移 + 已判用例白跑；v2.5.9 历史预检硬兜——CLI 裸路与兄弟 run 的 Issue 重叠时拒绝启动，`--fresh-first-run` 显式豁免全新首测）。该禁令留给断点补测——补测轮无源实例化（v2.5.13）按 `isSupplementaryTest` 交接锁 issueIds 范围，不在此列。复验两形态均可用 `--case-ids` 显式指定复验用例（须属于所选 Issue；显式含复验半径之外的用例时打中性提示不阻断——纯 pass 证据不构成修复触发，v2.4.7），补测形态 `--case-ids` 须属声明断点池（越出 skip/未定半径打中性提示不阻断，用户指令定向复测合法），result.json 缺失或不可读的用例属 fail-Issue 的随半径进、其余不选中，一律如实在返回 JSON 报告（补测的未定用例随半径进并计 unresolved_case_ids）。**补测轮**（v2.5.13，账本欠账补跑——workflow 扫账本 verification[].status 重建交接；有源/无源双路径，方案11）：`issueIds` 为空 → 无需补测，不预创建 run 根、不跑命令，直接回复「当前没有需要补测的内容，请您复核报告。」；上游给出源 run → 预创建 run 根 `test-input.json` 带 `isSupplementaryTest: true`（旧键 isRetest 一律硬拒——已更名）与 `issueIds`（与 batchId/uxIssueIds/supplementBreakpoints 互斥），`decisions` 须指现行账本（检查项带 breakpoint 键即断点标注副本，硬拒——副本 status 是标注时刻快照会过期），执行 `... --run-dir <源run> --output <该 run 根>`（复用源 run 用例与 scripts）；无源 run（无业务 run 的批次）→ 同样预创建并执行 `python <本skill>/assets/hypium/generate_cases.py --phase case --output <该 run 根> --sn <SN...> --bundle <包名>`（按首测成本实例化范围 Issue 全部检查项，内存标注现行账本、不落标注副本；其后按首测流程走阶段 2–5）。两命令退出码 4 = 无需补测（issueIds 空 / 半径为空）：原样回复 stdout 话术并结束，不重试；只含 `workflow-input/` 的空根自行删除（命令不删调用方目录）。有源半径 = 账本驱动：范围 Issue 剔 changeStatus=not_modified → status 非 passed/failed 的检查项 → 命中源 run 非健康 adapt 用例（用例 Issue 集合含目标 Issue ∧ checkId 相等 ∧ sourceTargetForms 含目标 form 或为空）；用例在源 run 跑没跑过不影响入选（点名作废可复活已 pass 用例，账本落后时可能多跑——「不漏」优先）；未映射检查项按 Issue 分「不在源 run / 该检查项没有对应用例」两文案告警不阻断；命中为零零写入（全是已结论项 / 全 not_modified → 退出码 4 话术；全映射不上 → 报错指引改走无源实例化）。isHealth 交接值即生效值（缺省 false、非布尔 false + 警告；有源/无源同规则，不依赖源 run）。绑定看现有绑定不看源 run 判定：带 `executionBinding` 或无 `device_sn` → 按有效注册表离线重算（预创建根补录副本优先；basis=`supp-registry-refresh`），无设备覆盖即剔除并告警（欠账保留，下次再补）；可用绑定原样保留零改动。`--issue-ids` 拒（一次一轮次）；`--case-ids` 只能收窄（越界/点名被剔除例即拒）。无源路兄弟守卫：范围 Issue 在兄弟 run 已有用例 → 拒绝并指回有源路径；仅「源 run 无法承接（prepare 报全映射不上）/ workflow 判定不可作补测源（中断 run）」显式 `--fresh-first-run` 豁免。登录发卡判定照常执行，补测不豁免（无源补测 run 无源 run 状态记录，按首测发卡判定）。回归 run 根名：复验一律 `run-reval-<批次>-<ts>`、断点补测一律 `run-supp-<批次>-<断点段>-<ts>`（断点段 = 声明断点排序相连，如 `lg` / `lg-xl`）、补测轮一律 `run-supp-<批次>-<ts>`（第六形态，与断点补测同前缀、不带断点段）（v2.5.8 闸门：`--output` 不符形即拒收并附可抄样例、零写入；未提供时按源 run 批次自动生成合规名，推导不出回落 `multi`）。

## 执行清单

- [ ] 确认输入与环境，复用有效的准备结果。
- [ ] 首轮脚本生成 Case；回归筛选原 Case，确认设备和断点覆盖。
- [ ] 按既定路由集中采证，分批并发判定适配内容。
- [ ] 全部适配内容终态落盘后，按健康检查指令执行 UX检测（绑定输入看 02 记录的 isHealth，缺省不执行；无绑定输入默认执行；**UX 复验轮（mode=ux-repair）无 isHealth 键**——复验用例自带检测项，按阶段 3 判定流程走，不运行 health_batch）。
- [ ] 汇总报告，如实说明未完成项。

### 1. 环境与 Case 生成

调用方指定设备时只用指定设备；未指定时可使用当前探测到的所有设备。将选用 SN 传给生成器，采证如实记录实际 SN 与实测断点。

**设备探测四分支（v2.4.0）**：探测用 `device_capabilities.py --output <探测结果.json>`（同时落盘运行时注册表副本，模拟器控制配置按 SN 注入，采证脚本构造时以 `device_registry_path` 传入该副本；探测快照与临时诊断产物一律落 `<工程>/.onemulti/evidence/tmp/`，不落 output/ 根、不混 run 目录——v2.5.8；matched 设备的 `controlConfig` 仅含 per-device 覆盖，为空且 `controlSource=global` 表示注册表全局 fold_control 兜底生效、软折展可用，勿误读为无命令——v2.4.1）——真机按产品名/型号精确匹配照旧；设备模拟器（身份 `const.product.name`/`model` 报 `emulator`）按**实测形态签名**匹配（注册表 `emulatorSignatures` 段：面板px/物理mm/密度/折叠词表，无序对全等——X6 2440×2240 与 X7 2416×2210 仅差 24px；**SN 永不作模拟器身份**，随启动顺序漂移）。按探测结果分四支执行：

| 分支 | 探测结果 | 行为 |
| --- | --- | --- |
| ① | 仅有真机 | 按真机断点测试；真机覆盖不了的断点 skip（`device_not_connected`）并给连接建议，不启动设备模拟器 |
| ② | 仅有设备模拟器 | 按模拟器断点覆盖的并集测试；并集外断点同样 skip 并给建议 |
| ③ | 真机与设备模拟器都有 | 断点重合**优先真机**，模拟器独有断点在模拟器上测（分配器内建：载体真机优先、多台模拟器重合档给覆盖最全的设备） |
| ④ | 真机与设备模拟器都没有 | 输出提示语「当前未连接设备，请连接真机（推荐）或启动设备模拟器后回复继续」并挂起等待回复，不生成 run、不预占 run 根、不以空或陈旧 SN 生成全 skip 用例 |

探测脚本对空设备清单报「没有已连接设备」即为分支④信号。**除用户明确指令启动设备模拟器外，任何阶段不得有主动启动设备模拟器的行为**——CLI 拉起语法未实证，启动动作一律由用户完成；run 中途上线的设备不中途加入（manifest 一致性），下一轮探测纳入。

已安装、可启动且符合当前测试目标的应用直接复用；缺失或失效才补齐构建、部署，不重新通读工程或强制重新构建。必须构建时显式 `--no-daemon`，模拟器不需要签名。开始设备操作时一次设置屏幕常亮；脚本执行组入口先调用 `wake_and_unlock()`（无密码的滑动锁一次滑动自动解锁），报 SCREEN_LOCKED（设备设有密码等凭据）时才提示用户物理解锁、开工前一次性告知预计解锁时机，明确记录，不循环尝试。

生成输入分两条线路，后续流程完全一致。**本 skill 单独跑**（无上游输入）：先对工程 `decisions.json` 现标现用出副本，再以 CLI 直传副本与 route-map 生成，不带 `--issue-ids` 即全部 Issue（`02-test-cases.json` 记 `source=decisions`）：

```text
python <本skill>/assets/hypium/annotate_decisions.py --decisions <工程>/.onemulti/decisions.json
python <本skill>/assets/hypium/generate_cases.py --phase case --decisions <工程>/.onemulti/decisions.breakpoint.json --route-map <工程>/.onemulti/output/route-map.json --sn <本次选用SN...> --bundle <包名> [--issue-ids <ID...>]
```

CLI 现状路产物为裸会话形态名 `run-<ts>[-hex8]`（default_output 天然合规；`--output` 自命名须同形，不符即被闸门拒收并附可抄样例，v2.5.8）。

补测轮无源实例化（v2.5.13，方案11）同样走本命令：上游交接无源 run（无业务 run 的批次）时，预创建 `run-supp-<批次>-<ts>` run 根写入 `isSupplementaryTest` manifest，再执行本命令（`--output <该 run 根> --sn … --bundle …`）——按绑定 issueIds 锁范围实例化范围 Issue 全部检查项（内存标注现行账本，工程 decisions.json 零改动；不写 regression.json），生成后按首测流程走阶段 2–5（现写脚本、采证判定、UX检测按 isHealth、报告）。

**嵌入开发流程**（上游交付 decisions 路径、routeMap 路径、issueIds、isHealth 四字段）：调用方在落地阶段用同一标注资产对上游 decisions 标注出副本（先落副本、后写 manifest），预创建仅含 `workflow-input/` 的 run 根并写入 `test-input.json`（`decisions` 地址指向副本），生成命令改传 `--output <该 run 根>`（manifest 模式，范围锁死 issueIds，契约见下段）。平台首测（v2.5.8）改以 `batchId` 替代 issueIds 交接（一次一轮次，不得并存）——范围 = 该批次全部 Issue，run 根名 = 平台形态 `run-<批次>-<ts>`；issueIds 形态属 Issue 复验交接，配 reval 形态名。断点补测（v2.5.9）以 `supplementBreakpoints` 交接（测试中途接入新断点设备的欠账补跑）——预创建 run 根后走上方回归入口的 prepare_regression supp 模式，配 supp 形态名，**不走生成命令**。复验轮按同一形态再次交接：issueIds 收窄至本轮复验的 Issue、isHealth 仍取当前批次，run 根预创建后不走生成命令，改走上方回归入口的 prepare_regression 复用模式（同契约校验、02 同记 testInput）。补测轮（v2.5.13）以 `isSupplementaryTest: true` 交接（workflow 未验证用例接续补验：扫账本 verification[].status 重建 test-input.json；`decisions` 指**现行账本**而非断点标注副本；`issueIds` 空 = 无需补测，直接回复固定话术不建 run）——有源走上方回归入口的 prepare_regression 补测模式（复用源 run 用例与 scripts），无源走上方生成命令（issueIds 锁范围实例化，生成后按首测流程走阶段 2–5），配第六形态名 `run-supp-<批次>-<ts>`；两命令退出码 4 = 无需补测（空 issueIds / 半径为空），原样回复 stdout 话术并结束。

命令启动即无条件两段式自检判定配置（v2.3.3）：段一纯格式校验（execute_model 双形态：`api_key` 内联 / `api_key_env` 指针二选一）、段二密钥可解析校验（`assemble_judge_config.py --resolve-check`——指针形态做宿主自证 + name/base_url 匹配，内联直过）。判定配置唯一事实源为**兄弟目录 ux-judge 根 config.yaml**（本 skill 不存储、不拷贝）。退出码 3 表示任一段未过，按 stderr 透传的指引修复后重跑，不得带病继续采证。harmonybot 平台形态（DevEco Studio / VSCode 插件部署）下，本会话本工程**首次判定前必须先核对授权状态，与判定配置是否存在无关：闸门通过 ≠ 授权完成**（闸门两段式自检只校验配置合法性；协议双前置条件 = 闸口机器校验① + 本会话已确认②，②刻意不落盘、机器不兜底）。本会话对话中已有用户同意记录 → 直接生成判定；没有 → 先按 [harmonybot 判定配置组装协议](references/harmonybot-judge-config.md) 走 A0：config 已存在且能解析出模型名 → **A2c 确认卡**（「检测到已有的 UX 判定配置。是否使用 XX 模型进行多模判定？」，选项逐字=「是，继续使用 XX」/「否」；点「是」即完成本会话授权，随后生成判定；点「否」→ 后续选择卡「A. 换个模型 / B. 停止测试」——卡面与分支全文以协议 A2c 节为准，不得改写选项文案）；**A2c 弹出时点（v2.5.3）：A0 `--status` 一返回 `config_exists:true` 且 `model_name` 可解析、本会话本工程尚未确认 → 立即弹卡、返回与弹卡之间零插入**（Case 生成、采证等模型无关工作不得先行）——「首次判定前」是最晚截止点而非顺延理由，先拍板再开工，授权后全链直跑；配置缺失或无效 → A1 自证 + A2 授权卡（「同意」/「不同意」——不同意 → 硬停：不建 run，自然语言总结产物与未验证原因）→ 纯名单匹配 → 按候选数交互（0 → 自然语言暂停、提示配置后回复继续；1 → 单候选确认卡；N → 选择卡——卡面逐字以协议 A3 节为准）→ 写兄弟目录 ux-judge 根 config.yaml 平台指针形态——**密钥永不落盘**；**授权/确认按「会话 × 工程」粒度**（协议 v2.2.153）：同会话同工程只确认一次，后续判定直跑不重复弹卡；新会话（含接续任务）、新工程必须重新弹卡，接续会话首次判定弹一次确认卡后本会话内直跑。standalone（宿主自证失败 exit 1）不走授权/组装链路，按协议 M 分支以自然语言提示用户在 ux-judge 根目录下参考 config.example.yaml 创建 config.yaml 并配置多模态模型、配置完成后回复「继续」，结束回合等待，用户回复「继续」后用 `assemble_judge_config.py --status` 复核通过再重跑；平台形态宿主配置不可读（exit 2）按协议 P 分支提示「系统环境异常，请稍后重试」并结束回合等待，用户再次发消息后重新组装——平台形态没有手动配置入口，不得引导平台用户改 yaml。不要直接读取或输出 ux-judge 根 config.yaml——查模型名用 `python <本skill>/assets/hypium/assemble_judge_config.py --status`（不含密钥），防密钥进入对话上下文。授权/确认卡与其分支卡**两卡分离（v2.4.2）**：前卡答复落定后才弹后卡，禁止合并进同一次询问；一次多问仅限相互独立的问题。

绑定输入 `test-input.json`（契约 `onemulti.test-input/v1`，测试侧定义，v2.2.150）：调用方预创建仅含 `workflow-input/` 的 run 根并写入 `<run>/workflow-input/test-input.json`，生成命令改传 `--output <该 run 根>`，可省略 `--decisions/--route-map`。文件含 `issueIds`（权威测试范围）与 `decisions`/`routeMap` 两个相对工程根的文件地址，另含可选布尔 `isHealth`（v2.3.11，上游每次 run 均给出）：true=本 run 执行 UX检测，false 或缺省=不执行；非布尔不触发 manifest 作废——视为缺省（false）并在生成 stderr 给警告行，范围锁定不受影响。**在场且合法即生效**：范围锁死为 issueIds，decisions 与路由改按文件内地址读取（`--decisions/--route-map` 被忽略），`--issue-ids` 只能对绑定范围收窄，超出报错，`02-test-cases.json` 记 `testInput` 溯源（source=manifest/decisions 两态；manifest 路并记 `isHealth` 生效布尔，缺省补 false），阶段 4 据此执行或跳过；缺失或不正确（schema 错、issueIds 空或重复、地址解析失败、ID 在 decisions 中找不到）一律走 CLI 现状路，行为零变化。（v2.3.14：复验复用路径同样消费该契约——`prepare_regression --output` 指向预创建 run 根时按同一校验读取，02 同记 testInput；不正确时硬报错，复验不走 CLI 现状路。）（v2.5.8 平台首测形态：issueIds/uxIssueIds 均缺席而 `batchId` 在场——批次声明即范围，manifest 改携 batchId/batchIssueIds，`--issue-ids` 只能对批次范围收窄且不得跨批；issueIds 与 batchId 并存即不正确，走现状路并 stderr 报「一次一轮次」。（v2.5.9 断点补测形态：三轮次键均缺席而 `supplementBreakpoints` 在场——断点声明即半径（源 run skip/未定用例 × 断点声明，prepare_regression supp 模式消费，generate_cases 不在补测轮出现）；与其余轮次键并存即不正确（一次一轮次）；isHealth 补测缺省 true——补测断点页面首次执行，UX检测跟采证走不得静默关掉。）（v2.5.13 补测轮形态：`isSupplementaryTest` 键在场且非 false 即接管（恰为 true 才合法，非布尔硬拒）——账本驱动欠账补跑，公开硬门 `load_supplementary_test_input` 供 generate_cases / prepare main 预检：键在场而不正确拒绝启动、不回退 CLI 现状路（补测回退全量适配 = 静默跑错轮次），合法补测 manifest 有源由 prepare_regression 消费、无源由 generate_cases 实例化（issueIds 锁范围，内存标注现行账本）；旧键 `isRetest` 在场即硬拒（已更名）；`issueIds` 键必须在场、允许空列表（空 = 无需补测——命令兜底 stdout 固定话术「当前没有需要补测的内容，请您复核报告。」+ stderr 原因行 + 退出码 4 零写入）；与 batchId/uxIssueIds/supplementBreakpoints 互斥（一次一轮次）；`decisions` 须指现行账本——任一检查项带 breakpoint 键即断点标注副本，硬拒；`isHealth` 交接值即生效值（缺省 false、非布尔 false + 警告，有源/无源同规则不依赖源 run）。无源路兄弟守卫：范围 Issue 在兄弟 run 已有用例（含 issueIds 扇入）→ 拒绝并指回 prepare_regression；仅源 run 无法承接 / workflow 判定不可作补测源（中断 run）时显式 `--fresh-first-run` 豁免。UX 复验门必须缺席清单同步加 isSupplementaryTest/isRetest 两键。）各通道 run 根名一律过闸：run_naming 正典六形态，被拒即教（附可抄样例）零写入。）

**UX 修复复验轮（v2.5.0）**：`uxIssueIds` 键在场即进入 UX 门（契约 = workflow `verification-ux.md`「UX 修复验证的输入契约」），与 issue 模式共用 `onemulti.test-input/v1`：`issueIds`/`isHealth`/`batchId` 必须缺席（互斥，UX 复验以 uxIssueIds 为准）；uxIssueIds 非空不重复、命中 decisions `uxIssues` 条目且 batchId 唯一（单批复验）。**门失败硬报错拒绝启动（exit 1），不回退 CLI 现状路**——与 issue 模式「缺失或不正确一律视为没有」相反：UX 复验回退全量适配 = 静默跑错轮次，且复验轮本无 ADAPT 用例可跑。生成走独立分路：每条 uxIssue × 每个目标形态（targetForms）一例，caseId = `UXR-<uxIssueId>-<form>`（确定性，workflow 证据 ID 依赖其稳定）；检测项 = 本轮采证可证据化的 UX-H 全集（挂载闸与常规 UX检测同一 evidenceRequirements 码路；采证计划三固定点只覆盖 page_top/page_views，键盘/弹窗/同区滚动对不在计划内——相应项不挂载，非字面全量）；02 = `adaptTestCases` 空 + `uxHealthTestCases` 全量，记 `testInput`（source=manifest、mode=ux-repair、uxIssueIds），stdout 带 `uxRepair:true`；`healthEvidenceSet` 仅占位 `sourceCaseIds: []`（无 schema 键，防被 run 内补充健康挂载误认领）。路由解析优先链：uxIssue `verification` 条目 routeId → 路由表 targetPage=页面锚且 steps 非空（同批优先）；设备绑定按断点级（v2.5.4）：targetForms 直译断点（tablet→lg / foldable→md / phone→sm，家族态表同 ADAPT），复用 ADAPT 分配器找可达载体（真机优先、姿态随设备 states）——检出问题的设备即可复验自己检出的问题；无可达断点时按 unavailable 占位（blocked → not_verified → uxIssue 保持未闭环，不伪造通过）。

生成器不执行设备动作。使用其返回的 `.onemulti/output/run-*/`，不改成工程根目录 output。生成后的 Case 是本次目标清单，不删目标、不改预期。检测范围以 issue 声明的修改内容为上限：检查点、expected、prompt 只覆盖声明的修改对象（含验证计划声明的检查意图）及其可观测判据，不得为未声明修改的元素、区域或行为新增检测项或兜底判据；范围外的页面异常由 UX检测通道覆盖，不在适配内容用例判定。输出与允许补充的字段、run 根命名六形态正典（v2.5.8；v2.5.9 增补测第五形态；v2.5.13 增补测轮第六形态）见 [Case 产物契约](references/case-artifacts.md)。

先读两个依赖 Skill 的 SKILL.md 和公开接口，直接调用现有能力，不阅读实现源码重新推导 API。不要求逐 Case 编写独立 Hypium 脚本。

**未登记机型处置（v2.3.13）**：设备探测无精确匹配（`unmatched`，reason「设备表没有精确匹配；不猜测断点」）时，不得猜测断点、不得以未绑定用例继续：先真机实测——`const.product.name`/`const.product.model` 身份、展开与折叠两组显示尺寸+dpi（px÷(dpi/160) 换算 vp，按 600/840/1440 分界定档）、`PhysicalFoldStatus` 词表；再按表内同构条目（同折叠家族、同控制 profile）补录注册表副本，以 `--registry` 指向副本重建 run（生成器拒绝覆盖已有 run 根，副本可置 run 外）。**交付总结必须上报新机型实测数据与补录位置（机型、SN、展开/折叠 vp 定档、匹配口径、副本路径），供仓库 `references/device-registry.json` 回填**；仓库回填前，该机型的后续 run 继续以 `--registry` 传该补录副本。

**未登记设备模拟器处置（v2.4.0）**：模拟器身份（`carrier=emulator`）但签名无匹配（`unmatched`，探测结果带 `scopeVerdict`）时，范围判定已由探测脚本按实测数据给出——`out_of_scope`（vp 宽越界或非折叠词表缺失，如 2in1/TV/穿戴/车机）只报告实测签名与建议后忽略，**不补录**；`in_scope`（foldable/phone/tablet）按下述流程自动补录，**直接写入无需用户确认**：

1. 实测状态集（本流程唯一需要设备操作的环节）：依次 `hidumper -s 4607 -a -m`/`-f`/`-g` 切换，每态读回**活体显示尺寸**（DMS 事件日志最新一条 width/height，可辅以截图/布局根 bounds 交叉验证），记录 (foldState, orientation, 显示px)；测毕恢复原形态。模拟器读回负例（实测登记，不得绕过）：`PhysicalFoldStatus` 恒 EXPAND 系不跟随切换、DMS 当前块与 RS 为开机锚定值、`-motion` 旋转通道全 no-op——切换确认一律用显示尺寸。
2. 按 vp 定档（px÷密度，600/840 分界）生成 `emulatorSignatures` 条目：`signature` 四元组（面板px 取 RS 最大分辨率屏、物理mm/密度/词表取 DMS）+ `breakpoints` + `foldControl`（切换 `args`、`emulator_display_states` 显示尺寸状态表；三折另含 `full_form`）。写入注册表副本后以 `--registry` 指向副本重建 run，该模拟器即参与当轮测试。
3. 交付总结上报补录位置与条目内容（签名四元组、状态集、副本路径），供仓库 `references/device-registry.json` 回填；仓库回填前，后续 run 继续传该副本。
4. 处置失败（状态集不收敛、命令无响应）不写入，该设备当轮不可用并如实报告原因；多台未登记模拟器逐台处置，互不阻塞。

**前置登录卡（v2.3.4，零代码；卡面文案 v2.3.9；事件驱动 v2.4.3）**：应用安装完成、开始采证前，先做**发卡判定**（不再每 run 无条件发卡），判定结果为发卡时才向用户发问答卡片——「检测即将开始，建议完成登录以提升检测页面覆盖度」，选项「已登录，继续测试」/「无需登录，继续测试」；两选项均直接继续、流程无分叉；因重置事件发卡时卡面写明原因（如「上轮 run 末已清数据，登录态已重置」）。发卡判定按序执行：①本 run 用例集无登录态用例 → 不发卡——登录态用例按双通道识别：三态排序的路由链登录门（expectPage 为登录页）∨ 共享簇内容相位含登录相位标注（内容随登录态变化的页面），任一命中即为登录态用例；识别拿不准进②。②拿不准、回溯链断裂或状态记录缺失 → 发卡（保守回退：错误方向永远是多发，不是漏发）。③本工程首个 run（含新任务清理旧产物后的首个 run）→ 发卡。④最近登录确认之后存在重置事件 → 发卡；重置事件 = run 末清数据（三态排序屏障）与卸载重装，install -r 覆盖安装不算重置。⑤其余（最近锚点在最近重置之后、链完整）→ 不发卡——同一纪元内至多问一次。多设备按 SN 各自判定，本 run 设备集中任一 SN 缺有效完整纪元即发一张卡覆盖。用户在会话内明确表示已登录/已重置登录态时视同一次确认锚点（不发卡，状态记录 reason 记 session_confirmed）。历史 run 状态记录 reason=runtime_auth_walls（v2.5.12：发卡判定漏识别、该 run 运行时撞 auth_required 登录墙的如实记法——收尾门禁按本 run 终态核对 no_login_cases 记录，矛盾即拒收尾）视同拿不准 → 下轮发卡，一次为限——该记录转 fired 后本触发不再命中，不会重蹈多发覆辙。

**登录状态记录（落盘契约，v2.4.3）**：每个 run 收尾必须在 run 根落 `login-choice.json`，未落盘不得收尾 run（v2.5.12 起机械执行：report_builder 收尾门禁对 completed 收尾硬校验——缺文件、card/reason 组合矛盾或 no_login_cases 记录与本 run auth_required 跳过矛盾即硬报错零写入，生效日 20261126 前存量 run 按根名时间戳警告放行，无逃生旗）；不发卡的 run 同样落痕——否则回溯分不清「合规跳过」与「记录漂移」，保守回退会频繁误触发。文件为实战既成 `login-choice.json` 的扩展（旧扁平 `{"choice": ...}` 形状向后兼容）：字段 `card`（fired/skipped）、`reason`（no_login_cases / uncertain_fallback / first_run / reset_since_last_confirmation / epoch_intact / session_confirmed / runtime_auth_walls）、按 SN 键控的 `devices`（每台记 `choice` 与 `data_cleared_at_end`）。runtime_auth_walls（v2.5.12）＝发卡判定漏识别、本 run 运行时撞 auth_required 登录墙的如实记法——下轮判定视同拿不准 → 发卡，一次为限，记录转 fired 后不再触发。card 与 reason 配对受收尾门禁矩阵校验：fired 只配 uncertain_fallback / first_run / reset_since_last_confirmation，skipped 只配 no_login_cases / epoch_intact / session_confirmed / runtime_auth_walls。仅「已登录」答复建立确认锚点；「无需登录」不建锚（下轮照常判定）；同 run 清数据恒作废本 run 确认（run 序即时间序，无需时间戳）；重置事件作废其之前全部锚点。新 run 判定时向后扫历史 run 的状态记录；存量扁平 choice 记录按「本 run 发过卡」对待；任务清理旧产物 → 链断 → 新任务首 run 发卡。此后本 run 内不再安排任何登录专项流程；登录态导致的不可达一律按阶段 2 的 skip 分类留痕，由用户按分类重测收口。

### 2. 导航与集中采证

**执行模型**：用第一张真实采证截图尝试公开读图工具。能实际读图则结合截图、精简布局与必要源码；明确不支持图片或无读图工具则使用布局、控件属性与必要源码，本次不再尝试图片。路径/权限错误只针对性修正一次，仍失败则记录图片读取不可用并使用布局；附件过大先减至一张。不按模型名猜能力，不额外导航探测或用 base64 绕过。两种模式均保存截图和布局树，交给独立多模 UX Judge 判定。

**采证入镜要求（v2.4.1）**：检查目标区域必须完整入镜——目标可滚动时先滚动到目标区域再采证，不以首屏视口边界裁切充当检查画面；滚动采证在采证记录中如实注明。完整/截断类检查的判定口径已由生成器附注于 prompt（视口边缘因滚动截断不算缺陷，仅控件容器内部裁切视为缺陷），采证画面须与之匹配。含 UX检测的 run 另须单独留存一张未滚动的首屏原貌截图（page_top 角色证据），滚动后的画面不得顶替首屏原貌。

**导航边界**：route-map 对应 routeId 的 steps 是唯一业务路径，按序执行，不自行换入口或查源码推导替代路由。结合 action、locator 与 desc 定位，不能默认选择第一个同名文本或 Image。歧义步骤最多补充观察一次，仍不能唯一确定则受阻。允许一次修正明确的参数类型、单位或接口签名翻译错误，不借机改路径、补 ID 或重构建；用户另行明确要求修正路由或补 ID 时才处理。注入点击无响应的富文本或系统组件控件，同一控件至多两种注入策略尝试后转用户协助请求并留痕，不反复重试。

**脚本留存**：实际跑通的导航、业务动作与采证脚本保存在本次 run 的 `scripts/` 中，不能只留在系统临时目录。保留真实调用参数（脚本注释或同目录简短说明），设备、断点和输出目录支持参数传入，避免回归覆盖旧证据。不要求一个 Case 一个脚本，不新增 Case—脚本映射表。run 外的临时诊断脚本、探测快照与中间产物一律落 `<工程>/.onemulti/evidence/tmp/`，不落 output/ 根、不混入 run 目录（v2.5.8）。

**形态接线与守卫（v2.3.6，硬纪律）**：采证脚本构造 `HypiumOperations` 或调用 `query_device_form` 时，必须传入本 run 目录的 `device-registry.json`（`device_registry_path` / `registry_path` 参数；首轮 run 由阶段 1 生成，回归 run 由 prepare_regression 从源 run 带入，v2.5.5）。漏传或注册表不可读时三折 full 仅有执行器内置关键词安全网兜底（日志出现 `TRIFOLD_FALLBACK` 即接线缺口；安全网仅覆盖 full——expanded/extra_forms 语义缺失为**静默降级**到默认词表，XT2 曾因此落 M右 弃用面致页面不可达，2026-11-20 实证），旋转标定与 extra_forms 语义丢失，且缺口会被误读为「设备不支持」——不要据此下结论。`set_fold_state` / `try_rotate` 返回 False 时立即中止当前用例采证：按 blocked 留痕并保存现场，不得带着错误形态继续截图，不得手动拼接 hidumper 开合命令绕过，不得要求用户物理掰折替代软件形态切换。

**执行与共享**：

- **先验证脚本，再扩展断点**：多个断点涉及相同页面时，优先选一个适用断点验证可复用的导航、业务动作与采证脚本，再参数化复用到其他断点；不固定从 SM 开始，仅要求单断点的用例不额外扩展。响应式入口与定位按实际页面重新确认，不沿用坐标或证据。失败页面及时隔离，不要求基准断点全量成功，不阻塞其他页面或断点，也不新增验收阶段；已就绪批次照常提交 Judge。
- 优先连续访问同设备、同断点下的相关页面，结合当前状态和既定路由减少折叠、旋转与重复导航；不为省切换增加页面访问，不新增计划文件或分组产物。
- 实际设备、断点、页面、内容状态及所需采集点完全相同的 Case，共享一次采集的截图与布局树，按契约落入各自目录；不同状态不强行共用。
- 共享簇的登录相位一致性：共享契约的「内容状态」含登录相位——内容随登录态变化的页面，簇内全部 Case 必须同相位采证，截图状态与用例路由的状态期望一致；内容与登录无关的页面一个簇只截一次，落在最限制性成员的相位；首装态截图只供首装态用例复用。判定标准须与实际采集相位一致（无状态要求页面默认在已登录态下采集）。
- 明确的连续动作批量调用，失败或歧义再观察。同设备、页面状态及断点内复用已确认定位，切换断点后重新确认，不照搬坐标或读取历史任务定位。
- 工具仅返回状态、路径和必要摘要，不输出整棵布局、大日志或图片 base64；证据及时落盘。

**三态排序纪律（v2.3.7，run 级）**：按 Case 绑定路由的 steps 划分采证相位，查链只做数据查询、不现场读源码——链在「首装引导进入主界面」转换步（expectPage 为主容器的那步）之前到达目标的用例为**首装态**（目标页只存在于未同意或未完成引导态）；转换步之后链上出现登录门（expectPage 为登录页）的用例为**登录态**；其余为**无状态要求**。登录态与无状态要求用例均在已登录窗口内采证：会话内默认登录态在前、仍按同设备同断点连续访问组织，先后不是硬序；run 级唯一硬序是屏障——本 run 全部断点×设备的非首装态用例就绪或终态后一次清数据，首装态用例跨断点收尾，清数据后本 run 收尾、不再回采。清数据是应用级操作、各断点会话共享同一应用状态，任一会话内不得提前清数据。需未登录态（已同意未登录）的用例不属本排序相位，照前置表 skip 语义处理、不尝试退出登录。门可见性依赖路由图生成视角、不保证完备——漏判由运行时登录墙按前置表兜底（auth_required / anonymous_required），不据此提前清数据；中途意外消耗首装态照旧 skip。计划内 run 末清数据不属「重建首次启动状态」，须同时满足：全部登录态与无状态要求用例已就绪或终态；剩余首装态用例共享这一次清数据；清数据后本 run 收尾。任一不满足则该用例照旧 skip。本纪律同样约束按分类重测与回归复用的采证会话。

**前置与失败处理**（均在提交 Judge 前）：

| 情况 | 处理 |
| --- | --- |
| 必须登录但当前未登录 | skip，`skip_reason: auth_required`，不尝试登录（是否向用户发卡确认登录由前置登录卡决定，本表只约束执行期不代登录） |
| 必须未登录但当前已登录 | skip，`skip_reason: anonymous_required`，不尝试退出 |
| 数据不足，不能验证原检查要求 | skip，`skip_reason: test_data_insufficient`，记录缺失条件，不反复搜索凑数据 |
| 断点无设备覆盖（如用例需 LG 档，仅连接双折叠） | skip，`skip_reason: device_not_connected`，reason 记建议（MD→连接双折叠；LG→连接三折叠或平板；均可建议启动对应形态的设备模拟器，由用户操作） |
| 被测引导/首次同意状态已消耗，需清数据或卸载重装才能恢复 | skip，`skip_reason: other`，不重建首次启动状态（中途一律不重建；计划内 run 末一次清数据见三态排序纪律） |
| 设备故障、路由步骤失败、无法确认目标页面 | blocked，保存现场，同一失败路径不逐 Case 重试 |

**skip 分类枚举（v2.3.4）**：`auth_required`（需登录态）/ `anonymous_required`（需未登录态）/ `test_data_insufficient`（数据不满足）/ `device_not_connected`（需连接设备）/ `other`（其余，reason 自由文本）。skip 时在 result 的 `skip_reason` 字段记录枚举值（与 execution_status 正交的叠加标记），reason 保留完整自由文本；报告据此分类展示、支持用户按分类重测。边界：**设备在且断点覆盖、页面该形态仍不可达是 form_unreachable 真实发现**（计问题侧，不属 skip）；「需登录后才有数据」记 `auth_required` 不是 `test_data_insufficient`。不写 `skip_reason` 的存量 run 由报告层按 reason 关键词兼容推导。

可通过当前页面、已有证据或定点源码检查确认前置条件，不因此展开工程研究或替代路由探索。expectPage 仅给出源码名不代表页面已校验。记录原因、routeId、失败 stepId（如有）、SN、实测状态及已有现场证据；不能采证的 Case 按产物契约记录结果，不调用 Judge 猜判，不伪造截图、模型请求或 Token。

### 3. 证据检查与适配内容判定

**提交前检查完整性**：保留原 Case 的全部检查要求，安排所需操作和采集点。例如键盘遮挡必须有聚焦后证据，图表比例必须采到图表。缺证据只定向补采缺失状态，不重跑全流程；条件限制无法补齐时保留要求与原因，不能以部分验证记 pass。功能确实缺失且属于被测要求时，有有效页面证据应交给 Judge，不自动当作不适用。

**批次就绪即判定**：按页面访问与证据就绪情况自主安排批次，一批完整后直接提交。不逐 Case 串行启动，不以全部采证结束为前置条件，也不为凑批拖延已就绪证据。

本分支使用 config 直连方案，默认 ux-judge `v2.2.3-config-supported`（平台指针形态需 ≥2.2.10），不使用 Agent-only 的 --emit-jobs / --ingest-answers。配置由调用方提供或用户自行配置，不读取、打印 Key，不自动提取当前执行环境的凭据；配置缺失明确报告，不退回当前 Agent 自行判定。判定命令经组装脚本包装器执行（v2.3.3）：包装器按 config 形态自适应——平台指针形态注入实时宿主密钥（每次判定重读 auth.json，key/provider id 轮转天然适应）、内联形态透明直通；包装判定 rc 原样透传。

```text
python <本skill>/assets/hypium/assemble_judge_config.py --exec-with-key -- python <ux-judge>/assets/hypium/llm_judge.py --run-dir <run> --cases <本批Case目录名...> --config <config.yaml> --concurrency 8
```

一次调用的全部 Case/检测项共享最多 8 个请求并发，不同时启动多批叠加并发。Judge 保存请求、响应和 result.json，当前 Agent 不加载全部判定图片。命令结束后确认每个 Case 的结果，非零退出也保留其他已完成结果。

**判定后不改写**：保留 Judge 的 checks、verdict、reason 和计数，包括 FAIL；不复核、补采改判或根据 changeStatus 修改结果。输出缺失或不符契约时记录不完整与原因，不手写检查结论或终态。

**服务错误**：401/403 等鉴权或权限错误后停止后续批次，不换认证头、模型或凭据，不额外探测或循环等待。允许 Judge 内置重试结束，Agent 不追加重试。保留证据、原始错误与未完成判定，不能当作页面 fail/blocked，也不能继续 UX检测、伪造终态或提前报告完成。

**判定后的固定去向（fail 不改道）**：阶段 3 判定终态（含 fail/skip/blocked）落盘后的下一步固定是阶段 4 → 阶段 5：`isHealth=true` 的 run 必跑 UX检测、报告必出，报告落盘前 run 不算终结。出现 confirmed fail 不改变这一顺序，不得从判定直接转入修复（修改被测工程源码、筹备新 run 均算转入）——修复只能发生在 run 终结之后。`isHealth` 契约对每个 run 独立生效，不得以「本 run 将被修复轮替代」为由跳过收尾。

### 4. UX检测：复用已有证据

UX检测执行规则：绑定输入在场时以 02-test-cases.json 记录的 `testInput.isHealth` 为准（生成闸已校验固化，不直读 `workflow-input/test-input.json`——manifest 作废走现状路时该文件仍在盘上，直读有歧义）——`isHealth` 为 true 正常执行，为 false 或缺省 运行一次 `health_batch.py --disabled` 落盘记录后跳过（重复调用幂等）。无绑定输入时默认追加，用户明确只测适配内容时关闭。会话覆盖单向：执行中可关闭；已关闭后同 run 内不可重新启用（护栏防选择性跳过），需要时以新 run 发起。不支持仅 UX检测。

采证前读取所选 ux-judge 的 `ux_judge_prompts.json` 中 evidenceRequirements，每个有有效目标页采证的适配内容用例都按实际场景在 case.json 的 healthEvidence 标注 capture_id 数组，例如 `{"page_top":["observations"]}`，仅真实顶部可如此标注；已有页面视图可标 page_views，不需要伪装为顶部。角色来自契约，不按文件名猜；不为 UX检测新增导航、滚动、键盘或弹窗操作。pageIdentity 由用例生成期按路由 targetPage 自动写入（sourcePath=targetPage、state 固定空串），采证与判定阶段一律不得增删改——workflow 读取器要求 page 与 pageIdentity.sourcePath 双双等于冻结路由目标页、且 02 模板与 case.json 实例一致，违规即整批保持未验证；report_builder 门禁在阶段 4/5 落盘前硬拦截（v2.5.2）。

全部适配内容判定及 skip/blocked 落盘后统一运行一次，不逐批生成 UX检测：

```text
python <本skill>/assets/hypium/health_batch.py --run-dir <run> --prompts <ux-judge>/assets/hypium/ux_judge_prompts.json --config <配置> --judge-command python <本skill>/assets/hypium/assemble_judge_config.py --exec-with-key -- python <ux-judge>/assets/hypium/llm_judge.py --config <配置> --concurrency 8
```

脚本校验适配内容终态，按证据内容、实测设备/页面状态、角色、契约及配置去重，生成独立 UX检测用例。缺角色的检查项排除并记录，不宣称六项全覆盖。UX-H-01 全档挂载（v2.3.8：v2.2.144 断点豁免废止，用户裁决 2026-11-09——sm/md/lg/xl 均检测留白，判定阈值按档位对照 ux-judge v4.19）；留白检出异常为建议修改级（judgments 落盘 advisory: true，verdict 不改写）——报告呈现「建议修改」、不计失败、剔出通过率分母并单列计数，仅含建议项的 UX检测用例归「通过（附建议）」。sourceCaseIds 保留来源，UX检测不关联 issue、不影响适配内容结论。

结果齐全后脚本自动完成阶段；--complete 可确认既有结果，未判定项不能报告完成。关闭用 --disabled，不生成空 Case；--prepare-only 仅生成测试，不代表判定完成。health-phase.json 记录生成、并发判定及总耗时和实际 API Token；截图耗时归适配内容。

UX检测生成失败保留 failed 与原始原因，修复原因后重跑原命令；不得删除角色、采证、UX检测目录或阶段文件来绕过错误，也不能改用 --disabled。已采证的 pass/fail 适配内容用例未标角色或未生成任何 UX检测时不能完成；skip/blocked 的失败现场不自动作为目标页证据。仅全部适配内容为 skip/blocked 且无可复用目标页证据时允许零用例完成并记录原因。

**UX 复验轮执行（v2.5.0，独立于上方 UX检测）**：`testInput.mode=ux-repair` 的 run 无 isHealth 键、无适配内容用例可复用——**不运行 health_batch**，02 的 `uxHealthTestCases` 桶即本轮全部用例，按阶段 3 同款判定命令分批判定（复验用例生成期已绑定检测项与证据角色）。采证纪律：①每 run 现写采证脚本（页面修复后路由可能变化，不复用历史 run 脚本）；②截图一律新采——引用旧 run 截图 = 作假，拒绝启动本轮收尾；③按用例 capturePoints 三固定点执行：先未滚动截 `page-top`（首屏原貌），再滚动采 `view-2`、`view-bottom`（页面不足时以实际到达画面为准，三点必须全部落盘）；④到达页面用用例 routeId 对应 steps，不自行换入口。判定后不改写、服务错误处置、固定去向（fail 不改道）与阶段 3 纪律同款。

### 5. 报告与完成

```text
python <本skill>/assets/hypium/report_builder.py --run-dir <run>
```

脚本只汇总落盘文件，同步索引与 JSON/HTML 报告，不操作设备或调用模型。缺终态结果的 Case 保持未完成，不用最终回复代替产物。汇总同时落 `run-state.json`（v2.5.0，`run_state` = completed/interrupted，值域与 workflow 读取方对齐）：增量收尾按当前真实状态重写，不以旧终态掩盖新中断；该文件由汇总脚本维护，不得手改伪造完成、不得手工补写替代重跑汇总。04 报告随每次汇总自动生成（v2.5.6）：02/03 落盘后、run-state 写入前同刻渲染，渲染失败则状态不落（不制造假终结）；UX 复验轮判定终了由 llm_judge `--run-dir` 自动拉本命令收尾。上方显式命令保留为 `--out/--title` 自定义与刷新入口，重跑幂等。

报告（v2.3.4）在「二 · 执行结果」区将跳过用例按分类拆行——需登录态 / 需未登录态 / 需连接设备 / 数据不满足 / 其他（空分类不渲染）；行头悬停显示分类说明与重测前置，药丸悬停显示该用例真实原因，用例明细卡归因位显示「分类·原因」。留白（UX-H-01）检出异常按「建议修改」呈现（v2.3.8）：检测项明细行独立蓝色徽章，总览指标卡与 UX检测横幅单列建议计数——不计失败、不入通过率分母，仅含建议项的 UX检测用例归「通过（附建议）」。

**按分类重测（v2.3.4）**：用户指定分类并完成对应前置（完成登录 / 退出登录 / 准备数据 / 连接建议设备）后：过滤 `skip_reason` 命中该分类的 Case → 重新采证（含 healthEvidence 标注）→ 按阶段 3 命令以 `--cases` 逐批判定（skip 用例无 judgments 文件，续判不挡路）→ 阶段 4 UX检测幂等重跑 → 重新生成本报告；真实判定覆盖原 skip 结果，用例自然移出分类行。「需连接设备」分类重测前，先以新 SN 重跑生成命令完成 Case 重绑（或按产物契约更新 executionBinding），再采证。

调用方提供阶段统计命令时，按其协议在实际阶段完成后及时提交，不提前完成、集中补报或手填 Token；提交失败记录原因，不把后续工作算入前序阶段。最终简要说明 run、覆盖及执行数量、结果和未完成原因。

## 测试职责边界（零源码修复，v2.2.151）

本 skill 只做测试，不修复被测工程。**run 创建到报告终结期间，不修改被测工程业务源码**——包括以调用方或任何其他身份执行的修改；执行 Agent 同时担任开发角色时，两职责以 run 边界切分，run 未终结不得切换执行修复（**run 终结 = 阶段 5 报告产物落盘，判定完成不等于终结**）。发现 confirmed fail 后的唯一动作：按现有流程完成本次 run（`isHealth=true` 则 UX检测必跑、报告必出），将失败结果交还调用方，由调用方修复后以新 run 复验（regression 模式或 issueIds 收窄调用）。修复的正确路径是跨 run 的，不是 run 内的：run 内修复会使同一 run 混装多个代码版本的证据，UX检测与报告口径随之失真，只能整轮补采返工（run-20261028-215315 实证：UI-003-LG confirmed fail 后 run 内改 ImageFit.Cover→Contain 续跑，旧证据污染 UX检测判出 4 项 fail，被迫第 3 轮补采 7 例重采重判 + UX检测删除重建 + 批次结论回退；正确路径工作量约为实际返工的 1/4）。

**pass 即终态（v2.4.7）**：修复循环（修改被测工程源码 + 筹备复验 run）的发起依据是且仅是本轮判定终态为 **fail** 的用例（含其检查项）。已判 pass 的用例，无论其 reason/checks 证据中出现何种与检查项意图不符的数据，不得据此自主发起修复、修改源码或发起复验 run——pass 的判定结果优先于对其证据的再解读。pass 证据与定量措辞的矛盾不构成修复触发，材料经会话复盘归档，按 ux-judge `references/prompt-maintenance.md` 评估提示词/判据修订（判定器放行缺陷或措辞定性不明两类成因皆可能）。用户显式指令对 pass 用例复验或修复的（含补测、换证、用户认定缺陷），按指令执行——用户裁决优先于本条，须在 run 记录注明系用户指令。

唯一允许的源码变更是控件定位 `.id()` 补齐（用户明确要求时，见阶段 2 导航边界；保存源码差异）。

## 避免的反例

- 为开始测试通读工程和依赖实现，或重写连接、布局解析、采证框架。只读公开接口，业务脚本编排已有能力。
- 失败后试菜单、换入口或逐 Case 重试同一路径。只轻量消歧，走不通保存现场并受阻。
- 每步调用模型、重复采同一画面或逐 Case 启动 Judge。连续动作批处理，共享证据，分批并发判定。
