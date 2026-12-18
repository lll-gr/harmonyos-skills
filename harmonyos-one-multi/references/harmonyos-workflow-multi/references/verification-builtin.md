# 多模态测试后端：builtin（内置）

仅在用户同意使用多模态测试，且本批 `testBackend=builtin` 时读取。本文件保留原有的图片探测、设备准备、直接采证与结果写回；第四步必选的基础测试、是否使用多模态、结果汇总及最多 5 轮修复统一见 [验证入口](verification.md)。

进入本后端前已取得本轮基础检查记录。仅基础测试时不进入本文件，不执行 `test-backend.py begin`、图片探测或设备准备。内置设备运行不会取代 L1/L2，也不为切换后端重复执行有效的基础检查。

H5、RN、Flutter 的资源部署、bundle、宿主及内部页面操作遵循 [框架接入](framework-workflow.md)。下文 Ability、原生组件树等命令只用于适用的宿主，不证明框架内部布局正确。

## 执行顺序与状态

```text
共用入口：本轮基础测试＋用户已同意使用多模态
→ 登记 builtin，校验本批边界与路由
→ 探测当前模型图片理解能力，记录已有范围选择
→ 发现、绑定并准备一台典型设备
→ 复用当前构建产物，安装启动、导航、操作和采证
→ 写回本轮结果，交回共用修复循环
→ 后端结束或中断时清理实际使用的设备资源
```

原有脚本仍返回以下模式；它们只描述本后端的可执行情况，不决定基础测试是否执行：

| 模式 | 含义 | 处理 |
|---|---|---|
| `STOPPED` | 边界不合法，或等待模型、授权等必要选择 | 保留原因和已有基础结果；等待或转交共用入口处理，不伪造多模态结果。 |
| `STATIC_ONLY` | 尚未绑定设备、路线不可达、设备不可用，或用户撤回多模态选择 | 不运行设备检查；按实际原因保留未验证。已完成的基础检查不在此重跑。 |
| `FULL` | 图片能力、授权及唯一设备就绪 | 执行本轮可运行的多模态检查；不能仅凭此模式宣称通过。 |

用户没有选择多模态时无需用 `STATIC_ONLY` 跑一遍本后端。已经进入后端才撤回选择时，按下文记录降级及清理。

## 1. 建立本批验证边界

```bash
python3 $OM/scripts/verification/test-backend.py begin .
python3 $OM/scripts/verification/preflight.py begin .
```

`test-backend.py begin` 只登记本批内置后端，不另行询问。`preflight.py begin` 校验 schema v4 账本、当前批次、已修改 Issue 的 `pages`、逐页 `verification` 和路由，冻结本轮边界；源码快照包含本问题声明的全部页面及适用文件、批次依赖。已完成任务的独立补测先按 [接续与新任务](task-ledger.md#接续与新任务) 处理；同一闭环中断恢复沿用轮次和证据。

- `stage=boundary_failed`：保持 `STOPPED`，不凭猜测重写账本。
- `stage=route_failed`：设备项保留 `not_verified`、`reason=route_table_invalid`。
- `next=record-static-only-results`：本批路线暂不可执行，按返回的 `unavailablePlans` 登记未验证，不探测图片或准备设备。
- `next=record-multimodal`：继续图片探测。

仅部分路线不可执行时，保留这些计划项的具体原因，其余路线继续。缺宿主、登录或运行入口不能补造通过，也不能把环境缺口写成用户主动跳过。

边界校验依脚本结果，不全量重扫源码或手工重做账本；失败诊断交回共用流程后再按必要范围读源码。不导航、截图或回归其他批次页面。发现跨批次影响时只登记建议：

```bash
python3 $OM/scripts/task-ledger.py add-deferred-regression $OM/decisions.json <issueId> --input - <<'JSON'
{"page":"<页面路径>","batchId":"<所属批次>","reason":"<影响原因>","suggestedCheck":"<建议检查项>"}
JSON
```

## 2. 探测图片能力并记录已有选择

准备设备前，使用当前宿主的图片读取或附件能力，将 `$OM/assets/verification/startIcon.png` 作为图片输入，要求当前模型描述可见内容、结构及主要颜色。实际识别成功才记录可用，不能以工具返回成功或文本推测代替看图。

```bash
# 实际识别成功
python3 $OM/scripts/verification/preflight.py record-multimodal . \
  --available --description "<模型实际看到的内容>"
# 实际识别失败
python3 $OM/scripts/verification/preflight.py record-multimodal .
```

探测通过后，脚本可能返回 `next=ask-test-scope` 及预计时间。是否使用多模态已在共用入口确认，此处直接记录已有选择，不再弹第二个确认卡：

```bash
python3 $OM/scripts/verification/preflight.py record-test-scope . --choice basic_and_multimodal
```

`next=wait-model-switch` 时，仅以文字提示，不调用询问选项卡：

> 当前模型未通过图片理解探测，基础测试记录已保留。可回复“仅基础测试”，结束本批多模态；或切换到支持图片理解的模型后回复“切换完，继续执行多模态测试”。

不得以默认值、预选项或超时代替答复。用户明确退出多模态时，运行 `record-test-scope --choice basic_only`，依赖设备的未执行项记为 `not_verified`、`reason=multimodal_declined_by_user`，然后交回共用入口汇总。用户明确切换模型后继续时，先记录 `basic_and_multimodal` 再重新探测；成功后不重复询问范围。

已授权多模态或已绑定设备后，用户明确改选仅基础测试时直接记录降级，保留既有证据、冻结边界及设备信息用于清理，无需重跑 `begin` 或图片探测。

## 3. 发现并准备唯一设备

有可执行设备计划项时运行默认命令；H5 先核实 [部署条件](framework-workflow.md#h5-部署判断)，RN 先核实 [运行条件](framework-workflow.md#rn-运行条件)。仅获准浏览器检查而不需设备时，不运行设备准备。

```bash
python3 $OM/scripts/verification/prepare-device.py .
# 用户明确指定时才覆盖自动选择
python3 $OM/scripts/verification/prepare-device.py . --use-device "<identifier>"
python3 $OM/scripts/verification/prepare-device.py . --instance-name "<existing-instance>"
# 无匹配设备且用户已同意安装后
python3 $OM/scripts/verification/prepare-device.py . --auto-install
```

按当前批 `verification` 选择一台能覆盖主要要求的设备，优先级为已连接匹配真机、已连接匹配模拟器、已安装匹配模拟器。已安装但未运行的实例可直接启动绑定；用户已有设备选择直接沿用。

目标为普通手机时匹配 `phone`；折叠、展开、悬停匹配适用的 `foldable/widefold/triplefold`；平板要求匹配 `tablet`。直板机基线允许在所选折叠设备的折叠态验证，证据注明实际设备与状态；不以折叠展开态冒充平板。单台设备覆盖不了的计划保留未验证，不为补齐数字新增设备。

无匹配设备、返回 `next=ask-install` 时，只询问一次安装方式：自动安装推荐模拟器、用户手动安装，或结束多模态仅保留基础测试。未获授权前不下载镜像或创建实例；License 未接受时展示协议并等待确认，不自动接受。

失败按实际环节处理：

- 枚举失败先排查，不能解释为没有设备并要求重装。
- 已安装但启动失败时核对实例配置与日志；可让用户从 DevEco Studio 启动同一实例，不凭报错要求重下镜像。
- 已启动但未连接时排查连接，不重装；退出码为 0 不等于设备就绪。
- 设备失效只恢复同一设备；恢复失败保留中断原因，不自行增加第二台。
- 唯一设备不能覆盖的计划记 `not_verified`、`reason=representative_device_unavailable`；不能继续时保留具体环境原因，不写成用户跳过或业务失败。

登记脚本实际返回的设备、失败环节、命令与错误；未知退出码不编造。只有用户明确撤回多模态时才记录 `multimodal_declined_by_user`。

## 4. 安装、操作与采证

### 复用构建与安装

使用共用基础测试确认的当前源码产物。已有对应版本部署时复用；需要安装时执行工程实际命令。原生示例：

```bash
devecocli run --module "<module>" --device "<name-or-serial>" --skip-build
```

无有效产物或源码发生变化时，回到 [基础测试入口](verification.md#1-基础测试每批每轮必选) 补齐检查，再安装，不在本后端另起一套 L1/L2。命令返回后核实应用实际启动状态，不能只看进程退出码。

安装前枚举本次依赖的 HAP/HSP。只有 HAP 时安装入口包；存在 HSP 时先将依赖的签名 HSP/HAP 放入设备上本任务的临时目录，再用 `bm install -p <设备目录>` 整体安装，避免漏装依赖。不得把桌面文件路径直接当设备路径。

唯一设备为真机且首次安装明确报告签名缺失、产物未签名或不接受 unsigned HAP 时，中断并等待用户完成签名配置或明确停止真机验证；不擅自改工程签名。等待时保留设备、`stage=device_ready` 和本轮记录，不提前把检查记为失败；用户确认配置完成后在同一设备、同一轮重试，明确停止时记 `not_verified`、`reason=real_device_signing_unavailable`。

### 执行冻结的检查要求

- 按每个 `verification.routeId` 精确读取路由表的 `targetPage`，逐页组织至少一个用例并覆盖该页全部已确认检查，不从 Issue 文件名或描述猜测目标。从约定起点导航，确认中间页面及目标页真实可达，执行 `check` 所需交互；仅途经页面不算完成该页验收。安装启动成功不等于页面或效果通过。
- `orientation/foldState` 是明确执行条件：设置后读回确认再采证；未指定时不补默认值，不从 `form` 猜方向或折展状态。
- 只执行当前批计划，不为设备矩阵临时增加验收项。相机按 [运行验证矩阵](domain-verification/camera.md) 覆盖已纳入计划的输出流、方向及生命周期。
- 只采关键状态，不每次点击都截图；同一画面可精确关联多个检查。多模态探测成功后优先看图，组件树仅辅助图片无法判断的内容。
- 需要换起点或重新推送应用时，保留计划要求的业务状态；不能把重新启动后的截图冒充折展连续性证据。H5、RN、Flutter 须确认运行的是本轮资源或 bundle，宿主节点树不能证明内部页面正确。

常用设备命令以当前工具帮助和实际目标为准：

```bash
devecocli emulator fold single --target "<instance-name-or-serial>"
devecocli emulator fold double --target "<instance-name-or-serial>"
devecocli emulator fold triple --target "<instance-name-or-serial>"
devecocli ui screenshot --device "<name-or-serial>" --path "$OM/evidence/<batchId>/round-<N>/<name>.png"
devecocli ui click --help
devecocli ui layout --help
```

定位优先使用唯一稳定 ID 或文本；必要时按当前节点 bounds 操作。完整树作为辅助证据时保存到本轮目录，并登记为 `component_tree`：

```bash
devecocli ui layout --format json --mode full --depth 0 > "$OM/evidence/<batchId>/round-<N>/<name>-component-tree.json"
```

执行中只记录事实与结果。业务失败归因及代码修复在本轮结果登记后交回共用流程，不边采证边改业务源码。

## 5. 登记本轮证据与结果

命令和环境事实写 `$OM/evidence/index.json`，本轮产物保存在 `$OM/evidence/<batchId>/round-<N>/`。按精确 `issueId + form + checkId` 关联，不生成独立结果镜像：

```bash
python3 $OM/scripts/verification/evidence-session.py record-batch . --input - <<'JSON'
{
  "round": 1,
  "commands": [],
  "artifacts": [{"type":"screenshot","path":"evidence/B01/round-1/B01-UI-001-foldable.png","links":[{"issueId":"B01-UI-001","form":"foldable","checkId":"waterflow-md"}]}],
  "results": [{"issueId":"B01-UI-001","form":"foldable","checkId":"waterflow-md","status":"failed","reason":"展开态底部按钮仍被遮挡","method":"multimodal"}]
}
JSON
```

`round` 是共用业务轮次，不按截图或导航次数递增。命令记录真实 `argv/exitCode/links`，工作目录用工程相对 `cwd`；成功命令不保存 `stdout/stderr`，失败时保留必要诊断。`passed` 的 `reason=null`；未通过必须说明原因。

只有实际通过图片判定的结果才填 `method=multimodal`，并关联本轮已登记的有效截图。命令失败、跳过或仅用组件树判断不填该标记。`verification_result` 是判定记录，不能单独作为通过证据。

实际修复后的多模态复验可附 `repairSummary`，仅描述本轮真实代码修改；不能把重判、设备恢复或补采截图算成修复：

```json
{"issueId":"B01-UI-001","form":"foldable","checkId":"waterflow-md","status":"passed","reason":null,"method":"multimodal","repairSummary":"调整底部避让并重新采证，按钮完整可见"}
```

结果可按检查项增量写入；本轮结束时补齐已执行及无法执行项，更新同一份外层 `verification`，保留历轮证据。未参与复验且不受影响的已通过项保留，不修改冻结的检查要求。

## 6. 交回共用循环与清理

本后端不另设业务修复循环。登记结果后，交回 [共用修复循环](verification.md#业务修复循环两种方式相同)，结合必选基础测试判断是否通过、继续修复或达到第 5 轮截止。需要修复时只读相关修改文件、必要直接依赖和领域资料，不全量重扫或扩展未确认范围。

缺路由、模型、签名、部署或设备时保留未验证及实际原因；用户中止单独记中断。结束后进入第五步，由报告汇总已有事实，不补拍截图、不重跑测试。

本后端结束或中断时，先保留执行模式、已执行轮次、失败证据与停止原因，再清理本次实际使用的测试资源。使用专用模拟器时，证据写回后执行：

```bash
devecocli emulator stop "<instance-name-or-serial>"
```

不关闭本方式未使用的设备，也不重复清理 pipeline 管理的设备。操作失败时优先查 [多模态常见问题](multimodal-common-issues.md)，保留真实错误。
