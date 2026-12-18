# 变更记录

## 2.2.23（2026-11-26）——先证后判契约重排 + UX-H-03 字号 B 指标机器注记（探针三臂对照定案）

> 背景（readTest run-supp-B01-lg-20261125-163259 HEALTH-d85d6a4a UX-H-03 误判，qwen4-max）：模型枚举样本、剔除截断嫌疑、数字全对（跨帧去重 24 节点、有效样本最小应用内容 H=42px、系统文本 39px、低于阈值 0 个），却把「42px vs 24px@density480」写成「低于」判 fail，evidence 尾部自纠「本条更正为pass」——verdict 字段已发射收不回。与 2.2.20/2.2.21 治过的 pass 侧同机制：输出契约 verdict 先行 × 自回归 write-once（结论字段在作业之前只能靠先验猜、发射后不可撤回、自纠只能追发）。**App 是对的，测试说它错了**（golden 2.21 入册）。方案两步经 probe-ef-20261126 三臂同日对照定案（A=2.2.22 现契约 / B=+契约重排 / C=+重排+注记；各 102 项判定、306+1 次 qwen4-max 计费调用，用户 2026-11-26 批准；全程 Temp 副本、生产 run 与账本零触碰）。

**变更**（prompts 契约 + runner 双轨）：
- **assets/hypium/prompts/system.md**：模板字段重排为作业顺序 `checks[{evidence→verdict}] → issues → verdict → reason → confidence` + 新增「字段顺序即作业顺序（ux-judge 2.2.23）」条款（发现已写内容有误=从头重发整份 JSON、后发者胜——与 parse_json_answer 双 JSON 后发者胜同款幂等哲学）+ verdict 汇总句改「总体 verdict 在 checks 全部写完后取其中最差」。把「先写结论再找证据」的猜-凑路径在契约层关闭。
- **assets/hypium/llm_judge.py**：新增 `_h03_font_note`（v4.26 机器注记，插在 `_h03_scroll_container_note` 之后、`load_valid_judgment` 之前）+ judge_item 两处接线（unit 口径块后取注记；滚动容器注记后、extra_context 前拼接）。B 主指标（文字容器高 H）的枚举/跨帧去重/剔除截断嫌疑/求最小 H/比阈值全部由 Python 算到底，判定层只保留范围归属与 A+C 次级路径；护栏照 v2.2.5/v4.21 先例（非 H-03、树缺失/不可读、退化树<10 可见节点 → 空串；density 缺失或界外经 `_density_is_dpi` 拒用 → 显式降级不产出阈值比对行，同 2.2.22 禁静默猜系数教义）；命中清单上限 6 条、超出标明截断，有效样本为空时显式写「0 个」而不落「未命中」（review 硬化；探针语料未触发这两条路径——命中最多 1 条、无全嫌疑页，与 C 臂运行时文本仍逐字节一致）；逃生阀 `HYPIUM_H03_FONT_NOTE=0`；机械事实不否决判定。
- **assets/hypium/ux_judge_prompts.json**：version 2.2.20 → 2.2.23（2.2.21/2.2.22 为 runner-only 未动 prompt 库，本笔恢复双轨）。
- **测试**：5 处版本钉同步 2.2.20→2.2.23（test_minimal_migration / test_adapt_quantitative_verdict / test_h03_v420_v421 / test_unsubstantiated_fail / test_unsubstantiated_pass）；新增 `tests/test_h03_font_note.py` 17 案（护栏五空串路径、根节点 bounds 不可解析整树跳过（坏树不混入统计）、阈值命中清单、命中清单超 6 条的截断标记、横向容器贴边嫌疑、嫌疑剔除不进命中清单且不进最小值、有效样本为空不落「未命中」、跨帧去重、density=0 与缩放系数 2 的显式降级、判读边界条款；review 补 4 案）+ `tests/test_output_contract_order.py` 7 锚（模板键序 checks→issues→verdict、check 内 evidence→verdict、旧 verdict 先行模板绝迹、作业顺序条款、verdict 汇总句、注记接线次序、prompts 版本钉）。
- **evals/golden-cases.md**：golden 2.21 入册（事故 + 探针定案 + 翻转复核遗留挂账：VIP 标签越界 36px 无压盖边界样本、r10/r14 纯视觉分歧【未看图】）。

**兼容性**：模板字段集零增删（只重排键序），消费端按字段名解析无序依赖；parse_json_answer 零改动（双 JSON 后发者胜照旧，新契约下自纠本就该整份重发）；存量 judgment 与账本零触碰、无重判需求；pipeline 无需配套发版（协议/schema 零改动）。探针实证的行为差异集中在「无证据 fail / 算术不成立的豁免放行」类：S12（详情大图 61.8%>50% 超限，B 类豁免宽 89.8%<95% 不成立仍被豁免，audit=bg_exempt_ungrounded）、S11（轮播 54.2% 归海报豁免 skip）在 B/C 判 fail 抓回，S10（verdict=fail 而零 fail-check，audit=unsubstantiated-fail）在 B/C 消失；S13 存量 fail 无三臂支持（存量误判嫌疑，非本笔回退）。标注口径：仓内新标注写「ux-judge 2.2.23」，system.md 既有 v2.2.24/25/26 裸标号为老线移植遗产（双流撞号隐患，待另行裁决）。

**验证**：全量 **226 passed + 11 subtests**（基线 202+11 零回归 + 新增 24，`python -m pytest tests -q --no-header` 仓根）；`assets/hypium/test_llm_judge_parse.py` 回归 10/10。探针端到端矩阵（生产 config.yaml + `--exec-with-key` 密钥通道，qwen4-max）：B/C 顺序遵从率 100%（顶层 checks 先行 102/102、check 级 evidence 先行 102/102、多 JSON 自纠 0 例；A 对照 0/102+2 例）；S1 误判标本 B/C 各 2 次 pass（A 同输入 ×2 亦 pass——「温度 0 必复现」证伪，触发随机、机制证据移至 S10 与 r29 自纠残句）；S4 合成真阳性三臂 fail；S2/S3（golden 2.20）三臂 fail；S7-S10 B/C 零「fail 无 fail-check」；completion 中位增幅 B −1.5%/C +7.3%（判据 ≤15%）；B/C 零解析失败零中断；C 臂 42 项 H-03 注记零矛盾（41 项带注记 + r10 空树按护栏不出注记；reason 引用机器事实，含系统/应用文本 39/42px 分读、density 缺失正确 skip）。**事实校正效果（review 复扫）**：reason 里不带限定词的「全部有效样本最小 H」与机器最小值不符的，A 臂 10/31、B 臂 10/31、C 臂 0/31（31 = 注记带阈值行的 case；口径 = reason 出现「全部有效…最小 / H≥ N px」陈述，且「全部」前与数值后紧邻位置不带范围限定词 应用/系统/不计入/除外/剔除，两种写法取并集）——错向均为偏大（漏状态栏系统文本），字号结论不变（C 臂注记「低于阈值 0 个」同样判过），错的是事实陈述，注记清零。review 初报 5/9/0 为较窄口径（只认「最小」字样）且 B 少计 1 例，以本条为准。**证据边界（review 补记）**：探针脚本 15 条判据中 S11/S12/S13 三条按「全臂 fail」口径判 FAIL，人工复核改口径计通过——S12 有 A 臂 audit=bg_exempt_ungrounded 独立证据，S13 的 B/C=skip 符合 fail > skip > pass，S11 无独立证据（未看图）；A→B 翻转 10 例（B↔C 噪声底 2 例）中机器可证 3 例（S10、S12、r29）、未决 2 例（r10、r14）；审计类计数无整体改善（bg_exempt_ungrounded 17/16/20、重判 3/3/5）；顶层 reason 中位长度 A 115.5 / B 92 / C 103 字符（各 102 条；B/C 变短系细节写入 checks.evidence【推断】）。

## 2.2.22（2026-11-25）——density 同名碰撞值域守卫：缩放系数拒用、显式降级不截断（runner-only）

> 背景（newsTest1 三折模拟器会话 2026-11-24 实证）：流程里并存两个同名 `density`——探测注册表 `emulatorSignature.density=2.875`（缩放系数 = dpi/160）与判定器要读的 captures `device_state.density`（期望 dpi=460）。采证侧把「有据可查」的 2.875 抄进 captures 后，`_annotation_density`/`unit_context_block` 双双 `int()` 静默截断成 2 → vp 附注「16vp[≈0.2px@density2]」+ 口径块「1vp ≈ 0.01px」荒谬系数进判定消息 → 003-lg 误判 FAIL。事后核算：46px÷2.875 = 16.0vp，与判据 16vp 分毫不差——**App 是对的，测试说它错了**（false FAIL，危害最高的失败类；靠采证 agent 反推单位才没进冤枉的修复循环）。正源本已存在：运行库 `device_state()` 实测注入 dpi（460），但无契约连线、判侧无守卫。

**变更**（runner-only——prompts 契约与版本零触碰，2.2.19/2.2.21 先例）：
- **assets/hypium/llm_judge.py**：
  - `_density_is_dpi`（新）：合法 dpi 值域 [100, 800]（现网实测 320~500 留裕量）；非 int/float 或界外 → False。
  - `_annotation_density`：界外正值（0<d<100 或 >800，即缩放系数一类）跳过该记录继续扫（混合记录取首个合法值）；无合法值返回 0 走既有缺 density 降级路径，并每进程一次打 `DENSITY_GUARD` stderr 警告（暴露被拒值 + 正源指向 `device_state()` 实测注入的 dpi）——镜像 python-hypium `TRIFOLD_FALLBACK` 每 SN 每进程一次的可见降级先例。d<=0 维持旧语义静默跳过。
  - `unit_context_block`：`dens` 收集同步走值域守卫——界外正值不再 `int()` 截断进「本机实测 density=2：px = vp × 2/160」荒谬口径行，落入既有「vp 判据未换算」显式降级分支。
  - 判定链零结构改动：所有 vp 附注的 density 仍经 `_annotation_density` 单一咽喉（L1885→unit_context_block/render_inline_criteria/annotate_vp_px），一处守卫全覆盖。
- **SKILL.md**：`device_state.density` 契约行强化——钉住 dpi 单位（如 460）、禁抄探测注册表 `signature.density`（缩放系数如 2.875）、界外值拒用并显式降级。
- **测试**：新增 `tests/test_density_dpi_guard.py` 7 锚——事故回归锚（2.875 绝不产生 `@density2`，附注原文返回 + 降级声明）、合法 dpi 逐字节不变（460/480/100/800）、混合记录跳非法取合法、口径块界外过滤（无 density=2/0.01px，460 时 1vp≈2.88px 正确换算）、d<=0 静默不警、DENSITY_GUARD 可见且每进程一次、SKILL 契约行钉住。

**兼容性**：合法 dpi（100~800 含边界）路径逐字节不变；界外正值的行为可见变化——从「截断成荒谬系数污染判定（false FAIL）」变为「显式降级：vp 判据不换算、结论依赖换算则 skip + evidence 注明单位未换算 + DENSITY_GUARD 警告」——教义同构（annotate_vp_px「禁止静默猜系数」红线、缺失显式降级），skip 可见可修，误判 fail 无声有害。含界外 density 的存量 captures 重判结果会变（不再出现 @density<100 荒谬附注）——旧输出本就是错的，属修正非回归。被否决备选：字段改名（破存量 schema）；自动纠正 2.875×160=460（恰是本仓明令禁止的静默猜系数）。

**验证**：全量 **202 passed + 11 subtests**（基线 195+11 零回归 + 新增 7，`python -m pytest tests -q --no-header` 仓根）。既有 density 语料（320/480/500）全在合法域，守卫零触碰；DENSITY_GUARD 警告仅 stderr 运行日志可见，判定 JSON 契约（audit_warning 字段）零改动。

## 2.2.21（2026-11-24）——pass 侧数字-结论矛盾审计：unsubstantiated-pass 机械校正 + conclusion-mismatch 终判词矛盾（runner-only）

> 背景（readTest 复验 revalidate-b01-20261123-201922 HEALTH-681ea4 UX-H-01 实证，golden 2.20）：单一完整 JSON 三重矛盾——verdict=pass / reason 编造「左右留白各 184px 对称」/ checks 逐项作业算出左 184px 右 368px 中心偏 92px、尾笔亲书 "Final decision: Fail."、issues[] 如实记账完整缺陷（对称差 8.33%>3% + 右留白 16.65%>10% md 档阈值，双规则真缺陷）。机制 = 输出契约 verdict 先行 × 自回归 write-once：结论字段在作业之前只能靠目视先验猜、发射后不可撤回；正确结局 = fail + advisory →「通过(附建议)」建议修改项，实际 = pass → 真缺陷蒸发（同用例 UX-H-06 反向误报，一条用例双向全错）。用户定性：非常严重的漏报型误判。golden 2.17 = fail 侧反方向实录，本例 pass 侧正向实录——双向证据齐，第二次实录上代码。

**变更**（runner-only 发布——prompts 契约与版本零触碰，2.2.19 先例；audit_rule 契约文案随下版 prompt 发布随动）：
- **assets/hypium/llm_judge.py**：
  - `audit_unsubstantiated_pass`（新，挂 aggregate_checks 同位）：verdict=pass 且 issues 非空（规范化后）→ 机械升 fail + reason 前缀「issues 已记录缺陷但总体声明为 pass，已按 issues 审计链校正」+ audit_warning 留痕 unsubstantiated-pass。与 aggregate_checks 同教义：只升不降——漏报/假 pass 的代价远大于多报；升级方向机械做，降级方向经重判二次举证（settle_rejudge）。下游零改动自动到位：verdict 变 fail → apply_advisory_mark 盖 advisory:true → issues 条目传播（v2.2.17）→ 汇总单列 advised → 04/ux_sync 建议修改项。
  - `audit_judgment`：①unsubstantiated-fail 加窄豁免——audit_warning 已含 unsubstantiated-pass（已校正）时跳过，防已校正终态被互踩进重判（其审计链支撑 = issues 记账本身；未校正的「fail + 无支撑」形态照旧触发）；②新增 conclusion-mismatch——check.evidence 尾窗（尾约 300 字）终判词（Final decision/最终结论/Verdict + pass|fail，尾窗内最后一次说了算）与该 check 自身 verdict 矛盾（双向）标警；对比对象只限 check 自身、不比对整体（多 check 项「某 check 尾词 pass 而整体 fail」是合法场景——误伤收紧）；③warning 落盘从整串覆盖改先并入既有再 join（UX-H-03 bg_exempt 块同款合并模式）——旧路径无既有值时逐字一致，存量重放零差异。
  - `needs_rejudge`：conclusion-mismatch 入强制集合（旁路零数字规则，同 fabricated-geometry 同位）；已机械校正（unsubstantiated-pass 在场）时 conclusion-mismatch 只留痕不触发——机械校正已是终态，不对已校正判定再掷骰子；unsubstantiated-pass 自身不触发重判。
  - `CM_REJUDGE_ADDENDUM`（新）：终判词一致性重判指令，镜像 USF_REJUDGE_ADDENDUM 分守卫思路（该场景证据本就在场，缺的是 check 尾词与其自身 verdict 的一致性——「补证据」主指令不对症）；重判接线 USF 优先、CM 次之。
  - settle 分支零触碰（工单沿革备注：v1 曾设计的 settle 新分支方向反了——照搬 fail 侧降级路径，全删净简化）。
- **测试**：新增 `tests/test_unsubstantiated_pass.py` 21 案 7 组——标本全链重放（fixture 拷入、原件零触碰：升 fail + advisory:true + issues 条目传播 + advised 谓词 + 双命中留痕 + 豁免重判）、非 advisory 计 failed、pass+空 issues 不动、防互踩 + 未校正 fail 零扰动、conclusion-mismatch 正反例（含「check 尾词 pass 整体 fail」合法场景、尾窗外、最后说了算、中文词、skip 不参与）、强制重判 + 已校正豁免、CM 指令 + prompts 零触碰契约（version 钉 2.2.20、UX-H-01 全库唯一 advisory 项）。
- **evals/golden-cases.md**：2.20 入册（pass 侧三重矛盾实录，与 2.12/2.17 凑双向判例；行号顺 2.19 接续）。

**兼容性**：无 issues 的 pass 与全部 fail 判定零影响（触发面 = pass+issues 非空，语料实证仅标本形态）；audit_judgment warning 合并改写对无既有 warning 的存量判定逐字一致；UX 修复复验（UXR）、汇总、报告、ux_sync、settle 三分支、prompts 库零改动。

**验证**：全量 **195 passed + 11 subtests**（基线 174+11 零回归 + 新增 21）。68 份真实判定全量重放（Desktop 判定件全集 output\**\judgments\*.json；工单分析期 61 份语料后续增长）：标本 + revalidate-b02-20261123-205832 HEALTH-761eacee UX-H-01（同型第二例真矛盾——pass + issues 完整量化记账左 184px/8.33%、右 368px/16.65% 超 md 档阈值 + check 尾笔 "Conclusion: Fail."）双命中，其余 66 份逐字段零差异（verdict/reason/audit_warning 全同、零新增、零异常消失）；误伤实证 0。重放 harness：`Temp\opencode\usp_replay.py`（离线重放惯例：几何/背景/引用审计需 captures 输入，按不可复现项全量入账，本语料实测消失账本为空）。

## 2.2.20（2026-11-23）——UX-H-03 v4.25 字号判据四条款：fail 发起权条款化 + 截断样本剔除（成对同批 pipeline v2.5.7 复验半径）

> 背景（shopTest 会话 2026-11-23 实证）：三轮 12 个 UX-H-03 字号判定（11 用例，2 对重复用例 token 浪费另账）2 fail **均为误判**——run-20261123-134600 HEALTH-f170d（md 首页）：副标题容器 H=32px 实为截断残高（底边=List 底=1980，完整行框 39px——同组件 sm 侧实测），judge 以残高「推算 16-18px」判 fail，无算术路径（越规则发明）；run-20261123-142000 HEALTH-4c0d（sm 商品页）：全部实测读数 ≥39px（阈值 24px@480dpi），仅凭「视觉约 20px」目测推翻判 fail（D 越权）。**两案全部实测数字没有一个低于阈值——唯一低于阈值的数字都是未经测量的目测/推算**。同批 pipeline v2.5.7（复验半径升级）使此类 UX 复验轮可整 Issue 重验，本笔堵住误判源头。

**变更**（四条款，①承重墙②③④关门；合成真阳性三轮猫鼠实证后追加四条精确化条款）：
- **assets/hypium/prompts/UX-H-03.md**（字号检测方法节重写，其余节零触碰）：①**fail 发起权条款化**——仅两条路径：B 容器级主指标（措辞升格为「存在至少一个有效样本」读数低于附注 px 值，f170d/4c0d 两案的实测读数均不满足即不可发起）；A+C 双条件缺一不可且仅限中文满行样本（W/N 满行限定——625px 宽容器 W/N=41.7 虚高 32% 实证；删除旧「非中文以 B 与 D 为准」授权）。全部有效样本读数均不低于阈值 → 判 pass。②**样本有效性节新增**——截断嫌疑样本（滚动容器子孙且底边≥容器底−2/顶边≤容器顶+2，水平容器同理左右；**包含关系必须成立**，容器外底栏标签边缘重合不算——tabbar 实证反例）的容器高度是截断残高而非上界（残高 32px/完整行框 39px 实证），一律剔除不得参与 A/B/C、不得以残高或比例推算；剔除后无有效样本判 skip 注记「截断样本，字号取样不足」；**截断嫌疑以机器注记清单为唯一权威**（自创「疑截断/单行紧凑」嫌疑剔除无效——第 5 跑逃逸形态堵口）。③**D 无判定发起权**——不得以视觉目测推翻实测读数（墨迹高≈字号 0.6–0.9 倍，「视觉约 N px」不得与阈值比较，4c0d 实证禁止复现）。④「不得仅凭单一指标下结论」自 v4.25 废止（与 B 主指标地位矛盾），改「不得以任何未经测量的数值发起或推翻判定」+ B/A+C/D 三者地位明示。合成真阳性（SYNTH-smallfont-18b1：18b1 副本副标题 H 改 22px<24px 阈值）三轮逃逸实证后追加：**阈值比对零容差**（22px<24px 即 fail，不得以「差值小/渲染容差/临界通过」放行——第 1 跑形态）；**pass 以完整枚举为准**（checks 逐条列全部有效样本读数，漏列低于阈值样本=数字-结论矛盾，「最小值为 X」须与枚举一致——第 2 跑形态）；**W/N 读数不得反向放行 B 命中**（A 仅在 B 未命中时参与且仅限满行——第 5 跑形态）。
- **assets/hypium/llm_judge.py**：`_h03_scroll_container_note` 扩 v4.25 截断嫌疑文本清单——扫描改携带滚动祖先链（DFS per-branch），文本节点属任一几何达标滚动容器（与垂直/水平分流同源）子孙且边缘贴合 ±2px（垂直看上下边/水平看左右边）时列入，跨帧按 (文本,bounds) 去重、上限 6 防膨胀；清单在场时附字号剔除判读段（残高≠上界/剔除后 skip 注记/容器外不适用）。头部 v4.24→v4.25，docstring 随注。真实 dump 数字全链验证：md 副标题 [751,1948][1376,1980]（底边=List 底 1980）与贴底完整标题 [66,1881][691,1979] 命中清单（后者属「完整文本误标」接受代价——注记只是清单不否决判定）；tabbar 首页 [0,1980][532,2084] 非子孙不列；sm 副标题 [600,2114][1074,2153]（距底 37px）不列零噪音。
- **assets/hypium/llm_judge.py `parse_json_answer`**：Extra data 分支新增平衡候选扫描（v2.2.20 配套）——模型自我修正形态（首份 JSON 闭合 + 复核评论 + 第二份更正 JSON，SYNTH-smallfont-18b1 两跑实证、解析全炸「判定调用失败」）下贪心首尾大括号连成一段报 Extra data；逐位 raw_decode 收集可完整解析的顶层候选（解码成功即跳到其后，嵌套对象不入选），**取最后一份（后发者胜**，与 04 渲染 last-wins 同款幂等哲学）；第二份截断无闭合不入选、贪心路径照旧。回归 `assets/hypium/test_llm_judge_parse.py` 扩 T8（双 JSON 后发者胜）/T9（尾份截断回贪心）/T10（嵌套不入候选）三案，10/10。
- **assets/hypium/ux_judge_prompts.json**：version 2.2.20（2.2.19 为 runner-only 未动 prompt 库，本笔跳号续 2.2.20）。
- **测试**：新增 `tests/test_h03_v425.py` 13 案（prompt 四条款契约 + 废止句在场形态 + 零容差/枚举/机器清单权威/W/N 禁反向锚 + 注记截断嫌疑 md/sm/横滑/嵌套祖先/跨帧去重/cap/不可见节点，fixture 用真实 dump 数字）；版本钉 4 处随动（test_h03_v420_v421 / test_minimal_migration / test_unsubstantiated_fail / test_adapt_quantitative_verdict）。
- **assets/agent_ux_health.md**（review 加固补同步——维护契约「Synchronize standards and runtime prompts」漏网，v4.18→v4.24 每次判据升级均同步、本笔初版漏）：§3 字体大小检测方法同步 v4.25——指标地位主次句替换「必须多指标交叉验证」（废止句退役）、A 行补满行限定、D 行改无判定发起权；新增「样本有效性」小节（截断嫌疑定义/机器注记唯一权威/残高剔除/无有效样本 skip）；判定规则改 fail 发起权双路径（B 零容差 + W/N 禁反向放行、A+C 双条件缺一不可限中文满行、删「非中文以 B 与 D 为准」旧授权、规则 3「D 视觉确认」退役为观察备注）；可靠性论证与禁止行为同步（未测量数值禁发起/推翻 + 两误判实证）；L416 版本链补 v4.25。
- **evals/golden-cases.md**（review 加固补立判例——P2 门 2.11→2.18 每次真实误判→修复均入册、本笔初版漏）：2.19 入册（f170d 截断残高推算 + 4c0d 目测推翻实测双误判 + 合成真阳性四逃逸形态 → v4.25 四条款修复 + 期望终态；表行号顺 2.18 接续非版本号）；2.17 尾挂账行升格「证据齐备待立项」（逃逸形态实录已齐）。

**兼容性**：UX-H-01/02/04/05/06 及 UX-H-03 排版子意图（决策表/排除项③④⑤⑥）零改动；注记对无截断嫌疑的页面零新增行（零噪音）；UX 修复复验（UXR）通道零改动；parse_json_answer 行为变化仅限「双完整 JSON+杂文」形态（原为硬失败「判定调用失败」），单 JSON/转义修复/无 JSON 路径零变化（T1-T7 回归锁定）。召回诚实边界：提示词层经合成真阳性五跑验证可收敛（B 路径真阳性 fail 最终达成），但模型对「树证据与截图冲突」场景的抵抗是概率性的——三轮逃逸形态（容差叙事/漏列/自创截断+W/N 反向）全部落规，机器侧防线（P3 数字-结论复算：枚举数字 vs verdict 机械复核）已攒齐三份复现证据，挂账待立项；真实语料内「容器带内边距+非满行」罕见形态（≈0）不回归。

**验证**：全量 **174 passed + 11 subtests**（基线 161+11 零回归 + 净增 13）+ 解析回归 10/10。终版提示词真机重判矩阵（qwen3.8-max，Temp 副本、原 run 零触碰）：f170d md 首页 fail→**pass**（截断嫌疑清单 3 处含肇事 48dB 副标题、有效样本 42/49px 承判）；4c0d sm 商品页 fail→**pass**（嫌疑 6 处全剔除、「最小有效样本 H=39px」）；18b1 pass→**pass**（注记在场、零漂移）；合成真阳性 SYNTH-smallfont-18b1（H=22px）→**fail**（B 路径按设计发起，bounds/H/阈值引用齐全）——误判对 2/2 修正 + 召回保持。

## 2.2.19（2026-11-23）——--run-dir 判定终了自动渲染 04（S2，配 pipeline v2.5.6 S1）

> 背景（readTest run4 实证，2026-11-21）：UX 修复轮不走 health_batch，llm_judge `--run-dir` 判完 03 已写而 04-ux-report.html / run-state.json 无人生成——缺口对下游不可见（workflow read 对缺 run-state 静默放行），同会话 report_builder 手动执行率 3/5。pipeline 侧 v2.5.6 S1 已让采集侧（health_batch 阶段 4 收尾）自动出报告；本笔补判定侧（UX 修复轮/最终轮）缺口。

**变更**：
- **assets/hypium/llm_judge.py**：`--run-dir` 批量模式（含 `--refresh-only` 收尾）03 聚合后新增 `auto_render_report(run_dir)` 钩子——subprocess 调兄弟 `multi-form-test-pipeline/assets/hypium/report_builder.py --run-dir`（三技能同目录部署契约，与 pipeline 侧 generate_cases.judge_check_command 反向同款推导；兄弟缺席即跳过）。**pipeline 形态守卫**：run 无 `cases/*/case.json`（ux-judge 独立消费的裸判定目录）时静默跳过——report_builder 会按空 run 重写 03，守卫保护 llm_judge 自身汇总产物不被覆盖（test_minimal_migration 实证回归后修复）。best-effort：调用失败/退出码非 0 只警告不拖死判定（03 仍为有效产物，消费侧由「缺 run-state 即拒读」兜底）；subprocess 读取固定 utf-8+replace，防 Windows 本地编码在警告路径抛线程异常。`--case-dir` 逐例模式不挂（频繁 spawn；边判边刷新 03 照旧由既有路径覆盖）；`--no-refresh` 分支不挂（03 未刷新，收尾统一 `--refresh-only` 时触发）。
- **测试**：新增 `tests/test_auto_render_report.py` 6 案（兄弟推导形状 / 兄弟缺席跳过不抛 / 失败仅警告不阻断+调用参数 / 裸目录形态守卫不触发 subprocess / 源锚恰两挂点 / --refresh-only 端到端出 04+run-state）。

**验证**：全量 **161 passed + 11 subtests**（基线 155+11 零回归 + 新增 6）。UX 修复轮端到端兑现待 bundle 同步后真 run 复验（与 golden 2.17/2.18 同批观察哨）。

## 2.2.18（2026-11-19）——判定层纯化：v4.19 呈现层机制退役 + 量口径四钉（两例 lg 档阈值内误报 fail 实战修正）

> 背景（2026-11-19 实战 run 两例 UX-H-01 lg 档误报 fail，数字链均全对、均自述满足对称与阈值后换框架推翻）：
> 案例1（golden 2.17）：内容容器 GridCol 居中、左右各 531px/16.68%，对称差 0%≤3%、两侧各 ≤20% lg 档阈值应 pass——模型自述「虽满足对称性且未超阈值」，却编造「依据 v4.18 断点豁免废止规则及数值先行原则需报告具体留白数值供人工复核」判 fail，自注「按 v4.19 规则此项为建议修改(advisory)，不构成阻断性失败，但判定侧仍输出 fail 以触发报告层重分类」。根因三层：①v4.19 呈现层措辞（建议修改/不构成失败/advisory/重分类/仍照常输出 fail）经 load_prompt_library 全文送达判定请求——advisory 是配置+机器注记，模型无需知道；②「检出异常」歧义 → 倒推「建议修改需 fail 才触发」——fail 被当上报通道（用户裁定：误报）；③system.md 规则 8 尾句「宁可 fail 留人工复核」句式被借用。审计全放行：unsubstantiated-fail 只查 checks 无 fail 检查项、fabricated-geometry 只查数字自洽——无「fail 理由对应真实判据分支」审计。v2.2.12 防的是建议级放松判定，实战冒出反面：advisory 让 fail 廉价。
> 案例2（golden 2.18）：设置页侧边 TabBar 288px + 内容 GridCol [771,285][2702,2148]，区内量测已对（左 483px/16.7% vs 右 482px/16.6%，自述「虽看似对称」），却换全屏基把侧栏折进左空白（771px/24.2% vs 482px/15.1%，差 9.1% > 3%）判「严重不对称」fail，另追加非判据「内容未充分利用大屏空间」。四洞：量口径定义句字面全屏锚定（771 定义值 vs 483 扣除值双值并存无裁决）、尾句「扣除只影响量多少，不参与门槛」双轨读法（本意防扣了强推 pass，字面放行不扣强推 fail）、留白 % 基未钉死（base-shopping：谈阈值用区内 16.7%、谈对称换全屏 24.2%）、侧栏组合无 worked example。侧边导航栏系大屏推荐适配形态——误报惩罚正确适配，设置类页面 lg 档结构性复发。两案同签名（数字对 → 换框架推翻 → fail）：同一 fail 廉价化的两个攻击面——案例1 编造出口、案例2 绕过入口。

**变更**：
- **assets/hypium/prompts/UX-H-01.md**：①v4.19 节重写纯判定语义——两侧各 ≤ 档位阈值且对称 → pass；档位阈值是唯一量判依据；数值链按「数值先行」写入 checks 即完成报告义务，verdict 只由本判定标准决定。删全部呈现层词汇（建议修改/不构成失败/advisory/重分类/verdict 不改写/判定纪律不因建议级而放松）——模型不知道建议级即无从放松，无知优于警告；②量口径尾句改写——可交互带扣除后的左/右留白量是唯一参与规则一/规则二比对的量，未经扣除的屏边距不作为比对量、不得另立全屏基重算对称性（v2.2.18 单口径）；补侧栏 worked example（TabBar 288px、内容容器起于 771px → 左留白 = 771 - 288 = 483px 不是 771px）+ 反锚句「内容区起点到屏幕左缘的总距离不是左留白」；③规则二补「留白 %、左右差 % 一律以屏宽为基（与规则一同基），不得换算内容区宽度等其他基」；④第一步定容器 chrome 枚举补「侧边导航栏」
- **assets/hypium/prompts/system.md**：规则 8 尾句「布局树无法确认条目数时照常判定——宁可 fail 留人工复核」→「照常判定、不虚 skip」（借词来源 + fail 倾向指令，与「照常判定」语义冲突）；句内「人工补数据按分类重测复核」保留（流程语义非判定出口）
- **assets/agent_ux_health.md**：零改动——v4.19 机制说明 L155 已在场，判定层与人侧标准解耦，人侧信息零损失
- **assets/hypium/ux_judge_prompts.json**：version 2.2.18
- **测试**：test_h01_v417 v4.19 锚拆三测试（纯判定语义正锚 / 呈现层词汇零容忍负锚——六词卫生扫及于全部 prompts/*.md 含 system.md，句内「分类重测复核」流程语义保留不在负锚 / 人侧标准保留锚防顺手删）+ 量口径四钉新测试（旧尾句「不参与 pass/fail 门槛」零残留 / 唯一比对量 / 屏宽基 / worked example / 反锚句）；版本钉 4 处随动（test_unsubstantiated_fail / test_h03_v420_v421 / test_minimal_migration / test_adapt_quantitative_verdict）
- **evals/golden-cases.md**：2.17/2.18 判例入册（P2 门误判回灌序列顺延——表行号沿 2.16 之后接续，非版本号）

**验证**：全量 **155 passed + 11 subtests**（基线 152+11 零回归 + 净增 3）。LLM 行为验证记观察哨：两例待 bundle 同步后下一次真 run 复验 pass；P3 数字-结论矛盾审计（机械复算 % vs verdict，v2.2.86 同族）挂账待复现证据立项。

## 2.2.17（2026-11-18）——建议级条目传播：advisory 注记写入 issues[] 明细（成对同批 pipeline v2.5.0「UX 修复复验模式」）

> 背景（review E 项）：workflow ux_sync 的建议级过滤按**条目**进行——失败明细 `issues[]` 中 `advisory is True` 的条目跳过、失败明细全部为 advisory 时按通过收口；而其 read_run 现不转发行级 `advisory` 字段（三字段缺口：item_name/issues[]/advisory），且判定行即便行级带 advisory，条目级过滤通道也拿不到。不传播则 UX 修复复验轮的建议项（UX-H-01 留白）会全部按真失败回写 uxIssues，advisory 终局裁决（2026-11-17 用户裁决「不再做」= 纯建议用例不拦截、不修复、不污染统计）在复验通道失效。传播与剥离同一不变量：fail+advisory 行逐条标记，改判 pass 行级与条目级一并剥净（review F5）。

**变更**：
- **assets/hypium/llm_judge.py**：`apply_advisory_mark` —— advisory 检测项 fail 判定在行级注记之外，同步把 `advisory:true` 写入 `issues[]` 每条 dict 明细（非 dict 元素跳过不炸，规范化前置照旧）；pass/skip 与非 advisory 项零传播。`settle_rejudge` R-a 采信审计链改判 pass 时，剥除从行级扩到条目级（`issues[]` 每条 `pop advisory`）——pass 行不得残留建议注记。判定规则、阈值、谓词 `is_advisory_fail` 零变化。
- **assets/hypium/ux_judge_prompts.json**：version 2.2.17。
- **测试**：新增 `tests/test_issue_level_advisory.py` 6 案（条目传播 / pass·skip·非 advisory 不传播 / 畸形条目防御 / issues 缺席不炸 / R-a 条目级剥净 / 谓词零变化）；既有版本钉 4 处随动（test_adapt_quantitative_verdict / test_h03_v420_v421 / test_minimal_migration / test_unsubstantiated_fail）。

**验证**：全量 **152 passed + 11 subtests**（基线 146+11 零回归 + 新增 6）。线上兑现依赖 workflow read_run 三字段缺口修复（条目级 advisory 其 reader 现不转发）——本仓侧传播已就位，联调时一并验证。

- **补漏（2026-11-19 推送后 review，同版不另占号，先例 v2.3.10/0c917da）**：`references/result.schema.json` 补声明 `issues[]` 条目级 `advisory`（v2.2.12 行级声明的随动遗漏——2.2.17 新增的公共消费字段没进公共契约文件；schema 无 additionalProperties 约束不属违约，补声明即补语义）+ 行级 advisory description 补 v2.2.17 传播注；`test_result_contract.py` 补两钉防静默删。

## 2.2.16（2026-11-16）——system 规则 10 定量措辞硬判：叙事性宽容禁用于定量判据（方案5·②，成对同批 pipeline v2.4.7「pass 即终态」）

> 背景（CaseAdaptiveLayoutStretch5 会话 2026-11-16T06-32-06 实证）：UI-005 检查项「两卡片等宽」，md 档 bounds 实测 955px/1120px（差 15%）、sm 档 390px/555px（差 42%），判定器以「差异约15%，**属正常边距/间隙分配范畴，视觉基本等宽**」放行 pass——叙事性宽容重释了定量措辞（且归因失真：165px 是卡片宽度差，不是边距）；执行侧随后从 pass 证据疑点自主发起修复轮 2，用户裁决：pass 的语义必须唯一，该 fail 的第一轮就 fail——「等宽」在定量判据下无灰区可解释。规则 7 定的是证据分级（bounds 优先），规则 10 补 verdict 语义（数值比对即终局），两层正交、编号独立。

**变更**：
- **assets/hypium/prompts/system.md**：全局强制规则新增第 10 条「定量措辞硬判（v2.2.16）」——定量判据（等宽/等分、宽度差、列数/行数/条目数、占比、尺寸上限、间距等）verdict 一律按布局树 bounds 实测值与措辞数值比对得出，比对不满足即 fail，禁「视觉基本等宽」「属正常边距/间隙分配范畴」「视觉可接受」等叙事性宽容措辞放行（叙事性宽容只适用于纯定性措辞检查项）；默认容差表：**等宽/等分 = 宽度差 ≤ max(较宽一方 × 2%, 2px)**（2px 绝对下限吸收小元素渲染取整噪声，review F8）、列数/行数/条目数 = 精确匹配（规则 7/8 已定）、占比与尺寸上下限 = 按措辞数值硬判；措辞显式写容差的从措辞，默认表只在措辞未定时兜底。
- **assets/hypium/ux_judge_prompts.json**：version 2.2.16。
- **测试**：新增 `tests/test_adapt_quantitative_verdict.py` 4 锚（规则 10 头部与 verdict 语义 / 叙事宽容禁令例句 / 默认容差表全表 / prompts.json 版本钉）；既有版本钉 3 处随动（test_h03_v420_v421 / test_minimal_migration / test_unsubstantiated_fail，review F6 枚举防半升级）。

**验证**：全量 **146 passed + 11 subtests**（基线 142+11 零回归 + 新增 4）。线上实证（955/1120 → fail）待 bundle 同步后下一次真 run 兑现——离线测试钉提示词契约，LLM 行为验证记观察哨：真 run 出现「定量检查项 + bounds 实测超容差仍 pass」→ 提示词硬判失效，升级 audit 代码层拦截评估；混合措辞意图（「等宽铺满，视觉协调」）被整体归入定性侧的风险并入同一观察哨。成对同批闭环：pipeline v2.4.7「pass 即终态」同日落位——判据先行封死后，pass 才是可信终态。

## 2.2.15（2026-11-13）——UX-H-03 排除项⑥滚动容器内截断豁免（v4.24）：单帧无法归因的截断/裁切不判 fail（方案3）

> 背景（run-20261113-0620 HEALTH-107a6fe2c2139d59 UX-H-03 fail 实证，横屏 2584×1828 商城页）：List 滚动容器（scrollable=true）内 GridRow 首行 4 张 164px 紧凑卡被判「卡片内部元素挤压裁切」结构性缺陷 fail——模型目视「¥3999 上方被裁/已售1.2万 下方紧贴容器底边」推翻**全部达标的容器高度指标**（B 指标 55px/35px 均 > 22px 下限），并把静态 GridRow 栅格目视为「顶部横向滚动商品预览区」。根因：滚动容器内单帧截图无法验证「滚动后内容是否完整可见」，目视截断在「滚动位置投影」与「结构性裁切」之间不可区分——v4.21 注记已注入且 List 已识别，模型仍走「内部挤压裁切」正面判据入口判读级豁免不够。用户裁决 2026-11-13：可滚动前提下误报概率远大于漏报，滚动容器内截断一律不判 fail（与 v2.2.9 悬浮衔接、v4.21 ④末态不满铺同向，滚动语义体系第四块拼图）。

**变更**：
- **assets/hypium/prompts/UX-H-03.md**：判定标准 3 排除项扩六类（v4.24：⑥ 滚动容器内截断豁免——垂直/水平滚动容器内及其视口边缘的内容截断/裁切，单帧无法区分滚动位置投影与结构性裁切，不判 fail、确需定性判 skip 注记「滚动容器内截断，单帧不可归因」，禁止对滚动容器内内容以目视「被裁」适用「内部挤压裁切」正面判据，附本案实证引用）；结构性正面判据「卡片内部元素挤压/裁切」收紧为**滚动容器外**（滚动容器内走排除项⑥）
- **assets/hypium/llm_judge.py**：`_h03_scroll_container_note`（v4.21→v4.24）——容器扫描补**水平滚动容器**（宽>屏宽80% 且高<屏高20%，几何分流照 v2.2.5 同源；此前只扫垂直——横向条带的视口边缘截断是本案误报形态的典型场景）；tokens 补 swiper + **Grid 精确匹配**（t=="grid"——GridRow/GridCol 断点栅格不滚动、GridItem 是条目，子串 "grid" 三者全误命中必须排除）；判读句加排除项⑥口径（skip 注记「滚动容器内截断，单帧不可归因」+ 正面判据滚动容器外限定）；护栏不变（树缺失/不可读/退化<10 节点→空串、无垂直且无水平容器→空串、逃生阀 HYPIUM_H03_SCROLL_NOTE=0）；跨帧合并 horizontal 按 (type,bounds) 去重随既有口径；UX-H-06 v2.2.5 注记零改动
- **assets/agent_ux_health.md**：排版排除项五类→六类（⑥ + 本案实证引用）；「滚动位置表现」清单与处置补截断/裁切口径（skip 注记双口径）；L416 版本链补 v4.24
- **assets/hypium/ux_judge_prompts.json**：version 2.2.15
- **测试**：test_h03_v420_v421 排除项锚加⑥（「滚动容器内截断豁免」/skip 注记文案在场）+ 版本钉；test_h03_scroll_note 扩三用例（水平容器扫描、Grid 精确匹配与 GridRow 排除、截断豁免判读句与正面判据滚动容器外限定）+ docstring 契约更新；test_minimal_migration / test_unsubstantiated_fail 版本钉 2.2.14→2.2.15

**验证**：
- 全量回归 `pytest tests/`：**142 passed + 11 subtests**（基线 139+11 + 新增 3，零退化）
- 实证重判本案：HEALTH-107a6fe2c2139d59 Temp 副本（judgments/UX-H-03.json 删除后 A2 续判单项补判，判定模型 qwen3.8-max）——**fail → pass**（verdict 链干净：无 unsubstantiated-fail、无 fabricated-geometry；1 条 generic-reason 风格观察 = reason 短语「布局正常」命中 pass 侧笼统话术黑名单 `_GENERIC_PATTERNS`，不否决判定、不触发重判 rejudged=0，judgments 与 result.json 双落盘一致；预期 skip、实际判「无结构性排版缺陷」直接 pass，更强）：字号走 **B 指标主判**（最小容器 H=35px > 22px 下限「指标B全部达标」，不再以 D 目视推翻达标 B 值）；第三行仅 1 卡正确归排除项④滚动末态不满铺；首行 4 列栅格列宽/间距均匀分析，不再判「内部挤压裁切」。请求在场断言：v4.24 机器注记 + 排除项⑥ + skip 注记文案 + 正面判据滚动容器外限定全部在判定请求；注记 DOM 扫描行另含高 Swiper（h>30% 屏高）按 v2.2.5 同款几何规则归「垂直滚动容器」——翻页位置投影的豁免语义仍适用，与 UX-H-06 既有行为一致，非缺陷

## 2.2.14（2026-11-13）——LLM 判定器参数自适应：400 参数契约不兼容按错误文本点名适配（方案2）

> 背景（k3 炸单实证，harmonybot-session-2026-11-13T06-29-58 L4310，run-20261113-030500 首轮判定全 interrupted）：错误原文 `{"error":{"message":"invalid temperature: only 1 is allowed for this model","type":"invalid_request_error"}}`——k3 API 锁 temperature=1，判定器固定发 0（贪心解码设计）→ HTTP 400 全量炸单。诊断定性：参数契约不兼容，非页面缺陷非鉴权；A3r 换 qwen3.7-plus 属换模兜底，本次落通用机制（按错误文本点名参数适配，非模型特例）。同族适配面：enable_thinking（DashScope 私有参数，严格网关 Unrecognized request argument 拒收 → 剔除）、max_tokens→max_completion_tokens（o 系改名要求 → 映射）。

**变更**：
- **assets/hypium/llm_judge.py**：
  - 采样参数（max_tokens 8192 / temperature 0 / enable_thinking False）从 chat() 内联字面量迁至 `LLMJudge.BASE_REQUEST_PARAMS` 类常量（注释史随迁）
  - `chat()` 返回值扩为三元组 (content, usage, adaptations)——adaptations 本调用私有，并发判定（v2.2.16 共享 child judge 多线程）下零竞态
  - 新增 `request_params()` / `_effective_params_locked()` / `_adapt_params_on_400()`：400 且错误文本点名采样参数 → 适配后**免 sleep 立即重发**（原参数重发必再 400）；适配记忆 `_ADAPTED_PARAMS` **类级** = 本 run 进程内跨 case/跨 child 生效（judge_cases 每 case 经 for_case 建独立 child，实例属性带不动——方案定稿时「实例记忆」的落地修正）；未点名参数/适配不动 → 原有 raise+sleep 重试链不变（max_retries 兜底，无死循环）
  - 审计链双轨修正：judge_item 的 requests 证据 request_options 改为 `**judge.request_params()` 与实发 payload 同源（此前硬编码 8192/0/False，适配发生后证据与实发脱节——证据先于 chat() 落盘 = 预发参数快照）；本项判定途中发生的适配落判定条目 `params_adapted`（judgments/*.json + result.json results[] 留痕）
  - 模块注释补参数自适应段
- **assets/hypium/ux_judge_prompts.json**：version 2.2.14
- **测试**：test_minimal_migration / test_unsubstantiated_fail / test_h03_v420_v421 版本钉 2.2.13→2.2.14；6 处 mock judge 契约跟进（chat 三元组 + request_params，test_single_frame_scroll_note / test_h03_scroll_note×2 / test_selected_upstream_fixes / test_background_exemption / test_minimal_migration×3）；新增 test_param_adaptation.py（k3 错误原文复刻免 sleep 重发、类级记忆跨实例、enable_thinking 剔除、max_tokens 改名映射、无关 400 走原重试链、request_params 随适配走、judge_case 全链审计双轨——首 case 中途适配留痕 + 次 case 预发即带适配参数）

**验证**：
- 全量回归 `pytest tests/`：**139 passed + 11 subtests**（基线 132+11 + 新增 7，零退化）
- k3 真跑验证：砍掉（用户无 k3）→ 挂账观察哨：k3 类「API 锁参数」模型接入时首判即验证（预期 400→适配→200 单项闭环，params_adapted 落审计链）

## 2.2.13（2026-11-10）——单位口径治理三合一：UX-H-03 字号 8vp 下限反转（v4.20）+ 判据无单位默认 vp + 排版滚动位置语义（v4.21）

> 背景①（v4.20，用户裁决 2026-11-10）：UX-H-03 字号上限 100px（v4.3）为工程启发式，无官方锚点——业内（鸿蒙/Material/Apple）均无字号上限定义，官方唯一硬门槛是设备分档下限（手机系 8vp）；上限判据事故史全为假缺陷（golden 2.9 IME 键帽 160px、golden 2.12 零支撑 fail 家族）无真阳判例。判据整体反转为纯下限 **≥8vp**：W/N 与 H 均为字号上界估计→下限判定无需余量；B 容器级为主指标（语言无关）、A+C 仅限中文（拉丁/混合文本 W/N 系统性偏低约一半）、D 视觉兜底；density 缺失→子意图 skip+注记不猜系数。检测项名随语义改「大图小字」。
> 背景②（无单位默认 vp，开发约定 2026-11-10 确认）：开发 decision 的宽度判据有时写 px、有时写 vp、有时不写——裸数值不走「N vp」换算附注（`_RE_VP_VALUE` 只匹配显式 vp 字样），LLM 可能直接拿它比 px 证据差 density/160 倍。以声明规则落地（unit_context_block 两分支 + system.md 规则 6）：尺寸/间距/位置类无单位数值默认按 vp 口径换算比对，百分比/条目数/倍数/时长不适用；不做机器附注（「哪个裸数字是尺寸」是语义判断，盲扫误伤），源头不补写单位保持开发原文（审计链溯源）。
> 背景③（v4.21，实证 run-20261110-185825-160de6af HEALTH-e14343c9caedad15，SN 6HQ0226213000123 折叠展开态 1828×2584@440dpi）：瀑布流末页 FlowItem×3（变高咖啡杯卡 1079px vs 同行 574px）+ 右侧列断档被判「瀑布流严重错乱」fail（confidence 0.95）——树内「已经到达底部」Text 与 Scroll 容器未被读取，同帧 UX-H-06 却正确引用单帧滚动事实+到底标记判 pass。根因四层：瀑布流变高语义缺失；单帧滚动语义只覆盖 UX-H-06；v4.1 排除项方向词不含横向列间断档；悬浮衔接截断无划界条款。共性能力「滚动容器瞬时视口状态 ≠ 结构性布局缺陷」落地 UX-H-03（能力通用、落地定向——各通道处置动作随语义各异，未实证误报的通道不预铺规则）。

**变更**：
- **assets/hypium/prompts/UX-H-03.md**：判定标准 1 反转为 8vp 纯下限（v4.20：100px 上限及 105/140/240 阈值表、超标四规则、110px 示例全废止；density 缺失子意图 skip+注记）；判定标准 3 排除项扩五类（v4.21：③瀑布流/变高布局语义——树含 WaterFlow/FlowItem 即瀑布流，卡片高度差是设计本意；④滚动容器末态不满铺——单帧或滚动末帧数据/布局归因不可分，不判 fail、需定性判 skip 注记「滚动末态不满铺，数据与布局归因不可分」、禁止「应该有更多内容」「懒加载可能失效」改判 fail；⑤悬浮衔接截断归遮挡口径）+ 结构性正面判据（重叠/越界/挤压/零负间距照常 fail，防过宽豁免）；字号方法节重写为下限判定规则（B 主指标语言无关 / A+C 限中文——拉丁文本 W/N 偏低约一半以 B、D 为准 / D 视觉兜底）；跳过注记与引导页文案随检测项名更新
- **assets/hypium/llm_judge.py**：
  - 新增 `_h03_scroll_container_note`（v4.21 机器注记）+ 词表常量 `_LIST_END_MARKERS`（已经到达底部/没有更多/到底了——保守子串匹配，命中才注记不阻断排除项适用；「查看更多/加载更多」不在词表不误命中）。扫描口径与 v2.2.5 `_single_frame_scroll_note` 同源并扩展 waterflow token；**不限截图张数**（滚动序列末帧同样适用——与 v2.2.5 单帧限定的有意设计差异）；附加条目节点计数（FlowItem/GridItem/ListItem——多帧证据跨帧合并：容器按 (type,bounds) 去重、计数取各帧最大防虚增、终结标记按文本去重）。护栏同 v2.2.5（树缺失/不可读/退化 <10 节点→空串）；无滚动容器→空串（非滚动页照常判定）；逃生阀 `HYPIUM_H03_SCROLL_NOTE=0`；UX-H-06 既有注记零改动（回归测试锁定）。接线进 judge_item 组包位（single_frame_note 之后并列注入）
  - `unit_context_block` 两分支补无单位默认 vp 声明（有 density：按本机系数换算比对+适用范围排除项；无 density：与 vp 判据同受未换算禁比约束）；附注示例格式对齐实际渲染 `[≈24px@density480]`
  - 模块注释同步 v2.2.13 两条（无单位默认 vp + UX-H-03 8vp 判据属性变化）
- **assets/hypium/prompts/system.md**：规则 6 补「判据中未标注单位的数值（尺寸/间距/位置类）默认按 vp 口径处理（开发约定）」及适用范围（百分比/条目数/倍数/时长不适用）；角色句与规则 9 检测项名同步「大图小字」
- **assets/agent_ux_health.md**：§3 字号部分同步 v4.20（判定规则/示例（480dpi 换算 24px 示例）/可靠性论证重写为下限方向；删除「先确认设备形态再选阈值」v4.3 陈旧句）；排版排除项 v4.1→v4.21 五类+正面判据（含 run-20261110-185825 判例引用）；新增「滚动位置语义（v4.21 排版判定二分法）」小节（滚动位置表现 vs 结构性缺陷二分 + 与 v2.2.5/v2.2.8/v2.2.9 三机制分工划界 + 机器注记实现说明）；L388 complete 文案/L390 问题类型（大图/小字拆分）/L13/L105 检测项名同步；L396 版本链补 v4.20/v4.21
- **assets/hypium/ux_judge_prompts.json**：version 2.2.13；UX-H-03 name「大图小字、页面布局问题」、objective「字号是否低于官方下限 / 图片尺寸是否超标；排版是否异常」
- **evals/golden-cases.md**：新增 2.16「瀑布流末页变高卡误判错乱（滚动位置语义缺失）」——事故签名（同帧 UX-H-06 pass 的规则引导差异铁证）+ 迁移后期望
- **README.md / references/prompt-maintenance.md**：检测项名同步
- **测试**：test_minimal_migration / test_unsubstantiated_fail 版本钉 2.2.12→2.2.13；test_selected_upstream_fixes 补无单位默认 vp 双分支断言；新增 test_h03_v420_v421.py（8vp 附注换算 480/500dpi、density=0 原文返回、上限字符串清零断言、排除项③④⑤与正面判据在场、改名与 objective 断言、system 规则 6 契约）+ test_h03_scroll_note.py（六用例：注记四要素齐/无标记省略行/无容器空串/多图仍注入/护栏与逃生阀/judge_item 接线+UX-H-06 回归锁定）

**验证**：
- 全量回归 `pytest tests/`：**132 passed + 11 subtests**（基线 118+11 + 新增 14，零退化）
- 实证重判（run-20261110-185825-160de6af 复制至 Temp 副本 `rejudge-h03-2213\`，原判证据零触碰；`--cases HEALTH-e14343c9caedad15 --items UX-H-03,UX-H-06 --rejudge`，qwen3.8-max）：
  - **UX-H-03 fail → pass**（confidence 0.95）。新判据语义面全部生效：字号按 `8vp(≈22px@density440)` 附注换算判定（最小文字容器 H=26px > 22px 下限）；右侧列断档按排除项④归内容量耗尽（3 条 < 2 列满铺需 4 条）且「已经到达底部」Text bounds 被正确读取引用（原判零引用）；结构性正面判据逐项核查（无重叠/越界/挤压）。**留痕注记**：两轮 verdict 字段均 fail 而 checks 全 pass（模型契约滑丝，golden 2.12 同族现象），经 v2.2.7 unsubstantiated-fail 审计链修正为 pass（`verdict_reconciled` 留痕、reason 不改写）——终态正确，审计网按设计兜底
  - **UX-H-06 维持 pass 零漂移**（audit 无警告）——单帧滚动事实机制与本次改动隔离良好

## 2.2.12（2026-11-09）——UX-H-01 v4.19：断点豁免废止（全档检测）+ 留白异常降级建议修改级（advisory 注记，verdict 不改写；配套 multi-form-test-pipeline v2.3.8）

> 用户裁决 2026-11-09 两项：①放开 md/lg 留白检测（连带 xl——v4.18 豁免三档一体，且设备矩阵实际不会出现 xl），v4.18 断点豁免废止；②新增「建议修改」字段——留白检出异常不再是 fail 而是建议修改项（全线降级含 sm）。计数口径同裁决：建议项剔出 failed 与通过率分母、单列 advised，仅含建议项的用例归「通过（附建议）」。设计要点：检测与严重度解耦——判定规则与阈值（v4.15/v4.17）零变化，模型照常按规则输出 fail（防「只是建议」放松判定倾向），llm_judge 机械加注 advisory: true（同 contract_status 另立字段模式，verdict 不改写）；审计链（fabricated-geometry 留白矛盾审计/unsubstantiated-fail）继续以 fail verdict 为触发键零改动照常工作——防编造建议与防编造失败同一强度。

**变更**：
- **assets/hypium/ux_judge_prompts.json**：UX-H-01 条目加 `"advisory": true`（单一事实源，其余五项不带）；source_of_truth 补 advisory 语义说明；version 2.2.9 → 2.2.12（json 内容变化沿 2.2.3/2.2.4 惯例 bump，两处测试钉同步）
- **assets/hypium/prompts/UX-H-01.md**：删「跳过条件」v4.18 断点豁免段（弹窗豁免保留）；新增「结果定性（v4.19）」节——全档检测 + 建议级呈现说明（判定侧行为不变：仍照常输出 fail 含完整数字链，判定纪律不因建议级放松）
- **assets/agent_ux_health.md**：§1 断点豁免条款替换为 v4.19 结果定性条款（检测范围/弹窗豁免/量口径/3% 对称线/v4.17 分档阈值/数值先行全保留）；文件尾版本链补 v4.19
- **assets/hypium/llm_judge.py**：
  - 新增 `apply_advisory_mark` / `is_advisory_fail` 两个纯函数（离线可测）：注记不改写 verdict；谓词要求 fail+advisory 双真（pass/skip 非建议载体）
  - judge_item 落盘前注记（interrupted 占位/配置缺失 fail 不注——infra 失败与配置错误非建议）
  - settle_rejudge R-a 分支改判 pass 时剥除残留注记
  - per-case summary：`failed` 排除 advisory 项、新增 `advised` 单列、`success` 将仅含建议项的用例归通过（附建议）
  - run 级 03：`advised_items` 单列、`judged` 分母剔除 advised（存量 case summary 无 advised 键 → 0，历史 run 重渲染口径不变）
  - 输出契约 docstring 补 advisory 字段；CLI 单 case 汇总打印补 advised 键、逐项行补 ⟨建议修改⟩ 标记
- **references/result.schema.json**：公共契约声明两处新字段——顶层 `advised`（整数单列计数）与 results 行级 `advisory`（布尔注记，带下游重分类语义 description）；required 不动（additive 兼容存量）
- **tests/test_h01_v417.py**：模块扩为四层覆盖；断点豁免契约测试重写为 v4.19 锚（负锚钉旧豁免指令文本「md/lg/xl 不检测留白」「仅在 sm 档检测」零残留 + 正锚 v4.19/建议修改/全档，prompt 与基线双文档同检）；新增 AdvisoryMarkTests（注记四态 + R-a 剥注记）与 AdvisoryConfigTests（UX-H-01 唯一携带 advisory 的检测项配置锚）
- **tests/test_minimal_migration.py / test_unsubstantiated_fail.py**：json 版本钉 2.2.9 → 2.2.12
- **evals/golden-cases.md**：P1 门标题补 v4.19 建议级；新增 1.7 建议级定性条目（1.1 MINE-009 双 fail 判定语义不变，仅落盘带建议级注记）

**兼容与边界**：
- 判定数值全不动（3% 对称线/v4.17 分档阈值/量口径/断点定档/数值先行）；UX-H-02~06 与 ADAPT 通道 fail 语义不变
- A2 断点续判：verdict 合法集（pass/fail/skip）不变零影响；新落盘判定带 advisory 字段自然随复用
- 存量 run 不回改：旧 judgments 无 advisory 字段 → 重渲染保持 fail（历史一致；旧 run 的 md/lg 页面本就未挂载 UX-H-01，无补挂）

**回归**：tests 118 passed + 11 subtests 全绿（存量 112+11 零回归，新增 6：AdvisoryMarkTests×5 + AdvisoryConfigTests×1，断点豁免契约测试 1 条重写不增减）

**配套**：multi-form-test-pipeline v2.3.8（生成侧 supplementary_health 挂载闸删除、report_builder 建议修改重分类——下一仓）；部署链：推送后仍需 GitCode→bundle 同步平台才生效

## 2.2.11（2026-11-06）——数据量不足 skip 归因收紧：结构化窄口（瀑布流/FlowItem）+ 归因方向裁决 + 反容量推理（规则 8 单条三处）

> 背景：RecipesOrigin 批跑 run-b02 ADAPT-B02-UI-004-lg-17112d16f17e（checkId blogger-content-maxwidth，qwen3.8-max，confidence 0.95）——博主主页瀑布流仅 1 条菜谱（3 个博主 × 懒加载前后均 1 条，会话侧 3 轮采证定性数据不足），LG 态 WaterFlow 容器 1633px 仅渲染 1 个 FlowItem（391px 宽，右侧 1016px 空白）被判「栅格列数不足」fail。四环排查实证：条款已部署（bundle ux-judge 2.2.10）、已送达（system_prompt 含规则 8 全文）、意图在范围内（瀑布流列数是判定标准明文意图）、条目数也对（FlowItem×1）——失败收敛在模型决策分支：窄口业务词枚举（观看历史/收藏/榜单类）不含瀑布流，「禁止泛化」压制类推认领；模型模仿了条款量化格式（「列数1 < 预期≥2列」）却以「容器宽 1633px 可容纳 ≥4 列」容量推理归因缺陷，并以无法排除未渲染条目（懒加载失效）走「归因存疑→宁可 fail」出口。与 v2.2.9 同族教训：模型真心相信的误判靠枚举示例压不住，要修判定语义。用户裁决 2026-11-06：回到判定侧单侧修复（否决采证侧滚动复核标配——复杂度不值当）；接受低计数强制 skip 的窄逃逸窗口（多图但树上恰好只组帧 1 条且未铺满的数据链 bug 会以 skip 逃过 Adapt 通道——数据链缺陷不属 Adapt 通道职责，skip 留白可见 + 分类重测收口；堆叠型列数 bug 由「计数 ≥ 下限」fail 分支照抓，拉宽铺满型由 v2.2.9 铺满例外照抓）。

**变更（纯提示词，llm_judge.py / pipeline 零改动）**：
- **assets/hypium/prompts/system.md 规则 8（三处收紧）**：
  - 窄口改结构词：「栅格按断点增列到 N 列、多条目网格——观看历史/收藏/榜单类」→「凡按条目计数确定列数/条目数的布局（栅格、瀑布流、多条目列表；按布局树 GridItem/FlowItem/ListItem 等条目节点识别，观看历史、收藏、榜单仅为示例非穷举）」——认领判据从业务场景类推改为节点结构机械比对
  - 归因方向裁决：计数 < 触发下限且未铺满整行 → 「归因一律为数据量不足」判 skip；不得以「可能存在未渲染条目/懒加载失效」为由改判 fail（未渲染条目属数据链问题，按 skip 留白、由人工补数据按分类重测复核）；「归因存疑或布局树无法确认条目数」收窄为「布局树无法确认条目数」——拆除存疑逃生口在低计数场景的滥用
  - 反容量句：不得以「容器可容纳 N 列」的容量推理作缺陷证据——列数由条目横向分布确定（规则 7），容器容量不是列数缺陷的证据；量化证据示例 GridItem×1 → FlowItem×1（对齐出生案例词汇）
- **assets/agent_ux_health.md**：「不适用项跳过」节同步（结构词窄口 + 不得以未渲染条目/懒加载失效/容器容量改判失败）
- **tests/test_minimal_migration.py**：新增 test_system_prompt_documents_data_insufficiency_attribution（8 锚：瀑布流/FlowItem/示例非穷举/归因一律为数据量不足/未渲染条目/容量推理/无法确认条目数 + 「归因存疑」负锚——旧逃生口已拆除）
- **evals/golden-cases.md**：新增 2.15 条目（四环排查 + 三处收紧 + 期望终态：瀑布流列数意图 skip、总体 skip、issues 空）；2.13 期望列补注 v2.2.11 收窄口径

**配置**：ux_judge_prompts.json 零改动（version 保持 2.2.9，沿 2.2.10 裁决——version 只随 json 内容 bump）；tests 版本钉 2.2.9 不动

**回归**：tests 112 passed + 11 subtests 全绿，存量 111+11 零回归

**实证（B02-UI-004 临时副本单例重判，qwen3.8-max 平台同款通道 assemble_judge_config.py --exec-with-key，原 run-b02 证据零触碰，A/B 变量仅规则 8 文本）**：
- 重判前（v2.2.10 提示词，run-b02 原判）：verdict **fail**（confidence 0.95）；瀑布流意图 fail——「容器宽 1633px 可容纳 ≥4 列却仅渲染 1 列…属栅格列数适配缺陷」（容量推理归因）；issues=1（栅格列数不足）
- 重判后（v2.2.11）：verdict **skip**（confidence 0.9）；瀑布流意图 skip——「条目数 1 < 2 列所需 ≥2 条，数据量不足以触发多列布局判定；右侧大片空白为内容不足所致，非栅格未适配」（量化双数字 + 归因方向全对，容量推理零出现）；限宽意图照常 pass（1725px 居中对称）、关注页意图照常 skip（未捕获）；issues 空
- 请求侧复核：新 system_prompt 含 v2.2.11 规则全文、旧「归因存疑」句零残留

## 2.2.10（2026-11-05）——config 双形态：平台指针 api_key_env（密钥不落盘，经包装器 env 注入）+ 直调防护与占位词表补全（配套 multi-form-test-pipeline v2.3.3）

> 用户裁决 2026-11-05：harmonybot 平台形态下密钥**永不落盘**——config.yaml 只存 api_key_env 变量名指针，每次判定由组装脚本包装器（--exec-with-key）从宿主 auth.json 实时读取注入环境变量；key 通道拍板环境变量注入（否决 api_key_command 引用式），接受判定命令串变化。standalone 形态不参与变更（三字段内联照旧显式存储）；平台流程不提供自备密钥出口。

**变更（assets/hypium/llm_judge.py）**：
- load_model_config 双形态解析：api_key（内联）/ api_key_env（指针）二选一——同时出现=歧义错、都不出现=缺失错；指针形态从 os.environ 实时解析出具体 key 后才建 client（下游 LLMJudge 零改动无形态感知）；env 缺失 → ValueError 含包装命令指引（--exec-with-key），主链路捕获转 sys.exit 清洁报错不裸抛 Traceback
- validate_config_file 双形态格式校验：指针只校验变量名合法（占位/合法标识符），**不校验 env 可解析性**——--check-config 运行环境本就不带 env，可解析性由组装脚本 --resolve-check 承担（两段式闸，机器只查该查的）
- --check-config 形态感知输出：key=平台指针 XX（env 已设置/未设置+归属说明）/ key=standalone 内联；env 已设置时也只报变量名不报值（密钥纪律）
- _CONFIG_PLACEHOLDER_TOKENS 归一化组补 your_api_key_env / your_env_var 系指针占位桩（占位检测先于正则，防手写占位 env 名静默过闸）
- 文件头 / resolve_config_path 全缺失指引 / config.example.yaml 头注释 / SKILL.md 配置段：双形态文档同步（模板仍为 standalone 三字段，平台形态由组装协议写入）

**配置**：ux_judge_prompts.json 零改动（version 保持 2.2.9——该次变更未动 json，version 只随 json 内容变化 bump，沿 2.2.3/2.2.4 惯例）；tests 版本钉 2.2.9 不动

**回归**：tests/test_minimal_migration.py 新增 7 个双形态测试（指针 check-config 无 env 通过 / 直调缺 env 清洁报错+包装器指引 / 双字段歧义拒 / 双缺失拒 / env 名占位与格式拒 / load_model_config env 解析与缺 env ValueError / check-config 永不打印 env 值）；111 passed + 11 subtests 全绿，存量 104+11 零回归

**配套**：multi-form-test-pipeline v2.3.3（组装脚本写指针形态、--exec-with-key 包装器、--resolve-check 两段式闸、授权按「会话×工程」粒度协议改版）

## 2.2.9（2026-11-04）——ADAPT 检测项范围限定 + 列数确定性 + 悬浮栏衔接语义（system.md 规则 2/7/8/9 四处联动，五轮真实重判迭代定型）

> 背景：批跑 run-20261104-123913-3ecf1d3c ADAPT-CE-B01-008-md-67390a0e3312（checkId audio-zone-columns-fold）——检测意图为音频故事专区 G 态列数+封面尺寸，issue 却越界上报「页面遮挡/留白：TabBar 遮挡内容区」（Grid [48,1967][2080,1992] 与 TabBar [0,1992][2128,2148] bounds 相邻衔接无重叠，实为截图滚动停在专区顶部边缘的正常衔接）。用户裁决 2026-11-04：系统提示词加条款「adapt 用例只针对修改内容做检测」（两个拍板点均选 A：规则 5 双重职责对 adapt 收窄到修改内容区域；范围外异常完全静默）。迭代中用户追加裁决：列数是本用例要判的缺陷，模型借遮挡把可判定的列数判 skip 属漏报，必须 fail。

**变更（纯提示词，llm_judge.py / pipeline 零改动）**：
- **assets/hypium/prompts/system.md 规则 9（新增）**「ADAPT 检测项只检测修改内容」——意图口径：判定与上报范围以判定标准拆解出的意图清单为限；issues 与 fail 意图一一对应，skip 意图不产生 issue（不可判原因只写入该意图 evidence，禁止借 skip 意图衍生遮挡/留白类独立 issue）；意图之外的观察（无论区域内 TabBar 遮挡/截断还是页面级异常）不作独立 issue/check 上报、不影响 verdict、不在 reason 作缺陷定性；本条只限定上报范围、不改变判定规则（防借范围条款虚 skip）；规则 5 双重职责（形态错配）对 adapt 检测项收窄到修改内容区域内执行
- **assets/hypium/prompts/system.md 规则 7（补）**：栅格列数由条目横向分布确定——条目铺满容器横向宽度即列数已定（不存在被垂直遮挡隐藏的列），垂直可见高度不足、底部遮挡、截图仅露局部均不构成对列数判 skip 的理由
- **assets/hypium/prompts/system.md 规则 8（补）**：数据量不足 skip 分支加前置条件「条目未铺满容器整行」；条目已铺满整行时布局已完整呈现（模板列数即实际条目列数，不存在隐藏列），不适用本 skip 分支——列数低于预期即适配缺陷照常 fail（防漏报；2.13 观看历史 1 条未铺满整行，skip 家族不受影响）
- **assets/hypium/prompts/system.md 规则 2（补）**：悬浮栏衔接语义——底部 TabBar/导航等悬浮栏与可滚动内容衔接、内容可通过滚动完整查看的属正常滚动布局，不是遮挡缺陷、不得作为 issue 上报（截图滚动位置停在内容顶部边缘所致「截断」同口径）；只有内容无法滚动避开、或悬浮层覆盖交互元素致不可见不可用才是遮挡缺陷（与 agent_ux_health.md UX-H-06 标准源 v4.2 悬浮豁免/单帧可滚动容器 pass 口径对齐）
- **assets/hypium/ux_judge_prompts.json**：version 2.2.8→2.2.9
- **tests**：test_minimal_migration.py 新增三个契约锚定测试（规则 9 意图口径+防虚 skip+skip 意图不产生 issue / 规则 7+8 列数确定性 / 规则 2 悬浮栏衔接语义）+ 版本钉 2.2.9；test_unsubstantiated_fail.py 版本钉 2.2.9
- **evals/golden-cases.md**：新增 2.14 条目（三层事故 + 四处防线 + 终态实证）

**实证（五轮真实重判迭代，ADAPT-CE-B01-008 临时副本，qwen3.8-max，原 run 证据零触碰）**：
- R1 首版区域口径：遮挡 issue 存活——TabBar 遮挡发生在音频专区区域内，被「区域内的异常照常上报」放行 → 收紧为意图口径
- R2 意图口径：issues 2→0，但列数意图被连带判 skip（「无法确认第 4 列」）——3×661px 条目铺满整行已确定 3 列模板，skip 系漏报（用户裁决：列数必须 fail）→ 补规则 7/8 列数确定性
- R3 列数确定性：列数 fail 恢复（证据含「横向铺满容器宽度…确认为 3 列布局」），但遮挡 issue 回潮 → 补「skip 意图不产生 issue」
- R4 映射约束：模型无视禁令，遮挡 issue 仍在（desc 自认「需滚动才能查看」却仍报「严重影响体验」）——禁令治标不治本 → 转攻判定语义
- R5 悬浮栏衔接语义（规则 2 补）后终态达成：**verdict fail；checks 列数 fail（3 列铺满整行 < 4 列+，issue desc 含「条目已横向铺满容器…不存在隐藏列」）/ 封面 skip（遮挡仅作因果说明）；issues=1（仅栅格列数）；reason 零遮挡表述**
- 方法论沉淀：模型「真心相信」的误判（把滚动衔接当严重缺陷）靠禁令压不住，要修判定语义治本——与 v2.2.7「错药『补证据』→ 一致性重判」同族教训

**设计边界**：防 skip 逃生舱三层（意图清单由判定标准拆解唯一确定、模型不可自行增设 / skip 意图不产生 issue / 证据可确定必须判定）；悬浮栏衔接语义全局生效（判定侧系统规则，与 UX-H-06 标准源口径已核对一致）；agent_ux_health.md 不动；本 run 实测 21/25 adapt 页面有健康专案兜底，4 个无覆盖页面（SettingAbout/MemberShipPage/ContactUs/PersonalInformationPage）的范围外缺口归路由覆盖；采集层伪影（专区 25px 懒加载 sliver、滚动定位贴底）列 P2 观察不在判定侧修。

## 2.2.8（2026-11-04）——数据量不足 skip 条款（system.md 规则 8：内容量不足以触发期望布局的意图判 skip，先数条目再定归因）

> 背景：批跑 run-20261104-123913-3ecf1d3c ADAPT-CE-B03-004-md-623bda36fdb4（checkId viewhistory-columns-fold）——观看历史仅 1 条数据，折叠展开态 Grid 渲染 1 列、右侧 48% 留白，被判「未达断点要求 2-3 列」fail。真实成因是数据量不足以触发多列布局（收藏要求 4 列而应用只有 1 个收藏同族），非栅格适配缺陷——测试条件不满足被当缺陷报告。用户裁决 2026-11-04：在 ux-judge 加提示词，数据量不足判 skip；适用域取窄口（内容量触发型意图），并要求真实单例重判实证。

**变更**：
- **assets/hypium/prompts/system.md**：新增全局规则 8「数据量不足 skip（v2.2.8）」——先数条目再定归因：布局树条目计数 ≥ 触发下限却未呈现目标布局 → 适配缺陷照常 fail；计数 < 触发下限 → 依赖该布局的子意图判 skip，reason 必含量化证据（实际条目数 + 触发下限双数字，如「GridItem×1 < 2 列所需 ≥2 条」，并说明留白为内容不足所致而非栅格未适配），复合判据其余可判意图（条目宽度/文字行拉伸）照常逐条判定（同规则 5 双重职责）；归因存疑或布局树无法确认条目数 → 照常判定（宁可 fail 留人工复核）；仅限栅格列数/多条目网格类内容量触发型意图，禁止泛化为笼统「测试条件不满足」跳过
- **assets/agent_ux_health.md**：「不适用项跳过」节同步数据量不足条目（标准源同步）
- **assets/hypium/ux_judge_prompts.json**：version 2.2.7→2.2.8
- **tests**：test_minimal_migration.py 新增规则 8 契约锚定（四要素关键词）+ 版本钉 2.2.8；test_unsubstantiated_fail.py 版本钉 2.2.8
- **evals/golden-cases.md**：新增 2.13「数据量不足误判适配缺陷」条目（事故签名 + 迁移后期望）

**实证**：ADAPT-CE-B03-004-md-623bda36fdb4 临时副本真实单例重判（qwen3.8-max，原 run 证据零触碰）——v2.2.7 提示词下误报 fail → v2.2.8 判 **skip**：reason「观看历史 GridItem 仅 1 条（< 2 列所需 ≥2 条），数据量不足无法触发多列布局验证，留白为内容不足所致而非栅格未适配」；checks 三意图拆解（增列 skip 带计数证据 / 条目宽度适中 pass 1004px≈49.4% 半宽 / 无文字行拉长 pass 逐行 bounds）——双重职责与量化证据要求全部生效，`skipped=1, success=true`。

**设计边界**：纯提示词条款（照 v2.2.6 开屏 skip 先例，llm_judge.py 零改动——skip 为一等 verdict，机制现成）；窄口适用域防逃生舱（skip 滥用的静默漏检比误报 fail 更隐蔽，证据不齐照常判）；本子类型 skip 的 reason 双数字要求高于 v2.2.26「skip 不强制数值」一般口径；不进 A3 确定性 skip（触发阈值因页面而异，无法机械统一）；机器审计守卫（insufficient-data-skip 无数量证据标警）列 P2 观察，实战误用再上；pipeline 零改动（意图文本不动，判定侧兜底）。

## 2.2.7（2026-11-04）——unsubstantiated-fail 终态修正（零支撑 fail 采信 checks 审计链 R-a/R-b + 分守卫重判指令）

> 背景：批跑 run-20261104-123913-3ecf1d3c HEALTH-afac55d6c5842310 UX-H-03——两轮判定（原始+重判）verdict 字段均 fail、checks 全 pass（字号 56px<105px、图高 587px<1221px）、reason 自认「修正结论为 pass」，终态保原判标红，报告红 badge 与 pass 文案自相矛盾，用户指出报告可信度受损。守卫出身案 run-20261023-182708 HEALTH-38f5d2（v2.2.1）同型，两例均为假 fail。用户裁决 2026-11-04：只做判定侧修正（方案一）；报告渲染复核信号（方案三）否决——报告暴露复核痕迹会让用户质疑模型能力，终态必须干净，复核过程痕迹只落 result.json 不进报告文案。

**变更**：
- **assets/hypium/llm_judge.py**：新增 `settle_rejudge` 纯函数（A6 终态裁决统一入口，离线可测）——**R-a**：原判+重判均 unsubstantiated-fail 且重判 checks 至少一条 pass（排除全 skip，「没检查」≠「通过」）→ verdict 按审计链修正为 pass，`verdict_reconciled` 留两轮痕迹、reason 保持模型原文；**R-b**：原判零支撑且重判翻转为 pass → 采纳 pass（零支撑原判不受防噪声保护，rejudge_conflict 仅保留给有审计链支撑的实质翻转）；既有三分支（同判采纳 / 仍泛化 rejudge_attempted / 实质翻转 rejudge_conflict）零改动。新增 `USF_REJUDGE_ADDENDUM` 分守卫重判指令（结论一致性复核——现行「补证据」主指令对该场景是错药：证据本就在场，缺的是 verdict 字段与 checks 一致性，当日重判一轮复刻同款字段错的直接原因），A6 块按守卫追加、终态分支收敛为 settle_rejudge 单调用；文件头 docstring 补 v2.2.7 语义段
- **assets/hypium/ux_judge_prompts.json**：version 2.2.6→2.2.7；aggregation.audit_rule 补 v2.2.7 终态语义（替换「终态由复核层处置」——failure-review 在本线不在场，该承诺是不存在的死路）
- **tests**：test_unsubstantiated_fail.py 新增 SettleRejudgeTests（R-a 改判 / 全 skip 不改判 / 第二轮补证 fail 成立 / 单侧 usf 保原判 / R-b 采纳 / 有支撑翻转仍 conflict 对照）+ RejudgeDirectiveTests（USF 指令文案）；版本钉 2.2.6→2.2.7（test_unsubstantiated_fail.py + test_minimal_migration.py）
- **evals/golden-cases.md**：新增 2.12「零支撑 fail 终态自相矛盾」条目（事故签名 + 迁移后期望）

**设计边界**：采信审计链的降级修正镜像 aggregate_checks 的升级修正（「证据说了算」两向成立），但降级多一道闸——必须经 A6 重判二次举证（真缺陷存在则第二轮会把 fail 编进 checks，该路径 fail 成立被采纳；两轮都举不出任何 fail 证据 → 该 fail 从未存在，两例实证均假 fail）；修正只动 verdict 字段与结构化痕迹，reason 不改写（报告口径终态干净）；全 skip 不改判；其他守卫（fabricated-geometry / bg_exempt_ungrounded 等）的翻转保原判语义零改动；报告层零改动（方案三用户否决）；重判仍是双倍 token 兜底，首判量化契约（v2.2.26）压力前移不变，usf 场景重判指令修正后预期首轮即出一致字段、R-a 触发率趋降。

## 2.2.6（2026-11-03）——UX-H-03 开屏瞬时页跳过条款（开屏广告/启动页/欢迎页判 skip，引导页照常检测）

> 背景：Recipes run-20261103-143602 HEALTH-0ccb1bc3e2075ca3 / HEALTH-16b9b4080d3ae0e8（LaunchAdPage 开屏广告页）UX-H-03 双 fail——开屏广告主图（hiad_splash_image）占屏高 82.9% 踩「广告图为内容图不豁免 50% 屏高」条款；同页 ADAPT 通道判 pass（全屏展示正是验收标准），两通道同事实两种裁决。用户裁决 2026-11-03：以「存在时间极短（自动倒计时消失或一键即逝）+ 不属于应用功能区」为豁免判据——开屏广告页/启动页/欢迎页大图大字不检测；引导页（多步指引、用户主动翻页、不自动消失，属首启功能性内容）**不豁免，照常检测**。

**变更**：
- **assets/hypium/prompts/UX-H-03.md**：新增「跳过条件（v2.2.6）」节（置于「禁止」与「输出要求」之间，对齐 v2.0 结构化模板与 UX-H-02 布局）——开屏瞬时页双条件（瞬时 + 非功能区）+ 三类强信号（广告组件节点/倒计时跳过文案、整页仅 logo、整页欢迎插画无功能容器）→ 判 skip 并注记「开屏/欢迎页，跳过大图大字检测」（checks 注明命中信号与依据）；引导页显式排除（与 UX-H-02「启动页、弹窗、引导页」滚动跳过口径划界：本项按页面停留语义，非视觉相似）；保守兜底（拿不准是否自动消失 → 照常检测）+ 边界（业务页内广告位/横幅不适用本条）
- **assets/agent_ux_health.md**：检测项 3 判断标准新增「开屏瞬时页跳过（v2.2.6）」小节（标准源同步，含实证出处）；footer 版本演进补 v2.2.6 段
- **assets/hypium/ux_judge_prompts.json**：version 2.2.5→2.2.6（prompts 文件内容变化随版 bump）
- **evals/golden-cases.md**：新增 2.11「开屏广告页大图大字误判 fail」条目（事故签名 + 迁移后期望）
- **tests**：test_minimal_migration.py / test_unsubstantiated_fail.py 版本钉同步 2.2.6

**设计边界**：skip 而非 pass——UX-H-03 是全系统唯一有 pass 答案专项审计的检测项（`bg_exempt_ungrounded` 强制重判且重判指令明文「广告图不得豁免」，与放行意图相反；needs_rejudge 只看 pass/fail，skip 零审计面），且 skip 与「不检测」语义严格一致；划界维度是页面停留语义（自动消失 vs 用户翻页）而非视觉相似；豁免需截图+布局树双佐证强信号，信号不齐照常检测（防过度豁免）；llm_judge.py 零改动（skip 为一等 verdict，机制现成）；管线侧零改动（判定器侧兜底，照 UX-H-01 弹窗豁免先例）。

## 2.2.5（2026-11-02）——UX-H-06 单帧证据形态条款（单图+DOM 滚动容器分流：按类记 pass + 照判防线 + 反向收紧）

> 背景：UX-H-06 出口提示词整份按「多图滚动序列」书写（首图顶部+逐屏滚动），而证据契约 `page_views min=1` 允许单图——单帧下跨截图对照（悬浮识别、滚动终点确认）全部失效，滚动中间帧在可视区上下/左右边缘的「滚动位置假截断」必然误报（golden-cases 3.3 非终点帧叙事、run-20260921-220220-EvalNews 悬浮误判同族）。用户裁决 2026-11-02：按类豁免（非整项豁免）+ 双层实施（提示词 + llm_judge 机器注记）；豁免类记 **pass**（不记 skip/无法判定），reason 必须注明事实（「单帧+可滚动容器，按 pass 处理」），可辨识为证据形态约束下的放行。

**变更**：
- **assets/hypium/llm_judge.py**：新函数 `_single_frame_scroll_note`——UX-H-06 且证据仅 1 张截图时扫描布局树（几何判据与检测项 6 情况 B 同源：垂直=scrollable/Scroll/List 且高 > 屏高 30%；水平=含 Swiper、宽 > 屏宽 80%、高 < 屏高 20%），注入【单帧滚动事实】机器注记：容器类型+bounds+分流指令（①容器内上下/左右边缘截断、底部系统导航对滚动内容遮挡、悬浮压盖滚动内容 → pass；②单帧可判定类照判；无任何滚动容器 → 反向收紧「单帧即全页，不得以可能滚动移出豁免」）；护栏照 deterministic_skip 先例（树缺失/不可读/退化 <10 可见节点 → 不注入不豁免，屏幕尺寸不可解析的树不产出事实）；逃生阀 HYPIUM_SINGLE_FRAME_SCROLL_NOTE=0；judge_item 接线（截图清单后注入，随 user_text 请求证据落盘，first text block 内自动可审计）
- **assets/hypium/prompts/UX-H-06.md**：新增「单帧证据形态（v2.2.5）」节——DOM 滚动形态分流、pass 类与照判类清单、pass reason 必须引用单帧滚动事实（不得写成目视确认无遮挡）
- **assets/agent_ux_health.md**：检测项 6 新增「单帧证据形态（v2.2.5）」小节（标准源同步，置于执行步骤与判定标准之间）；悬浮元素定义（术语定义节）补单帧识别判据（DOM 归属：被压盖对象 bounds 落在滚动容器内，替代跨截图对照）；footer 版本演进补 v2.2.5 段
- **assets/hypium/ux_judge_prompts.json**：version 2.2.4→2.2.5（prompts 文件内容变化随版 bump，对齐条目号）
- **tests**：新增 test_single_frame_scroll_note.py 6 条（垂直容器分流指令、水平容器左/右 pass、无容器反向收紧、多图/异项不触发、无树/坏树/退化树/逃生阀护栏、judge_item 单图接线注入）；test_minimal_migration.py / test_unsubstantiated_fail.py 版本钉同步 2.2.5

**设计边界**：按类豁免不整项豁免——顶部状态栏入侵（golden-cases 2.6 扁槽/贴状态栏防线）、同视口控件互相压盖/文字裁切、非容器内容边缘截断、悬浮遮挡滚动容器外固定交互控件、悬浮自身被裁切照常判定；悬浮压盖滚动内容沿用 v4.2 豁免（单帧下识别判据从跨截图对照退化为 DOM 归属）；无 DOM 事实不豁免（树缺失/退化照常判定）；机械注记不否决判定，分流指令与提示词条款同源。

**版本消歧**：main 线自然递增至 2.2.5；fork（main-forDev e0976df@2.2.4）未含本变更，跨线对表以提交哈希锚定。

**验证**：py_compile 通过；ux_judge_prompts.json 解析 OK（version 2.2.5）；新增 tests/test_single_frame_scroll_note.py 6/6 通过；全量 `python -m unittest discover -s tests` 74 条仅 1 error——test_prompt_files 因本机 pytest 未安装无法导入（环境既有缺口，非本次回归；其核心断言已手动复跑：load_prompt_library 6 items、全部 prompt==file、SYSTEM_PROMPT==system.md 均通过）。

## 2.2.4（2026-10-31）——几何量化证据分级（提示词）+ fabricated-geometry 审计放开到全部检测项（adapt 栅格误判实证回灌）

> 实证：run-20261030-120407-f99c5392 cases/ADAPT-B01-UI-002-md-8c4d9aefc271（adapt 栅格宽度，qwen3.8-max，temperature=0）——MD 断点（709.3vp/2128px）下判 fail，声称「内容区左右各留白约 354px（占比 16.6%）」；DOM 与像素级双重复核：GridCol [0,285][2128,1980] 全宽、白卡 Column [48,309][2080,1911] 两侧实际留白 (48+48)/2128≈4.5%，内容占屏宽 95.5%，应判 pass。354 恰为 LG span=8 公式理论值 (2128−2128×8/12)/2≈354.7——模型先按修复目标公式算出理论值再当实测报告（确认偏差）；且其 checks 自引的全宽数据与留白声称直接矛盾。根因二：system.md 规则3「DOM 与截图冲突以截图为准」被泛化到几何量化场景，而截图发送前经降采样（2128→1144，max_side=1200），像素目测不可靠——模型据此用「目视」推翻了自引的 DOM 全宽数据。前科：run-20261012-125002 UX-H-01 同型（自引 bounds 算 3.3% 留白被目视推翻为 40.2%，当时处置即 fabricated-geometry 审计）——但该审计被 item_id=="UX-H-01" 限定，adapt 类复发时静默漏过。用户裁决 2026-10-31：改动二（encode_image_with_evidence 提高发送分辨率）**不动**；只落改动一（提示词证据分级）+ 改动三（审计硬闸）。

**变更一（提示词层，assets/hypium/prompts/system.md + assets/agent_ux_health.md 基线同步）**：
- system.md 规则3 限定「截图兜底」适用范围：遮挡/覆盖/视觉呈现类以截图为准；宽度/留白/栅格/占比等几何量化类以布局树 bounds 为准
- 新增规则7（几何量化判定证据分级 v2.2.4）：可量化几何判定以 bounds 为首要证据、截图仅用于发现异常与交叉验证；目视估算与 bounds 冲突时以 bounds 为准复核（截图降采样后像素目测不可靠）；禁止以「视觉上留白明显」等目视描述推翻 bounds 数值；evidence 引用的坐标/边界/留白数值必须来自布局树 bounds 或可由其算出
- agent_ux_health.md 全局规则3 追加「证据分级」bullet（标准源同步）

**变更三（审计层，assets/hypium/llm_judge.py）**：
- `audit_judgment` 加 `layout_tree_text` 参数（本请求实际发送的压缩树文本，调用处由 layout_tree_text_parts 汇入）
- 路径A放开：fabricated-geometry（留白声称 >10% vs 自引宽体容器两侧留白 ≤10%）不再限 item_id=="UX-H-01"，覆盖全部检测项——本案即由该路径命中（自引 [48,309][2080,1911] 全宽数据却声称 16.6%）；screen_w 提取同步放开（原仅 UX-H-01 时取 display_width）
- 新增路径B `_cited_bounds_missing_in_tree`：fail 判定自引的 bounds 必须真实存在于实际发送的布局树文本（「[x1,y1][x2,y2]」原样子串匹配），编造坐标即标警——零误报口径，与路径A互补（A 抓坐标真实但结论矛盾，B 抓坐标本身编造）
- **执行中修正**：原拟路径B「树中最宽容器 margin ≤10% → 编造」口径废弃——GridRow/页面根/底栏恒全宽（margin=0），adapt 真缺陷（内容居中留白）场景下结构性全宽容器必导致误报；自引口径与原版 _h01_fabricated_margin 判定学边界一致
- 处置不变：标警不否决 + A6 单次重判保原判（needs_rejudge 对 fabricated-geometry 已旁路零数字规则，零改动）

**配置**：ux_judge_prompts.json version 2.2.2→2.2.4（跳过 2.2.3——该次变更未动 json，version 只随 json 内容变化 bump，对齐本次条目号）；audit_rule 同步路径A放开与路径B口径；tests/test_minimal_migration.py、tests/test_unsubstantiated_fail.py 版本钉同步

**回归**：新增 tests/test_fabricated_geometry_adapt.py——本案原文节选复刻（adapt item 命中路径A）、编造 bounds 命中路径B、adapt 真缺陷（自引自洽）不误伤、pass/无屏宽/无树文本不触发、needs_rejudge 联动；tests/test_h01_v417.py 存量断言 `test_audit_judgment_ignores_other_items` 随 item 限定放开更新为 `test_audit_judgment_covers_other_items`（契约变更本体）

**验证**：全量 tests/ 68/68 通过、0 failures（唯一 error 为 test_prompt_files 的 pytest 未装——既有环境事实，5 断言脚本等价验证 5/5，含 system.md 改动后 SYSTEM_PROMPT 与文件一致性）；新增测试 8/8；**实证重放**——本案 responses/adapt-f847f452eed6.json 原始完整判定（非节选）+ requests 实际发送树文本（19092 字符）+ captures display_width=2128 过新版 audit_judgment：audit_warning None→fabricated-geometry（路径A命中：声称 16.6% vs 自引全宽容器 0%）、路径B 不误触（自引 bounds 均真实在树中）、needs_rejudge 强制重判 True

## 2.2.3（2026-10-27）——config 单一事实源：判定链就近读 skill 根 config.yaml，出厂模板三字段全占位桩（配套 multi-form-test-pipeline v2.2.147）

> 用户裁决 2026-10-27 四点：①集成部署不会中途修改 ux-judge 根 config（无修改入口，续判混判窗口不存在）；②跨机重判跟目标机器的 config 走（想精确复现自会用相同 config）；③三 skill 部署在同一工作目录（pipeline 阶段 1 闸 sibling 直读本仓 config.yaml，无跨仓路径问题）；④出厂模板三字段全占位桩（此前 name/base_url 是示例值 qwen3.7-plus/dashscope——只填 api_key 就能静默拿示例模型判定，占位不彻底）。

**变更**：
- **assets/hypium/llm_judge.py**：判定链第 3 级从 `config.example.yaml` 改为 `config.yaml`（对齐本 SKILL.md 一直记载的 `cp config.example.yaml config.yaml` 流程——此前链读 example 而文档教用户造 config.yaml，代码与文档指向不同文件）；**退役模板级自动复制进 run 根**（v2.2.43 的 run 自包含 config 快照语义退场——新 run 零 config，跨机重判跟环境走）；删除 `_run_root_from_args` 与未用的 `import shutil`；报错指引同步（占位桩会被拦）；前两级不动（显式 `--config` 最高优先；run 根/case 目录级保留做**存量兼容**——旧 run 自带的 config 照旧就近使用，存量不回改）
- **config.example.yaml**：三字段全占位桩（`your_model_name`/`your_base_url`/`your_api_key`——均在占位桩词表内，保证被闸拦）；头注释改 ux-judge 口径（原头注释是 pipeline 复制残留）
- **SKILL.md**：Configuration lookup order 第 6 级改为 skill 根 `config.yaml`（单一事实源 + cp 指引）；Commands 自检示例改为无 `--config`（就近读 skill 根）

**配套**：pipeline v2.2.147 阶段 1 闸改为 sibling 读 `<ux-judge>/config.yaml`（三 skill 同工作目录契约），缺文件/占位桩/无效均建 run 时 rc=3 拦截；pipeline 仓删除自身 config.example.yaml。

**回归**：tests/test_minimal_migration.py 既有断言零改动即覆盖（`test_example_config_placeholder_is_rejected`：三占位桩下 `--check-config --config config.example.yaml` 仍拒——api_key 占位问题行照报；`test_runtime_files_present`：example 文件仍在场）；显式 `--config` 路径测试用例不受链改动影响。

## 2.2.2（2026-10-27）——UX-H-01 v4.18 断点豁免：md/lg/xl 判 skip（配套 multi-form-test-pipeline v2.2.144 生成侧不挂载）

> 用户裁决 2026-10-27：断点档为 md/lg/xl 的用例跳过 UX-H-01 检测——不检测、不在最终报告展示，仅 sm 档保留。权威实施点在调用方生成侧（pipeline v2.2.144：supplementary_health 挂载闸——md/lg/xl 不挂载 UX-H-01，llm_judge 只判挂载项，无判定调用、无结果条目、报告自然无此项）；本仓为规则层兜底——手工复判与存量重放遇到 md/lg/xl 档的 UX-H-01 时判 skip，防误判 fail。判定代码（llm_judge.py）零改动。

**规则层（prompts/UX-H-01.md + assets/agent_ux_health.md 基线同步，v4.18）**：
- 跳过条件新增「断点豁免（v4.18）」：断点档 md/lg/xl → verdict=skip、reason 注记「断点豁免：md/lg/xl 不检测留白」、checks 报断点档与定档依据即可（无需量留白）；断点定档口径不变（px + density → vp，600/840/1440 分界）
- agent_ux_health.md UX-H-01 节同款豁免 bullet（紧跟弹窗页面豁免）+ 文件尾版本链补 v4.18

**配置**：ux_judge_prompts.json version 2.2.1→2.2.2（tests/test_minimal_migration.py、tests/test_unsubstantiated_fail.py 版本钉同步）

**回归**：tests/test_h01_v417.py 新增 prompt/baseline 断点豁免契约断言（断点豁免 / md/lg/xl 不检测留白 / v4.18 三锚点，prompt 与基线双文档同检）；MINE-009 golden 与编造留白审计不动（阈值数学与审计链不受 skip 豁免影响）

**验证**：test_h01_v417 14/14（13 存量 + 1 新增）、test_unsubstantiated_fail 11/11（版本钉）通过；test_minimal_migration 版本断言脚本等价验证（pytest 未装为既有环境事实）；全量 tests/ 回归见验证记录。

## 2.2.1（2026-10-26）——unsubstantiated-fail 不可审计 fail 守卫（AI 复核问题一回灌）

> 实证：run-20261023-182708 HEALTH-38f5d2 UX-H-03——两轮判定（原始 + --rejudge）
> 均为 verdict 字段 fail、checks 5/5 pass、reason 以「Verdict 应为 pass」结尾，
> fail 结论无任何审计链支撑；原守卫面（no-checks / pass 侧 generic-reason /
> H-01 fabricated-geometry / aggregate_checks 只升不降）全部漏过，静默 fail
> 进入复核只能 uncertain 保留。与 fabricated-geometry 同型处置：**标警不否决 +
> 强制 A6 重判一次（旁路零数字规则），不机械改判**——终态由执行侧复核按
> multi-form-test-pipeline failure-review.md 新条款处置（输出矛盾 + 量化达标 →
> false_positive）。

**机器层（llm_judge.py，3 处）**：
- `audit_judgment`：verdict=fail 且 checks 非空且无任何 fail 检查项 → 标 `audit_warning="unsubstantiated-fail"`（全 skip 检查同样无支撑，照标）
- `needs_rejudge` 旁路集合 +unsubstantiated-fail（reason 数字在场也强制重判一次）
- 守卫不触发面：checks 含 fail（有支撑）/ pass / checks 为空（归 no-checks）/ skip

**配置**：ux_judge_prompts.json audit_rule 增 unsubstantiated-fail 子句；version 2.2.0→2.2.1（test_minimal_migration 钉同步）

**回归**：tests/test_unsubstantiated_fail.py——触发（全 pass checks / 全 skip / 案例 1 复刻端到端）+ 不触发（fail 有支撑 / pass / 空 checks / skip）+ 重判旁路与向后兼容 + audit_rule 契约

## 2.2.0（2026-10-26）——UX-H-01 v4.15/v4.17 双维判定 + 编造留白审计（迁移 P1 子集合入）

> 来源：feat/migrate-upstream-v2.2.113（老线 multi-form-test-pipeline v2.2.113 迁移分支）的 P1 子集；
> P2–P4（UX-H-02/H-03/H-06 规则升级、树标记管线、机器注记、judge_audit、judge-fixtures、
> SKILL/README 重写、version 3.0.0）仍留在该分支待议。验证门与 golden 数值见
> evals/golden-cases.md（P1 门 1.1–1.6 本次达成）。

**规则层（prompts/UX-H-01.md 整文件 + agent_ux_health.md §1 基线同步）**：
- UX-H-01 v4.15/v4.17：对称性（左右差 >3% 屏宽且非分屏 fail）+ 断点分档（sm 各≤5% / md 各≤10% / lg·xl 各≤20%，各侧独立非合计）+ 弹窗页面豁免 + 容器 chrome 排除 + 可交互带扣除 + 数值先行数字链（MINE-009 同故障双形态双标准回灌）

**机器层（llm_judge.py，4 处函数级移植）**：
- 新增 `_h01_fabricated_margin`（自老线 v2.2.86，fail 侧编造留白窄口径纯文本自洽检查）
- `audit_judgment` 签名扩展 `item_id/screen_w`（向后兼容默认值）+ fabricated-geometry 检查
- `needs_rejudge` 旁路集合 +fabricated-geometry（数字在场也必须重判一次）
- `judge_item` 调用点：UX-H-01 时取 captures 实测 `device_state.display_width` 传审计（缺失→0 不审计，无从证伪）

**配置**：ux_judge_prompts.json——audit_rule 增 fabricated-geometry 子句；version 2.1.1→2.2.0（tests/test_minimal_migration.py 版本钉同步）

**回归基建**：tests/test_h01_v417.py（prompt/基线契约 + MINE-009 golden 数值 + 编造留白审计闭环）；evals/golden-cases.md（P1–P4 验证门清单）

**验证**：test_h01_v417 13/13 通过；全量 tests/ 48 项中 46 过、2 ERROR 为环境缺依赖（jsonschema/pytest 未安装，纯净 origin/main worktree 复跑同样失败，与本次改动无关）

## 2.1.1（2026-10-20，5705006）

选择性迁移上游修复：H-04 焦点语义（裁剪版）、H-03 背景豁免 v4.23 + bg_candidate 标记 + bg_exempt_ungrounded 审计、capture_id 引用审计、单位口径 density 降级链。

## 2.1.1 之前

见 git 历史：minimal migration（d624607）→ v2.2.103 整体拷贝 + revert（de28b52/28766a0）→ 显式证据契约 + prompt 文件化（9e67465…67cfd57）。
