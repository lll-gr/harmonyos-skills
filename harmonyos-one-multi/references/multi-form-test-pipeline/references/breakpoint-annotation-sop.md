# 断点标注 SOP

测试流程的 decisions 实际输入一律是**断点标注副本**（`.onemulti/decisions.breakpoint.json`），由标注步骤从开发侧 `decisions.json` 确定性生成，原文件零改动。

## 为什么

v2.3.0 断点声明穿刺：副本 verification 条目带 `breakpoint` 声明时，生成侧只取声明档位经家族态表展开，不再按 form 全集枚举——封掉设备不可达的构造性误判 case。v2.3.2 家族态表升级：无声明条目不再回退 form 全集，改取**形态默认档**（统一模型：默认 = 该形态/家族在该方向的最大可达档——竖屏在任何折叠设备无 lg 物理态、竖格一律 md）。断点直译（R1/R2/R3 或上游显式 breakpoint）优先级不变，家族态表只作用于无断点声明的推导层。

## 时机（双线路共用同一资产）

| 线路 | 标注时机 | 后续 |
| --- | --- | --- |
| 嵌入开发流程（上游交付 decisions 路径、routeMap 路径、issueIds、isHealth 四字段） | 落地阶段：上游 decisions 到场后、写 `test-input.json` 前 | manifest 的 `decisions` 地址指向副本；`generate_cases --output <run>`（范围锁死 issueIds） |
| 本 skill 单独跑（无上游输入） | 每次生成前，对工程 `decisions.json` 现标现用 | CLI 直传：`generate_cases --decisions <副本> --route-map <工程 routemap>`，不带 `--issue-ids` 即全部 Issue（`source=decisions`） |

顺序约束：**副本先落、manifest 后写**——manifest 写入即「输入就绪」提交声明；test-input.json 不合法时生成器会静默走 CLI 现状路，半写入的 manifest 会造成模式错配。

## 调用

```text
python <本skill>/assets/hypium/annotate_decisions.py \
    --decisions <工程>/.onemulti/decisions.json \
    [--out <副本路径>]      # 缺省 = 源同目录 decisions.breakpoint.json
    [--audit-json <路径>]   # 缺省仅 stdout 逐条审计
```

## 规则（确定性，逐条留痕）

| 规则 | 匹配对象 | 模式 | 结果 |
| --- | --- | --- | --- |
| R1 | check 文本句首 | `^(sm\|md\|lg\|xl)\s*[下档]` | 该档 |
| R2 | check 文本 | `(sm\|md\|lg\|xl)\s*(?:宽度)?窗口` | 该档（如「lg 宽度窗口下」「lg 窗口下」） |
| R3 | checkId 后缀 | `-(sm\|md\|lg\|xl)$` | 该档 |
| R4 | check 文本 | `三折` / `阔折` | foldKind=trifold / wide（上游无 foldKind 字段，纯文本探测） |
| R5-foldState | check 文本 | `折叠态\|外屏` / `全展\|完全展开\|全屏` / `展开态\|内屏\|双屏` | folded / full / expanded（仅字段缺失时回填，固定顺序首命中） |
| R5-orientation | check 文本 | `横屏\|横置\|landscape` / `竖屏\|竖置\|portrait` | landscape / portrait（仅字段缺失时回填） |
| 无匹配 | — | — | 不加断点声明（走生成侧家族态表形态默认档；预期仅包装类检查） |

R1 优先于 R2 优先于 R3（同一条目首个命中即定档）。R5 上游字段优先：已有 foldState/orientation 不被文本词覆盖；foldState/foldKind 仅折叠家族（foldable/fold-* 复合）回填——phone/tablet 文本中的姿态词多为共享档位语境（如「sm（直板/折叠态）」），回填会构成生成器拒绝的非法声明；「折叠屏」不触发 folded（须整词「折叠态」）、「全展开」命中 full 而非 expanded——`全屏` 有「全屏显示」类误报风险，以审计行兜底，实战误报即除名。

## 不变量

- 只写 `--out`，源 `decisions.json` 零触碰（`--out` 与源同路径 → exit 1）；
- 确定性、幂等：同输入同输出，每次运行无条件重生成（单跑模式副本永远新鲜，不消费陈旧副本）；
- 失败快速且明确：源缺失 / 不可解析 / 顶层非对象 / `issues` 缺失或为空 / 其他结构性违规（非对象条目、非字符串字段）→ exit 1，stderr 指明原因，不抛 traceback；`check` 为 null 按无文案处理（形态默认），schema 硬校验归生成器。

## 审计行

stdout 逐行：`issueId | checkId | form | foldState | orientation | foldKind | breakpoint | annotated|form-default fallback`，末行汇总「共 N 条：标注 X / 形态默认 Y → 副本路径」。`--audit-json` 落盘为机器可读数组，行含 `textFilled` 字段留痕 R4/R5 文本回填命中（与上游字段区分）。

## 失败处置

- exit 1：按 stderr 指引修复源文件或路径后重跑；不得手改副本（下一次标注会覆盖）。
- 生成侧校验（M1 直译 / validate 自洽）报断点范围/互斥错误时，回查 decisions 原文是否与 foldState/form 矛盾，修开发侧 decisions，不修副本。
