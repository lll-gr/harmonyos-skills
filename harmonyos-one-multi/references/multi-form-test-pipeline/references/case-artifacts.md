# Case 产物契约

执行方法自由，输出格式固定。生成器已提供 Case 目标与设备绑定；直接在原目录补证据，不创建第二套 Case。

```text
<工程>/.onemulti/output/run-*/
  coverage-plan.json
  device-registry.json
  devices.json
  02-test-cases.json
  scripts/                 # 已跑通的采证脚本与实际调用参数
  cases/<caseId>/
    case.json
    captures.json
    screenshots/<captureId>.jpeg
    layout_trees/<captureId>.json
    judgments/<itemId>.json
    result.json
  03-ux-health-report.json
  04-ux-report.html
```

### run 根命名规范（v2.5.8 正典；v2.5.9 增补测第五形态；v2.5.13 增补测轮第六形态）

轮次即身份——名字只答「何时、何种轮次」，语义从 02/evidence/index 查。六形态：

| 形态 | 通道 | 目录名 | 例 |
| --- | --- | --- | --- |
| 首测·平台（有批次归属） | generate_cases（test-input.json 带 `batchId`，无 issueIds/uxIssueIds） | `run-<批次>-<YYYYMMDD>-<HHMMSS>` | `run-B01-20261124-093015` |
| 首测·裸会话（无批次） | generate_cases（CLI 现状路，无 test-input.json） | `run-<YYYYMMDD>-<HHMMSS>[-hex8]` | `run-20261124-093015` |
| Issue 复验 | prepare_regression；或 test-input.json 带 `issueIds` | `run-reval-<批次>-<YYYYMMDD>-<HHMMSS>` | `run-reval-B01-20261124-093015` |
| UX 复验 | test-input.json 带 `uxIssueIds` | `run-uxr-<批次>-<YYYYMMDD>-<HHMMSS>` | `run-uxr-B06-20261124-093015` |
| 断点补测 | prepare_regression supp 模式（test-input.json 带 `supplementBreakpoints` 或 CLI `--supplement-breakpoints`） | `run-supp-<批次>-<断点段>-<YYYYMMDD>-<HHMMSS>` | `run-supp-B01-lg-20261124-150000` |
| 补测轮 | 有源 prepare_regression 补测模式 / 无源 generate_cases 实例化（test-input.json 带 `isSupplementaryTest`，账本驱动欠账补跑，issueIds 空 = 无需补测；只能经预创建 run 根触发） | `run-supp-<批次>-<YYYYMMDD>-<HHMMSS>` | `run-supp-B01-20261124-150000` |

批次段为字母数字 1~16 位；跨多批写 `multi`（不做语义校验）；断点段（v2.5.9）= 声明断点排序去重、连字符相连（`lg` / `lg-xl`），每段字母数字 1~16 位；时间戳统一 `<YYYYMMDD>-<HHMMSS>` 收尾；hex8 可选后缀仅限裸会话首测。`run-supp-` 前缀两种形态共用（v2.5.13）：带断点段 = 断点补测、不带 = 补测轮，段数即判据，两正则无交集、闸门双向拦（漏写断点段按断点补测通道被拒、多写一段按补测轮通道被拒）；`run-supp-<ts>`（批次段=supp）仍是平台形态。历史习惯（日期在前、自创前缀）不追认，历史目录保留不代改。六通道入口闸门（`assets/hypium/run_naming.py`）在 generate_cases / prepare_regression 的 main 接线（v2.5.13 起补测轮双向接线：generate_cases 无源实例化同样校验 retest 形态）：名字不符即拒收——报错附期望形态与可抄样例，零写入退出；被拒后按样例改名重建，不得绕闸、不得自创前缀（违规实录：`revalidate-b01-20261123-201922`）。

不得修改生成的 caseId/id、issueId、routeId、device_sn、verifyStates、deviceState 目标、expected_result 或 detectionItems.prompt。可补实际执行的 steps/test_steps、必要采集点及 evidence 绑定。默认自定义适配内容项使用 observations 角色，不机械追加 UX-H 检查。任何角色、采集点、多图绑定均以任务所选 ux-judge 契约为准。

captures.json 使用该 UX Judge 的公开记录格式，例如：

```json
[{"capture_id":"observations","name":"observations","purpose":"实际目标页面和业务状态","screenshot":"screenshots/page.jpeg","layout_tree":"layout_trees/page.json","device_state":{"device_sn":"授权SN","display_width":1140,"display_height":2442,"density":480,"orientation":"portrait","fold_state":"folded"}}]
```

保存真实设备状态；截图与树来自同一画面。相对路径位于对应 Case 内；相同采证可复制到多个 Case，但不同画面、不同断点不得复用。已采证尚未判定时保留 captures.json，不伪造 result.json。优先使用 Judge --check-input 检查输入，再按公开 --cases 批量判定，配置通过 --config 指向任务提供文件，不将 Key 写入 Case 或终端。

正常 result.json 必须由 UX Judge 生成，保留 judgments 中的真实请求与响应。不能采证的 Case 可以记录终态 result.json：case_id 为原 ID、judgment_status=completed、results 按 detectionItems 每项写 item_id、verdict=blocked（环境/页面不可达）或 skip（数据/条件不适用）、reason 为真实原因；不写虚假模型请求、Token 或原始响应。临时命令失败不等同 UX fail。

report_builder.py 验证结果项与 Case 对应关系，以及 PASS/FAIL 的截图和布局路径；缺结果保持 pending。它同步 02-test-cases.json，再输出 03-ux-health-report.json 和 04-ux-report.html，无需伪造任何执行器回执。
