# 变更记录

仅记录当前目标驱动流程的主要变化；完整历史见 Git 提交记录。旧流程中的文件和命令不适用于当前分支。

## main 版本移植记录（goal-driven 分支，2026-11-02 起逐版本确认合入）

- **v2.2.143（用例维度指标 / main 样式报告）— 2026-11-02 合入**：main 版报告渲染器整体落地——04 报告换为 main 样式卡片（生成 / 实执行、用例通过率带分子/分母副行、用例维度四桶、问题分解、检测项对照行），`case_level_outcome` / `case_level_counts` 随 `report_builder` 进树，`tests/test_case_level_metrics.py` 4 条回归生效。融合方式：main 版渲染器为主体，保留本线 `collect_run_report`（Case/结果一致性校验 + 02/03 同步，`health_batch` 等三处调用方 API 不变）；`main()` 先收集校验再渲染 04；main 版原 `contract_status` 置 completed 逻辑随该模块在本线的删除一并移除（run_state 由 `collect_run_report` 计算）。适配：`ensure_summary_fields` 为缺失 v1 汇总字段的最小构造 fixture / 中间态产物按明细重算补齐（真实判定产物自带 total/passed/failed/skipped，无需补全，幂等）。口径说明：本线 blocked verdict 按 main 版归「待判定」剔出分母（与本线剔分母效果一致）；混合 pass+skip 用例按 main 143 裁决归「通过」（跳过项不拖累用例），与本线旧口径（归跳过）不同，从 main。

- **v2.2.144（UX-H-01 断点豁免 / 03 健康汇总接线）— 2026-11-02 合入**：UX-H-01 仅 sm 档（vp<600）挂载检测，md/lg/xl 在生成侧挂载闸豁免（不挂载 → 不判定 → 报告自然无此项），excluded 记「断点豁免：md/lg/xl 不检测留白」；档位无法判定、采证列表为空或混合含 sm 时保守保留。豁免判定先于证据判定（非 sm 档即使证据不足也记断点豁免，从 main）。`supplementary_health.py` 零冲突进树（`_capture_tier` 与 UX-H-01 断点定档同口径：px ÷ (density/160)，600/840/1440 分界）。豁免测试移植为新文件 `tests/test_health_breakpoint_exemption.py`（pytest 参数化 6 档 + 混合档防御，与 main subTest 语义等价）；`tests/test_supplementary_health.py` 冲突取本线版（health_batch 测试，与 main 测试体系结构不同）。SKILL.md 取本线版（2.2.147 独立版本线），Health 挂载段补豁免约束句。**接线**：`collect_run_report` 按 main 版 llm_judge 聚合语义（写入方文件在本线已删，03 最终写入方为此处）补写 `adapt_summary` / `health_summary`——健康行在本线位于独立 HEALTH Case 的 case.json `supplementaryHealth` 标记，`partition` 需带 case 参数（main 为裸 result 调用，两线架构差）；无健康行（纯 Adapt run）不写字段、口径不变；有健康行时 `pass_rate` 重写为 Adapt 项维度口径（main 语义；已核实本线 03.pass_rate 无其他消费方）。新增 2 条接线回归（`test_case_level_metrics.py`）。真实 run（86 例）冒烟：47 源回放——42 个非 sm 源（md 21 / lg 21）全部断点豁免、4 个 sm 源保留挂载、1 个 sm 源维持证据不足，其余五项决策与 144 前完全一致（A/B 对照）；端到端 03 得 adapt（pass32/fail8/skip7/total47）、health（pass68/fail14/skip32/total114）、pass_rate→80.0，04 切「Adapt 用例通过率」+「附加 Health」横幅，本线 case 维度字段（pass38/fail20/skip28）原样保留。配套关系：ux-judge ≥2.2.2 判定侧兜底照旧管存量重放/手工挂载（三仓配套，本处为权威实施点）。pytest 68 passed + 4 subtests（基线 59+4 + 豁免 7 + 接线 2）。

- **v2.2.145（阶段一判定配置自检 / main 效果合并 145+147 起步步）— 2026-11-02 合入**：`generate_cases.py --phase case` 启动即无条件自检判定配置——subprocess 调兄弟 `ux-judge/assets/hypium/llm_judge.py --check-config`（纯本地格式检查，零网络），rc≠0 → stderr 转发判定器指引 + exit 3，在阶段一拦截，缺 config 不再拖到判定环节才暴露；兄弟 ux-judge 判定器缺失同样 exit 3（三技能同目录部署契约）。`--skip-check` 逃生口保留在脚本层（main 同款；SKILL 指令不宣传，Agent 吃机械闸：rc=3 按指引修复后重跑）。校验对象 = 兄弟 ux-judge 根 config.yaml——main v2.2.147「单一事实源」契约；本线无 new_run、无模板/run 根拷贝机制（天然零拷贝），故 main 145 的中间形态（拷模板到 run 根再查拷贝）不落，直接按 145→147 终态闸实施，147 步仅剩文案精化。检查先于任何文件写入（优于 main 的先建 run 后查，无孤儿 run）。测试：main `tests/test_new_run_config_gate.py` 测的是本线不在场的 new_run，不照搬；按其 4 断言语义适配为 `tests/test_generate_cases_config_gate.py`（沙箱部署根：合法 config 通过并生成、缺 config rc=3 且零写入、`--skip-check` 逃生、兄弟判定器缺失 rc=3）；`tests/test_generate_cases.py` 的 subprocess 调用补 `--skip-check`（单测聚焦生成逻辑，不依赖部署环境）。

- **v2.2.146（ADAPT 检测范围上限，指令层）— 2026-11-02 合入**：主句「检测范围以 issue 声明的修改内容为上限——检查点、expected、prompt 只覆盖声明的修改对象及其可观测判据，不得为未声明修改的元素、区域或行为新增检测项或兜底判据；范围外页面异常由 Health 通道覆盖」落 SKILL 阶段 1 目标清单句后。适配说明：main 三处文本落点（SKILL 生成段 / checkpoint-rules.md / stage2-test-case-gen.md）中后两个 reference 本线不在场，不补建；本线 Case 由脚本确定性生成（detectionItems 仅来自 decisions 验证计划的 check 字段），范围上限结构性成立，本句为指令层强化与文档化；main 的 test_detection_scope_rule.py 断言的是不在场文件的话术一致性，不照搬。字段措辞取中性「验证计划」（149 契约迁移后亦无需改动）。零代码变更。

- **v2.2.147（判定配置单一事实源 / 145+147 效果合并收尾）— 2026-11-02 合入**：单一事实源契约——判定配置唯一存放于兄弟目录 ux-judge 根 config.yaml，pipeline 侧零存储、run 根零拷贝——其**效果**已在 145 步随终态闸整体落地（check_judge_config 直接校验该文件，本线从无模板/run 根拷贝机制，天然满足零拷贝）。本步残余：SKILL「输入与职责」句精化（「及 Judge 配置」→「判定配置唯一事实源为兄弟目录 ux-judge 根 config.yaml，本 skill 不存储、不拷贝」）。零代码：llm_judge.py / new_run.py / config.example.yaml / test_new_run_config_gate.py 在本线均不在场（前两者 modify/delete 保持删除，config.example.yaml 无可删项，测试已由 145 适配版取代）。配套：ux-judge v2.2.3（817137f）判定侧同契约（解析链 = 显式 → run/case 存量 → skill 根），frontmatter `ux_judgment_default_ref: v2.2.3-config-supported` 已声明。

- **v2.2.148（harmonybot 判定配置组装协议）— 2026-11-02 合入**：四文件照收——`assets/hypium/assemble_judge_config.py`（预检+组装：A0 存在性 → 宿主自证授权/确认卡 → 纯名单匹配 → 写兄弟目录 ux-judge 根 config.yaml；--status/--dry-run 预检、--apply 组装、退出码 0/1/2/3）、`assets/verification/multimodal-models.json`（纯名单数据）、`references/harmonybot-judge-config.md`（协议文档）、`tests/test_assemble_judge_config.py`（12 案照收）。SKILL 阶段 1 闸句后补预检句（平台形态走组装协议、standalone 按 stderr 指引手动配置）。gda 适配：main 句锚定 new_run（本线不在场），改锚定 generate_cases 退出码 3 闸。
- **v2.2.149（decisions 字段 verificationPlan+verificationResults → verification 合并，方案 B）— 2026-11-02 合入**：`generate_cases.py` 5 处迁移——`validate_inputs` 旧字段在场即硬报错（「含旧版 verificationPlan 字段（v2.2.149 起由 verification 取代）；条目结构兼容，可将该数组整体改名为 verification 迁移」，与 main verification_plan.py 逐字同义），读取改 `issue.get("verification")`；错误消息与 `source` 串 verificationPlan→verification（4 处）。`device_capabilities.py` docstring 同步（pick 自动合并）。测试面：fixtures `decisions.json` 方案 B 合并迁移（29+29 → 29，verificationResults 条目按 (form,checkId) 配对注入 status/reason，3 个空结果 issue 保持无状态对）、`expected.json`/`README.md` source 串迁移、`test_generate_cases.py` 2 处引用迁移 + 新增旧字段负测试。main 的 test_verification_plan.py 增补测的是不在场 impl，其「旧字段拒绝/新字段展开」语义已由上述负测试与全量 fixtures 迁移覆盖。
- **v2.2.150（结构化绑定输入 test-input.json，onemulti.test-input/v1）— 2026-11-02 合入（Option C 接线）**：`test_input.py` 照收（零改动）。gda 接线：`generate_cases.py` —— `--decisions/--route-map` 变可选；启动闸后探测 `<--output run 根>/workflow-input/test-input.json`，合法即锁范围（issueIds 为权威测试范围、decisions/routeMap 用文件内相对工程根地址、CLI 同名参数被忽略并 stderr 提示）、`--issue-ids` 只能收窄（超出报错）、`02-test-cases.json` 记 `testInput` 溯源（main 逐字形状：`{"source":"manifest","issueIds":[...]} / {"source":"decisions"}` 两态，恒写入）；缺失或不正确一律走 CLI 现状路（不正确时 stderr 提示原因），无 manifest 且无 CLI 输入报错。`write_bundle` 放宽：允许调用方预创建**仅含 workflow-input/** 的 run 根（其余内容仍拒绝覆盖），此时直接写入（全部校验先于任何写入）。`report_builder.py` 采集重写 02 时保留 testInput 溯源（main 由 issue_execution_plan 写入方负责，该 impl 本线不在场，适配到本线唯一 02 写入方）。main 的 test_test_input_gate.py 测不在场 impl，按其用例语义适配为 `tests/test_test_input_gate.py` 7 案（锁范围+忽略 CLI、收窄、超出报错、不正确走现状路、缺失+无 CLI 报错、现状路溯源、污染 run 根拒绝）；main 的 issue_execution_plan 终检双保险在本线由单命令生成天然成立（cases 仅由锁定范围派生）。SKILL 阶段 1 补契约句。
- **v2.2.151（测试职责边界：零源码修复）— 2026-11-02 合入**：SKILL 新增「测试职责边界（零源码修复，v2.2.151）」节（### 5 与「避免的反例」之间），按 D4 不补建 failure-review.md / issue-driven-workflow.md（本线不在场）。主句逐字同义；适配两处：「失败项轻量复核」不进 gda 版（本线判定后不改写，改为「Health、报告产出」），例外句「见『定位准备』」改指阶段 2 导航边界（本线补 ID 以用户明确要求为前提，无安装回执概念）。跨 run 复验路径与实证案例（run-20261028-215315）照收。

- **v2.2.152（组装恢复分支载荷）— 2026-11-02 合入**：`assemble_judge_config.py`（+64：rc=1 恢复分支输出 `manual_config` payload——模板与目标绝对路径，指引参照 ux-judge 根 config.example.yaml 填 execute_model 三项；rc=2 宿主配置不可读输出 `platform_config_unreadable` payload——回平台侧配置；SCRIPT_VERSION 2.2.152）、`references/harmonybot-judge-config.md`（+30：M/P 分支协议文档）、`tests/test_assemble_judge_config.py`（+56）三文件照收（基座为 a34d77e 逐字版本，自动合并零冲突）。SKILL 阶段 1 句升级为 152 终态措辞：standalone（exit 1）M 分支自然语言指引 + 结束回合等待「继续」+ `--status` 复核；平台形态（exit 2）P 分支回平台侧配置，不得引导平台用户改 yaml；补「查模型名用 --status（不含密钥）」防密钥进入上下文。本机冒烟：--dry-run 真实落 rc=1 standalone 分支并输出 manual_config payload（模板/目标绝对路径）。

## v2.3.0 断点声明穿刺（分支自有功能，2026-11-03，e73e245）

- **断点声明展开**：decisions 副本的 verification 条目按文案明确词汇声明断点/折叠/窗口档位（如「lg 窗口」「sm 窗口」「折叠态」，`breakpointTerms` 留痕，只依据明确词汇不推断）——命中时该条目 targets 只取声明档位经 **M1-M18 静态映射**（`expand_declared_breakpoints` 纯函数，生成期零设备依赖）展开的形态，不再按 form 全集枚举，封掉设备不可达的构造性误判 case。`validate_declarations` 自洽校验（非法断点档/形态互斥违反/空词表 → 报错可行动）。compile 侧：composite 交集；序列字段 `orientation`/`foldState`/`sequenceId`/`sequenceOrder`/`entryTiming` 透传（validate_cases 六字段比对口径）；unavailable 覆盖缺口按 validate_cases 同口径分组合并为多状态占位 case；policy 串更新。
- **registry 补录**：三款 trifold `md` 数组补 `expanded·landscape`（Mate XT 直测 776.3vp=md；XTs/XT2 同面板几何推导，source 分标「实测/推导」）；Mate XT `productModels` 补 `GRL-AL10`（真机 probe 复验 profileMatched false→true，五态齐全）。
- **无声明路径零变化**：单测锚定 + homestay 真实 run 对照（与 2026-10-30 原 run 零差异，仅归一化旧键名 verificationPlan）双实证。
- **测试**：新增 `tests/test_breakpoint_declaration.py` 29 案（M1-M18 映射锚定）；全量 **132 passed + 15 subtests**（基线 103+4 零回归）；`tests/test_device_capabilities.py` md 候选 2→3 联动。
- **试点**：homestay 离线双跑 baseline 47 → annotated 44 cases，消失的恰为 3 个构造性误判；断言脚本 10/10 全过。
- **P1 待办**：annotation SOP 文档化（`references/breakpoint-annotation-sop.md`）/词表生成器与一致性守卫/SKILL「断点标注副本」节/「大屏·小屏」词汇收录裁决。

## v2.3.1 断点标注资产化与双线路输入（分支自有功能，2026-11-03，acc911a）

- **标注脚本资产化**：新增 `assets/hypium/annotate_decisions.py`——读 decisions.json 产出断点标注副本（`--decisions` 必填、`--out` 缺省 = 源同目录 `decisions.breakpoint.json`、`--audit-json` 可选逐条审计落盘），R1/R2/R3 规则自工程临时脚本原样移植（句首 `^(sm|md|lg|xl)\s*[下档]` / `(sm|md|lg|xl)\s*(?:宽度)?窗口` / checkId 后缀 `-(sm|md|lg|xl)$`；同条目首个命中即定档，无匹配不加声明保留 form 全集回退）。不变量：只写 `--out`、源文件零触碰（`--out` 与源同路径 → exit 1）；确定性幂等，每次运行无条件重生成；源缺失/不可解析/顶层非对象/issues 空 → exit 1（stderr 指明原因）；其他结构性违规（非对象条目、非字符串字段）同款干净 exit 1 不抛 traceback（镜像 generate_cases main 兜底），`check` 为 null 按无文案处理（schema 硬校验归生成器）。
- **双线路输入模型**（SKILL 阶段 1 正式化，test-input 契约段零改动）：**本 skill 单独跑** = 标注（现标现用）→ CLI 直传副本 + route-map 生成，不带 `--issue-ids` 即全部 Issue（`source=decisions`）；**嵌入开发流程** = 上游三字段落地时调用同一资产标注出副本（先落副本、后写 manifest）→ `test-input.json` `decisions` 地址指副本 → `--output` manifest 模式（范围锁死 issueIds）。两线共享「副本+route-map → 生成 → 采证 → 判定 → Health → 报告」尾巴；标准命令 `--decisions` 改指副本。
- **SOP 文档化**：新增 `references/breakpoint-annotation-sop.md`（v2.3.0 P1 部分落地：SOP / SKILL「断点标注副本」节 / 词表生成器由本资产承担；一致性守卫与「大屏·小屏」词汇收录裁决仍留待办）。
- **验证**：Recipes-after 真实 decisions.json 回归——新资产副本与既有副本**逐字节一致**（加固后以 strip 复原输入→再标注的往返法重证）、源 sha256 前后不变、审计 68 条 = 67 标注/1 全集回退（恰为包装类）；CLI 反向 4 案（源缺失/坏 JSON/issues 空/顶层非对象）均 exit 1；源被上游编辑（affectedPages/notChangedReason 回填）致副本陈旧——标准命令刷新自愈（输出 == 确定性重算、源 sha 不变）、编辑后全量生成冒烟 69 例（source=decisions）；单跑 E2E `run-20261103-170039-9a1527ba`：`source=decisions`、29 Issue 全量、69 例 caseId 集合与 manifest 跑（run-20261103-143602）完全一致（health 用例由下游补挂阶段生成，生成器固定写空表）。新增 `tests/test_annotate_decisions.py` 17 案（R1/R2/R3、无匹配回退、零触碰、幂等、显式 `--out`、审计落盘、null check、无 verification 键、结构违规干净 exit 1、同路径拒绝、5 反向）；全量 **149 passed + 15 subtests**（基线 132+15 零回归）。

## v2.3.2 断点推导家族态表重构（分支自有功能，2026-11-04，4694641）

- **统一模型**：无断点声明的推导层不再回退 form 全集，改取**形态默认档**——默认 = 该形态/家族在该方向的最大可达档（竖屏在任何折叠设备无 lg 物理态、竖格一律 md）。断点直译（R1/R2/R3 标注或上游显式 breakpoint/breakpoints）第一优先**不变**；`references/device-registry.json` 零改动（家族断点态已完备，家族区分由断点档本身吸收）。
- **家族态表（expand_declared_breakpoints 重写，零设备/registry 依赖）**：phone 任意 → sm；tablet 竖 md / 横与未指 lg；foldable 折叠态（任意家族）→ sm；普通折叠展开系（expanded/unfolded，full 物理同态归并）横竖一律 md；阔折叠内屏（展开系）与未声明态 竖 md / 横 lg / 未指 lg；三折叠未声明态与全展（full）竖 md / 横 lg / 未指 lg；三折叠双屏（expanded，unfolded 同语义取档且永不写入约束）横竖 md。foldKind（trifold/wide）为声明侧家族提示，只参与推导、不写入 target 约束——派生 (断点, foldState, orientation) 组合已唯一指向对应设备态；matches/allocate/unavailable 机制零改动。`validate_declarations` 扩 foldKind 值域（trifold/wide，仅 foldable 可声明）。
- **annotate R4/R5**：R4 家族词（上游无 foldKind 字段，纯文本探测）——三折 → trifold、阔折 → wide；R5 状态词回填（**字段优先，仅上游字段缺失时**；各维度固定顺序首命中）——foldState：折叠态|外屏 → folded、全展|完全展开|全屏 → full、展开态|内屏|双屏 → expanded；orientation：横屏|横置|landscape → landscape、竖屏|竖置|portrait → portrait。门控（E2E 实证后加）：foldState/foldKind 仅折叠家族（foldable/fold-* 复合）回填——Recipes `mainentry-bottom-tabs-sm` 文案「sm（直板/折叠态）」即共享档位语境，回填会构成 validate 拒绝的非法声明；orientation 全形态回填。防误报锚：「折叠屏」不触发 folded（须整词「折叠态」）、「全展开」命中 full 而非 expanded；`全屏` 有「全屏显示」类误报风险，审计兜底、实战误报即除名。审计行扩 `orientation|foldKind` 列，result 值 `full-set fallback` → `form-default fallback`，`--audit-json` 行含 `textFilled` 留痕 R4/R5 文本回填命中（与上游字段区分）。
- **测试**：`test_breakpoint_declaration.py` 家族态表群（wide/trifold 行、full 归并、仅方向词、M1 数组同 order 合并）6 案新增、12 案期望随新表更新；`test_annotate_decisions.py` +6 案（R4 词、R5 回填、字段优先、防误报、非折叠家族门控、与断点规则并行）；fixture `expected.json` 69→68（md 17→16、R-B01-MAIN 6→5——受影响条目仅为无声明无复合形态的 packaging tablet，其余无声明条目均被 composite 交集钉住档位、零变化）；`test_generate_cases.py` fallback 全集→默认档。全量 **161 passed + 17 subtests**（基线 149+15 零回归）。
- **E2E（Recipes-after 临时副本，源与基线 run 零触碰）**：标注审计 68 条 = 67 标注 / 1 形态默认（与 v2.3.1 逐条一致）、textFilled 0（门控后无文本回填）；再生成 **68 例 vs 基线 run-20261103-170039-9a1527ba（69 例）**：唯一差异 = packaging tablet md 档用例消失（`ADAPT-B01-PKG-001-md-*`，md+lg → lg 单档），**68 个公共用例断点与 deviceState 逐条零差异**、unavailable 双零（R5 约束透传收窄风险未落地）、policy 串更新为新措辞。

## v2.3.3 判定配置密钥不落盘 + 授权按「会话 × 工程」粒度（分支自有功能，2026-11-05）

> 用户裁决 2026-11-05 两点：①harmonybot 平台形态下密钥**永不落盘**——config.yaml 只存 `api_key_env: HARMONYBOT_UX_JUDGE_KEY` 变量名指针，每次判定经组装脚本包装器从宿主 auth.json 实时读取注入环境变量；key 通道拍板环境变量注入（否决 api_key_command 引用式），接受判定命令串变化。②授权/确认卡按「会话 × 工程」粒度——同会话同工程只确认一次（含 health/重判/多轮修复-测试循环），新会话（含接续任务）与新工程必须重新弹卡；确认态**刻意不落盘**（接续任务从账本恢复任务状态、不恢复授权状态），接续会话首次判定弹一次确认卡后本会话内直跑；fail-safe：无同意记录或记忆模糊必须弹卡。接续卡点「否」= 二选一（换模型 / 停止测试），平台流程不提供自备密钥出口。standalone 形态不参与变更（三字段内联照旧）。

**变更（assets/hypium/assemble_judge_config.py，SCRIPT_VERSION 2.2.153）**：
- `write_config` 改写平台指针形态——`execute_model` 三行变 name/base_url/`api_key_env`，**密钥零落盘**；`--write` 流程不再读取密钥（`has_key` 保留为写前置，防组装出无法解析的配置）
- `read_config_status` / `_execute_model_problems` 双形态校验（指针查变量名合法性，不查可解析性）；无 yaml 回退路径补 name/base_url/api_key/api_key_env 四字段正则提取（指针形态不再被误报无效）
- 新增 `--exec-with-key -- <判定命令...>` 包装器：指针形态 → 自证宿主 + `resolve_platform_key`（**按 name+base_url 匹配，provider id 轮转免疫**）注入 env；内联形态 → 透明直通不碰 env；rc 原样透传；REMAINDER 位置参数承载命令（argparse `--` 边界须位置参数承载，选项式 REMAINDER 不吃 `--`——实测定位）；**每次判定重读 auth.json/opencode.json，key 轮转与 provider id 轮转均无需重组装**
- 新增 `--resolve-check`（闸口段二）：inline → 0；指针+可解析 → 0；standalone 误用指针 → 1 带修复指引；宿主不可读 → 2；匹配不到模型 / 匹配到但无 key → 3；输出 JSON status 永不含密钥值
- 密钥纪律不变式扩展：全程 stdout/stderr/config 落盘零密钥，测试断言用 sha256 哈希

**变更（assets/hypium/generate_cases.py）**：`check_judge_config` 两段式——段一 `llm_judge --check-config`（格式：双形态合法性）+ 段二 `assemble --resolve-check`（密钥可解析），任一段 rc≠0 → exit 3 透传原因，保「带病不采证」：密钥可解析性问题在采证前暴露，不再拖到首个判定 HTTP 失败。`health_batch.py` 零代码改动（`--judge-command` REMAINDER 天然承载更长命令串）。

**文档**：`references/harmonybot-judge-config.md` 协议 **v2.2.153** 重写——D6 密钥纪律（指针形态+包装命令）、新增「授权粒度与会话规则」节（弹卡条件/不落盘保证/接续处理/fail-safe/双前置条件/场景速查表）、A2c 否分支二选一（换模型/停止测试，无自备密钥出口）、A2 授权卡措辞（密钥不写入任何文件+会话粒度）、A4 两段式闸 + 包装判定命令 + 恢复矩阵 E1-E8（轮转两行「无感」）；SKILL.md frontmatter 2.3.1→2.3.3、自检段两段式+会话粒度句、阶段 3/4 判定命令改包装形态。

**测试**：`test_assemble_judge_config.py` +14（写盘零密钥/指针落盘断言；resolve-check 7 案：指针可解析/内联直过/缺 config/standalone 误用/宿主不可读/匹配不到/keyless；exec-with-key 7 案：指针注入 sha256 哈希断言/内联直通不注 env/rc 透传/**key 轮转吸收**/**provider id 轮转免疫**/缺 config/命令不可启动清洁 127 无 Traceback），存量 17 案中写读回案随新落盘形态更新断言；`test_generate_cases_config_gate.py` 4 存量改两段式语义（合法配置改内联完整形态）+3 新案（指针形态段二拦截/密钥形态缺失段二兜住/组装脚本缺失）。全量 **178 passed + 17 subtests**（基线 161+17 零回归）。配套 ux-judge v2.2.10（双形态解析 + env 实时解析 + 直调防护；111+11）。

## v2.3.4 前置登录卡 + 跳过分类 + 按分类重测（分支自有功能，2026-11-05）

> 用户裁决 2026-11-05：①登录治理前置化简化——应用安装完成后发「请先完成应用登录」问答卡（「已登录，继续测试」/「无需登录继续测试」，两选项都直接继续、流程无分叉，选择落盘留痕）；**之后不再安排任何登录专项流程**（收尾卡/自动重试方案废弃）。②skip 分类体系只要 4 类 + 其他：`auth_required`（需登录态）/ `anonymous_required`（需未登录态）/ `test_data_insufficient`（数据不满足）/ `device_not_connected`（需连接设备，建议按断点推导：MD→连接双折叠；LG→连接三折叠或平板）/ `other`（其余，reason 自由文本保留）；首次状态消耗、通道受阻等一律归其他。③v2.2.34 拆分确认：断点无设备覆盖（A 侧）= skip + 建议 + 可重测（原为 form_unreachable→error→fail，本次改语义）；设备在且断点覆盖、页面仍不可达（B 侧）保持 error 计问题侧不动。④login_wall→fail（v2.2.93 装后门自担）改归 skip 家族，自担语义由「分类可见 + 用户主动按分类重测」接替。⑤总览区不加新卡（分类展示只在「二·执行结果」区分行），胶囊悬停展示逐例原因（用户明确要求）。

**变更（assets/hypium/report_builder.py）**：
- 新增分类体系：`SKIP_CATEGORY_LABELS/ORDER/TIPS`（4 类 + 其他；设备类 tip 含设备建议）；`skip_case_reason` 按 result.reason → exec_result.reason → 首个 skip 项 reason → case_outcome 兜底的优先级提取真实原因（reason 落点按 run-20261104 真实数据磨准）；`skip_category` 结构化信号优先（skip_reason 枚举 / login_wall / login_state_preempted / env_block.kind=device_not_connected）→ 存量自由文本 reason 关键词兜底（登录类优先于数据类——「需登录后才有数据」是登录问题；真实数据磨准，2 处误归类已修）。
- 桶口径：`case_outcome` 将登录墙/登录态抢占/断点无设备覆盖路由为 skip（单一归因源，`case_level_outcome` 零逻辑改动自然跟随；B 侧 form_unreachable→error 计问题侧不变）；明细卡 bold meta 改 skip 语义（含重测前置）；总览卡 fail 归因拆分仅保留形态错误（登录墙计数退出 fail 侧）。
- 渲染：「二·执行结果」区跳过行按分类拆行（空分类不渲染）；行头 `data-tip` = 分类说明 + 重测前置（设备类含建议）；药丸 `data-tip` = 逐例真实 reason（title 让位避免双浮层）；明细卡归因位 = 「分类·原因」；新增 `[data-tip]` 深色浮层 CSS；区段副标题补「悬停看跳过分类与原因」。
- 兼容：旧字段/关键词推导使存量 run 不重跑即出分类视图；03 JSON 口径零变化（`collect_run_report` 走独立 verdict 逻辑）。

**指令（SKILL.md 2.3.3→2.3.4）**：阶段 1 末新增前置登录卡（零代码，选择落 run 目录 json）；阶段 2 前置表按分类重写 + skip 分类枚举段（边界：form_unreachable 真实发现不属 skip、需登录后才有数据记 auth_required、skip 时记 `skip_reason` 字段与 execution_status 正交叠加）；阶段 5 新增分类报告说明 + 「按分类重测」能力（过滤 → 重采证 → `--cases` 判定（skip 用例无 judgments 文件续判不挡路）→ Health 幂等 → 刷新报告；设备类重测先以新 SN 重跑生成命令完成重绑）。

**测试**：`test_case_level_metrics.py`——桶钉死更新（login_wall fail→skip）+ 新增登录态抢占/设备未连接/结构化 skip_reason 三案（form_unreachable 保持 fail，B 侧口径锚定）；新增 `SkipCategoryTests` 3 案（结构化信号 9 断言 / 存量关键词 5 断言 / reason 提取 4 层）；渲染断言 +6（分类行拆分 / data-tip 悬停 / 副标题提示 / 分类化归因）。全量 **181 passed + 17 subtests**（基线 178+17 零回归）。

**E2E（真实 run-20261104-164721 临时副本，源 run 零触碰）**：分类拆行 需登录态 21 / 数据不满足 4 / 其他 6（与三轮预览确认稿完全一致）；设备类空分类零渲染；旧「跳过（31）」行消失；药丸悬停显示逐例完整 reason；明细卡归因「需登录态·全新安装为未登录态…」；03 JSON 零变化（pass_rate 78.4 / adapt skip 31）。ux-judge 仓库零改动。展示方案经三轮预览（`preview-04-skip-categories.html`：初版→砍总览卡→模拟 LG 设备场景）用户确认后实施。

**提交前 review 加固（用户要求复查后补两处）**：① 有效 fail 判定优先于 skip 信号——`case_outcome` 将 rows/real_fail 计算提前，login_wall / login_state_preempted / device_not_connected 三分支加 `not real_fail` 守卫：误记录的 skip 标记不得掩盖真实 UX 失败（v2.3.4 把 login_wall 从 fail 改 skip 后该防御必须跟上，verdicts 明细是唯一事实源，v2.2.63 精神；env_mismatch 通道的既有 skip 短路语义不变）；② `collect_case` 透传 case.json `executionBinding`，`skip_category` 对 `status=unavailable`（生成器对断点无覆盖确定性写入）结构化推导 `device_not_connected`——agent 忘写 skip_reason 时设备类不再落「其他」，生成器信号优先级低于 agent 结构化 skip_reason、高于 reason 关键词。新增测试 2 案（login_wall+fail 判定矛盾共存 → fail；unavailable 推导 + skip_reason 优先级）。全量 **182 passed + 17 subtests**；真实 run 复跑展示零变化（21/4/6）、`executionBinding` 字样零泄漏进 HTML。

## v2.3.5 三折 full_form 运行时推导 + GRL-AL10 实证补录（分支自有功能，2026-11-05）

> 起因：用户实连 Mate XT（GRL-AL10，SN 3DJ0124329000316）质疑「XT M 档旋转通道全静默」的 9-29 标定结论——当场实测 7/7 全通（含 M 档横竖双向，DMS 回执齐全），证实旧标定系 2SR 单机时点现象且已过期；同场暴露真缺口：GRL-AL10 上 `set_fold_state('full')` 被 `FOLD_FULL_UNSUPPORTED` 拒绝（per_device 机型名单只有 GSI-AL00/LAP-AL10），且「物理 M + 全面板窗口」两层判定因缺 panel_dims 无法识别 full——生成侧五态齐全（v2.3.0 补过 productModels）、执行侧切不上去，full 态用例整批假失败。用户确认方案：门从「机型名单」升级为「能力判定」，新三折叠零登记可用（`-g` 是否有效由读回验证当场发现，不假设）。

**变更（python-hypium/scripts/hypium_advanced.py）**：
- `parse_dms_state` 新增 `phy_bounds` 捕获（`RE_DMS_PHY_BOUNDS`；物理面板尺寸，XT 两物理态实测恒为全面板尺寸）。
- full_form 三层解析（`load_full_form_config` 重构）：Tier 1 registry per_device 机型键/SN 键显式登记优先（已登记设备零行为变化）；Tier 2 运行时推导（新增）——`_is_trifold`（trifold_keywords 对营销名/型号归一化子串匹配，或 sn_registry=trifold；关键词缺席直接 False 零设备 IO，离线行为与旧版逐字节一致）+ `_derive_full_form_config`（PhyBounds 现场取面板尺寸、arg 缺省 `-g` 可被 fold_control.full_form.arg 覆盖）；Tier 3 非三折维持 FOLD_FULL_UNSUPPORTED 拒绝语义。**防双折误判为硬前提**（X5 展开态 Bounds==PhyBounds 不可读 full）；显式登记但 panel_dims 无效 → None 不推导不掩盖（registry 错误保持可见）。
- `query_device_form` 两处调用透传 `dms_state`（推导复用查询链 DMS dump，零额外往返）；`set_fold_state('full')` 拒绝消息更新为两层语义。
- 语义等价替换：v2.2.37 门控「防双折/未实测机型误发 -g」由机型白名单换成「三折能力分类 + 读回验证」——失败安全（`-g` 无效 → Bounds≠PhyBounds → 超时如实失败，不静默错乱）。

**registry（references/device-registry.json 2.1→2.2）**：
- `fold_control.per_device` 补 `GRL-AL10`（Mate XT 一代）full_form（arg `-g`、panel_dims 2232×3184；2026-11-05 SN 3DJ0124329000316 实证：`-g` 直发显示层全面板 3184×2232 确认、开合 `-p/-y` 全通、`-y` 可驱动 PhysicalFoldStatus full→EXPAND）——Tier 1 双保险，同型号新机即用。
- `form_tables` 补 `3DJ0124329000316` 旋转标定（full 竖 `-motion,1` / 横 `-motion,2`；expanded 横 `-motion,1` / 竖 steps=[] 原生；RPC 通道本机未测不登记——按实证登记不猜）。
- 双 note 补反证与机制：form_tables.note 记 2026-11-05 GRL-AL10 实测反证（M 档 -motion 受理正常，「M 档全静默/受理漂移」系 2SR 单机时点现象非机型共性；标定快照有时效以当次回执为准）；fold_control.note 记 v2.3.5 推导机制与防双折前提。

**测试（python-hypium/tests/test_advanced.py）**：新增 `FullFormDerivationTests` 8 案——PhyBounds 解析 / 推导生效（arg+panel_dims）/ 未登记三折全面板窗口读 full（零额外 dump 断言）/ **双折防误判安全钉**（Mate X5、Pura X 双名下 expanded 恒不读 full）/ 无关键词离线零推导 IO / Tier 1 优先（命中即零设备 IO）/ 显式坏配置不掩盖 / set_fold_state 真发 `-g`。python-hypium 全量 **55 passed + 20 subtests**；pipeline 全量 **182 passed + 17 subtests**（基线零回归）。

**真机闭环（SN 3DJ0124329000316）**：`phy_bounds` 解析实测正确 (2232,3184)；`set_fold_state('full')` 从 M 档 True（原失败点赎罪：`-y`→`-g`→轮询确认 full）；旋转走 3DJ 表直连（`ROTATION_TABLE_OK` 2232x3184 / 3184x2232，不再走 legacy CALIB 探测）；终态 full 与起始形态同类。过程中设备自锁屏由 `wake_and_unlock` 滑动锁自动解锁（SCREEN_LOCKED 按设计不绕密码锁）。**提交后 review 补验（Tier 2 推导真机闭环）**：零登记临时 registry（仅 trifold_keywords、无 per_device/fold_control）实机演练「全新型号」场景——纯推导识别 M 档不误判 full（两案对照 T1=T2=expanded）、`set_fold_state('full')` 经推导 `-g` 直达 True、推导配置读回 full、终态恢复起始形态（3184×2232 横屏 full）；关键词命中为真实 `param get` 营销名（非 mock）。

## v2.3.6 registry 缺席安全网：三折判定内置关键词回退（分支自有功能，2026-11-06）

> 起因：harmonybot RecipesOrigin 会话（2026-11-06 02:35）形态误判根因诊断——采证脚本构造 `HypiumOperations`/`query_device_form` 均未传 registry 路径，v2.3.5 的 Tier 1/Tier 2 双双失效：Tier 1 open(None) 异常、Tier 2 拿不到 trifold_keywords → `FOLD_FULL_UNSUPPORTED`（-g 未发）+ 两层判定失效把显示层 full 读成 expanded，agent 顺错误认知越走越偏（手动命令、误判「-g 无效」、请用户物理掰三段、带 folded 形态采了 UI-002-lg 无效证据）。登记齐全的 run-b01 registry 就躺在 run 目录未被接线——**一次漏参数 → 三折形态能力全灭**的单点故障。根因是我方文档缺口：runtime-api.md 两个主示例均不含 `device_registry_path`（仅一句 may require 软注脚）、pipeline SKILL.md 零处提及接线、python-hypium SKILL.md 还指向不存在的 `generate_case_script.py` 生成器（幽灵引用，本地/历史/部署 bundle 三处核实均无）。用户裁决：消灭该单点——「新三折叠零登记直接用」推进到「连 registry 都没接也能用」。

**变更（python-hypium/scripts/hypium_advanced.py）**：
- 新增 `DEFAULT_TRIFOLD_KEYWORDS = ('mate xt', 'lap-al10')`（内置三折关键词，与 registry trifold_keywords 同源实测固化）。
- `_is_trifold` 回退语义：registry 可读时以其为唯一词源（**已接线路径行为零变化**）；registry 不可读（路径 None/文件缺失/JSON 损坏）或 `trifold_keywords` 字段缺失 → 回退内置关键词；**字段显式空数组 = 人工关断推导出口**（零身份探测、零提示）。防双折误判硬边界保持：内置词不命中 "mate x5"/"pura x"。
- 可见提示（防静默退化）：回退命中时打印 `TRIFOLD_FALLBACK: registry 未接入…请把 run 目录 device-registry.json 接入构造参数`（每 SN 每模块实例一次；hypium_runtime 的 importlib 隔离加载 + 脚本直连混用时至多 2 次，有界无害——提示越可见越安全）。
- `FOLD_FULL_UNSUPPORTED` 拒绝消息补接线指引（若本机为三折叠，请确认传入 device_registry_path）。

**文档接线硬纪律**：
- python-hypium `references/runtime-api.md`：两处构造示例补 `device_registry_path`（含一多采证必须传的硬句）；`query_device_form` 段补 registry_path 语义与安全网行为；L150 软注脚（may require）升级为硬纪律（must 传入 + 未传后果）。
- python-hypium `SKILL.md`：删除幽灵引用（`generate_case_script.py`/`hypium-runner-api.md`/`HypiumCaseRunner` 均不存在）——改为一多脚本基于公共运行库直写、runtime-api.md 为唯一接口事实源、构造必传 device_registry_path。
- python-hypium `assets/case_template.py`：`run_case` docstring 补 device_registry_path 必传语义。
- pipeline `SKILL.md` 阶段 2 新增「形态接线与守卫（硬纪律）」：采证脚本必须接 run 目录 device-registry.json；`TRIFOLD_FALLBACK` 日志=接线缺口不得误读为设备不支持；`set_fold_state`/`try_rotate` 返回 False 即中止当前用例（blocked 留痕），不得带错误形态采证、不得手动拼 hidumper 绕过、不得要求用户物理掰折。

**registry（references/device-registry.json 2.2→2.3，机型数据零改动）**：notes 补 trifold_keywords 执行侧语义（回退触发条件/内置清单/显式空数组关断/内置与词表同步维护纪律）。

**测试（python-hypium/tests/test_advanced.py）**：新增 `TrifoldFallbackTests` 8 案——C1 无 registry 内置关键词生效（营销名/型号双路）+ 提示登记 / C2 无 registry 整链查询读 full / C3 无 registry 整链切换真发 -g / C4 双折安全钉无 registry 路径（X5、Pura X） / C5 显式空数组关断 + 自定义词表覆盖内置 / C6 非三折拒绝零 hidumper 开合命令 / R3a 文件缺失回退 / R3b JSON 损坏回退。适配既有 2 案：`test_registry_without_keywords_keeps_refusal_and_stays_offline` 重写为字段缺失回退+双折拒绝语义（允许只读身份探测断言）；`test_already_full_needs_no_control_calibration_or_mutation` 断言从「零 hdc 调用」收窄为「零 hidumper 控制/变更命令」（回退身份探测为只读 param get，不属其打击面）。python-hypium 全量 **63 passed + 22 subtests**（基线 55+20 + 新 8 + subtests 20→22）；pipeline 全量 **182 passed + 17 subtests**（零回归，已接线路径零影响实证）。

**真机闭环（SN 3DJ0124329000316，故意零 registry 重演事故场景）**：`wake_and_unlock` 滑动锁自动解锁后——无 registry 查询读 `full`（bounds 3184×2232 = 显示层 G 全面板窗口，即会话误读点赎罪）；`set_fold_state('folded')` True（3.7s，基础开合本就不依赖 registry）；**`set_fold_state('full')` True（6.9s）——Tier 1 缺席、Tier 2 纯推导（内置关键词 → 真实 param get 营销名命中 → -y → -g → 读回 full），即会话 `FOLD_FULL_UNSUPPORTED` 失败点赎命**；复查询读 full；`TRIFOLD_FALLBACK` 提示可见（双模块实例各一次，语义符合设计）；终态 full 横屏（orientation=3，与起始同态）。

## v2.3.7 采证编排三态排序纪律 + 共享簇登录相位一致性（分支自有功能，2026-11-09）

> 起因：harmonybot RecipesOrigin 会话（2026-11-06）复盘——一次 run 登录卡 ×2（B01 为采首装态页清数据 → 登录态级联丢失，B03 菜篮子撞墙重登）、富文本链接手动协助 ×2（隐私页 Span 与登录页账号组件链接各 4+ 次注入点击失败后才降级人工）、后段多轮现场排查登录态。定案（方案一）：纯编排纪律零新机制，清数据从「随用例中途发生」改「run 末屏障一次发生」，级联受害者归零；用户全程只登录一次。

**指令（SKILL.md 2.3.6→2.3.7）**：
- 阶段 2「执行与共享」后新增**三态排序纪律**：按 Case 绑定路由 steps 查链分相位（链在首装引导转换步之前到达目标=首装态；转换步后链含登录门=登录态；其余=无状态要求），查链纯数据查询不读源码；采证顺序登录态 → 无状态要求 → run 级屏障（全部断点×设备非首装态就绪或终态后一次清数据）→ 首装态跨断点收尾、清后 run 收尾不回采。清数据为应用级操作、排序作用域=整个 run 非单断点会话（防先跑会话清掉后跑会话的登录前置）。门可见性依赖路由图生成视角不保证完备，漏判由运行时登录墙按前置表兜底，不据此提前清数据；中途意外消耗首装态照旧 skip。计划内 run 末清数据不属「重建首次启动状态」，三守卫（非首装态全部就绪或终态 / 剩余首装态共享一次清 / 清后收尾）任一不满足照旧 skip。纪律同样约束按分类重测会话。
- 共享契约句旁新增**登录相位一致性**：内容随登录变脸的页面簇内同相位、截图状态与路由状态期望一致；内容无关页面一簇一截落最限制性相位；首装态截图只归首装态用例；判定标准与实际采集相位一致（无状态要求页面默认已登录态采集）。Health 复用（case 内嵌 healthEvidence）同帧受益。
- 导航边界补句：注入点击无响应的富文本/系统组件控件，少量策略尝试后转用户协助请求并留痕，不反复重试。
- 前置表「首次同意状态已消耗」行补交叉引用（中途一律不重建；计划内 run 末一次清数据见三态排序纪律）。

**验证依据（RecipesOrigin 真实工件实测，run 证据零触碰）**：route-map.json 24 条路由全量核验——全部「全新安装」视角生成，全部需登录可达页面的路由链均含登录门、零漏（菜篮子/个人资料/设置×2 入口/消息中心/浏览历史/会员中心/上传菜谱，会员与上传路由内嵌完整登录步）；判据曾以「链经隐私协议页」为③信号，因全图每条路由都路过隐私页会全场误判，修正为「首装引导转换步」判据。02-test-cases.json 携 routeId（查链=02⨝route-map，两文件阶段 2 均在手）；healthEvidence 字段实证 Health 复用为结构性绑定。上游边界：route-map 为上游每计划周期生成物、测试侧只读冻结版（上游 route-map.md 契约），入口变更（如条款页已登录入口）属上游路由分析非测试侧动作。

**测试**：零代码变更；全量 182 passed + 17 subtests（基线零回归）。

**触点文档**（user-interaction-touchpoints.md，仓外伴生文档）：新增「富文本/系统组件手动协助」自然语言触点（注入无响应时一次协助请求、同 run 同类墙共享说明）；前置登录卡节补三态排序说明（每 run 前置登录一次为预期节奏）。

**待验证（下一 run 实测收口）**：排序纪律全程跑通（含 run 级跨断点屏障）+ 富文本协助触点。条款页已登录入口可自动点击属上游下一计划周期路由分析依赖，非本版范围。跨 app 有效性：判据为泛化结构词（登录门 expectPage / 首装引导转换步），门可见性召回需下个 app 首跑对照实测。

**提交后 review 加固（2026-11-09）**：①召回表述修正——原「召回 24/24」计数口径不成立（24 为路由总数，召回对象是需登录页面），改精确表述；并补验上传菜谱路由门（S05-S07 在场——此前该路由块未实际读过，按实测纪律补验后结论成立）。②排序措辞去全局硬序——「登录态 → 无状态要求」改「会话内默认登录态在前、仍按同设备同断点连续访问组织，先后不是硬序；run 级唯一硬序是屏障」，消除与既有「优先连续访问同设备、同断点」效率分组的读法冲突。③导航边界富文本句对齐触点文档具体界（「少量」→「同一控件至多两种」）。④纪律块补「需未登录态（已同意未登录）用例不属本排序相位，照前置表 skip 语义」边界句；「按分类重测」扩「按分类重测与回归复用」。⑤触点文档收尾节小节号 6.1/6.2 随节顺移 7.1/7.2。零代码变更，测试复跑 182 passed + 17 subtests。

## v2.3.8 UX-H-01 断点豁免废止（全档挂载）+ 留白建议修改级报告重分类（分支自有功能，2026-11-09，配套 ux-judge v2.2.12/4f74586）

> 用户裁决 2026-11-09 两项：①放开 md/lg 留白检测（连带 xl——v2.2.144 豁免三档一体，且设备矩阵实际不会出现 xl），断点豁免废止；②留白检出异常不再是 fail 而是建议修改项（全线降级含 sm）。计数口径同裁决：建议项剔出 failed 与通过率分母、单列 advised，仅含建议项的 Health 用例归「通过（附建议）」。配套关系：ux-judge v2.2.12 落判定侧——advisory 注记（verdict 不改写，检测事实保留）+ 判定汇总 advised 口径 + v4.19 全档检测提示词；本仓为生成侧挂载闸与报告重分类的权威实施点。

**生成侧（supplementary_health.py）**：
- 删 UX-H-01 sm-only 挂载闸（v2.2.144）与 `_capture_tier`（仅为豁免服务，随豁免退役）；excluded「断点豁免」分支删除，「已有证据不足」审计模式保留
- `summary()`：advisory fail 不计 fail、单列 advised；verdict 阶梯「仅含建议项 = pass」（真实 fail 仍主导）

**报告侧（report_builder.py）**：
- `case_outcome`：`real_fail` 排除 advisory 行（不构成问题用例、不入失败桶）；新增仅含建议项 → pass 分支（「通过（附建议）」，以行级注记为准，兼容旧产物汇总字段缺失）
- `collect_run_report` 状态闸：advisory 行不触发 case fail（仅含建议项的 HEALTH 用例 status=pass，interrupted 占位语义不变）；`ensure_summary_fields` 补全路径同步 advised 口径（已齐备产物原样返回不回改，存量 run 零触碰）
- 04 呈现：检测项明细行 advisory 独立蓝色徽章「建议修改（不构成失败）」；总览指标卡 / 检测项对照行 / Health 横幅单列建议计数（无建议项时不渲染，存量 run 零噪音）；VERDICT_LABEL + `.b-advisory` CSS

**指令（SKILL.md 2.3.7→2.3.8）**：Health 挂载段改写——UX-H-01 全档挂载（v2.2.144 断点豁免废止）+ 留白建议级语义；报告段补「建议修改」呈现说明。

**测试**：`tests/test_health_breakpoint_exemption.py`（v2.2.144 的 7 条豁免测试）废止删除，改写为 `tests/test_health_full_tier.py`（8 条：参数化 6 档全挂载含旧豁免档 md/lg/xl 与无法定档 + 混合档挂载 + 证据不足排除通道保留）；`test_supplementary_health.py` +2（summary 建议级重分类 / 仅含建议项 verdict=pass）；`test_case_level_metrics.py` +1 用例桶测试（advisory-only 归通过）+2 口径表条目（仅建议=pass / 真实 fail 与建议并存=fail 主导）+2 collect 接线测试（advisory-only HEALTH 用例 status=pass / INTEGRITY 重算 advisory 口径——edd45be 补，1da2827 时点为 +1），adapt_summary 精确断言补 advised:0 键。全量 188 passed + 17 subtests（基线 182+17：−7 豁免 +8 全档 +2 summary +3 用例级/collect/INTEGRITY，零回归）。

**实修记录**：summary() 首版 `r.get("advisory")` 链式 and 在存量行（无注记键）返回 None 使 sum() TypeError——三处统一 `bool()` 包裹（any/过滤上下文功能免疫处一并加固）。A/B 实证（RecipesOrigin run-b01/b02 真实页面临时副本重判，原 run 零触碰）再暴露一处：04 完整性断言（INTEGRITY 重算 顶层 vs verdicts 明细）不识 advisory 口径——顶层 failed=0/advised=1（v2.2.12 落盘口径）被判失配误报；重算器补 advisory 排除 + 新增 advised 重算键（完整性断言网同步覆盖新字段），配套渲染级回归 `test_integrity_recompute_respects_advisory`。

**推送前 review 加固（2026-11-09）**：推送决策前全量 diff review 三处修补——① `judged_total` 本地兜底分母补剔 advised（原 `total − interrupted − page_mismatch − public_skipped` 漏剔建议项；该分母仅在 03 缺 pass_rate 时启用，常规链路 03 由 llm_judge 落盘口径已剔——但兜底路径会把建议项留在分母静默压低检测项通过率，违背「剔出通过率分母」裁决）；② 用例明细卡 meta「判定：通过/失败/跳过」行补建议计数（`/建议修改 N（不构成失败）`，存量 run 无 advised 键零噪音，与行级蓝徽章信息对称）；③ 本条目测试计数修正 187→188（edd45be 的 INTEGRITY 渲染级回归 +1 未计入 1da2827 时点段落）。配套回归 `test_fallback_item_rate_excludes_advisory_denominator`（03 缺失场景夹具：检测项对照行 `建议修改 1 · 100.0%` 钉兜底分母剔 advised——未剔时 50.0%）。ux-judge 侧 review 零缺陷（advisory 注记/汇总/CLI/schema 全链自洽，118+11 复跑核对）。

**验证依据（RecipesOrigin 真实工件 A/B 实测，run-b01/b02 临时副本重判，原 run 零触碰）**：生成侧——lg 源用例（ADAPT-B01-PKG-001-lg，MainEntry.ets，3184px/460→1107vp）旧侧 excluded「断点豁免：md/lg/xl 不检测留白」落盘在案，新 select_health 同输入返回 healthItemIds 含 UX-H-01（闸拆除实证）。判定侧——lg MainEntry 判 pass（Scroll 全宽、左右 0px ≤ lg 20% 阈值，九环数字链齐全：3184px→1107vp→lg 档→bounds→0%→阈值→终判）；sm 对照（同页 350vp）复判 pass 与原判定一致（检测纪律跨版本稳定）；MinePage lg fail+advisory:true（左留白 591.5px=20.34% > 20% 阈值 581.6px）与 PrivacyPolicyPage lg fail+advisory:true（左留白 730px=22.9% > 636.8px）——建议级注记正向实证；DietPlanPage lg 判 pass（居中 17.49% ≤ 20%，不误报）；lg MainEntry 的 UX-H-03 真实 fail 无 advisory（非建议项不注记）；BloggerProfilePage/MemberCenterPage 的 UX-H-01 连续解析中断（模型对大树输出 Markdown，既有运营已知风险）——interrupted 占位不注记 advisory。报告侧——collect health_summary pass9/fail1/advised2/interrupted2/total14；MinePage 与 PrivacyPolicyPage 用例 status=pass+advised=1（「通过（附建议）」）；04 渲染锚点全中（b-advisory 徽章/建议修改 2 横幅计数/留白建议级说明/仅含建议修改项归因）。

**存量兼容**：旧 judgments 无 advisory 字段 → 重渲染保持 fail（历史一致）；旧 run 的 md/lg 页面本就未挂载 UX-H-01，无补挂；A2 断点续判 verdict 合法集不变；03 顶层 pass_rate 两形态（用例口径 / Adapt 项口径）均不受建议项影响。

**部署链**：推送后需 GitCode→bundle 同步平台才生效（ux-judge 2.2.11 同样待同步，可一并）。

## v2.3.9 交互文案修订（判定配置指引 + 前置登录卡，2026-11-10，用户五条裁决）

> 独立需求（不挂 UX-H-01 版本链）：用户 Plan 模式逐条给出并锁定的五条交互文案修改。①**判定模型选择卡去推荐化**——协议 A3「`is_current` 者预选」改「标注『（当前使用）』」（原「预选」措辞诱发推荐倾向），并新增中性呈现纪律（A3/A3r 同适用）：选项 label = 模型名 + 厂商，唯一允许的标注是「（当前使用）」（保留，用户裁决）；label 与 description 禁止推荐性措辞（推荐/建议/最优/优先等）；description 仅事实字段——声明输入（供参考）与密钥状态（has_key=false 时提示需先补 key）。起因=会话库实证（ses_e547c1c6df）：agent 组卡自拟「qwen3.8-max（推荐）」，推荐理由用了协议明文 never trusted 的 declared_input。②**M 分支 standalone 指引简化**——「请在 ux-judge 根目录下参考 config.example.yaml 创建 config.yaml 并配置多模态模型，配置完成后回复『继续』。」（用户原文 + 目标文件名 config.yaml；独立形态说明/三项字段清单/自检命令按用户裁决删除，example 文件内含字段结构）。③**P 分支指引简化**——「系统环境异常，请稍后重试。」（用户原文）；导语删「用户出路是回平台侧配置多模态模型」、保留防改 yaml 护栏（「不得引导平台用户改 yaml」）；流转触发从「回复『继续』后」放宽为「用户再次发消息后」重走 A1——文案已不含『继续』，不放宽则用户打「重试」agent 不动作、会话挂死。④**A3 零候选话术简化**——「当前未配置多模态模型，请配置后回复继续。」（用户原文；名单概念与 inventory 清单不再前置，已知取舍：用户配了名单外多模模型会循环同句）。⑤**前置登录卡软化**——「检测即将开始，建议完成登录以提升检测页面覆盖度」+ 选项 2 补逗号对齐（祈使改建议+收益说明，与零分叉设计更贴：登录是有收益的可选项而非前置条件；选项 1 不变）。

**配套一致性（实施中新发现）**：assemble_judge_config.py 的 P 分支 stdout payload `next` 指引、stderr 提示与 docstring 分支描述原文「guide them to configure models on the platform side」与新文案矛盾——agent 读 payload 指引组话术，不同步则新文案白改；三处同步为「tell the user the system environment is abnormal and to retry later」（零行为变更，测试零钉这些字符串）；exit 3 提示「listed multimodal model」去「listed」对齐零候选新话术。落点：references/harmonybot-judge-config.md（协议头标注 + M/P 节头标注 + 三条消息正文 + P 流转触发 + A3 零候选/选择卡行）、SKILL.md（版本 2.3.8→2.3.9、判定配置段 M/P 转述、前置登录卡）、assemble_judge_config.py（字符串同步）、仓外伴生 user-interaction-touchpoints.md §3 与 pipeline-flow.md（流程图 + §4.2）。CHANGELOG 历史条目不回改。**测试**：189 passed + 17 subtests（基线零回归）。**部署链**：推送≠生效，待 GitCode→bundle 同步（与 ux-judge 2.2.11/2.2.12 同批）。

## v2.3.10 报告与平台交互全链术语中文化（2026-11-10，用户裁决：Adapt→适配内容、UX-Health→UX检测）

> 独立需求（不挂 UX-H-01 版本链）：平台交互过程与报告中不体现 Adapt / UX-Health 英文术语，用户可见文案统一「适配内容」「UX检测」。**范围裁定**：改报告渲染层 + 交互话术规范 + agent 可转述的脚本错误文案；判定提示词与判定理由层实测零命中不动（llm_judge CLI 输出零命中，ux-judge 整仓零改动）；**结构标识符保留英文**（用户拍板）：用例 ID（ADAPT-\*/HEALTH-\*）、检测项 ID（UX-H-01..06）、文件名（02/03/04）、JSON 键（adapt_summary/health_summary/adaptTestCases/uxHealthTestCases）、CLI 旗标、HTML 锚点 ID（#exec-adapt/#exec-uxh/#fail-tbl-adapt/#fail-tbl-uxh）。**集成影响核查（用户问「开发侧从测试侧取内容会不会取不到」，实测）**：03 JSON 显示词 0 次（48 处 HEALTH、28 处 UX-H 全为 ID）、产物契约钉的是数据字段非标签、仓内 04 HTML 零程序化消费方 → 零影响；历史 04 不回改，重渲染自动出新标签（标签是渲染期产物，零数据迁移）。

**落点**：`report_builder.py` 12 处渲染串（L518 行标签分类值、横幅与图例、导航链接文字、指标卡、区段标题、通过率标签——锚点 href 与 caseId 不动）+ 显示层归一（旧 run case.json title 前缀「Health · 」渲染时归一为「UX检测 · 」，数据零回改；新 run 由 health_cases.py 直接生成新前缀）；`health_batch.py` 16 处与 `health_cases.py` 10 处、`supplementary_health.py` 1 处错误/生成文案（raise ValueError、p.exit、empty_reason、capturePoints description、execution-receipt reason——guard 消息经 agent 转述进交互，v2.3.9 payload 漏改同类教训；纯英文串「Health Case collection differs from phase manifest」顺带成句中文化）；SKILL.md（frontmatter description + 版本 2.3.9→2.3.10 + 21 处散文，agent 话术词源；含推送后 review 补漏 1 处——阶段 4 段尾「不为 Health 新增导航、滚动、键盘或弹窗操作」藏在 400+ 字符长行段尾，首轮枚举的 160 字符截断显示漏改，逐 occurrence 全行复扫确认）；README、references（case-artifacts/regression/harmonybot-judge-config 各 1-2 处）；测试钉串 4 处（`test_case_level_metrics.py` 1 断言、`test_supplementary_health.py` 3 处 pytest.raises match——match 面是散钉串盲区，专项 grep 补抓）；仓外伴生 touchpoints/flow 22 条替换（18 处术语 + 2 处依据版本顺延 + 2 条文档头术语对照注；历史条目不回改）。

**验证**：全量 **189 passed + 17 subtests**（基线零回归）；A/B run（whitespace v2.3.8 实证 run）临时副本重渲染——新旧 04 字符串级 diff 19 处全对照（含旧 title 数据经显示层归一的用例卡头）、新 04 白名单外 Adapt/Health 残留全零、UX检测 21 处/适配内容 12 处到位；03 JSON 与原判数据零变化（仅副本路径 case_dir）。**部署链**：推送≠生效，待 GitCode→bundle 同步（与 v2.3.9 同批，同步后旧 bundle 报告仍显示英文术语属预期）。

## v2.3.11 test-input.json 契约新增 isHealth 健康检查指令（2026-11-10）

> 上游每次 run 均给出 `isHealth`（可选布尔）：true=本 run 执行 UX检测，false/缺省=不执行——**manifest 模式默认从「追加」翻转为 isHealth 驱动、缺省不执行（破坏性变更）**；standalone（无绑定输入）与回归 run（prepare_regression 新建、无 manifest）维持现状默认执行。非布尔不触发 manifest 作废：视为缺省（false）+ 生成 stderr 警告行，issueIds 范围锁定不受影响（可选字段坏不丢范围锁）。会话覆盖单向（health_batch 既有护栏实测）：执行中可经 `--disabled` 关闭；disabled 落盘后同 run 不可重新启用（raise「UX检测已关闭，不能在同一 run 中重新启用」），需新 run。agent 阶段 4 决策源 = 02 的 `testInput.isHealth`（生成闸已校验固化，不直读 workflow-input/test-input.json——作废 manifest 仍在盘上有歧义）。**部署顺序约束**：上游须先于或同批开始写 isHealth——本版生效后旧 manifest（无 isHealth）的 run 健康检查静默不跑。

**落点**：`test_input.py`（isHealth 解析——布尔透传/缺省 False/非布尔 False 并携 isHealthWarning 走 manifest dict 由 generate_cases 打 stderr；docstring 两处同步，isHealth 从「不正确」枚举排除）；`generate_cases.py`（02 溯源块 manifest 路加 `isHealth` 生效布尔、缺省补 false；stderr 探测行追加健康检查指令回显 + 非布尔警告行；stdout 摘要加 `isHealth` 键——CLI 路为 null，加法兼容，仓内零消费方/零形状钉串已探明；闸注释同步）；`health_batch.py` **零改动**（`--disabled` 即不执行的落盘机制，disabled 分支先于重启用检查故幂等）；`report_builder.py` 零改动（02 重写整块保留 testInput——v2.2.150 接线，isHealth 自动带过，本版补测试锚定）。SKILL.md（版本 2.3.11 + 执行清单行改「按健康检查指令执行」+ 嵌入开发流程四字段 + 契约段补 isHealth 三值语义与作废排除 + 阶段 4 开头句改写为双模式执行规则）；README（默认语义补绑定输入模式分支）；references（regression.md 补「回归 run 无 manifest 按 standalone 语义」、breakpoint-annotation-sop.md 四字段）；仓外伴生 touchpoints（UX检测开关行 + 上游输入行 + 依据版本顺延）、pipeline-flow（入口表 + 总图入口/阶段 4 两节点 + 开关分支拆双模式 + §4.5 + 产物行 + 依据版本顺延；**顺带修正 v2.3.8 残留 2 处**——总图节点与 §4.5 的 UX-H-01 断点豁免描述仍为废止前旧语义，与 SKILL「全档挂载」裁决矛盾）。测试：`test_test_input_gate.py` 既有全字典相等钉串更新（加 `"isHealth": False`）+ 新增 6 案（true 记录+回显 / false / 缺省补 false / 非布尔宽松保范围锁+警告 / CLI 路无键+stdout null / 02 采集重写保留）。契约版本 `onemulti.test-input/v1` 不变（可选字段加法兼容）。

**验证**：全量 **195 passed + 17 subtests**（基线 189+17 + 新增 6，零回归）；临时目录四份 manifest 实测（true/false/缺省/非布尔，副本落 Temp 不碰真实 run）：02 记录、stdout 摘要回显、探测行健康检查指令回显、非布尔警告行、issueIds 范围锁定保持全部符合预期。**部署链**：推送≠生效，与 v2.3.9/v2.3.10 同批 GitCode→bundle 同步；上游开始写 isHealth 必须先行或同批。

## v2.3.12 04 报告总览卡片与问题明细空态渲染（2026-11-10，用户四条裁决）

> 纯显示层，数据面（02/03/case.json）与产物契约零改动。**①总览「hypium 执行总耗时」卡删除**（含「共 N 轮（含修复重试）」副行；`exec_ms_total`/`rounds_total` 两项展示层合计随之移除——用例卡「执行耗时」与「各轮执行耗时」明细不受影响）。**②适配内容/UX检测问题用例卡双态化**：0=绿显（`v pass`）+ 副行「无问题」+ 不带跳转链接；有数=红显（`v fail`）+ 数字跳转明细表（现状）。**③LLM 判定总耗时 / LLM token 消耗两卡零值整卡不渲染**（判定 latency 求和为 0 / 03 `tokens_total.total_tokens` 为 0 或缺字段——无判定数据与 0 同向 fail-safe，两卡独立驱动；数据源 03 契约不变）。**④「三 · 问题用例明细」空侧折叠**：无问题侧不渲染明细块（「无问题用例」占位行与恒红恒链渲染退场），两侧全零=仅头部计数「适配内容 0 + UX检测 0」；跳转提示句与导航子链接随目标显隐（全零态子链接整组隐藏，杜绝死锚点）。「执行与判定异常」块与模块二零触碰（异常≠问题用例，fail-safe 可见性保持）。

**落点**：`report_builder.py`——问题卡双态渲染（`_problem_card` 局部函数）、`_llm_cards` 零值条件块、`sec_issues` 空侧守卫与跳转提示条件化、导航问题子链接条件组、模板三行卡替换（hypium 耗时卡删除 + LLM 两卡条件化）、`exec_ms_total`/`rounds_total` 计算删除（`_fail_section` 函数体零改动，空分支留作防御）。`tests/test_case_level_metrics.py` 新增 3 案（混合态：红卡跳转+空侧绿卡折叠+零值卡不渲染；全绿态：模块三仅头部+子链接整组隐藏；LLM 两卡零值隐藏与数据在场含独立驱动）。SKILL.md 版本 2.3.12（纯展示规则无 agent 语义，散文不进）。仓外伴生：touchpoints §7.2 报告 UI 交互表 +1 行；pipeline-flow 零改动（该三卡在流程文档零提及，无陈旧文本需同步）。

**验证**：全量 **198 passed + 17 subtests**（基线 195+17 + 新增 3，零回归）；A/B 实测 21 项全过（`Temp\opencode\probe_v2312_report.py` 可复跑）——红路径真实 run 新旧 04 对照（ab-v2310-rerender 副本：token 224515/latency 200143ms 在场两卡保留；适配内容 0 fail 绿显无链+明细块折叠+导航子链隐藏；UX检测 1 fail 红显带链+明细块保留；「无问题用例」占位行退场；头部计数新旧一致）；绿路径合成全绿 run（双卡绿 0、无 fail-tbl 锚点、LLM 两卡隐藏、模块三仅头部计数、导航子链接整组隐藏）。

## v2.3.13 授权核对前置显式化 + 未登记机型处置 + Mate X7 注册表回填（2026-11-10，平台真机会话复盘三项）

> 起因 = 2026-11-10 harmonybot 平台真机会话（CaseAdaptiveLayoutStretch，部署 bundle 与本线 v2.3.12 工作树逐文件一致）复盘暴露三缺口。**①A2c 授权核对被跳过**：SKILL 阶段 1 把组装协议触发条件写死为「判定配置缺失时」，而 A2c 确认卡的目标场景恰是「config 已存在 + 新会话未确认」——闸门两段式自检通过（①机器校验）被当成完整放行，会话级确认（②协议纪律，刻意不落盘、机器不兜底）整个被跳过，两轮全部判定（合计约 38.1 万 tokens）在未经确认的配置下执行完毕才被用户问出；协议本体 A0 规则无误，坑只在 SKILL 摘要的触发框架——「配置已存在」场景没有任何入口读到 A2c 规则。**②新机型实测无回流通道**：Mate X7 不在 `breakpoint_models`，会话内按 unmatched reason「不猜测断点」实测补录 run 侧副本（`--registry` 重建 run）走通全流程，但实测数据只躺在 run 目录（后随工作区清理灭失），仓库表零回流、该链此前零文档（会话靠 reason 字符串临场推演走对）。**③X7 条目未回填**：实测依据完备（SN 021137259H057191：展开 2210x2416px@500dpi=707.2vp=md、折叠外屏 1080px@500dpi=345.6vp=sm；`const.product.model` 返回 ohos 不可用按产品名匹配）且经两轮真机 run 全链验证。

**落点**：SKILL.md（版本 2.3.13 + 三处）——①授权句重构：触发条件「判定配置缺失时」→「首次判定前必须先核对授权状态，与配置是否存在无关」，显式反陷阱句「**闸门通过 ≠ 授权完成**」（双前置条件：闸口机器校验① + 本会话已确认②，②刻意不落盘），A0 两分支显式化（config 已存在 → A2c 确认卡；缺失或无效 → A1 自证 + A2 授权卡 → 组装），授权粒度规则句原文保留。②新增「未登记机型处置」段（阶段 1，依赖 Skill 段后）：unmatched → 不得猜断点、不得以未绑定用例继续 → 实测（产品名/型号、展开与折叠两组尺寸+dpi 换算 vp 按 600/840/1440 定档、`PhysicalFoldStatus` 词表）→ 按同构条目补录副本 `--registry` 重建 run → **交付总结必须上报实测数据与补录位置供仓库回填**，回填前后续 run 继续传副本。③`references/device-registry.json` `breakpoint_models` 首位增 `HUAWEI Mate X7` 条目（standard 家族、sm=折叠 portrait + md=展开 portrait/landscape、`productModels` 空——产品名匹配、source_verified 实测溯源 2026-11-10），结构与 X5 条目同构、控制命令按 profileId=standard 家族复用，registry 其余键零改动。仓外伴生：touchpoints（总览表 +1 行「未登记机型实测数据上报」、自然语言计数 9→10、依据版本顺延；行号引用面已探明仅 #1/#2 被引用，重排 12-15→13-16 零悬挂）；pipeline-flow 仅依据版本顺延（§3 组装树 A0 无条件核对 + 两分支框架本就正确，内容零改动——本版是 SKILL 对齐流水文档，非反向）。

**验证**：全量 **198 passed + 17 subtests**（基线零回归——注册表为数据文件非测试钉扎面，SKILL 散文不进测试）；resolve() 探针三向——伪身份 `HUAWEI Mate X7`（model=ohos）精确匹配成功（matchBasis=product-name、foldFamily=standard、sm+md 三形态齐出）、X5 老条目零回归（matched、3 states）、陌生机型 X6 正确 unmatched（reason「不猜测断点」保持）；SKILL 一致性扫描——「缺失时」旧框架在授权语境零残留（全文 0 命中），注册表处置链单一落点。**设计裁定（用户 2026-11-10）**：X6 无真机不入表（实测优先不猜）；断点能力层维持逐机型精确匹配、不做家族级兜底（响亮的 unmatched 优于静默的档位错判——若 X8 内屏跨 840vp 则档位集完全不同，家族推断会静默给出错误 sm+md）。**部署链**：推送≠生效，GitCode→bundle 同步后生效（X7 回填后平台连 X7 零补录直跑）。

## v2.3.14 复验 manifest 复用模式 + 回归失败收窄 + 执行组入口 wake_and_unlock（2026-11-11）

> 起因 = 平台会话（CaseAdaptiveLayoutStretch，2026-11-11）复测链路两断点实证。**断点一（意图/范围断链）**：修复后复验未按五字段再调用——workflow 侧每轮复验均按五字段交接（issueIds 收窄、isHealth 取当前批次），测试侧 SKILL 回归入口却把复验拉去 `--issue-ids` 裸路径（standalone 语义），isHealth 意图断链（本次 uxCheck=true 与 standalone 默认一致属侥幸）；且 Issue→Case 为 1:N，`--issue-ids` 按 Issue 粒度全量复制用例形成超集（run-095747 实证：复验 B01-UI-005-sm 拖入第一轮已 skip 的 lg）。**方案（用户设计）**：复验时开发侧五字段一样落 test-input.json——`prepare_regression --output` 指向调用方预创建的仅含 `workflow-input/` 的 run 根，复用源 run 用例与脚本，manifest 模式语义完整（02 记 testInput：source=manifest + isHealth）。**行为变更（回归选择）**：选择从「Issue 全量 Case」收窄为「Issue ∩ 源 run verdict=fail」（两形态统一）；`--case-ids` 显式覆盖（须属于所选 Issue）；result.json 缺失/不可读不选中、进 `unresolved_case_ids`（不猜）。**裸会话语义不变**（v2.3.11 裁定维持：无绑定输入默认执行 UX检测）。**明确不做**：`regression.json`（会话 agent 发明的 onemulti.regression/v1）不入产物契约，复验产物三缺口（regression.json/run-state.json/coverage-plan.json）搁置（用户裁决）；`onemulti.test-input/v1` schema 零改动；裸会话不加 `source=regression` 枚举、不加 `--is-health`。
> **附带（撞锁链，乙项）**：设备准备句补脚本执行组入口先调 `wake_and_unlock()`（无密码滑动锁一次滑动自动解锁；报 SCREEN_LOCKED=凭据锁才提示用户物理解锁、开工前一次性告知预计解锁时机）——修「撞锁后直接喊用户而不走自动解锁」（同会话实证：无凭据锁设备被提示人工解锁，实测 fling 一次即解；python-hypium 侧文案修正为甲项独立提交）。

**落点**：`prepare_regression.py`——绑定输入解析复用 `test_input.load_test_input`（同一契约、isHealth 非布尔宽容同 v2.3.11：缺省 false + 警告），预创建根校验（仅含 workflow-input/ 且含 test-input.json，多余内容 FileExistsError），不正确硬报错（复验无 CLI 现状路可退，与 generate_cases 的宽容回退有意区分）；`--issue-ids` 变可选（manifest 在场免传，同传须完全一致——复验 manifest 即本轮收窄范围，不支持再收窄，与 generate_cases 的首测收窄语义有意区分）；`--case-ids` 新增；`_case_failed` 读源 run result.json（results[].verdict==fail）；02 manifest 路记 testInput（形状与 generate_cases 逐字一致：source/issueIds/isHealth）；regression-source.json 增 case_ids + manifest；返回 JSON 增 case_ids/excluded_case_ids/unresolved_case_ids/manifest/isHealth/warnings；预创建根原子替换（workflow-input 搬入 stage → rmdir → rename，中途变化回滚报错）；CLI stderr 补 isHealth 探针行与警告（generate_cases 同款）。`SKILL.md`——回归入口双形态路由（平台复验 manifest 复用 / 裸会话现状）、嵌入开发流程补复验轮同形态再调用句、manifest 契约段补复用消费注记、设备准备句补执行组入口 wake_and_unlock（乙项）、版本 2.3.14。`references/regression.md`——输入双形态、流程第 1/5 步重写（失败收窄、--case-ids、02 testInput、standalone 限定裸会话）、边界补选择不变式与内容不变式（decisions 更新 → 走 generate_cases 全量再调用）。`README.md`——默认语义段与问题回归节同步。`tests/test_prepare_regression.py`——存量 6 案夹具补 result.json（失败收窄适配）+ 新增 8 案（manifest 复用全链、裸会话形状、--case-ids 覆盖与校验、多余文件拒收、manifest 各类不正确硬报错、issue-ids 冲突、unresolved 报告、isHealth 非布尔宽容）。

**验证**：全量 **206 passed + 17 subtests**（基线 198+17 零回归 + 新增 8）；Temp 副本三场景实测（原 run 零触碰）——A 平台复验（run-094258 副本 + manifest issueIds=[B01-UI-005] isHealth=true → 仅选 sm、第一轮已 skip 的 lg 进 excluded、02 记 testInput、workflow-input 保留）；B 裸会话（--issue-ids → 仅 sm、02 无 testInput）；C 覆盖（--case-ids 指定 lg → 选中，绕过失败收窄）。**部署链**：推送≠生效，GitCode→bundle 同步后生效；仓外对齐待平台侧（verification-pipeline.md 补「复验轮同样预创建 run 根写 manifest，测试侧走复用模式」）。

## v2.4.0 设备探测四分支 + 设备模拟器形态签名注册表（2026-11-11）

> 起因 = 模拟器设备侧能力实锚（2026-11-11 六形态实测）：DevEco 设备模拟器形态信息只存在于**宿主侧** config.ini/lists.json，设备侧 `const.product.name`/`model` 统一报 `emulator` 零区分度，而 SN 随启动顺序漂移（5555 先后=三折叠→MatePad→Pura X Max 三次实锤）——设备侧唯一稳定身份标志 = 形态签名四元组（面板px/物理mm/密度/PhysicalFoldStatus 词表），且均为**开机锚定值**（RS screen=面板常量、DMS 当前块=开机滞后值，形态切换不跟随），任意探测时刻读数一致、探测零切换。

**注册表**：新增 `emulatorSignatures` 段——`scope`（inScope=[foldable,tablet,phone]、折叠词表族、vp 宽分档 phoneVpMax 600/tabletVpMax 1440/minVp 320、范围外忽略不补录政策）+ `entries` 5 条实测签名：三折 2232×3184@2.875（sm=folded·p、md=expanded·p、lg=full·横，-g 原生横屏）、双折X6 2440×2240@3.125（sm/md，X6 与 X7 面板仅差 24px——无序对精确匹配是唯一防串型手段）、双折X7 2416×2210@3.125（sm/md，phy 按实例 config.ini hw.lcd.phy 158×141 登记、与 X6 实测同值，config↔DMS 对应关系由同日 X6 在线实测锚定）、宽折 Pura X Max 1828×2584@2.75（sm/lg——md 展开竖屏不可达（-motion 旋转死）条目如实不含，与真机三档结构差异独立成条不迁移真机结论）、平板 2880×1920@2.0（lg/lg：竖 960vp 横 1440vp 均 ≥840）。每条含 `foldControl`（args -m/-f、三折 full_form -g + half 别名、`emulator_display_states` 显示尺寸状态表）。**只登记实测数据**：Mate 90 Pro（手机）未实测不预录，首遇走处置；MateBook（2in1）范围外。

**device_capabilities.py**：`is_emulator_identity`（product/model 任一报 emulator）分流 → `measure_signature`（只读实测：`parse_panel_from_rs` RS 最大分辨率屏 + `parse_dms_signature_fields` DMS 物理/密度/词表，纯函数可实录回归）→ `signature_matches`（无序对全等；登记条目缺席字段如未实测 phy 不参与匹配）→ `build_emulator_device`（与真机同构设备字典：states/basis/verification/controlConfig 同构，carrier=emulator，matchBasis=emulator-signature）；真机路径补 carrier=real。无匹配走 `classify_emulator_scope`（实测数据零猜测：折叠词表命中→foldable；非折叠 min(面板px)÷密度 vp 宽分档）→ in_scope（带 scopeForm，处置补录）/out_of_scope（不补录）。`probe()` 增 measurer 钩子（仅模拟器身份触发测量；测量失败如实 probe_failed）。

**issue_coverage.py**：`device_rank` 载体维度前置（真机 0 / 模拟器 1，形态优先与 SN 决胜不变）；候选构建处规则③过滤——真机候选在场时剔除模拟器候选（目标显式约束模拟器 SN 时真机本就不满足约束不受影响）；分配行增 carrier（coverage-plan.json 自描述）。多模拟器重合档给覆盖最全设备由原「单设备覆盖最大化→形态优先平局」分配环天然承担。

**generate_cases.py**：`compile_input` 离线重解析传存档签名（`_stored_identity` 透传 emulatorSignature——生成期零设备访问，与确定性生成原则一致）；case 新增 `carrier`/`carrierProfile`（真机=产品名条目键/模拟器=签名键），devices.json 落盘保留实测签名供后续 run。

**report_builder.py**：`collect_case` device 三形态统一（旧 dict/eval-v2 sn 字符串/管线 device_sn）+ 载体字段缺省吸收；用例卡设备行载体感知（模拟器显示「设备：设备模拟器 · 签名键」）；总览新增 `carrier_coverage_note` 载体×断点覆盖摘要行（仅模拟器参与时渲染，纯真机 run 零渲染变化）。

**SKILL.md**：阶段 1 新增四分支表（①仅真机/②仅模拟器按并集/③重合优先真机+模拟器独有档在模拟器/④零设备输出定稿提示语「当前未连接设备，请连接真机（推荐）或启动设备模拟器后回复继续」挂起等待，不生成 run、不预占 run 根、不以空或陈旧 SN 生成全 skip 用例）+ 禁令句「除用户明确指令启动设备模拟器外，任何阶段不得有主动启动设备模拟器的行为」（CLI 拉起语法未实证，启动一律用户完成；run 中途上线不中途加入）+ `未登记设备模拟器处置`（scopeVerdict 分流：out_of_scope 报告忽略；in_scope 自动补录——-m/-f/-g 三态实测+活体显示尺寸回读（模拟器读回负例：PhysicalFoldStatus 恒 EXPAND 系不跟随、DMS 当前块/RS 开机锚定值、-motion 全 no-op，确认一律用显示尺寸）→ emulatorSignatures 条目→注册表副本**直接写入无需用户确认**→--registry 副本重建 run 当轮生效→交付总结上报回填；处置失败不写入）；skip 建议 device_not_connected 行补「可建议启动对应形态的设备模拟器（由用户操作）」；frontmatter 2.4.0。

**python-hypium（v2.4.0 同步，hypium_advanced.py）**：`load_emulator_display_states`（per_device 状态表读取）+ `_classify_emulator_form`（活体显示尺寸→注册状态表无序对匹配；活体源=DMS 滚动事件最新一条 width/height，无事件回退当前块 Bounds）+ `query_device_form` 钩子（状态表在场即启用，跳过 RS——面板常量不可作确认通道）。set_fold_state 轮询确认链零改动即通（switch 命令经 per_device args 注入，-m/-f/-g）。

**验证**：新增 `tests/test_emulator_support.py` 32 条（实录 dump 解析回归、5 条签名全解析、X6/X7 24px 区分+轴向互换、三折/宽折/平板结构、范围判定 in/out、缺签名、probe 测量钩子+真机跳过+失败、注册表注入零泄漏、规则③分配、多模拟器覆盖最全、deviceConstraint 覆盖、模拟器 e2e、混合 e2e、报告载体 note+设备视图、SKILL 提示语/禁令句锚点）+ python-hypium 7 条（事件优先于滞后当前块——模拟器病灶复现、横屏无序对、无事件回退、未注册尺寸 None、override 门控、per_device args 整链切换）。全量 **pipeline 238 passed + 17 subtests**（基线 206+17 零回归+新增 32）、**python-hypium 70 passed + 22 subtests**（63+22 零回归+新增 7）。**实机验证 2026-11-11**：两台在线模拟器探测全匹配（5555→emulator-widefold-440 sm/lg、5557→emulator-dualfold-500-x6 sm/md，签名实测值与登记全等）；分支 B 并集分配闭环（required sm/md/lg 全覆盖、sm/lg→宽折 md→X6、unavailable 空）；X6 切换往返 -m→folded 活体确认→-f→expanded 原态恢复（per_device args 注入+事件分类毫秒级确认）；分支 A/C 真机 021137259H057191 Offline 待重连（规则③分配已由单测覆盖）；分支 D 提示语由 SKILL 锚点测试钉扎（零设备错误路径 v2.3 前已有）。

## v2.4.1 首战复盘契约修复（2026-11-12）

> 起因 = harmonybot 首战（CaseAdaptiveLayoutStretch4，2026-11-12，仅 Mate X7 真机、无模拟器；v2.4.0 四分支新纪律全部生效，最终 7 passed / 6 not_applicable / 0 failed）复盘：结果正确但三个 run 留下 14 个手工修补脚本与 2 次账本索引手术——根因全部为 pipeline↔workflow 产物契约无机器校验对齐（「coverage 双命名」「REMAINDER 口径」两项旧挂起实战坐实）。问题全清单与逐项源码核实见 `v2.4.0-field-test-findings.md`；修 7（healthEvidence 角色采集前置）用户裁决挂起，完整设计与解冻条件记账于 `v2.4.1-deferred-fix7-healthevidence.md`，挂起期以修 8 首屏原貌软提示缓解干扰向量 A。

**修 1（coverage-requirements.json）**：`generate_cases.py` 在覆盖分配前从 requirements 全量投影产出 `coverage-requirements.json`（`{"issues":[{"issueId","targets":[{"id","sourceForms"}]}]}`）——workflow 读取器逐 run 解析 verificationRefs 的 form 归属，此前该文件不存在、首战为人工派生补写；unavailable 目标一并投影（lg skip 用例的 ref 同样要能按 id 溯源）。

**修 2（顶层 coverageTargetIds）**：case.json 与 02 条目（同一 dict）补顶层 `coverageTargetIds`（verifyStates 各状态 targetIds 保序并集）——读取器 verificationRefs 从 [02 条目, *verify_states] 取 ref，顶层此前拿不到三态引用。修 1+2 合并解除首战 13 个 case 的「form 缺省告警」与 gen_coverage_requirements / fix_case_refs 两类手工修补。

**修 3（regression.json，破坏性变更）**：`prepare_regression.py` 改产读取器契约 `regression.json`（`{"schema":"onemulti.regression/v1","mode":"regression","sourceRun","issueIds","caseIds","manifest"}`，camelCase），**`regression-source.json` 停写**（读取器从不消费 snake_case 版，首战由 bot 派生补写、两份清单并排一个 run 根）；回归 run 同时带入源 run 的 `coverage-requirements.json`（读取器按 sourceRun 逐 run 解析，回归 run 自身行的 ref 溯源需要本 run 下的清单）。

**修 4（弃 stage+rename 整目录改名）**：预创建 run 根曾走「搬 workflow-input 入 stage → rmdir 空 output → stage.rename(output)」，首战实测 Windows 间歇 WinError 5；且失败点在 rename 时 workflow-input 已搬入 stage、被 finally 清理**连带销毁 manifest**（首战只能手工重建 test-input.json）。改为全部校验与选择完成后在 output 内直接展开；预创建根支持原参重入整备（多余条目仅为准备产物且 cases 内无任何采证时，清产物重建并顺带清掉旧版 regression-source.json 残留），已含采证产物的 run 根拒绝覆盖。

**修 5（REMAINDER 兼容裸 `--`）**：`health_batch.py` 在 parse 前手工切分 argv——`--judge-command` 之后的 token 原样透传不经 argparse（SKILL 判定模板内层 `assemble_judge_config --exec-with-key -- python llm_judge.py ...` 值内含裸 `--`，argparse REMAINDER 对其处理随版本变化，3.12 实测报 `unrecognized arguments: --`，首战即此故障）。run() 的命令 append 流与「--judge-command（或 --prepare-only）」校验零变化。

**修 6（controlSource 三态）**：probe/resolve 输出补 `controlSource`（per-device / global / none）——真机 foldable 无 per-device 覆盖时注册表全局 fold_control（4607 hidumper SA）兜底生效（首战 X7 `controlConfig: {}` 被误读为软折展不可用）；模拟器不吃真机全局兜底（-motion 旋转通道全 no-op 实测），条目无 foldControl 即 none；非折叠形态 none。

**修 8（采证入镜 + 滚动判定口径）**：SKILL.md 阶段 2 新增「采证入镜要求」——目标可滚动先滚动到目标区域再采证、不以首屏视口边界裁切充当检查画面（首战 UI-002 采证视角误判多烧一轮返工）；完整/截断类检查 prompt 由生成器附注滚动判定口径（`with_scroll_context` 词表触发：完整/截断——视口边缘因滚动截断不算缺陷、仅控件容器内部裁切视为缺陷），expected_result / checkKey 保持原文（既有 caseId 与指纹不受影响）；含 UX检测 的 run 另须单独留存未滚动的首屏原貌截图（page_top 角色证据）。

**配套**：SKILL.md probe 段补 controlSource 语义句 + frontmatter 2.4.1；`references/regression.md` 复验条目改述 regression.json 契约与重入规则；workflow 侧缺陷（W1-W5：run-foundation devecocli、test-backend stdout/stderr、read/begin 轮次防呆、render-report unfinished、digest 提示文案）不在本 repo，待用户指路源码或移交。

**验证**：契约类修复**测试先行**（先红后绿）。新增 `tests/test_contract_outputs.py` 5 条（coverage-requirements 全量投影逐 Issue 与覆盖计划分毫不差、含 unavailable 目标；顶层 coverageTargetIds 逐用例（含 lg skip 用例）可在清单内按 Issue 溯源、02 条目与 case.json 同源一致；滚动口径仅命中词表追加、expected_result 不受触）——X5 夹具（无 lg 档）复现首战 unavailable skip 场景；`test_prepare_regression.py` 更新 2 处契约断言 + 新增 2 条（coverage-requirements 带入/源缺失不造；预创建根中途失败原参重入整备、含采证拒绝）；`test_supplementary_health.py` 新增裸 `--` 透传向量（旧实现本机 3.12 实测复现 `unrecognized arguments: --`，修复后转绿）；`test_device_capabilities.py` 新增 controlSource 三态 + 模拟器两态。全量 **pipeline 248 passed + 17 subtests**（基线 238+17 零回归 + 新增 10）、**python-hypium 70 passed + 22 subtests**（零改动零回归）。

## v2.4.2 闸门卡两卡分离纪律（2026-11-12）

> 起因 = RecipesOrigin 会话（2026-11-12）实证：A2 授权卡与 A3 模型选择卡被合并进同一次 question 调用——bot 自知「轻微越界」仍以「减少交互往返」合并，并现场自造「拒绝则忽略第二问」处理规则（协议无此规则）。「不同意 → 硬停」的闸门语义被架空（已弹出的选择卡无法收回），候选模型（用户平台私有配置 opencode.json/auth.json 派生）在授权落定前披露。同会话取证：4 次提问中 2 次闸门合并全部发生在无明文纪律处，4 处已有明文纪律点（探针失败禁卡、零设备挂起、M/P 结束回合、模型选择中性呈现）全部被遵守——明文纪律 = 遵守、无明文 = 违反。同会话另有 workflow 侧 SPEC 确认+方案选择合并（L4270），不在本 repo，仅记录。

**修复**：`references/harmonybot-judge-config.md` 三处 + 头部版本注记——①A2 节两卡分离（授权卡独立成一次交互、答复落定后才可进入 A3；A3 选择卡及候选信息禁止与 A2 合并进同一次 question 调用；「减少交互往返」不构成合并理由）；②A2c 节同钉（确认卡与「否」分支后续选择卡分离，点「否」落定后才弹）；③D5 卡片边界一般化原则——凡后卡选项/语义/有效性依赖前卡答案必须分两次交互，question 一次多问仅限相互独立的问题（判据：任一答案不改变另一问的选项集合/语义/有效性，防过度矫正成永不批量）；④SKILL.md L68 尾部压缩纪律句 + frontmatter 2.4.2。

**验证**：新增 `tests/test_gate_question_discipline.py` 4 锚（A2/A2c/D5/SKILL 关键句逐字钉扎）+ `test_emulator_support.py` 版本锚 2.4.1→2.4.2。全量 **pipeline 252 passed + 17 subtests**（基线 248+17 零回归 + 新增 4）。

## v2.4.3 前置登录卡事件驱动化（2026-11-12）

> 起因 = RecipesOrigin 双会话（2026-11-12）实证：①11-21-30 会话——B01-r1 用例不含登录态（启动链+主页+隐私页），卡面自述「本批次不依赖登录态」仍无条件发卡（L7365）；B01-r1 末三态排序屏障 bm clean 抹掉登录态（L8409）使 B02 的卡 load-bearing（L15861）；修复轮 r2/r3 未发卡系漂移（references/regression.md 零字提登录，bot 按「流程没写的不做」跳过）；install -r 覆盖安装不破坏登录数据（L11183/L15790）。②12-31-36 会话——B02 无清数据动作、B03 登录态完好仍被发卡，用户进 app 验证「已登录」：冗余卡成本 = 打断 + 一次设备验证往返。用户裁决目标 = 最少「登录造成的断点」（卡片次数 + 登录返工轮数），完整版达理论下界：每次真实状态丢失恰好问一次（典型 6 批次任务 ~2-3 卡 vs 现行 ~10-12）。方案事实源：`未完成的方案/登录门提醒.md`（判定清单/锚点-重置模型/状态记录契约/双通道识别/回归覆盖/场景验收表）。

**指令（SKILL.md 2.4.2→2.4.3）**：前置登录卡纪律改写为事件驱动——发卡判定五步清单（①无登录态用例不发——登录态用例双通道识别：三态排序路由链登录门 ∨ 共享簇内容相位标注，任一命中；②拿不准/链断/记录缺失保守发（错误方向永远是多发，不是漏发）；③本工程首 run 发；④最近确认后有重置事件发——重置事件 = run 末清数据与卸载重装，install -r 覆盖安装不算重置；⑤其余同纪元不发，两个重置之间至多问一次）；多设备按 SN 各自判定、任一缺有效纪元发一张卡覆盖；卡面保持 v2.3.9 文案，因重置发卡时写明原因。登录状态记录落盘契约：每 run 收尾落 `login-choice.json`（实战既成文件名，11-21-30 会话 L7416 实证；旧扁平 `{"choice": ...}` 向后兼容），字段 card/reason/devices（按 SN 键控 choice 与 data_cleared_at_end），**未落盘不得收尾 run**；不发卡 run 同样落痕（否则回溯分不清合规跳过与记录漂移）；仅「已登录」答复建立确认锚点、「无需登录」不建锚；会话内用户明示已登录视同锚点（session_confirmed，不发卡——封堵分类重测后「怎么又问」缺口）；同 run 清数据恒作废本 run 确认（run 序即时间序）。`references/regression.md` 补「回归 run 的发卡判定与主流程同一份事件驱动清单」——消灭 r2/r3 型漂移；源 run 末清过数据且本轮含登录态用例必须发卡（不发则白跑一轮）；回归 run 收尾同落状态记录。仓外伴生（user-interaction-touchpoints.md / pipeline-flow.md）不随动（本版范围裁定，仅 pipeline 仓内）。

**验证**：新增 `tests/test_login_card_discipline.py` 4 锚（事件驱动门/重置事件/落盘契约/回归同规则关键句逐字钉扎）+ `test_emulator_support.py` 版本锚 2.4.2→2.4.3。全量 **256 passed + 17 subtests**（基线 252+17 零回归 + 新增 4）。

**推送后 review 补（2026-11-12，同版不另占版本号，先例 v2.3.8 推送前 review 加固）**：①「此后不再安排任何登录专项流程」句域澄清为「此后本 run 内不再安排任何登录专项流程」——原句在 v2.3.4 无条件发卡时代「此后」= run 内自明，但新文本中紧随跨 run 语句（任务清理旧产物 → 链断 → 新任务首 run 发卡）之后，run 内范围不再自明，可被误读为全局禁卡、以该句为不发卡找正当性——正是 r2/r3 型漂移的复现路径；锚点测试同步钉扎该句域。②「判定通过才发卡」改「判定结果为发卡时才发卡」（消除「判定通过」歧读）。

## v2.4.4 判定后固定去向纪律（2026-11-13）

> 起因 = RecipesOrigin 会话（2026-11-13T01-50-13）B05 实证：r1 判定 2 PASS + 2 FAIL + 1 skip 后直切修复（改 SettingsPage/MemberCenter 源码），r2 判定 UI-003 仍 FAIL 后再切修复——两轮 test-input.json 均绑 `isHealth=true`，却未跑 health_batch（UX检测）、未跑 report_builder（04 html）、未 read 进账本；对照组 B04-r1 同会话完整收尾（UX检测 + 04 + read round 1）。同规不同行证明「判定 fail 后先收尾再修复」时序未被钉住：bot 遵守了测试职责边界的「修复跨 run」半边（开新 run），跳过「完成本次 run」半边。磁盘实况：r1/r2 无 04-ux-report.html、无 health-phase.json、0 个 HEALTH 用例；r3/r4/r5 齐全。用户裁决：UX检测开关权只在 isHealth 字段（上游每 run 给定），不设任何「中间轮」豁免。

**指令（SKILL.md 2.4.3→2.4.4）**：阶段 3 节尾新增「判定后的固定去向（fail 不改道）」——判定终态（含 fail/skip/blocked）落盘后的下一步固定是阶段 4 → 阶段 5；`isHealth=true` 的 run 必跑 UX检测、报告必出，报告落盘前 run 不算终结；不得从判定直接转入修复（修改被测工程源码、筹备新 run 均算转入），修复只能发生在 run 终结之后；isHealth 契约对每个 run 独立生效，不得以「本 run 将被修复轮替代」为由跳过收尾。测试职责边界段两句收紧：「run 未终结不得切换执行修复」补终结定义（run 终结 = 阶段 5 报告产物落盘，判定完成不等于终结）；「完成本次 run（UX检测、报告产出）」补 isHealth 条件（`isHealth=true` 则 UX检测必跑、报告必出）。B05 r1/r2 缺失产物不回补（用户裁决 2026-11-13）。

**验证**：新增 `tests/test_run_finalization_discipline.py`（3 测试 8 断言逐字钉扎：固定去向与修复时序 / isHealth 每 run 独立 / 终结定义）+ `test_emulator_support.py` 版本锚 2.4.3→2.4.4。全量 **259 passed + 17 subtests**（基线 256+17 零回归 + 新增 3）。

## v2.4.5 三色卡统一形式：适配内容口径句（2026-11-13）

> 起因 = shopTestSkill_2 会话 run `run-20261112-221500` 实测质询：`HEALTH-dd8bf9feee3d2d33` 判定失败（UX-H-03 硬失败 + UX-H-01 建议修改级，03 `fail_cases=1`），总览「通过 / 问题 / 跳过（测试用例）」卡却显示 2/0/0——机制为 v2.2.143 主口径按 ADAPT 用例分账（HEALTH 用例不入，设计如此非计算 bug），但只看卡片易误读「本轮零问题」，且副行混口径（用例三色 + 检测项对照同卡）。用户裁决链（2026-11-13，三轮收窄）：①主卡片设计保持、只改副行口径；②对照行整行撤除、副行只留一句口径说明；③统一形式不分健康/非健康（原「非健康不动」作废），通过率取用例维度主口径——「一条用例错一项即该用例挂，10 条挂 1 条 = 90%」，不需要项级语义。

**落点（report_builder.py）**：三色卡两种模式统一为「通过 / 问题 / 跳过（适配内容用例）」标题 + 三色 + 单句副行「适配内容通过率 {clc pass_rate}% · UX检测不计入，单独卡片呈现」——用例维度主口径同源同句（健康模式仅 ADAPT 用例、非健康全部用例即全部 ADAPT）；指向句两态皆成立（「UX检测问题用例」卡两种模式本就渲染，非健康显示 0）。旧副行整体退役：拆分行（UX判定未通过/执行失败或受阻）与检测项对照行（含检测项率尾数）——逐用例归因在「执行结果」表、形态错误明细在「执行与判定异常」分节，无信息损失。死代码清理：`case_card_k1/k2`、`case_uxfail_n/case_execfail_n`、`item_pass_rate`、`_fail_detail`、`passed/failed/skipped` 项级聚合、`public_skipped/judged_total` 兜底分母（对照行与 03 项率兜底路径整体消亡；03 顶层 `pass_rate` 照常落盘、不再进 04 展示——两仓 llm_judge 均不改）。SKILL.md 报告描述段「检测项对照行」提及同步摘除。

**验证**：`tests/test_case_level_metrics.py` 随动——三色卡标题锚（适配内容用例）、口径句双模式锚（非健康 50.0% fixture + 健康 100.0% fixture）、拆分行/对照行退场 assertNotIn；`test_fallback_item_rate_excludes_advisory_denominator` 前提随对照行消亡重命名为 `test_advisory_only_case_passes_card_case_rate`（保留 v2.3.8 行为锚：仅含建议项用例归通过、不拖累卡片用例率 2/2=100.0%）；`test_emulator_support.py` 版本锚 2.4.4→2.4.5。全量 **259 passed + 17 subtests**（与 v2.4.4 基线同数，零回归）。真实数据复核：shopTestSkill_2 run 副本 A（健康模式：2 ADAPT + 2 HEALTH）与 B（剥离 HEALTH 的纯 ADAPT）以真 builder 重跑，两种模式三色卡逐字一致（2/0/0 + 100.0%），健康横幅与「UX检测问题用例=1」卡旁路信息完整保留。

## v2.4.6 单候选确认卡与禁用知情提示（2026-11-16）

> 起因 = 单模型场景协议化裁决（2026-11-16 用户裁决）：现行协议两处单候选免询问直填（A3 首次组装 1 候选 → 默认填充+报告；A3r 1 候选≠XX → 默认填充直接换用+报告）剥夺了用户对唯一选项的确认权；连带发现 A2c 续用场景信息不对称——config 指向的模型已被平台禁用时，A2c 卡面不可见（`--status` 只读 config.yaml）、点「是」照跑（密钥解析有意忽略 enabled），禁用意图被无声违背。方案留存：`C:\Users\Lenovo\.opencode\plan\方案4-单模型判定配置交互收紧.md`。

**落点（协议 + 触点 + 两脚本）**：
- **卡 1（单候选确认卡，A3 首次组装恰好 1 候选）**：「检测到唯一可用多模态模型 XX…是否使用 XX 进行多模判定？」——是 → `--write`（不带 `--model`，默认填充即 XX）→ 报告组装 → 续跑，点选即视为本会话已确认；否 → 自然语言挂起（D5）。与 A2 授权卡两卡分离。
- **卡 2（换用确认卡，A3r 1 候选 ≠ XX）**：二值+原因行「当前判定模型 XX 已不可用（原因行）…是否换用 YY？」——结构保证：1≠XX 触发时 XX 必不在候选池（在池则 ≥2 走选择卡），否分支无「回 XX」中间态；原因行取材两层六方面（配置对象层：被删/改名/base_url 变更；协议过滤层：禁用/排除表命中/名单除名），无 key 与判定中 400 不属此列（XX 仍在池，走选择卡或 1=XX）。否 → 自然语言挂起，config 原样留盘不动。
- **C（禁用知情提示，非阻断非确认）**：`assemble_judge_config.py` resolve-check 成功 payload 于指针形态新增 `model_enabled` 信息字段（disabled 仍 rc=0——知情不阻断，密钥解析纪律与退出码语义不变；inline/失败路径不带）；`generate_cases.py` 段二成功路径（现状 payload 被吞：capture_output 仅失败时转发）解析 payload，`model_enabled is False` 时 stderr 多一行「[config] 提示：当前判定模型在平台配置中处于禁用状态（不影响判定执行）；如需换模型可随时提出。」，true/缺字段输出与旧版逐字节一致；agent 同会话首次转述、后续静默，用户可当场开口换模；`--exec-with-key` 包装器保持透明零输出。
- **措辞统一（v2.4.6 随动）**：A2c 否→A「候选为 0 或仅剩 XX → 告知实情，只剩 B 一条路」与 A3r 未变化确认卡统一——仅剩 XX 即未变化确认卡（「告知实情」的实现），仍点否 → 挂起可恢复（= B 停止语义）；D5 决策类清单补单候选确认卡；场景速查表加两行。
- **明确不动**：XX 活着的否分支三段卡序（A2c → A/B 后续选择卡 → 模型选择卡）、未变化确认卡、`--write` 默认填充脚本能力（agent 侧协议变更而非脚本能力变更）、E 表补行（k3 型）继续挂账——其单候选处置已按本版对齐为换用确认卡。

**验证**：`test_assemble_judge_config.py` 新增 2 案（disabled → rc=0 且 payload `model_enabled:false`；enabled → `:true`）+ inline 无字段断言；`test_generate_cases_config_gate.py` 新增 opencode-bundle/vscode token 沙箱 helper + 2 案（段二成功 + disabled → rc=0 照常生成 + stderr 提示行；enabled → 无提示行零噪音）+ inline 无提示断言；`tests/test_single_candidate_cards.py` 协议锚点 4 条（卡 1/卡 2/C/措辞统一关键句逐字钉扎，推送前 review 补——句子+锚点成对套路）。全量 **267 passed + 17 subtests**（基线 259+17 零回归 + 新增 8）；`test_emulator_support.py` 版本锚 2.4.5→2.4.6。

## v2.4.7 pass 即终态（方案5·①，成对同批 ux-judge 2.2.16 定量判据硬判）（2026-11-16）

> 起因 = CaseAdaptiveLayoutStretch5 会话（2026-11-16T06-32-06）实证：轮 1 判定 10 PASS + 4 skip（lg 无设备）零 FAIL，执行侧从 **pass 用例** reason 的数据（签到/秒杀卡 sm 390/555 差 42%、md 955/1120 差 15%）认定「本批修改引入的视觉回归」，自主改源码（Flex→Row + layoutWeight）并显式 `--case-ids` 复验 pass 用例发起轮 2——用户裁决（2026-11-16）：pass 后又修第二轮，用户对检测能力的信任受损；pass 的语义必须唯一——「有问题第一轮就 fail；pass 就是没问题」两句都要成立。同会话 bot 悬置提问（「判 pass 即可接受吗」）由本裁决完结。修复触发无明文 = 自由裁量（同 B05「无明文 = 违反」铁律结构）；脚本层自动收窄（fail 用例）被显式 `--case-ids` 绕过——现行 regression.md「需要复验非失败用例时用」明文祝福了该绕过（review F3 取证）。方案留存：`C:\Users\Lenovo\.opencode\plan\方案5-pass即终态与定量判据硬判.md`。

**落点（SKILL.md + regression.md + prepare_regression.py）**：
- **SKILL.md「pass 即终态（v2.4.7）」**（测试职责边界节）：修复循环（改被测工程源码 + 筹备复验 run）的发起依据是且仅是本轮判定终态为 **fail** 的用例（含其检查项）；pass 用例证据与检查项意图不符的数据不得据以自主发起修复、修改源码或发起复验 run——pass 的判定结果优先于对其证据的再解读；pass 证据与定量措辞的矛盾不构成修复触发，材料经会话复盘归档按 ux-judge `references/prompt-maintenance.md` 评估提示词/判据修订（判定器放行缺陷或措辞定性不明两类成因皆可能）；用户显式指令对 pass 用例复验或修复的（含补测、换证、用户认定缺陷）按指令执行——**用户裁决优先于本条**，注明系用户指令（review F1：目的不做门槛，不架空用户主权）。
- **regression.md 选择规则改写**（review F3：原「绕过失败收窄——需要复验非失败用例时用」与新增纪律矛盾并排，**改写而非追加**）：`--case-ids` 用途白名单——修复改动可合理影响的同 Issue 兄弟用例（含此前 pass 者，修复影响面复验，review F2a：md fail 修复殃及 sm 兄弟用例时必须可复验）、skip 用例补测（review F2b：lg 补测是记载的收口路径）、用户指令定向复验；纯 pass 证据不得作为修复触发（互指 SKILL「pass 即终态」）。
- **prepare_regression.py 中性提示（review F7，脚本层保险）**：显式 `--case-ids` 含源 run 非 fail 用例时打一行 stderr 中性提示（不阻断——白名单用途皆合法，堵的是 pass 证据疑点当修复触发的绕行路径）；纯 fail 显式指定与自动收窄路径零输出。
- **明确不做**：不动脚本自动收窄逻辑（已正确）；pass 证据疑点不落 run 产物/报告附注（报告出现「pass 但有疑点」= 换形式自我否定 pass，升级素材经会话复盘链进维护侧账本）；不动 rejudge/audit 代码（「语义宽容」不可机械探测，verdict 硬判入提示词是正确层位——ux-judge 2.2.16 同批）。

**验证**：`test_run_finalization_discipline.py` 新增 2 锚（pass 即终态全关键句 + 用户裁决优先；regression.md 白名单句族）+ docstring 补本案起因；`test_prepare_regression.py` 新增 1 案（非 fail 显式指定 → stderr 中性提示且照常准备不阻断；纯 fail 指定与自动收窄 → 零提示噪音）；版本锚 2.4.6→2.4.7（SKILL.md frontmatter + test_emulator_support）。全量 **270 passed + 17 subtests**（基线 267+17 零回归 + 新增 3）。成对同批闭环：ux-judge 2.2.16 让该 fail 的第一轮就 fail——只封死不收紧 = 掩盖真实缺陷（15% 不等宽对被测工程是真实视觉回归），成对才自洽。

## v2.4.8 decisions.json v4 适配（schema 门 + pages 契约）（2026-11-17）

> 起因 = 测试团队交接《decisions.json 变更说明》（基线 4851e5e）：schema v3→v4——Issue 层 `page`/`affectedPages` 删除、改必填 `pages` 数组（1–3 个不重复页面），「一个 Issue 可以涉及多个页面，每个页面都必须验收」，且不兼容旧版本。影响扫描实证：全仓唯一硬消费点 = `generate_cases.py` 用例 page 来源——v4 删字段后自动落路由 `targetPage` 回退，语义恰与交接 §3.2（verification.routeId → 路由 targetPage）一致，代码零改不坏；其余模块（annotate/coverage/regression/report/health/test_input）全部消费 verification 或用例级字段（`Case.page` 保留），零改动。真正的缺口是两个「静默坏」：① v3/v4 混跑不报错（无 schema 门）② 声明页无路由映射时静默少生成用例，验收时「未验证」且查不出成因——本版把两者变为生成期明确报错（fail-loud 铁律）。方案留存：`C:\Users\Lenovo\.opencode\plan\decisions-v4-适配方案.md`。

**落点（generate_cases.py + fixture + 测试 + 联调样例）**：
- **schema 门（`validate_inputs` 顶部）**：`schemaVersion` 必须为 `4`；v3、缺键、类型不对一律 ValueError 带当前值与迁移指引。单点收口于 `validate_inputs`——CLI 路（main 直接调）与 manifest 路（test_input 探测成功后同经 main 调 validate_inputs）双入口全覆盖；有意不加在 `test_input.py`：其「缺失或不正确一律视为没有」的优雅回退语义会把 v3 decisions 误报成「无 manifest 且缺 --decisions」的噪音，真实门在消费点更响更准。
- **pages 形状校验（issue 级，随所选 Issue）**：必填数组、1–3 项、非空字符串、不重复——照抄交接契约。
- **pages 覆盖校验（计划解析之后）**：交接 §3.2「每个声明页面至少一个用例」——`pages` 每页必须能由某条 routeId 映射（路由 `targetPage`）到达，缺映射即 decisions 侧自相矛盾，生成期 ValueError 指明 issueId+页面。放在计划解析后 = verification 与 fallback 两路同规（无 verification 的回退 Issue 只能从 issue 级 routeId 覆盖一页，声明双页同样拦截）；路由缺失仍由 missing 汇总先报，既有报错次序不变（`test_missing_route_rejected` 零改动通过即为实证）。
- **case.page 口径钉死（注释，代码零改）**：v4 起 Issue 层 page/affectedPages 已删除，case.page 唯一来源 = 路由 `targetPage`（缺 targetPage 退回 routeId）；issue.page 分支防御性保留——schema 门已拒 v3，正常路径不可达。v3 的「issue.page 可覆盖路由」语义随字段删除消失。
- **fixture v4 化**：`tests/fixtures/recipes/decisions.json` schemaVersion 3→4，每 issue `page`+`affectedPages` → `pages`（原位替换，往返 dumps 逐字节稳定保证最小 diff）。B06-UI-001（浏览历史+我的收藏）与 B07-UI-004（条款+隐私详情）天然双页——verification 两条 routeId 各映射一页，结构/计数零变化（expected.json 68 例未动）；`test_breakpoint_declaration.py` 内联文档经 `routes()`/`decisions()` 两个 helper 升 v4（补 targetPage / schemaVersion+pages），40+ 调用点零触碰。
- **联调样例**：新增 `references/decisions-v4-sample.json`——交接 §2 最小示例具体化（公共弹窗双页 Issue，R-HOME/R-PROFILE 两条验收），交 workflow 做真实输出联调；样例本身被回归钉住（过 schema 门 + 双页各有用例），交付物不随代码演进漂移。

**验证**：新增 `tests/test_decisions_v4.py` 9 案——v3/缺键/字符串值 subTest×3 + 进程内 main() CLI rc=1+stderr（同 test_test_input_gate 门测试惯例，规避子进程控制台编码）；pages 形状七违例 subTest；v4 残留旧字段拒绝 subTest×2（review 修正补）；声明页无映射拒绝（verification 路 + fallback 双页案——review 修正位）；fixture 全量「每声明页 ≥1 用例」+「case.page=targetPage」29 Issue subTest 实证；annotate v4 round-trip（schemaVersion 透传、pages 原样、旧字段不回流）；样例文档过门双页覆盖。全量 **279 passed + 87 subtests**（基线 270+17 零回归 + 新增 9 案 70 subtests）；版本锚 2.4.7→2.4.8（SKILL.md frontmatter + test_emulator_support）。
- **Review 修正（2026-11-17 推送前 agent 代 review，同版不另占版本号，先例 v2.3.8/v2.4.3/v2.4.6 推送前 review 加固）**：①**v4 残留字段门**——初版 schema 门只校验 schemaVersion，`schemaVersion=4` 而 Issue 层仍带 page/affectedPages 的文档会静默放行，用例 page 的防御性回退分支（issue.page 优先于路由 targetPage）将复活 v3 覆盖语义——正是交接指出的转换陷阱；补 per-issue 残留键拒绝（「v4 已删除字段」ValueError 带迁移指引）+ case.page 注释改「schema 门 + 残留字段门双重封死，正常路径不可达」+ 2 subTest 回归。②fixture README 预存计数失真顺手修正：「69 例：SM 21、MD 17、LG 31」与 expected.json（68 例：SM 21、MD 16、LG 31）矛盾——v2.3.2 时代 expected 更新后 README 未跟（非本批引入），按 expected.json 为准。③fixture 转换无损证明：review 脚本逐 issue 比对 git HEAD 版与工作区版（键序一致、pages 严格等于 page+affectedPages 保序去重、其余字段含 verification 深度相等），29/29 通过。

## v2.4.9 A2c 卡面事故加固（卡面逐字纪律 + 概要句补全）（2026-11-17）

> 起因 = CaseAdaptiveLayoutStretch6 会话（2026-11-17T12-51-13）实证：A2c 确认卡选项被自造为「是，使用该模型判定」/「取消判定」（协议逐字 = 「是，继续使用 XX」/「否」），用户点「否」被直接按停止分支收口（13 条验收误写 `multimodal_declined_by_user` + D-MULTIMODAL-CANCELLED 决策）——协议明定的「否 → 后续选择卡（A. 换个模型 / B. 停止测试）」被整体跳过；bot 被质疑后读协议全文，行为立即正确（协议本体无缺陷）。三层根因：① bot 未读协议全文凭概要即兴（直接原因）② SKILL.md A2c 概要句只写「是」分支、「否」分支零字（本仓结构性缺口——B05「无明文 = 违反」同型）③ workflow 侧 verification.md decline 条款未区分「拒绝当前模型」≠「拒绝多模态测试」（转达件，不在我仓）。方案留存：`C:\Users\Lenovo\.opencode\plan\卡面加固-v2.4.9-方案.md`。

**落点（SKILL.md + 协议 + 锚点测试）**：
- **SKILL.md 概要句补全**（规则钉在 bot 决策瞬间在场位置）：A2c 概要补问句全文与选项逐字（「是，继续使用 XX」/「否」）+「否」分支存在性（→ 后续选择卡「A. 换个模型 / B. 停止测试」，卡面与分支以协议为准）；同段 A2 授权卡概要补「不同意 → 硬停：不建 run」。
- **协议卡面补齐**：A2c 否分支新增后续选择卡逐字卡面（原只有分支描述、无问句文案）；N 候选选择卡新增逐字问句（原只有中性呈现纪律）；A3r ≥2 候选处标注卡面同 A3 选择卡。
- **卡面逐字纪律（D5 节新增）**：协议给出【卡片】卡面的卡，问句与选项标签逐字照抄——不得改写措辞、不得增删选项描述、不得附加协议外语义；选项语义不得预绑分支结果，分支走向由下一张卡落定。
- **明确不做**：既有六张卡面（A2/A2c/单候选/换用/未变化）与场景速查表零改动——实证协议本体无缺陷；脚本零改动；k3 型「判定中 400」原因行与 E4 死角维持 v2.4.6 挂账另案。
- **workflow 转达件**：verification.md decline 条款建议加限定——仅 B 停止分支或明示不做多模态测试适用，A2c「否」≠ decline（联调时转达 workflow 团队）。

**验证**：`test_gate_question_discipline.py` 新增 5 锚（SKILL 概要否分支句含「不同意 → 硬停」+ 缺失路径按候选数交互句 + 后续选择卡逐字卡面 + 选择卡逐字问句 + 卡面逐字纪律），docstring 增补 v2.4.9 起因；版本锚 2.4.8→2.4.9（SKILL.md frontmatter + test_emulator_support）。全量 **284 passed + 87 subtests**（基线 279+87 零回归 + 新增 5）。

- **Review 修正（2026-11-17 推送前 agent 代 review，同版不另占版本号，先例 v2.3.8/v2.4.3/v2.4.6/v2.4.8）**：①**协议标题版本链补「卡面逐字纪律 v2.4.9」**——v2.4.6 里程碑进标题链的先例，防文档头与正文版本脱钩。②**缺失路径概要句补 A3 候选数交互**——初版只补 A2c「否」分支，SKILL 缺失路径「A1 自证 + A2 授权卡 → 纯名单匹配 → 写」仍把 0/1/N 候选交互压缩消失，bot 凭概要可跳过单候选确认卡/选择卡直写 config（与事故同型缺口：概要空白 = bot 即兴）；补「按候选数交互（0 → 自然语言暂停、提示配置后回复继续；1 → 单候选确认卡；N → 选择卡——卡面逐字以协议 A3 节为准）」+ 新锚 `test_skill_missing_path_cards_summary`。③**锚点补钉要害句**——逐字纪律核心「不得预绑分支结果」（正是「取消判定」事故的语义要害）、「不得增删选项描述」与 SKILL「不得改写选项文案」未入锚，补钉防未来编辑静默丢要害。全量复核 **284 passed + 87 subtests**。

## v2.5.0 UX 修复复验模式（2026-11-18）

> 需求来源 = workflow 定型功能「UX 规范检测/UX 修复验证」（references/verification-ux.md，ux_sync.py 逐行核对）：UX检测发现按页落账 decisions `uxIssues` → 用户选择修复 → 每批最多 3 轮 UX 修复验证（`test-backend begin/read --ux-repair`）。复验轮 workflow 传 `uxIssueIds`（不传 issueIds/isHealth）调 pipeline 验证——本仓此前无此通道：issue 门只认 issueIds，UX 复验输入会被当「issueIds 缺失」回退 CLI 现状路 = 静默跑成全量适配（且复验轮无 ADAPT 用例可跑）。成对同批 ux-judge 2.2.17（建议级条目传播——复验轮 advisory 过滤依赖）。

**落点（双仓 15 文件 + 测试）**：
- **assets/hypium/test_input.py**：新增 `load_ux_test_input` UX 门——schema 正确且 `uxIssueIds` 在场才接管（不可解析/schema 错/无键 → (None, None) 归 issue 门，回退语义不变）；接管后失败一律硬失败（区别 issue 门「视为没有」）：互斥（issueIds/isHealth 必须缺席）、非空不重复、地址解析、`uxIssues` 命中、**单批次校验**（batchId 唯一且为非空字符串，review F6——workflow 按批次登记，跨批次会把别批页面洗进本轮验证结果）。
- **assets/hypium/generate_cases.py**：`main` UX 门分支（失败 exit 1 零写入，不回退现状路）+ `compile_ux_repair` 独立分路（不读外层 issues、不展开断点、不走 validate_cases）——每条 uxIssue × 每个目标形态一例，caseId = `UXR-<uxIssueId>-<form>`（确定性，workflow 证据 ID E-UX-VERIFY-<uxIssueId>-<form>-<checkId> 依赖其稳定）；检测项 = **本轮采证可证据化的 UX-H 全集**（`mounted_health_items` 与常规 UX检测同一 evidenceRequirements 挂载闸，review F1；采证计划三固定点 page-top/view-2/view-bottom 只覆盖 page_top/page_views，键盘/弹窗/同区滚动对不在计划内——UX-H-02/04/05 不挂载，非字面全量；UX-H-01..06 必须齐全，防部署残缺静默少检）；路由解析优先链（uxIssue.verification routeId → 同批按页反查 → 全表按页反查，全部要求 targetPage == 页面锚——workflow _row_page 按 plan.routeId → 路由 targetPage 归页）；`issueIds: []` 显式空、无 issueId/chainSource（workflow reader UX 桶只要求 ⊆ 外层本批 Issue，adapt 桶才要求非空）；`healthEvidenceSet` 仅占位 `{"sourceCaseIds": []}` **无 schema 键**（review F4 红线——防被 run 内补充健康挂载 health_cases 按 schema 键认领；workflow form 判定链 sourceCaseIds[0] 断点 → case.json form 回退生效）；形态无可用设备 → ADAPT 同款 unavailable 占位（blocked → not_verified → uxIssue 保持未闭环，不伪造通过）；`write_bundle` 桶归属改为与 report_builder 同口径（healthEvidenceSet 在场入 uxHealthTestCases——review 实施期发现：原无条件全装 adaptTestCases 桶，workflow UX 通道按桶消费、错桶 = 整体失明，ADAPT 用例无该键零变化）；stdout `uxRepair:true`，02 记 testInput（mode=ux-repair）。
- **assets/hypium/report_builder.py**：C1 `run-state.json` 写入方（`run_state` = completed/interrupted，值域与 workflow read_run 校验集对齐）——此前全仓无写入方，Stretch7「run 2 全绿仍起 run 3」实证会话侧手写把未完成 run 误标 finished；collect 幂等，增量收尾重写当前真实状态。C2 零 ADAPT 分区容差经查**结构性成立零代码**：UX 复验用例无 supplementaryHealth 标记 → partition 不分流 → 不触发 adapt_summary/pass_rate 重写——测试钉行为防回归。
- **SKILL.md**：frontmatter 2.5.0；绑定输入契约段补 UX 复验轮段（门语义 + 生成分路 + F4 占位 + 路由链 + unavailable 语义）；阶段 4 补「UX 复验轮执行」块（不运行 health_batch、02 uxHealthTestCases 桶即全部用例、阶段 3 同款判定；采证纪律：每 run 现写脚本不复用 / 截图一律新采（旧截图 = 作假）/ 三固定点含 page-top 先于滚动 / routeId steps 导航）；阶段 5 补 run-state.json 维护纪律（脚本维护、增量重写、不得手改伪造完成）。
- **明确不做**：常规 UX检测（health_batch 补充健康）通道零改动；prepare_regression 复验复用通道零触碰；`uxIssueIds` 不进 issue 模式 manifest；CLI 现状路（无绑定输入）行为零变化。
- **测试**：新增 `tests/test_ux_repair_mode.py` 20 案（用例形状/确定性/挂载全集/路由链/校验门/结果形状 7 + UX 门透传/互斥/非法 id/跨批次 F6/非法 batchId/缺 uxIssues 7 + main 流程、硬失败零写入、--issue-ids 拒绝 3 + C1/C2/04 零 ADAPT 渲染 2 + annotate 透传 F2 1）；版本锚 2.4.9→2.5.0（test_emulator_support）。

**验证**：全量 **304 passed + 87 subtests**（基线 284+87 零回归 + 新增 20）。04 零 ADAPT 渲染实证通过（实施期验证项——build_report 空 adaptTestCases 桶不崩，复验轮照常出 04）。端到端联调依赖 workflow 侧三缺口（read_run 三字段转发 / 复验回写覆盖核算 / verification.md decline 限定句——转达件见桌面《UX复验-开发侧修改清单》）；advisory 复验语义（每轮重测、条目级过滤、全 advisory = 通过不耗轮次）链路现状断在 workflow reader，修通后整链生效。方案留存：`C:\Users\Lenovo\.opencode\plan\UX复验模式-v2.5.0-方案.md`。

- **补漏（2026-11-19 推送后 review，同版不另占号，先例 v2.3.10/0c917da）**：README 输入模式段与问题回归节补 UX 修复复验（`uxIssueIds`）通道句——第三输入形态此前只在 SKILL.md 操作契约层，README 摘要层缺失。


## v2.5.1 多模模型名单增补（2026-11-18）

> 需求：`multimodal-models.json` 检索基准停在 2026-10-30，市面新多模模型未收录 → 用户平台有货但选不了（纯名单匹配 D-F 裁决下 not_listed 即不可选，运行时无探针兜底）。2026-11-18 检索全量增补，全部官方级证据，置信低不进收录表（仍待核实不收：qwen4 非 Max 变体、LongCat-2.0、MiMo-V2.5、Inkling gen-1、InternVL 4）。

**落点**：
- **assets/verification/multimodal-models.json**：收录新增 **+10 条**（qwen4-max、deepseek-v4.1、Hy4、step-3、gemma-4、minimax-m3、longcat-2.5、nemotron-vl、inkling-2、mimo-v2.6，窄 patterns 防同族纯文本变体误命中——glm-5.3 教训）；收录增改 6 处（doubao-seed-2.1 补方舟连字符形 patterns、kimi-k3 examples 补 k3.1-pro、kimi-k2.6 条目扩 kimi-k2.7-code*、gemma-3 note 挂账销案指向 gemma-4、deepseek-v4-flash-vision-exp note 已下线条目保留兼容、hunyuan-vision note 指向 Hy4）+ 文件头 purpose/notes 同步；排除增改 4 处（zhipu 条目并 glm-5.2——官方 docs 归 text 线 + HF 基座 no vision 三源互证、早前「多模态」系讹传澄清；tencent 条目并 hy3——Hy4「首次引入视觉」反证；deepseek 补 v4-1 横杠形防御 unless；kimi 补 kimi-k2.7-code* unless）；`updated` 升 2026-11-18，收录 49→59 条、排除条目 14 条不变（四处全是原条目增改）。
- **tests/test_assemble_judge_config.py**：+2 钉（20 模型三态批量断言 + qwen4-max-preview 全链路 `--write`）。实施期测试钉抓出两处自纠：kimi-k2.7-code 横杠形原不命中任何条目（须收录 patterns 增补，仅排除 unless 不够）；deepseek-v4-1 横杠形 unless 只免死不进候选（收录侧还须自己命中）。

**验证**：全量 **306 passed + 87 subtests**（v2.5.0 基线 304+87 零回归 + 新增 2）。机制讨论存档：canary 硬闸 + 全弹标注机制方案用户暂搁置（不阻塞）；flint/beam/big-pickle/iceman 为免费池文本/未知模型维持不收。

- **补漏（2026-11-19 推送后 review，同版不另占号，先例 v2.3.10/0c917da）**：`references/harmonybot-judge-config.md` 名单维护节例句随动——「置信低不收录」例句仍举 deepseek-v4.1/gemma-4（v2.5.1 已核实登记），改为指向仍待核实清单，与名单 `notes` 同步。


## v2.5.2 pageIdentity 页面身份全链 A+B+C（2026-11-19）

> 需求（harmonybot 会话 2026-11-19T02-48-43 实证，样例工程 run-20261119-103130）：7/7 判定 pass 回写仍被拦「测试用例 page/pageIdentity 与 routeId 的目标页不一致」整批 not_verified，agent 三轮手工补数据才放行。根因三层：ADAPT 生成路径不产键（仅 v2.5.0 UXR 复验路径产）+ 契约靠 agent 采证期自觉补写（SKILL 一句 prose，实战漏填）+ pipeline 全链静默容忍（判定/报告零引用 pageIdentity，health_cases 防御读空）。workflow 读取器硬校验：page 与 pageIdentity.sourcePath 皆 == 冻结路由 targetPage、02 模板与 case.json 实例一致——漏填即整批 not_verified，错误暴露在最贵的回写侧。

**落点（A+B+C 全量）**：
- **A 生成侧落键**（generate_cases.py）：ADAPT case 构造新增 `pageIdentity=dict(sourcePath=targetPage, state="")`（state 弃权固定空串，页面身份 pipeline 全权，采证/判定不得增删改）；`write_bundle` 同源落 02 与 case.json → 读取器 G1（绑定）/G2（模板+实例双过）/G3（漂移比整个 dict）出厂即过；unavailable 占位同一构造自动带身份；HEALTH 用例经 health_cases `if k in case` 拷贝继承；UXR 路径 v2.5.0 已有同款写法不动。
- **B 门禁前移**（report_builder.py）：新增 `validate_page_binding(root, case_defs)` 复刻读取器 G1/G2（路由可解析、page == pageIdentity.sourcePath == route.targetPage、路由缺 targetPage 同拦），插在 collect_run_report 落盘区之前——违规硬报错，02/03/run-state 零写入，错误暴露在阶段 4/5 而非回写侧；HEALTH（无 routeId）豁免；compilation-source 缺省（历史 run / 夹具）跳过；存量兼容：pageIdentity 全员缺席 = 前代生成跳过门禁（历史 run 照旧重渲染，读取器回写侧行为同 v2.5.2 前），一例在场即严格校验全员（半修补态漏补者现形）。
- **C 投影加宽**（generate_cases.py）：coverage-requirements targets 补 `checkKey/checkId/routeId/targetPage` 四字段（pipeline_sync.refresh_verification 关联匹配要的正是这四个，缺任一即「缺少逐页覆盖目标」整批 not_verified）；新增 `verification_check_key` = 读取器公式快照（test_backend.verification_key：全长 sha256、dict{checkId,check,routeId,targetPage}、sort_keys、ensure_ascii=False），与内部 12 位截断 checkKey（detectionItems/覆盖计划用）显式分立不得复用——上游公式若变，公式快照钉先红。
- **SKILL.md**：阶段 3 契约句改写（生成期按路由 targetPage 自动落键、采证与判定一律不得增删改、读取器双等要求、report_builder 门禁落盘前硬拦截）；frontmatter 2.5.2。
- **测试**：新增 `tests/test_page_identity_binding.py` 8 案（A×2：ADAPT 全用例含 unavailable 出厂带身份 / 02 模板与 case.json 同源全等；B×5：正常过 / 改坏 sourcePath 硬拦零写入 / 路由摘 targetPage 硬拦 / 无 compilation-source 跳过 / 存量全员缺席跳过 + 一例在场即严格；C×1：targets 四字段 + checkKey 公式快照 64 位全长钉）。

**验证**：全量 **314 passed + 291 subtests**（v2.5.1 基线 306+87 零回归 + 新增 8；subtests 87→291 为 A×2 逐用例、C 逐 target 的 subTest 放大）。深度 review（基准 = workflow 定型代码逐字节核对）：公式逐字节一致、G1 镜像报错更友好（读取器裸 KeyError vs 门禁可读错误）、G3 由 collect 末尾 02 镜像重写天然覆盖、L467 plan.targetPage 回声天然成立、UXR 全链出厂带身份、回归流安全（prepare_regression 不拷 compilation-source → 门禁自动跳过）、「零写入」口径 = 02/03/run-state（result.json 幂等回填系 v2.2.143 既有语义）；review 抓出并修复存量 run 重渲染误杀（半修补态严格模式——同版加固先例 v2.3.8/v2.4.3/v2.4.6/v2.4.8 不另占号）。


## v2.5.3 A2c 授权卡弹出时点纪律（2026-11-20）

> 背景：harmonybot 会话 2026-11-19T11-25-35 实证——`--status` 在 Case 生成前（step 41）即返回模型名，A2c 确认卡被拖到采证之后、判定之前（step 107）才弹。现行文本只写「首次判定前」（截止点）无触发点，bot 合法顺延（其推理：判定发生在阶段 3，只要在阶段 3 命令执行前完成授权即可）。结局无损（用户点「是」，两用例 PASS），定位为**交互质量加固**而非缺陷修复（用户裁决 2026-11-20：修）。成本账：是分支收益 = 卡弹在用户在场时刻；否分支收益 = 配置链路开工前理清（证据本就模型无关可复用）；死跑分支成本 = 多付一次点击。净收益为正。

**变更**：
- `references/harmonybot-judge-config.md`：A0 节新增「A2c 弹出时点纪律」段——A0 在本会话进入流程、首次需要判定配置信息时执行（首轮即 Case 生成前的配置状态核对，**不得拖到判定前才查**）；返回 `config_exists:true` 且 `model_name` 非空且本会话本工程尚未确认 → **立即弹 A2c 确认卡，返回与弹卡之间零插入**（Case 生成、采证等模型无关工作一律不得先行）；「首次判定前」是最晚截止点不是顺延理由；含三重代价实证与起因会话引用。接续任务行同步（A0 返回模型名后立即弹，时点纪律同 A0 节）。
- `SKILL.md`：A2c 概要句后插弹出时点压缩句（bot 在场位置可见）；frontmatter 2.5.3。
- `tests/test_gate_question_discipline.py`：新增 `test_a2c_immediate_pop_timing` 锚（协议 4 断言：立即弹 A2c 确认卡 / 返回与弹卡之间零插入 / 最晚截止点 / 不得拖到判定前才查 + SKILL 2 断言：零插入 / 最晚截止点）；`tests/test_emulator_support.py` L366 版本钉随动 2.5.2→2.5.3。

**已知残留（范围外，另案观察）**：A1+A2 授权组装链（config 缺失场景）无时点规则——无实证不立规矩。

**验证**：全量 **315 passed + 291 subtests**（基线 314+291 零回归 + 新增 1 锚）。


## v2.5.4 UX 复验断点级绑定（2026-11-20）

> 背景：harmonybot 会话 2026-11-19T12-33-00 实证（工程 sample_ux_problem_5，批次 B01）——UX 检测在折叠屏 Pura X Max 展开横屏（lg 档）检出 B01-UX-001（底部边缘裁切），workflow 落账按断点映射 lg→tablet 记为 tablet 形态；UX 复验轮按**设备形态**绑定（form_pool 建池），池中无平板 → UXR-B01-UX-001-tablet 出生即 unavailable。不对称：**检出问题的设备永远无法复验自己检出的问题**（检测轮 ADAPT 按断点覆盖分配，foldable@lg 本可承接 tablet 目标）。用户裁决（2026-11-20）：与 ADAPT 同口径——targetForms 直译断点，按连接设备可达断点分配，不管连接的是什么设备。

**变更**：
- `assets/hypium/generate_cases.py`：`compile_ux_repair` 设备绑定从 form_pool（形态建池）改为断点级——`expand_declared_breakpoints` 直译（家族态表同 ADAPT：tablet→lg / foldable→md / phone→sm），每断点一个 target 经 `issue_coverage.allocate` 在授权设备里找可达载体（真机优先、同设备多断点归并、姿态取自设备 states）；命中用例带 `deviceState`（orientation/foldState，ADAPT case 同款通道）；无可达断点 → unavailable 占位（reason 换「无可达 X 断点」口径，防伪造红线不变）；coverage 补 `requestedBreakpoints`。
- `SKILL.md`：UX 修复复验轮段补断点级绑定句；frontmatter 2.5.4。
- `tests/test_ux_repair_mode.py`：新增断点级绑定锚（tablet 问题 + 仅折叠屏 → 绑定 SN-FOLD@lg、deviceState 姿态在场、账本形态不动）与不可达 reason 锚；fixture 增 TestFold（md/lg states）。
- `tests/test_emulator_support.py`：版本钉随动 2.5.3→2.5.4。

**兼容性**：caseId（UXR-<uxIssueId>-<form>）与 case.form 字段不动（workflow ux_sync 按形态回退读取，零改动）；verifyStates/healthEvidenceSet 占位口径不动；账本落账口径（lg→tablet）不动——逆变换只发生在绑定瞬间。真机无 states（未确认显示尺寸/表无条目）= 不可达 → unavailable，与 ADAPT 行为一致；重复 `--sn` 两路同硬错（ADAPT 路本就如此，对齐非回归）。多载体同断点（如真平板与折叠屏都可达 lg）按 ADAPT 分配器既有平局规则取覆盖最全载体（折叠屏优先于平板）——形态不参与绑定决策，与「不管连接什么设备」裁决一致。同断点不等于同宽度（foldable-lg ≈940vp vs tablet-lg 最大 1440vp）——复验回到检出档位是回归验证口径，与检测轮一致。

**已知残留（范围外，挂账另案）**：同会话发现的两问题不在本笔——①复验 run 全军 unavailable 时未跑 report_builder 即交 workflow read（run 无 03/04 无 run-state，「报告必出」明文缺口）；②workflow 批次报告 renderer `runs[-1]` 遮蔽（最新 run 为 UX 复验轮时 ADAPT 统计被清空、账本与报告打架——转达件域）。

**验证**：全量 **317 passed + 291 subtests**（v2.5.3 后基线 315+291 零回归 + 新增 2 锚）。


## v2.5.5 回归 run 注册表副本 + XT2 注入源对齐（2026-11-20）

> 背景：readTest 会话（2026-11-20）复验轮实证——XT2（SN 7TY0126522000157）md 段采证中断，设备呈右侧双屏（M右 2048×2232，v2.2.116 标定弃用面：Top=1136 显示偏移、页面不可达）。全链：prepare_regression 建的回归 run 根不含 `device-registry.json`（仅生成器产 run 有）→ 采证脚本按阶段 2 硬纪律指向本 run 注册表 → 文件不存在 → 运行时静默回退默认词表（expanded=`-y`）→ XT2 落 M右 → 页面不可达锚点超时；补采自 G 基底弹回恰好落 M左 2128（运气非修复）。首轮 run 有副本、机型键优先命中 `-lf` 全程正常——缺口仅回归入口独有，「默认词表落点 ≠ 标定落点」机型必踩且全程零报错（M右 与 M左 共享 expanded 语义窗口，状态确认照样 [OK]）。

**变更**：
- `assets/hypium/prepare_regression.py`：回归 run 根从源 run 带入 `device-registry.json`（阶段 2 硬纪律的接线目标）。副本取源 run 而非仓库表——SN 级 per_device 注入只存在于 run 副本（仓库表只有机型键）；快照滞后为有意取舍（回归=复现源 run 环境，换设备走既有重绑纪律重跑生成）。护栏：源注册表损坏（不可解析）→ stderr 警告 + 跳过拷贝（与缺失同路径，不传播烂文件）；源 run 无注册表 → 警告不阻断（兼容旧 run），文案带下一步（指向补录副本或仓库表）。重入两处清单（stale 白名单 + 清理清单）同步加该文件——副本属准备产物，重入先清后写。返回 JSON 增 `registryCopied` 布尔（增量字段）。
- `references/device-registry.json`：`breakpoint_models["HUAWEI Mate XT2"].foldControl` 对齐 v2.2.116 标定——expanded `-f`/[2048,2232]（M右）→ `-lf`/[2128,2232]（M左），args.half `-f`→`-lf`，与机型级 `per_device["LAP-AL10"]` 全等。该条目是探针注入源（per_device[sn]）：此前机型键优先遮蔽未踩雷，机型解析失败回退 SN 键即直接踩回 M右。全表扫描：其余真机条目与 per_device 机型键重叠处零矛盾（Mate XT 两侧本就全等）；emulatorSignatures 各 profile 自带 foldControl 属模拟器标定域，零触碰。
- `SKILL.md`：阶段 2 硬纪律句补注册表来源（首轮生成/回归带入）与「安全网仅覆盖 full、expanded/extra_forms 缺失为静默降级」实情；回归入口段补副本句与 `registryCopied=false` 处置（含存量回归 run 手工接线）；frontmatter 2.5.5。
- 测试：`tests/test_prepare_regression.py` +3 锚（副本逐字节拷贝 + 缺失警告不阻断 / 损坏跳护栏 / 重入白名单接受并重写）；v2.4.7 零噪音锚夹具补 `device-registry.json`（源 run 真实形态——缺失时注册表警告会进 stderr，该锚只测 v2.4.7 提示）。`tests/test_device_capabilities.py` SN 注入链旧钉 `'-f'`→`'-lf'`（随数据更新，链不变）+ XT2 全等锚 + 通用锚（凡 breakpoint_models 带 foldControl 且 productModels 与 per_device 机型键重叠，两侧必全等，防注入源再埋雷）；`tests/test_emulator_support.py` 版本钉随动 2.5.4→2.5.5。

**兼容性**：旧源 run 无注册表 → 警告不阻断、回归 run 照常可用（采证前按 SKILL 句手工接线）；拷旧快照的 SN 键可能残留旧 `-f`（机型键优先遮蔽下无害，机型解析失败才暴露；新生成 run 注入即正确）；`registryCopied` 为新增可忽略字段；read_run/报告按 regression.json 契约消费，run 根多一文件零影响。

**验证**：全量 **322 passed + 291 subtests**（v2.5.4 后基线 317+291 零回归 + 新增 5 锚）。

**补漏（推送后 review，同版不占号）**：`references/regression.md` 回归流程两处随主体同步——复验 bullet 带入枚举补 `device-registry.json` 与 `registryCopied=false` 处置指针；「仅复制用例定义和 scripts」句改为「复制用例定义、scripts 与源 run 的 run 级文件」并补返回字段 `registryCopied`（SOP 侧未随主体更新的文档缺口，review 抓出；两处均无测试钉，改后全量复跑不变）。


## v2.5.6 Run 终结报告缺口 S1：04 随采集自动生成（2026-11-23）

> 背景：readTest 会话（2026-11-21，B01+B02 五 run）实证 Run 终结报告缺口——run3（B02 验证轮）UX检测 fail 后 agent 直进修复询问，health_batch 阶段 4 收尾写 run-state=completed 而 04 未出（假终结）；run4（UX 修复轮 1）判完 03 后同样无人出报告（无 04 无 run-state）。两口子：阶段 5 无任何机械闸门（同会话纪律句执行率 3/5，纯看自觉）+ run-state 与 04 写入不同刻。修复哲学（用户裁决 2026-11-23）：自动化让「漏跑」不存在，优于闸门拦「忘了」——闸门仍依赖 agent 对报错的正确反应。桌面转达件 v1 三闸门（A/B/C）随之改版：A→A′（开发侧消费口校验，可选纵深）、B→被本笔同刻落盘消解、C→挂账观察。

**变更**：
- `assets/hypium/report_builder.py`：`collect_run_report` 在 03 落盘后、run-state 写入前**同刻渲染默认 04**（`build_report`，幂等 last-wins）——run-state 与 04 从此同刻落，渲染失败则状态不落（绝不制造 completed 无 04 的假终结，随 v2.5.2 B 错误暴露哲学硬报错）。health_batch 三处入口/中间调用与终态共用本函数：mid-flight 半成品 04 属预期、终态覆盖；**04 从此不再是「终结」标志，判终结一律看 run-state 终值**。`main()` `--out/--title` 覆盖路径不变（后渲染者胜）。
- `SKILL.md`：frontmatter 2.5.6；阶段 5 补自动生成契约句（04 随每次汇总自动生成、UX 复验轮由 llm_judge `--run-dir` 自动收尾、显式命令保留为 `--out/--title` 自定义与刷新入口）。
- 测试：新增 `tests/test_auto_render_report.py` 4 锚（04+run-state 同刻 / 渲染失败状态不落且 03 已写 / pending 中间态半成品渲染 state=interrupted / 幂等重采集）；`tests/test_emulator_support.py` 版本钉随动 2.5.5→2.5.6。

**兼容性**：02/03/run-state 产物格式零变化；04 新增「会话中间即存在」生命周期（此前仅显式 report_builder 运行后在场）——下游无按 04 存在性判终结的消费方（workflow read 只认 run-state）。UX 复验轮的补报告动作此后由配套 ux-judge 2.2.19 S2 自动完成（readTest 会话 agent 手工补跑 17:35:54/17:36:00 的场景不再需要）。缺 captures 的 pass/fail 用例在渲染前照旧被既有校验硬拦（v2.5.2 B 家族），非新增行为。

**验证**：全量 **326 passed + 291 subtests**（v2.5.5 后基线 322+291 零回归 + 新增 4 锚）。配套：ux-judge 2.2.19（S2 判定终了钩子，另仓一笔）。


## v2.5.7 复验半径升级：含 fail 用例的 Issue → 其全部用例（2026-11-23）

> 背景：readTest 会话（2026-11-23，shopTest B01-UX-001）实证复验「腰斩缺口」——Issue 三个断点用例 sm fail、md/lg pass 时，修复后复验默认只重验 sm，md/lg 的账面结论仍是**修复前**旧证据；修复是代码级改动，同 Issue 兄弟断点共用同一实现，md/lg 是否被修复改坏无人回答。用户裁决（2026-11-23）复验半径升级为 Issue 全用例成员制，并拍板**结果未定（result.json 缺失/不可读）兄弟一并进半径**——blocked 常即无 result.json 形态，进半径获得修复后全新判定；unresolved_case_ids 照旧如实上报（不猜纪律不变：不猜的是 verdict，选中是 Issue 成员制）。

**变更**：
- `assets/hypium/prepare_regression.py`：选择自动收窄从「所选 Issue 判定失败的用例」改为「**含判定失败（verdict=fail）用例的 Issue → 其全部用例**」（成员制：用例同属多 Issue 时任一所属 Issue 含 fail 即进）；无 fail 用例的 Issue 不进半径，其用例复验仍须 `--case-ids` 显式指定。v2.4.7 中性提示触发面随半径收窄：显式含**复验半径之外**（所属 Issue 全部无 fail）的用例才提示，半径内子集显式（含此前 pass 兄弟）零提示；「pass 即终态」语义不变。错误路径文案随语义微调。
- `SKILL.md`：frontmatter 2.5.7；回归入口句两处（选择规则 + --case-ids 提示触发面与 unresolved 归属）。
- `references/regression.md`：选择规则 bullet 重写（半径语义 + 白名单三用途保留、v2.4.7 四锚子串零触碰）；边界「选择不变式」随语义改写。
- `README.md`：问题回归句随语义更新。
- 测试：`tests/test_prepare_regression.py` 6 锚改写（半径核心/pass 兄弟进半径/unresolved 兄弟进半径/提示触发面收窄/半径内子集零提示/manifest+裸会话双形态）、新增 2 锚（无 fail Issue 不进半径且单独请求报错 / 多 Issue 成员制进半径）；`tests/test_emulator_support.py` 版本钉随动 2.5.6→2.5.7。

**兼容性**：返回 JSON 字段（selected/excluded/unresolved_case_ids/registryCopied）零变化；regression.json schema、02 testInput、UX 修复复验（UXR）通道零改动；`--case-ids` 校验规则不变（须属于所选 Issue）。行为变化仅一处：复验默认选择集从「fail 用例」扩为「fail-Issue 全用例」（含此前 pass/skip/结果未定兄弟）——首轮生成与首验流程零影响；不升级 workflow 侧无依赖（复验范围由本脚本自足决定）。

**验证**：全量 **328 passed + 291 subtests**（v2.5.6 后基线 326+291 零回归 + 新增 2 锚）。配套：ux-judge 2.2.20（UX-H-03 v4.25 判据修复，另仓一笔，同会话施工）。


## v2.5.9 断点补测复用通道：prepare_regression supp 模式 + generate_cases 历史预检（2026-11-24）

> 背景（.onemulti1 会话实录，2026-11-24）：11:22 首测 run-20261124-112200 平板缺位——lg 5 例全 skip（executionBinding=unavailable「无设备快照」）→ 13:50 平板上線后接续走 generate_cases 全批重生成：新 SN 入 caseId digest → 用例名整体漂移 + sm/md 已判用例白跑。用户规则（2026-11-24 原文）：测试过程中接入新断点设备，补测 run 只测对应断点用例，其他断点不测。补测的正解 = 执行欠账的补跑（原名复用零重生成），不是重新生成。

**变更**：
- `assets/hypium/run_naming.py`：增第五形态 SUPP_RE `run-supp-<批次>-<断点段>-<YYYYMMDD>-<HHMMSS>`——断点段 = 声明断点排序去重、连字符相连（`lg` / `lg-xl`），每段同批次段规则 [A-Za-z0-9]{1,16}；时间戳收尾使解析唯一（无断点段的名字落平台形态 batch=`supp`，合法批次段无歧义）；`supp_name` 生成 + FORM_SPECS 登记（闸门被拒即教同款）。
- `assets/hypium/test_input.py`：增断点补测 manifest 形态——issueIds/uxIssueIds/batchId 三轮次键均缺席而 `supplementBreakpoints` 在场；断点段字符校验（空/非字符串列表/坏字/重复 → 不正确）；`supplementBreakpoints` 与三轮次键并存报「不得同时携带（一次一轮次）」（预检一次性覆盖三组合）；isHealth **缺省 true**（与其余门 false 缺省相异——补测断点页面首次执行，UX检测跟采证走不得静默关掉；显式 false 合法，非布尔视为缺省 true 并携警告）；UX 门互斥清单增 supplementBreakpoints。
- `assets/hypium/prepare_regression.py`：supp 模式（early-return 自包含块——reval/裸会话路径零触碰）。入口：CLI `--supplement-breakpoints <断点...>` 或 manifest 同义键（同传须完全一致，同 issueIds 纪律；不接受 `--issue-ids`；CLI supp 撞其他轮次 manifest 报形态不匹配）。半径 = 源 run「判定含 skip」（新 `_case_has_skip`）或「结果未定」（result.json 缺失/不可读）的 adapt 用例，且用例 verifyStates 断点**全部 ∈ 声明集合**（多状态用例部分命中整例不进——执行会连带跑未声明断点；健康类照旧跳过；同断点内永远缺环境的用例拉进去幂等 skip + unresolved 如实上报）。选中用例**原名**复制 case.json（caseId 不重算——名字保留首测身份，绑定字段反映本轮设备，二者解耦）。写前两道（方案成立前提）：①注册表预检——run 根有效注册表（预创建根补录副本优先，否则源 run 副本）须为每个声明断点存在授权设备行（sn_registry→breakpoint_form_scope），否则报错附 v2.5.5 补录纪律句零写入；②绑定重算——`_rebind_supplement_case` 按有效注册表离线确定性重算（deviceType 覆盖断点 + sourceTargetForms 交集优先，交集空退回任意覆盖行、注册表顺序第一条命中；移除 executionBinding 键 + 顶层 device_sn/form/carrier[模拟器 SN 形态启发]/carrierProfile[留空同生成器 fallback] + deviceState[断点取首个非空声明、orientation/foldState 取首 verifyState + basis=`supp-registry-refresh` + verification=candidate]——可用绑定与生成器同形）。`--case-ids` 须属声明断点池（越出 skip/未定半径打中性提示不阻断，定向复测合法）；声明断点无欠账报错零写入、附源 run 该断点用例清单；形态断言兜底（产物断点 ⊄ 声明集 → 零写入硬错）；regression.json 记 mode=supplement + supplementBreakpoints；02 testInput 记 source/supplementBreakpoints/isHealth；平台 manifest 误投 prepare 改人话报错（此前 `manifest["issueIds"]` KeyError 崩栈）；main 增 supp 闸门形态 + 默认名（断点段 CLI 先行校验，批次推导沿用 `_derive_batch`；闸门形态从「实际轮次」推导而非只看 CLI——manifest-only supp 无 CLI 同传时 probe 绑定输入（只读，缺失/不合法不抛）按第五形态过闸，正名 `run-supp-*` 根不误拒、`run-reval-*` 根混 supp 产物必拦）。
- `assets/hypium/generate_cases.py`：**历史预检**（CLI 裸路硬兜，工单 §4.2）——decisions 现状路（非 manifest 轮次声明）与兄弟 run 的 02-test-cases.json adaptTestCases[].issueId 重叠时拒绝启动（`_history_overlap` 只读兄弟 run-* 根、目标自身排除、不可解析跳过不猜），报错附三样例指引（补测 → prepare_regression --supplement-breakpoints / 修复复验 → test-input issueIds / 全新首测 → `--fresh-first-run` 显式豁免），先于 probe 与一切生成写动作；supp manifest 误投 generate_cases 硬拒（「不在补测轮出现」——防静默跑错轮次）。
- 测试：新增 `tests/test_supplement_gate.py` 38 案（SUPP_RE/闸门 4、manifest 门 6、黄金 fixture 端到端 17：半径/绑定重算/预检零写入/补录副本通道/欠账清单/收窄提示/多状态排除/未定上报/幂等、命名 main 4 含 manifest-only supp 闸门认领正/反两态、历史预检 5）；新增黄金 fixture `tests/fixtures/supp-golden/run-20261124-112200/`（12 ADAPT + 5 HEALTH 判定件 + device-registry.json + compilation-source.json，Desktop 实录原件零触碰只读拷入）。
- 文档：`references/case-artifacts.md` 正典节四→五形态表 + 断点段规则句；`SKILL.md`（frontmatter 2.5.9；回归入口三形态 + 嵌入流程 supp 交接 + 绑定契约段 + 产物引用句共五处）；`references/regression.md`（输入三形态 + 流程 supp bullet + UX检测开关补测缺省 true + 选择不变式补测句）；`README.md` 命名句。

**兼容性**：无 supplementBreakpoints 输入时四通道（平台/裸会话/reval/UX）行为逐字不变；CLI 现状路新增历史预检为唯一存量行为变化——仅当兄弟 run 已有同 Issue 用例时拦截（防的正是绕轮次全批重生成），全新 Issue 集或显式 `--fresh-first-run` 不受影响；补测形态 isHealth 缺省 true 仅作用于新形态；supp 通道产物的注册表回写仅在补测模式走补录副本语义，reval 拷源行为不变。

**验证**：全量 **399 passed + 291 subtests**（v2.5.8 基线 361+291 零回归 + 新增 38 案全绿）。


## v2.5.8 run 命名规范与入口闸门：四形态正典 + 被拒即教（2026-11-24）

> 背景（.onemulti1 会话实录，2026-11-24）：run 根命名无正典——首测混用裸时间戳名（平台批与裸会话不可辨）、复验轮自创 `revalidate-b01-20261123-201922` 前缀、补测全批重生成换名漂移（方案3 v2.5.9 另行收口）。名字承担「轮次即身份」的机器可读语义（人工按名溯源、工作流按名定位），无正典即每次现场发明。用户裁决：首测分治——平台（有批次归属）带批次号、裸会话不带；复验轮天然单批。

**变更**：
- `assets/hypium/run_naming.py`（新）：四形态正则 + 闸门文案（被拒即教：附期望形态与可抄样例，零写入 exit 1）+ reval 默认名生成。平台 `run-<批次>-<ts>`、裸会话 `run-<ts>[-hex8]`、Issue 复验 `run-reval-<批次>-<ts>`、UX 复验 `run-uxr-<批次>-<ts>`；批次段 [A-Za-z0-9]{1,16}，跨多批 `multi`；历史习惯不追认、历史目录不代改。
- `assets/hypium/test_input.py`：增平台首测形态——issueIds/uxIssueIds 均缺席而 batchId 在场，范围 = decisions 中该批次全部 Issue（manifest 携 batchId/batchIssueIds，isHealth 口径同 issue 门）；沿用「缺失或不正确一律视为没有」回退语义；issueIds 与 batchId 并存报「不得同时携带（一次一轮次）」；UX 门互斥清单增 batchId。
- `assets/hypium/generate_cases.py`：main 三通道闸门——UX 门 uxr 形态、issue manifest reval 形态、平台 manifest 平台形态、CLI 现状路裸会话形态（default_output 天然合规，`--output` 自命名须同形）；平台 manifest 生成分路新增（`--issue-ids` 只能收窄且不得跨批，02 testInput 记 batchId + 批次绑定全范围）；闸门先于一切生成写动作。
- `assets/hypium/prepare_regression.py`：main 闸门——产物一律 reval 形态；`--output` 未提供时按源 run compilation-source.json selectedIssues 批次生成合规默认名（多批/不可推导/段不合规回落 `multi`，批次进名不说谎）。
- 测试：新增 `tests/test_run_naming_gate.py` 33 案（正则分类正/负例、报错文案要素、四通道被拒不写 + 平台形态批次范围/收窄越界/坏 batchId 回退/双键回退、prepare_regression 闸门与默认名两态）；存量清扫 test_test_input_gate / test_generate_cases_config_gate / test_ux_repair_mode 的 `--output` 目录名全部改合规形态；`test_emulator_support.py` 版本钉随动 2.5.7→2.5.8。
- 文档：`references/case-artifacts.md` 增「run 根命名规范」正典节（四形态表）；`SKILL.md`（frontmatter 2.5.8；回归入口/设备探测/CLI 生成/嵌入流程/绑定输入契约/UX 互斥/产物契约引用/脚本留存八处）；`references/regression.md` 复验 bullet 补根名句；`README.md` 两句。

**兼容性**：无绑定输入的 CLI 行为零变化（闸门只拦 `--output` 自命名形态，default_output 产物天然合规）；存量合规 run 目录零影响；issueIds manifest 语义零变化（仅 run 名要求收紧）；平台首测 batchId 形态为新增通道，旧 manifest（无 batchId）照旧走 issue 门。

**验证**：全量 **361 passed + 291 subtests**（v2.5.7 基线 328+291 零回归 + 新增 33 案全绿）。闸门语义 = 只拦名字形态，不拦同 Issue 重复生成（防绕闸属 v2.5.9 历史预检职责）。


## v2.5.10 三折叠模拟器签名词重录：trifold-460 foldVocab 数据修正（2026-11-24）

> 背景（用户实测+裁决，2026-11-24）：在连三折叠模拟器（127.0.0.1:5555）两实例（当日首测 + 用户新起实例）同款只读探测四元组中，panel 2232×3184 / phy 219×156 / density 2.875 与 2026-11-11 登记全同，唯 PhysicalFoldStatus 均报 FOLD_STATE_EXPAND_WITH_SECOND_EXPAND ≠ 旧录 EXPAND。用户裁决「上次录入的不对……重新录入……不要兼容方案」：判定旧值为错误录入，原位重录唯一实测值（双词并录/加条目等兼容方案否决）。

**变更**：
- `references/device-registry.json`：`emulator-trifold-460` 唯一数据修正——`signature.foldVocab` EXPAND → FOLD_STATE_EXPAND_WITH_SECOND_EXPAND（执行侧词表映射 full，python-hypium v2.2.37；真机 Mate XT 同款词）；同条目 source 重写记重录证据，三态断点/foldControl/verification 原样。双折（X6/X7）/阔折（widefold-440）零动——SECOND_EXPAND 物理上仅三折存在（双折/阔折无第二级展开机构报不出该词；真机 Mate X5 词表实证仅 FOLDED/HALF_FOLD/EXPAND）。
- `assets/hypium/device_capabilities.py`：`measure_signature` docstring 补「PhysicalFoldStatus 以探测实测词录入登记（2026-11-24 双实例实证同一词；登记值错录走重录）」，行为零改。
- `tests/test_emulator_support.py`：`TRIFOLD_SIGNATURE` 常量随动新词（硬依赖：`test_all_five_registered_entries_resolve` 等以真实注册表断言匹配）；版本钉 2.5.9→2.5.10。
- `SKILL.md`：frontmatter 2.5.10。

**兼容性**：签名四元组精确匹配语义零改、foldVocabWords 词表零动、supp-golden fixture 历史快照不追改（supp 测试不消费其 emulatorSignatures）。影响面 = 报旧词 EXPAND 的三折模拟器实例不再匹配（如实 fail-loud，走实测→重录循环，正是本次同款处置）。

**验证**：全量 **399 passed + 291 subtests**（v2.5.9 基线 399+291 零回归；值修正零新案）。活体验收：在连 127.0.0.1:5555 经 `device_capabilities.py --sn` 全链探测（read_identity + measure_signature + resolve）→ status=matched、profileKey=emulator-trifold-460、foldFamily=trifold、三态断点（sm=folded/md=expanded/lg=full·landscape）basis 全指重录条目、unmatchedReason=None。


## v2.5.11 GLM-5.4 名单收录 + Mate X8 设备表回填（2026-11-26）

> 需求（用户 2026-11-26「剩下两点一起补进去」）：①GLM-5.4 于 2026-11-23 发布（Coding Plan 首发开放），官方 docs.z.ai 模型页「输入支持文本、图片、视频和文件」、bigmodel.cn「支持原生多模态」、Z.ai 官方公告「New vision capabilities」，2026-11-26 检索——官方 docs 主源（review 当日直取复核：Input Modality = Video / Image / Text / File）成立，后两源为检索摘要辅证（bigmodel.cn 页面直取为 JS 空壳、正文未复核）——**基座即多模态**（与 glm-5.3 基座纯文本相反，排除表 glm-5.3 精确匹配不波及）；纯名单匹配（D-F）下未收录即不可选，收录表及时登记防漏配。同页注明「The Model API will be made available upon completion of the security assessment」——通用 Model API 开放前，网关侧按理调不到本条目【推断】；开放后首用前先用 7319 探针图做读图穿刺（口径同 2026-10-30：glm-5.3 声明 image 仍读不出 7319、HTTP 200 静默盲，见 multimodal-models.json 文件头）。②Mate X8 真机在线（SN 7ZC0126813000062），按 v2.3.13「未登记机型实测优先，不猜」处置回填。

**变更**：
- `assets/verification/multimodal-models.json`：zhipu-glm 块收录 **glm-5.4**——patterns `["glm-5.4*", "zhipu*glm-5.4*"]`，第二 pattern 覆盖带厂商标识的模型 id 形态（opencode vol 目录实测 `vol/zhipu/glm-5.4` → 模型 id `zhipu/glm-5.4`；assemble 标签=[模型 id, provider_id, provider_name]，fnmatch 整串锚定，裸 pattern 不命中带斜杠形）；glm-5.3-flash note 措辞随动（「GLM 家族当前多模态线」→「GLM 5.3 线多模态款」，5.4 起基座即多模态）；`updated` 升 2026-11-26、purpose 同步，收录 59→60 条。
- `tests/test_assemble_judge_config.py`：+2 钉——`glm-5.4`（裸 id）/`zhipu/glm-5.4`（vol 网关实测形态）均断言 candidate。
- `references/device-registry.json`：`breakpoint_models` 首位增 `HUAWEI Mate X8` 条目（standard 家族、productModels=["SKY-AL00"]、sm=折叠 portrait + md=展开 portrait/landscape、source_verified 实测溯源 2026-11-26），结构与 X5 条目同构、控制命令按 profileId=standard 家族复用，registry 其余键零改动。实测依据：展开态内屏 2340x2424px@500dpi（density 3.125）=748.8vp md（横屏 2424px=775.7vp 亦 md，未跨 840——v2.3.13「若 X8 内屏跨 840vp 则档位集完全不同」的担心不成立）；折叠态外屏 1132x2444px@500dpi=362.2vp sm（4607 -p 实测，词表 FOLDED/EXPAND 同族）；本机 const.product.name 自报项目代号 DPX 非营销名，按型号匹配（零售机营销名亦命中同条目）。**目标约束注意（review 读码，未活体跑）**：`deviceConstraint` 只允许 sn/form/product/foldFamily（issue_coverage.py，无 model 键），`product` 比对的是设备自报值而非条目键名——本工程机自报 DPX，写 product=HUAWEI Mate X8 不会选中它，指定本机只能用 sn；零售机自报营销名才能用 product。python-hypium 零改动：name/model 关键词判定仅 `_is_trifold`（DPX/SKY-AL00 不含 mate xt/lap-al10 不误判三折），家族归属走条目显式 foldFamily。
- `references/device-matrix.md`：+X8 行；补 v2.3.13 起缺失的 X7 行。
- `tests/test_device_capabilities.py`：+1 案——工程机身份 (DPX, SKY-AL00) 按型号命中（matchBasis=product-model、foldFamily=standard、controlSource=global、states sm+md 三形态 basis 全指 X8 条目、无 lg）；营销名身份 (HUAWEI Mate X8, SKY-AL00) 同条目零冲突（matchBasis=product-name）。
- `SKILL.md` / `tests/test_emulator_support.py`：版本钉 2.5.10→2.5.11。

**验证**：全量 **400 passed + 291 subtests**（v2.5.10 基线 399+291 零回归，+1 新案）。活体验收：在连 Mate X8 SN 7ZC0126813000062 经 `device_capabilities.py --sn` 探测 → status=matched、profileKey=HUAWEI Mate X8、matchBasis=product-model、foldFamily=standard、sm+md 三形态齐出（matched 设备无 reason 字段，该键仅未匹配/冲突时写入）；折叠态实测走注册表全局 4607 `-p`（FOLDED，外屏 1132x2444@3.125）→`-y`（EXPAND，2340x2424 复原）——standard 家族开合命令在 X8 实证可用。


## v2.5.12 登录状态落盘收尾门禁：login-choice 硬闸 + runtime_auth_walls（2026-11-26）

> 起因（2026-11-25 RecipesOrigin 会话复盘，登录卡机制第三次事故、方向为漏发）：前置登录卡 v2.3.4 引入、v2.4.3 事件驱动化后，该会话 11/11 run 发卡判定零执行、login-choice.json 0/11 落盘——B02 3 例 + B04 12 例 auth_required 静默跳过，全程无人被问登录；B04 决策点 agent 明确列过「提示用户登录后重测」选项并引用前置表自证否决（前置表语义被误引为「永不去问用户」）。「未落盘不得收尾 run」纸面契约零机械执行即不绑定——纯纪律在 11-06（多发）、11-25（漏发）两方向各失效一次。

**变更**：
- `assets/hypium/report_builder.py`：新增 `validate_login_choice` 收尾硬闸（v2.5.2 B 同位序：validate_page_binding 后、02/03/04/run-state 落盘前，违规零写入）——三层校验：①completed 收尾缺 login-choice.json 硬报错，指引先按「前置登录卡」做发卡判定再按「登录状态记录」契约落盘重跑；②card/reason 一致性矩阵（fired 配 uncertain_fallback/first_run/reset_since_last_confirmation，skipped 配 no_login_cases/epoch_intact/session_confirmed/runtime_auth_walls——防随手写 no_login_cases 的 checkbox 合规骗闸），矩阵对持痕 run 不论收尾与否均生效、缺文件仅拦 completed；③reason=no_login_cases 与本 run auth_required 终态矛盾检查（计数经 skip_category 与 03/04 跳过分类同源口径——含 login_wall 信号与存量自由文本关键词兜底，报告说有登录墙而记录说无登录用例即矛盾；限 skip 终态，内存内零额外读取零 token）拒收尾，逼出 runtime_auth_walls 如实记录，下轮判定据此保守发卡。interrupted/半成品汇总降为 stderr 警告（v2.4.3 判定本就把「无记录」按保守回退发卡）；存量豁免按 run 根名时间戳 < 生效日 20261126 警告放行（run_naming 五形态正典保证目录名含时间戳；无时间戳名按存量对待），不设 --allow 逃生旗；门禁绝不代写 login-choice.json（代写＝伪造判定）。
- `SKILL.md`：登录状态记录段补机械执行声明（三层校验+生效日+无逃生旗）、runtime_auth_walls 枚举语义与 card/reason 配对规则；前置登录卡②补触发「历史记录 reason=runtime_auth_walls → 视同拿不准 → 下轮发卡，一次为限」；前置表「必须登录但当前未登录」行补半句「是否向用户发卡确认登录由前置登录卡决定，本表只约束执行期不代登录」（堵 B04 式自证路径）；版本钉 2.5.11→2.5.12。
- `tests/test_login_choice_gate.py`：+12 案——缺文件 completed 拒收零写入 / fired+first_run 放行 / skipped+no_login_cases（无墙）放行 / 存量扁平 `{"choice"}` 放行 / card-reason 矩阵矛盾拒收 / no_login_cases 撞 auth_required 墙矛盾拒收 / login_wall 信号同源计数拒收 / runtime_auth_walls 撞墙放行 / 非法 JSON 拒收 / 非 dict JSON 拒收 / 生效日前 run 警告放行 / interrupted 未落盘警告放行。
- `tests/test_login_card_discipline.py`：+3 锚点断言钉 v2.5.12 纪律句在场（机械执行 / runtime_auth_walls / 视同拿不准→下轮发卡一次为限）——该文件职责即防纪律句被未来编辑静默删除。
- `tests/test_prepare_regression.py`：回归全流程夹具随动补落 login-choice.json（真实时间戳命名的新回归 run ≥ 生效日即入闸——新纪元回归 run 同样自己做发卡判定并落痕；该测试同时覆盖「中间态汇总警告放行 + 收尾持痕放行」两形态）。
- `tests/test_emulator_support.py`：版本钉随动 2.5.11→2.5.12。
- `references/regression.md`：回归镜像段补机械执行句（v2.5.12 收尾门禁对回归 run 同样入闸）——沿 v2.4.3 回归镜像纪律。

**设计要点（review/成本评估裁决）**：矛盾检查内置收尾闸门而非下轮判定重读 137KB 03 报告（≈3.5 万 token/次的真负担）——下轮判定只读 200 字节小文件即可触发保守发卡；无豁免车道（ux-repair/Health-only/纯 Adapt 轮一律判定+落痕，一行 JSON 30 秒）；成本实测口径 ≈ 每 run 1–2k token、全会话 <0.5%，发卡 ≤1 次/纪元（⑤封顶）；一次事故补跑（15 例 auth_required 全跳）≈ 20–40 万 token，判决「加」。生效日边界预检：全仓调 collect 的测试夹具目录名均为生效日前硬编码日期或无时间戳名，零误伤。

**验证**：全量 **412 passed + 291 subtests**（v2.5.11 基线 400+291 零回归，+12 新案 +1 夹具随动；含自审修订轮：口径同源 R1 / 硬分支补测 R2 / 文案与 docstring 失真 R3）。


## v2.5.13 补测轮：isSupplementaryTest 通道 + 有源/无源双路径与 isHealth 交接值（2026-11-28）

> 起因：workflow「未验证用例接续补验」接入（2026-11-27 用户与开发侧约定）——workflow 扫账本 verification[].status 取 not_verified/not_applicable 重建 test-input.json，多传 isSupplementaryTest: true（原 isRetest 作废）。pipeline 侧无对应通道：supp（v2.5.9）按断点声明圈半径、复验按 fail-Issue 圈半径，账本欠账（首测缺设备/需登录留下的 not_applicable）两者都覆盖不到。方案9 工单（11-27）落通道骨架：半径 = 方案1 账本驱动、run 根名 supp 家族 `run-supp-<批次>-<ts>` 第六形态。方案11 工单（11-28 用户裁决）补两项适配：①**有源/无源双路径**——有源走 `prepare_regression --run-dir <源run>`，无源（曾跳过多模态、无业务 run 的批次）走 `generate_cases` 按首测成本实例化（方案9「没有源 run 的补测不存在 / 无源 run 批次按首测处理」否决作废）；②**isHealth 交接值即生效值**——缺省 false、非布尔 false+警告，不再继承源 run 02（有源/无源同规则）。补测流程定稿 R0–R8：R0 issueIds 空 → 不建 run、固定话术「当前没有需要补测的内容，请您复核报告。」exit 4（话术走 stdout 供 Agent 原样回复、原因行走 stderr）；R1 有源；R2 无源（内存标注、范围 Issue 全部检查项、不写 regression.json）；R3 半径空同 R0；R4 全映射不上 → 报错指引改 R2 带 `--fresh-first-run`；R5 兄弟守卫拒并指向 R1、`--fresh-first-run` 豁免（含 issueIds 扇入）；R6 isHealth 交接值；R7 02 记 isSupplementaryTest: true；R8 无源批次第二次补测以首次补测 run 为源。

**变更**（方案9 骨架 + 方案11 增补合并记录）：
- `assets/hypium/test_input.py`：新增 `_load_supplementary_test`（补测轮核心校验）与公开硬门 `load_supplementary_test_input`（语义同 UX 门：isSupplementaryTest 键在场才接管，缺席/false 返回 (None, None) 行为零变化；在场不正确返回 reason，调用方拒绝启动、不回退 CLI 现状路）。核心校验：isSupplementaryTest 恰为 true；与 batchId/uxIssueIds/supplementBreakpoints 互斥（一次一轮次）；issueIds 键必须在场、不重复、**允许空列表（空 = 无需补测，消费端 R0 兜底——方案11 改定，原「空 = 账本全部 Issue」语义废除）**；**decisions 指断点标注副本即硬拒**——任一检查项带 breakpoint 键 = annotate_decisions 产物（现行账本允许键不含它），副本 status 是标注时刻快照会过期（实测 B04 副本 27 条 not_verified vs 现行账本 0），按它圈半径会把已结论项当欠账多跑用例；**isHealth 交接值即生效值（方案11 R6）**：缺省 false、非布尔按 false 并携 isHealthWarning，调用方直接生效、不再由 prepare 继承源 run。新增常量 `NOTHING_TO_RETEST_MESSAGE`（固定话术）与 `NOTHING_TO_RETEST_EXIT = 4`（R0/R3 出口契约：stdout 话术、stderr 原因行、零写入）。`load_test_input` 在 schema 校验后插两行：旧键 isRetest 在场即拒（已更名，防 workflow 用旧名交接时静默落回既有轮次）；isSupplementaryTest 非 false 即转交。UX 门必须缺席清单加 isSupplementaryTest/isRetest 两键。
- `assets/hypium/run_naming.py`：第六形态 `run-supp-<批次>-<YYYYMMDD>-<HHMMSS>`（RETEST_RE + FORM_SPECS["retest"]）——与断点补测同 run-supp- 前缀、靠断点段有无区分，两正则无交集、闸门双向拦（漏写断点段按断点补测通道被拒、多写一段按补测轮通道被拒）；`run-supp-20261124-150000`（批次段=supp）仍是平台形态不变。补测轮只能经预创建 run 根触发，无默认名函数；形态表行注明双通道（有源 prepare_regression 补测模式 / 无源 generate_cases 实例化）。
- `assets/hypium/prepare_regression.py`：新增 `_prepare_supplementary_test`（prepare() 在 supp 块后一行分派，early-return 自包含——supp/reval/裸会话三路径零触碰；补测 manifest 带 issueIds 键，分派必须在「issueIds 不在 manifest」形态护栏之前，否则空列表误入复验路径报「至少一个 Issue」）。半径 = 账本驱动：范围 Issue（交接 issueIds 集合；空在入口按 R0 拒绝）→ 剔 changeStatus=not_modified → 目标 = status 非 passed/failed 检查项 → 命中 = 源 run 非健康 adapt 用例（Issue 集合 issueId+issueIds 含目标 ∧ checkId 相等 ∧ sourceTargetForms 为空或含目标 form）；用例在源 run 跑没跑过不影响入选（点名作废可复活已 pass 用例；账本落后可能多跑——「不漏」的有意取舍）。目标检查项全部映射不上源 run 用例（R4）→ 报错指引改走 `generate_cases --fresh-first-run` 无源路；部分映射不上维持跑 + 告警。命中为零 → R3 `NothingToRetest`（三原因分别说人话：全 not_modified / 全已结论 / 全映射不上）。新增异常类 `NothingToRetest(Exception)`（非 ValueError 子类）承载 R0/R3；main 中其捕获必须排在 `except (ValueError, OSError)` 之前（顺序颠倒会被吞成 exit 1），打话术到 stdout、原因到 stderr、`SystemExit(4)` 零写入。main 的 R0 判空先于命名闸（空 issueIds 若先报根名错会盖住真因）。isHealth = 交接值直接生效（不读源 run 02——方案11 R6）。绑定看现有绑定不看源 run 判定（review 改定——有可用绑定的欠账不得改写成离线近似）：带 executionBinding 或无 device_sn → 重算（预创建根补录副本优先，basis=supp-registry-refresh），无设备覆盖剔除并告警（欠账保留）；可用绑定原样保留零改动。--issue-ids 拒（一次一轮次）；--case-ids 只能收窄（越界/点名被剔除例均拒，不做定向复测豁免）。产物：02 记 testInput 四键 {source: manifest, issueIds, isSupplementaryTest: true, isHealth: 交接生效布尔}；regression.json 与复验同键集只换 mode="retest"；返回增 mode/scopeIssueIds/targetChecks/unmappedChecks/skippedNotModifiedIssueIds/droppedNoDeviceCaseIds/reboundCaseIds/keptBindingCaseIds。main() 补测硬门先于命名闸（输入不正确先报具体原因，防根名报错盖真因；合法即期望 retest 形态）。
- `assets/hypium/generate_cases.py`：方案9 为拒绝分支（「补测必带源 run，走 prepare_regression」exit 1），**方案11 整段替换为无源实例化 `_generate_supplementary_test`**（合法补测 manifest 即接管）：R0 空 issueIds → 话术 exit 4 → `--issue-ids` 拒（范围以绑定 issueIds 锁死，一次一轮次）→ 命名闸（第六形态）+ multi 批次段拒（补测轮按单批次进行，workflow 回写按批校验；跨批/缺 batchId 的 issueId 按「越出批次」拒不猜）→ 范围 = issueIds ∩ 根名批次段、剔 changeStatus=not_modified（空 → R3 话术 exit 4）→ **R5 兄弟守卫**（先于 probe 与一切生成写动作，零写入；扫描将写入目录的兄弟 run-* 根，范围 Issue 在兄弟 run 已有用例即拒——含 issueIds 扇入；报兄弟名并指引 `prepare_regression --run-dir <源run>` 有源路，`--fresh-first-run` 显式豁免「源 run 无法承接 / workflow 判定不可作补测源」场景）→ **内存标注现行账本**（`annotate` 返回副本，工程 decisions.json 字节不动——现行账本检查项不带 breakpoint，不标注会落形态默认档测错断点）→ validate_inputs → probe（或 --devices）→ compile_input → write_bundle：02 记 testInput 四键（source=manifest + issueIds + isSupplementaryTest: true + isHealth 交接生效布尔）；**不写 regression.json**（补测轮无回归半径概念，复用清单在 02/coverage 件中）。配套改动：`_history_overlap` 增 `include_fanin` 形参（默认 False——CLI 裸路 v2.5.9 历史预检逐字节不变；补测轮守卫传 True 把 02 的 issueIds 扇入重叠一并计入）；`write_bundle` 对预创建根内孤立 `device-registry.json` 特判报错（本命令注册表一律经 --registry 传入，给专属指引不说笼统「拒绝覆盖」）；`--fresh-first-run` help 补双形态说明。
- `assets/hypium/report_builder.py`：L1054 注释「五形态」→「六形态」（收尾登录闸对补测 run 照常生效：run-supp-<批次>-<ts> 时间戳可提取，需登录欠账最常见、源 run 记 runtime_auth_walls 的本轮必发卡——发卡判定不因「补测」豁免）。
- 测试：`tests/test_supplementary_test_gate.py` 方案9 建 46 案，**方案11 翻转 + 增补至 60 案**——闸门组随语义翻转（空 issueIds 从放行改 R0 语义、isHealth 从继承改交接值生效）；`RetestIsHealthTests` 重写 4 案（缺省 false / 交接 true 生效 / 非 bool 警告 / 交接值压过源 02）；半径组补 R0/R3/R4 案；`RetestGenerateTests` 重写覆盖无源路 N1–N14（R0 exit4 / 命名闸与 multi 拒 / 跨批拒 / not_modified 剔除+R3 / 守卫先于 probe（mock 断言 probe 未被调）/ 豁免放行 / 账本字节不变 / 02 四键 / 无 regression.json / 内存标注断点在场 / --issue-ids 拒 / include_fanin 扇入 / 预创建根注册表特判指引）；`tests/test_login_choice_gate.py` +1（补测 run 名 completed 缺 login-choice.json 拒收）；`tests/test_supplement_gate.py` 断言翻转（无断点段 run-supp 名从「不属任何形态」改判「属补测轮」）；`tests/test_emulator_support.py` 版本钉 2.5.13。
- 文档：SKILL.md（版本、回归入口形态 + 补测轮块、无源生成命令段、禁令例外句、绑定契约 v2.5.13 段、六形态句）、references/regression.md（补测轮条目 ×2、UX检测开关句、登录卡补句、选择/内容不变式补句、双路径句）、references/case-artifacts.md（形态表 +补测轮行、同前缀段数区分、六通道、闸门接线）、README.md 命名句。

**偏差（工单 §5 表外，评审知悉）**：方案11 工单只要求改 `retest_doc` 的 docstring，实际把默认参数 `issue_ids=()` 改为显式 `ISSUES`——R0 生效后「空默认 = 账本全部 Issue」的语义不复存在，保留空默认会打断该 helper 上 20 余个「保留不动」用例；显式 `[]` 专测 R0 拒绝。

**验证**：全量 **473 passed + 291 subtests**（v2.5.12 基线 412+291 零回归；+46 补测轮案 +1 登录闸案 + 方案11 净增 14 案；`GenerateHistoryTests` 全绿证明 `_history_overlap` 加参后 CLI 裸路零变化）。真实数据演练 52 项全过（探针 `%TEMP%\opencode\rehearsal-v2.5.13\rehearsal11.py`，全程桌面原件零写入、md5 前后一致）：①有源（方案9 时点拷件）——四批半径 3/10/5/24 与方案9 记录一致；isHealth 交接 true 生效（02 testInput.isHealth=true）；交接缺席 → false（源 run 02 记 true 亦不再被读，证明不继承）；R0/R3 exit 4 + 话术 stdout + 原因 stderr + 根内仅 workflow-input 零写入。②无源（temp 账本拷件 + 空 output 合成工程）——exit 0；27 例 caseId 与首测 27/27 全重合；工程 decisions.json 字节不变；.onemulti 仅新增 run 根产物；27/27 用例带断点（内存标注生效）；R0 exit 4；放回首测 run 兄弟 → 守卫 exit 1 报兄弟名并指引 `prepare_regression --run-dir`（零写入）；`--fresh-first-run` 豁免 exit 0。③回写联测（workflow `retest-ledger.py`，temp 拷件 + 合成 evidence index，无源补测 run 喂首测结果件模拟执行）——invalidate 24 targets；write-back reverified=24、restoredOutsideScope=3（清单外 passed 检查项保持原值）、restoredUnreverified=0、testConclusion 重算 passed；evidence 登记 isSupplementaryTest=true + retestRound=1。实测事实：桌面现行账本已被工作流重写（taskId one-multi-20261123-001，7 Issue/21 检查项全已结论、零欠账），无源/回写演练改用方案9 时点拷件（taskId one-multi-20261125-001，29 Issue/42 not_applicable）——唯一带欠账的真实状态。workflow 侧 W1–W8 对齐（工单 §7）另行跟踪，不阻塞本仓。


## 当前维护

- 清理失效的内置 Judge 配置模板、重复的验证目标展开命令及其旧测试。
- Case 生成后直接校验覆盖完整性、重复目标及设备绑定一致性。

## 目标驱动流程

- 脚本根据 Issue、设备表和连接设备生成独立 Case，当前 Agent 负责导航与采证。
- 使用外部 Python Hypium 操作设备，使用外部 UX Judge 批量判定。
- Health 复用 Adapt 证据，生成去重后的独立用例，可明确关闭。
- 报告从真实 Case 证据及判定结果生成，保持现有产物契约。
- 支持基于历史 run 回归，复用已验证的采证脚本。
- 执行支持图片与布局树模式，优先减少重复操作、耗时和 Token。
