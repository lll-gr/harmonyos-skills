# -*- coding: utf-8 -*-
"""
report_builder.py —— UX 健康检测可视化 HTML 报告生成器（multi-form-test-pipeline 阶段3 固定产物）

职责：汇总一个 run 目录的全部产物（用例定义 / hypium 执行日志 / 捕获记录 / LLM 判定结果 / token 用量），
生成自包含的单文件 HTML 报告（内联 CSS，截图走相对路径），落盘为 run 目录下 04-ux-report.html。

用法：
  python report_builder.py --run-dir <.onemulti/output/run-xxx> [--out 04-ux-report.html] [--title "自定义标题"]

数据源（缺任一不致命，对应区块显示占位说明）：
  cases/{case_id}/case.json        用例定义（页面/导航/场景/检测项）
  cases/{case_id}/run*.log         hypium 执行日志（轮次 + 每轮耗时，取日志时间戳首尾差）
  cases/{case_id}/captures.json    捕获点清单（截图 + 布局树 + 设备形态）
  cases/{case_id}/result.json      判定汇总（verdict/reason/issues/latency_ms/tokens）
  03-ux-health-report.json         run 级聚合（通过率 / token 总量 / 模型）
"""

import argparse
import glob
import html
import json
import os
import re
import sys
from datetime import datetime

# GBK 控制台自愈（v2.2.22 D2）：chcp 936 下 print 中文直接 UnicodeEncodeError 崩断执行链
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

LOG_TS = re.compile(r"\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})")

VERDICT_LABEL = {"pass": "通过", "fail": "问题", "skip": "跳过",
                 "blocked": "受阻（补采）", "error": "错误（形态·真实发现）",
                 "interrupted": "中断（调用失败·待重判）",
                 "page_mismatch": "页面不符（导航未达·不计分母）",
                 "advisory": "建议修改（不构成失败）"}


def _case_status(result: dict) -> str:
    """E4（v2.2.23）执行口径分类：gated / env_mismatch / error / executed / pending。

    v2.2.34（用户裁决 2026-09-28）：形态不可达（env_block.kind=form_unreachable，
    含旧 env_mismatch 产物）重分类为 error——计入通过率分母；其余 env_mismatch
    仍不进分母。v2.2.47 分型扩展：rotation_locked_by_app（app 锁定方向=真实
    发现）同口径 error 计入分母；rotation_channel_dead/assist_timeout 保持
    env_mismatch 不进分母（待人工复核）。

    旧数据兼容：无 execution_status 但带 device_gate 键 → gated；无 result.json →
    pending；其余 → executed（含判定产物与纯执行产物）。"""
    if not result:
        return "pending"
    if result.get("execution_status"):
        st = result["execution_status"]
    else:
        st = "not_executed_gated" if result.get("device_gate") else "executed"
    if (st == "env_mismatch"
            and (result.get("env_block") or {}).get("kind") in (
                "form_unreachable", "rotation_locked_by_app")):
        return "error"
    return st


def e(s) -> str:
    return html.escape(str(s if s is not None else ""))


OUTCOME_LABELS = {
    "pass": "通过", "ux_fail": "UX判定未通过", "execution_failure": "执行失败或受阻",
    "judgment_failure": "UX判定未完成", "pending": "待执行或待判定", "skip": "跳过",
}


def case_outcome(case):
    """展示层归因，不修改原始verdict、计数或通过率分母。"""
    result = case.get("result") or {}
    receipt = case.get("execution") or {}
    status = _case_status(result)
    # v2.3.4 review 加固：有效 fail 判定优先于 skip 信号（login_wall 等误记录
    # 不得掩盖真实 UX 失败——verdicts 明细是唯一事实源，v2.2.63 精神）
    rows = [row for row in result.get("results") or [] if isinstance(row, dict)]
    # v2.3.8 建议级（用户裁决 2026-11-09，配套 ux-judge v2.2.12）：advisory 行
    # （UX-H-01 留白 fail+advisory 注记）不是有效失败——不构成问题用例、不入
    # 失败桶；verdict 不改写，展示层另行渲染「建议修改」。
    real_fail = any(row.get("verdict") == "fail" and not row.get("interrupted")
                    and not row.get("advisory") for row in rows)
    if status == "not_executed_gated":
        if result.get("skip_reason") == "test_data_insufficient":
            return "skip", str(result.get("reason") or "测试数据不足，无法验证")
        return "skip", "设备门禁未执行"
    if receipt.get("status") in ("failed", "blocked"):
        return "execution_failure", str(receipt.get("reason") or "脚本执行失败或设备受阻")
    # v2.3.4（用户裁决 2026-11-05）：登录墙/登录态抢占 → 跳过（剔分母）——
    # v2.2.93「fail·装后门自担」语义由「报告分类可见 + 用户按分类重测」接替；
    # real_fail 在场时信号失效照常走 ux_fail（纪律钉死 skip 信号只写未执行用例）
    if result.get("login_wall") and not real_fail:
        return "skip", "登录前置条件不满足，未到达被测目标（需登录态）"
    if result.get("login_state_preempted") and not real_fail:
        return "skip", "登录状态不符，被测目标不可达（需未登录态）"
    # v2.3.4 v2.2.34 拆分 A 侧：断点无设备覆盖 = 环境前置 → 跳过（剔分母，
    # 分类可见 + 可重测）；B 侧设备在且断点覆盖、页面仍不可达（form_unreachable
    # → error）保持计问题侧——真实发现，口径不变
    if ((result.get("env_block") or {}).get("kind") == "device_not_connected"
            and not real_fail):
        return "skip", str((result.get("env_block") or {}).get("reason")
                           or "已连接设备覆盖不了用例断点")
    if status in ("env_mismatch", "error", "failed", "blocked"):
        return "execution_failure", str((result.get("env_block") or {}).get("reason") or "执行或设备形态受阻，详见执行记录")
    if result.get("exec_verdict") in ("fail", "error"):
        return "execution_failure", "代码断言未通过；不是UX模型判定结论"
    if real_fail:
        return "ux_fail", "存在有效UX失败判定；具体证据见检测项明细"
    if result.get("page_mismatch") or any(row.get("verdict") == "page_mismatch" for row in rows):
        return "execution_failure", "页面不符，导航未到达目标页"
    if result.get("interrupted") or result.get("judgment_status") == "interrupted" or any(row.get("interrupted") for row in rows):
        return "judgment_failure", "模型调用或判定流程中断，不能视为应用缺陷"
    if result.get("blocked") or any(row.get("verdict") == "blocked" for row in rows):
        return "judgment_failure", "判定证据受阻，需要补充证据或修复判定输入"
    if result.get("passed", 0) > 0:
        return "pass", "已有通过判定"
    # v2.3.8：仅含建议项（advisory fail）也归通过——「通过（附建议）」；
    # 以行级注记为准（不依赖 result 汇总 advised 键，旧产物缺失兼容）
    if any(row.get("verdict") == "fail" and bool(row.get("advisory"))
           and not row.get("interrupted") for row in rows):
        return "pass", "仅含建议修改项（留白建议级，不构成失败）"
    if result.get("skipped", 0) > 0:
        return "skip", "所有已返回检测项均不适用"
    return "pending", "脚本已执行，等待UX判定" if receipt.get("status") == "executed" else "尚无有效执行与判定结果"


# v2.3.4 跳过分类体系（用户裁决 2026-11-05）：4 类 + 其他。skip_reason 为执行期
# 结构化信号（与 execution_status 通道正交，叠加标记）；报告层对旧字段
# （login_wall / login_state_preempted / env_block.kind）与自由文本 reason 做
# 兼容推导，存量 run 不重跑也能出分类视图。分类仅服务展示与用户按分类重测，
# 不改变四桶口径与通过率分母。
SKIP_CATEGORY_LABELS = {
    "auth_required": "需登录态",
    "anonymous_required": "需未登录态",
    "device_not_connected": "需连接设备",
    "test_data_insufficient": "数据不满足",
    "other": "其他",
}
SKIP_CATEGORY_ORDER = ("auth_required", "anonymous_required", "device_not_connected",
                       "test_data_insufficient", "other")
SKIP_CATEGORY_TIPS = {
    "auth_required": "页面不可达·被测页面需要登录态。重测前置：完成应用登录。",
    "anonymous_required": "页面不可达·被测页面需要未登录态（当前已登录）。重测前置：退出登录。",
    "device_not_connected": "已连接设备覆盖不了用例断点。建议：MD→连接双折叠；LG→连接三折叠或平板。重测前置：连接建议设备后按分类重测。",
    "test_data_insufficient": "页面到达但被测数据缺失，无法验证检查要求。重测前置：准备测试数据。",
    "other": "未归入上述分类的跳过；悬停药丸查看逐例原因。",
}
# 存量 run 兼容关键词（run-20261104 真实数据磨准）：仅当无结构化信号时启用；
# 登录类优先于数据类（「需登录后才有数据」是登录问题不是数据问题）
_SKIP_AUTH_PATTERN = re.compile(r"未登录|需已登录|需登录|登录后才有|isLogin")
_SKIP_TESTDATA_PATTERN = re.compile(r"数据|数量")


def skip_case_reason(case) -> str:
    """跳过用例的真实原因文本（v2.3.4）：优先结构化伴生字段，逐层回退。

    存量 run 的 reason 落点：test_data gated → result.reason；登录类 gated →
    exec_result.reason；执行全跳 → results[].reason（首个 skip 项）。"""
    result = case.get("result") or {}
    reason = result.get("reason")
    if reason:
        return str(reason)
    reason = (result.get("exec_result") or {}).get("reason")
    if reason:
        return str(reason)
    for row in result.get("results") or []:
        if isinstance(row, dict) and row.get("verdict") == "skip" and row.get("reason"):
            return str(row["reason"])
    return case_outcome(case)[1]


def skip_category(case) -> str:
    """v2.3.4 跳过用例分类：结构化信号优先，存量自由文本 reason 关键词兜底。"""
    result = case.get("result") or {}
    sr = result.get("skip_reason")
    if sr in SKIP_CATEGORY_LABELS:
        return sr
    if result.get("login_wall"):
        return "auth_required"
    if result.get("login_state_preempted"):
        return "anonymous_required"
    if (result.get("env_block") or {}).get("kind") == "device_not_connected":
        return "device_not_connected"
    # 生成器确定性信号：断点无设备覆盖 → executionBinding.status=unavailable
    # （生成期形态；agent 忘写 skip_reason 时的兜底结构化通道）
    if (case.get("executionBinding") or {}).get("status") == "unavailable":
        return "device_not_connected"
    reason = skip_case_reason(case)
    if _SKIP_AUTH_PATTERN.search(reason):
        return "auth_required"
    if _SKIP_TESTDATA_PATTERN.search(reason):
        return "test_data_insufficient"
    return "other"


def case_level_outcome(case) -> str:
    """v2.2.143 用例维度四桶归类（报告主口径，用户裁决 2026-10-27）。

    与 case_outcome 展示层归因的区别：环境受阻（env_mismatch，通道死等非真实
    发现）按 v2.2.23 精神归跳过剔出分母，而形态不可达（error，v2.2.34 真实发现）
    计问题侧——case_outcome 将两者并作 execution_failure，用例分账必须分家。
    其余归类复用 case_outcome（单一归因源，与「执行结果」分节展示一致）：
    pass→通过；ux_fail/execution_failure→问题（执行侧真实发现计问题侧）；
    skip→跳过；judgment_failure/pending→待判定（剔出分母，v2.2.61 精神沿用）。
    v2.3.4：登录墙/登录态抢占/断点无设备覆盖经 case_outcome 统一路由为跳过
    （剔分母），与执行结果区分类展示、按分类重测能力对齐。"""
    result = case.get("result") or {}
    if _case_status(result) == "env_mismatch":
        return "skip"
    kind = case_outcome(case)[0]
    if kind in ("ux_fail", "execution_failure"):
        return "fail"
    if kind == "skip":
        return "skip"
    if kind in ("judgment_failure", "pending"):
        return "pending"
    return "pass"


def case_level_counts(entries) -> dict:
    """用例维度四桶计数 + 用例通过率（v2.2.143 报告主口径）。

    通过率 = 通过用例 ÷（总用例 − 跳过 − 待判定）；entries 为含
    result/execution 两键的 case 列表（collect_case 产物或过滤视图）。"""
    buckets = {"pass": 0, "fail": 0, "skip": 0, "pending": 0}
    for case in entries:
        buckets[case_level_outcome(case)] += 1
    judged = len(entries) - buckets["skip"] - buckets["pending"]
    return {**buckets, "judged": judged,
            "pass_rate": round(buckets["pass"] / judged * 100, 1) if judged else 0}


def fmt_tokens(t: dict) -> str:
    if not t or not any(t.values()):
        return "—"
    return f"{t.get('total_tokens', 0):,}（输入 {t.get('prompt_tokens', 0):,} / 输出 {t.get('completion_tokens', 0):,}）"


def fmt_ms(ms) -> str:
    if ms is None:
        return "—"
    s = float(ms) / 1000
    return f"{s:.1f}s" if s < 90 else f"{int(s // 60)}m{int(s % 60):02d}s"


def parse_log_duration(log_path: str):
    """hypium 日志每行带 [YYYY-MM-DD HH:MM:SS] 时间戳，取首尾差为该轮执行耗时。"""
    try:
        with open(log_path, encoding="utf-8", errors="ignore") as f:
            text = f.read()
    except OSError:
        return None
    stamps = LOG_TS.findall(text)
    if len(stamps) < 2:
        return None
    try:
        t0 = datetime.strptime(stamps[0], "%Y-%m-%d %H:%M:%S")
        t1 = datetime.strptime(stamps[-1], "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None
    return max(0.0, (t1 - t0).total_seconds() * 1000)


def load_json(path: str):
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError):
            pass
    return None


# --------------------------------------------------------------------------
def collect_case(case_dir: str) -> dict:
    """收集单个用例目录的全部报告数据。"""
    case = load_json(os.path.join(case_dir, "case.json")) or {}
    captures = load_json(os.path.join(case_dir, "captures.json")) or []
    for cap in captures:  # Windows 路径分隔符归一化（href/src 需正斜杠）
        for k in ("screenshot", "layout_tree"):
            if isinstance(cap.get(k), str):
                cap[k] = cap[k].replace(os.sep, "/")
    result = load_json(os.path.join(case_dir, "result.json"))
    # v2.2 双格式兼容：执行格式 result（{"id","result","asserts"}，FUNC 代码断言类，不调 LLM）
    # 无判定 summary 字段，直接进渲染会 KeyError——折算为等价 summary 形态：每条 assert
    # 转一个"检测项"行（verdict=pass/fail、reason 标注代码断言），error 用例整体 success=False。
    if result and "total" not in result:
        # v2.2.25 审计②：asserts 元素非 dict 防御（与 issues/checks 同缺陷类）
        asserts = [a for a in (result.get("asserts") or []) if isinstance(a, dict)]
        verdict = result.get("result")
        ok_n = sum(1 for a in asserts if a.get("ok"))
        result = {
            "total": len(asserts), "passed": ok_n,
            "failed": len(asserts) - ok_n, "skipped": 0,
            "success": verdict == "pass",
            "exec_verdict": verdict,
            "results": [{"item_id": "CODE-ASSERT",
                         "item_name": a.get("assert", ""),
                         "verdict": "pass" if a.get("ok") else "fail",
                         "reason": f"代码断言（不调 LLM）；执行判定 {verdict}",
                         "latency_ms": None, "tokens": None, "issues": []}
                        for a in asserts],
            "tokens": None,
        }

    rounds = sorted(glob.glob(os.path.join(case_dir, "run-round*.log")))
    final_log = os.path.join(case_dir, "run.log")
    durations = {os.path.basename(p): parse_log_duration(p) for p in rounds}
    if os.path.isfile(final_log):
        durations.setdefault("run.log", parse_log_duration(final_log))
    exec_ms = next((d for d in reversed([durations.get(k) for k in sorted(durations)]) if d), None)

    # v2.2.61：滑动证据信号聚合（hypium_lib swipe_verified 落盘 swipe_signals.log）。
    # all_fallback = 有滑动调用、锚点从未正命中（无 ANCHOR_OFFSCREEN/ANCHOR_MOVE）、
    # 且发生过 fallback——By 对象误注入/锚点文本过期等配置错误的指纹（此前只进
    # stdout，报告无从发现；单次 fallback 合法：窄屏顶出首屏属正常回退）
    swipe = {"calls": 0, "anchor_pos": 0, "fallback": 0, "all_fallback": False}
    sig_path = os.path.join(case_dir, "swipe_signals.log")
    if os.path.isfile(sig_path):
        try:
            with open(sig_path, encoding="utf-8", errors="ignore") as f:
                tags = [ln.strip() for ln in f if ln.strip()]
            terminals = {"SWIPE_VERIFIED_ANCHOR_OFFSCREEN", "SWIPE_VERIFIED_ANCHOR_MOVE",
                         "SWIPE_VERIFIED_SIG", "SWIPE_UNVERIFIED", "SWIPE_NAV_HIJACK"}
            anchor_pos_tags = {"SWIPE_VERIFIED_ANCHOR_OFFSCREEN", "SWIPE_VERIFIED_ANCHOR_MOVE"}
            calls = sum(1 for t in tags if t in terminals)
            anchor_pos = sum(1 for t in tags if t in anchor_pos_tags)
            fallback = sum(1 for t in tags if t == "SWIPE_ANCHOR_FALLBACK")
            swipe = {"calls": calls, "anchor_pos": anchor_pos, "fallback": fallback,
                     "all_fallback": calls > 0 and anchor_pos == 0 and fallback > 0}
        except OSError:
            pass

    # v2.3.10：旧 run 的 case.json title 带旧前缀「Health · 」——显示层归一为新术语，
    # 数据零回改（新 run 由 health_cases.py 直接生成「UX检测 · 」前缀）
    _title = str(case.get("title", "") or "")
    if _title.startswith("Health · "):
        _title = "UX检测 · " + _title[len("Health · "):]
    # device 字段三形态：旧版 {model,sn} dict / eval-v2 sn 字符串 / 管线 device_sn（case-artifacts
    # 契约）——统一为 dict；载体标注（v2.4.0）：carrier=real|emulator，carrier_profile=
    # 真机产品名条目键 / 设备模拟器形态签名键。
    device = case.get("device") if isinstance(case.get("device"), dict) else {
        "sn": case.get("device") or case.get("device_sn") or "—", "model": ""}
    device.setdefault("carrier", case.get("carrier", "real"))
    device.setdefault("carrier_profile", case.get("carrierProfile", ""))
    return {
        "case_id": case.get("caseId") or os.path.basename(case_dir),
        "title": _title,
        # page 字段双形态：script_template 契约为路由字符串，旧版为 {name,route} dict——统一为 dict
        "page": case.get("page") if isinstance(case.get("page"), dict) else {
            "name": case.get("pageName") or case.get("page") or "—",
            "route": case.get("routeId", "")},
        "device": device,
        "navigate": case.get("navigate", []),
        "scenarios": case.get("scenarios", []),
        # v2.3.4 review 加固：透传生成器写入的 executionBinding（断点无设备覆盖
        # 时 status=unavailable），skip_category 据此结构化推导「需连接设备」——
        # 生成器信号比自由文本 reason 关键词可靠
        "executionBinding": case.get("executionBinding") or {},
        # v2.4.0 载体×断点覆盖摘要用（渲染层只读，不回改数据）
        "verifyStates": case.get("verifyStates") or [],
        "rounds": len(rounds) or (1 if os.path.isfile(final_log) else 0),
        "exec_ms": exec_ms,
        "round_durations": durations,
        "captures": captures,
        "result": result,
        "execution": load_json(os.path.join(case_dir, "execution-receipt.json")) or {},
        "swipe": swipe,
        # Windows 跨盘符 relpath 会 ValueError（案例盘 D: / cwd 盘 C:），报告固定落
        # run_dir、用例固定在 run_dir/cases/<id> —— 直接拼相对段，挂载点无关
        "rel_dir": ("cases/" + os.path.basename(case_dir.rstrip("/\\"))).replace(os.sep, "/"),
    }


CSS = """
:root{--pass:#16a34a;--fail:#dc2626;--skip:#6b7280;--line:#e5e7eb;--ink:#111827;--muted:#6b7280;--bg:#f6f7f9}
*{box-sizing:border-box}
body{margin:0;font:14px/1.6 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:var(--ink);background:var(--bg)}
.wrap{max-width:1180px;margin:0 auto;padding:28px 20px 60px}
header h1{font-size:22px;margin:0 0 4px}
header .sub{color:var(--muted);font-size:13px}
.metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:20px 0}
.metric{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.metric .k{font-size:12px;color:var(--muted)}
.metric .v{font-size:24px;font-weight:700;margin-top:2px}
.metric .v.pass{color:var(--pass)}.metric .v.fail{color:var(--fail)}
/* == v2.2.96 四部布局：侧栏 + 状态表 + 明细表 == */
.layout{display:flex;max-width:1440px;margin:0 auto;align-items:flex-start}
main.wrap{flex:1;min-width:0;max-width:none;margin:0;padding:26px 28px 60px}
aside.sidebar{width:232px;flex:none;position:sticky;top:0;max-height:100vh;overflow-y:auto;background:#fff;border-right:1px solid var(--line);padding:22px 18px}
.side-brand{font-weight:700;font-size:14px;line-height:1.5}
.side-brand small{display:block;color:var(--muted);font-weight:400;font-size:11px;margin-top:2px;word-break:break-all}
nav.side-nav{margin-top:16px;display:flex;flex-direction:column;gap:2px}
nav.side-nav>a{display:block;padding:7px 10px;border-radius:8px;color:var(--ink);text-decoration:none;font-size:13.5px;font-weight:600}
nav.side-nav>a:hover{background:#f3f4f6}
nav.side-nav>a.on{background:#fef2f2;color:var(--fail)}
nav.side-nav .sub{margin:2px 0 10px 14px;display:flex;flex-direction:column}
nav.side-nav .sub a{font-size:12.5px;color:var(--muted);text-decoration:none;padding:4px 10px;border-left:2px solid var(--line);line-height:1.4}
nav.side-nav .sub a:hover{color:var(--ink);border-left-color:var(--fail)}
.sec-title{font-size:19px;margin:22px 0 14px;padding-bottom:9px;border-bottom:2px solid var(--line);display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
.sec-title .cnt{font-size:12.5px;color:var(--muted);font-weight:400}
table.stat-tbl td{vertical-align:top}
.pillwrap{display:flex;flex-wrap:wrap;gap:4px;align-content:flex-start}
a.pill{display:inline-block;padding:2px 9px;border-radius:999px;border:1px solid var(--line);background:#fff;font-size:11.5px;text-decoration:none;color:var(--ink);white-space:nowrap}
a.pill.p-pass{border-color:var(--pass);color:var(--pass)}
a.pill.p-fail{border-color:var(--fail);color:var(--fail);font-weight:600}
a.pill.p-gated{border-color:var(--skip);color:var(--skip)}
a.pill:hover{background:#f9fafb}
/* v2.3.4：跳过分类行头/药丸悬停提示（深色浮层；data-tip 与 title 二选一，避免双提示） */
[data-tip]{position:relative}
[data-tip]:hover::after{content:attr(data-tip);position:absolute;bottom:calc(100% + 6px);left:0;z-index:60;background:#111827;color:#fff;padding:8px 12px;border-radius:8px;font-size:12px;font-weight:400;line-height:1.7;white-space:normal;width:max-content;max-width:420px;box-shadow:0 4px 14px rgba(0,0,0,.25);text-align:left;pointer-events:none}
a.jump{color:inherit;text-decoration:none;border-bottom:2px dotted rgba(220,38,38,.5);padding-bottom:1px}
a.jump:hover{border-bottom-style:solid;opacity:.85}
section.failtbl tbody a.cid{color:var(--fail);font-weight:600;text-decoration:none}
section.failtbl tbody a.cid:hover{text-decoration:underline}
.fail-reason{font-size:12.5px;line-height:1.55}
.int-note{color:#b45309;font-size:12.5px}
section.failtbl tbody tr:nth-child(even) td{background:#fafafa}
@media (max-width:960px){.layout{display:block}aside.sidebar{position:static;width:auto;max-height:none;border-right:0;border-bottom:1px solid var(--line)}main.wrap{padding:18px 16px 40px}}
section.case{background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px 20px;margin-bottom:18px}
.case-head{display:flex;flex-wrap:wrap;align-items:baseline;gap:10px}
.case-head h2{font-size:17px;margin:0}
.badge{display:inline-block;padding:2px 10px;border-radius:999px;font-size:12px;font-weight:600;color:#fff}
.b-pass{background:var(--pass)}.b-fail{background:var(--fail)}.b-skip{background:var(--skip)}.b-interrupted{background:#d97706}.b-advisory{background:#2563eb}
.b-blocked{background:#7c3aed}.b-gated{background:var(--skip)}.b-error{background:#b45309}
.b-page_mismatch{background:#c2410c}
.integrity{background:#fff7ed;border:1px solid #c2410c;border-radius:10px;padding:12px 16px;margin:16px 0;font-size:13px;color:#7c2d12}
.integrity b{color:#c2410c}
.case-meta{color:var(--muted);font-size:13px;margin-top:6px;display:flex;flex-wrap:wrap;gap:16px}
details.blk{margin-top:12px;border:1px solid var(--line);border-radius:8px;padding:8px 12px;background:#fafafa}
details.blk summary{cursor:pointer;font-weight:600;font-size:13px}
table.items{width:100%;border-collapse:collapse;margin-top:10px;font-size:13px}
table.items th,table.items td{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
table.items th{color:var(--muted);font-weight:600;background:#fafafa}
.issue{border-left:3px solid var(--fail);background:#fef2f2;border-radius:4px;padding:6px 10px;margin:6px 0}
.issue .t{font-weight:600;color:var(--fail)}
.gallery{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px}
.shot{width:150px}
.shot img{width:150px;border:1px solid var(--line);border-radius:6px;display:block}
.shot .cap{font-size:11px;color:var(--muted);margin-top:3px;word-break:break-all}
footer{color:var(--muted);font-size:12px;margin-top:26px;text-align:center}
.tok{color:var(--muted);font-size:12px;white-space:nowrap}
"""

JS = """
document.querySelectorAll('a.shot-link').forEach(a=>a.addEventListener('click',ev=>{ev.preventDefault();window.open(a.href,'_blank')}));
(function(){var links=[].slice.call(document.querySelectorAll('nav.side-nav>a'));
var map={};links.forEach(function(a){map[a.getAttribute('href').slice(1)]=a});
var ids=['sec-overview','sec-results','sec-issues','sec-cases'];
var secs=ids.map(function(i){return document.getElementById(i)}).filter(Boolean);
function upd(){var cur=secs[0];
for(var i=0;i<secs.length;i++){if(secs[i].getBoundingClientRect().top<=130)cur=secs[i]}
links.forEach(function(a){a.classList.remove('on')});
if(cur&&map[cur.id])map[cur.id].classList.add('on')}
window.addEventListener('scroll',upd,{passive:true});upd();})();
"""


def render_issue(iss: dict, rel_dir: str) -> str:
    shot = iss.get("screenshot") or ""
    # 判定 issues[].screenshot 为裸文件名（judgment 证据引用），归档实文件在 case/screenshots/
    # ——裸名补 screenshots/ 前缀；已含路径分隔符（向后兼容旧格式）原样拼接（run-20260923-155657 实证断链）
    if shot and "/" not in shot and "\\" not in shot:
        shot = "screenshots/" + shot
    link = f'<a class="shot-link" href="{e(rel_dir)}/{e(shot)}" target="_blank">{e(shot)}</a>' if shot else ""
    return (f'<div class="issue"><span class="t">[{e(iss.get("type", "问题"))}]</span> '
            f'<b>{e(iss.get("location", ""))}</b> — {e(iss.get("description", ""))} {link}</div>')


def carrier_coverage_note(cases) -> str:
    """v2.4.0 载体×断点覆盖摘要（总览一行；纯真机 run 返回空串零变化）。

    多设备 run（真机+设备模拟器协同）的执行载体分布：各载体按断点计数，
    模拟器标注签名键（与用例明细卡的「设备模拟器 · 签名键」同源）。"""
    rows = {}
    for c in cases:
        device = c.get('device') or {}
        carrier = device.get('carrier', 'real')
        profile = device.get('carrier_profile') or ''
        for state in (c.get('verifyStates') or []):
            bp = state.get('breakpoint')
            if not bp:
                continue
            rows.setdefault((carrier, profile), {}).setdefault(bp, 0)
            rows[(carrier, profile)][bp] += 1
    if not any(carrier == 'emulator' for carrier, _ in rows):
        return ''
    parts = []
    for (carrier, profile), bps in rows.items():
        label = ('设备模拟器' + ('·' + profile if profile else '')) if carrier == 'emulator' else '真机'
        detail = '、'.join(f'{bp.upper()} {n} 例' for bp, n in sorted(bps.items()))
        parts.append(f'{label}：{detail}')
    return ('<p style="color:var(--muted);font-size:13px;margin:4px 0 0">载体覆盖 —— '
            + e('；'.join(parts)) + '</p>\n')


def render_case(c: dict, idx: int) -> str:
    r = c["result"]
    outcome, outcome_reason = case_outcome(c)
    if outcome == "skip":
        # v2.3.4：跳过用例归因 = 分类·真实 reason——分类可见，用户按分类重测
        outcome_reason = f"{SKIP_CATEGORY_LABELS[skip_category(c)]}·{skip_case_reason(c)}"
    st = {"pass": "pass", "ux_fail": "fail", "execution_failure": "error",
          "judgment_failure": "interrupted", "pending": "skip", "skip": "skip"}[outcome]
    st_txt = OUTCOME_LABELS[outcome]
    page = c["page"]
    meta = [
        f"页面：{e(page.get('name', '—'))}（{e(page.get('route', '—'))}）",
        # v2.4.0 载体标注：真机显示型号/条目键，设备模拟器显示「设备模拟器 · 签名键」
        (f"设备：设备模拟器 · {e(c['device'].get('carrier_profile') or c['device'].get('sn', '—'))}"
         if c['device'].get('carrier') == 'emulator'
         else f"设备：{e(c['device'].get('model') or c['device'].get('sn', '—'))}"),
        f"执行轮次：{c['rounds']} 轮" + (f"（≤4 轮预算{'内' if c['rounds'] <= 4 else '超限'}）" if c["rounds"] else ""),
        f"执行耗时：{fmt_ms(c['exec_ms'])}",
        f"捕获点：{len(c['captures'])} 个",
    ]
    meta.append(f"归因：{e(outcome_reason)}")
    if r:
        meta.append(f"判定：通过 {r['passed']}/失败 {r['failed']}/跳过 {r['skipped']}"
                    + (f"/建议修改 {r['advised']}（不构成失败）" if r.get("advised") else "")
                    + (f"/中断 {r['interrupted']}（待重判，不计分母）" if r.get("interrupted") else "")
                    + (f"/页面不符 {r['page_mismatch']}（导航未达，不计分母）"
                       if r.get("page_mismatch") else "")
                    + (f"/<b>已登录致检测目标消失（skip·需未登录态·重测前置：退出登录）</b>"
                       if r.get("login_state_preempted") else "")
                    + (f"/<b>未登录受阻（skip·需登录态·重测前置：完成应用登录）</b>"
                       if r.get("login_wall") else ""))
        meta.append(f"判定 token：{fmt_tokens(r.get('tokens'))}")
        judge_ms = sum(x.get("latency_ms") or 0
                       for x in (r.get("results") or []) if isinstance(x, dict))
        meta.append(f"LLM 判定耗时：{fmt_ms(judge_ms)}")
    sw = c.get("swipe") or {}
    if sw.get("all_fallback"):
        meta.append(f"⚠ 滑动锚点全程未命中（{sw['calls']} 次调用均回退整树签名、正命中 0）"
                    "——guard/anchor 疑似配置错误（By 对象误注入/锚点文本过期），证据等级降级")

    rows = []
    # v2.2.25 审计②：results 为显式 null / 元素非 dict 防御——此前 x.get("issues", [])
    # 只防键缺失不防 null 值（for i in None → TypeError），单个畸形判定断掉整 run 报告
    if r:
        for x in (r.get("results") or []):
            if not isinstance(x, dict):
                continue
            v = x.get("verdict", "fail")
            # v2.2.61：调用失败占位（interrupted）独立徽章——不再混入 fail 伪装 app 缺陷
            if x.get("interrupted"):
                v = "interrupted"
            # v2.3.8：建议级行（UX-H-01 fail+advisory）独立徽章——不渲染为问题
            elif x.get("advisory"):
                v = "advisory"
            item_name = x.get("item_name", "")
            marker = r.get("supplementary_health") or {}
            if marker.get("schema") == "onemulti.supplementary-health/v1":
                category = ("UX检测" if marker.get("independent") else "附加 UX检测") if x.get("item_id") in marker.get("healthItemIds", []) else "适配内容"
                item_name = category + " · " + item_name
            # v2.2.34：旧产物形态不可达（blocked 项）→ error 展示（徽章+名称）
            # v2.2.47：rotation_locked_by_app（真实发现）同口径；分型文案与
            # skip_case 落盘一致
            bk = x.get("blocked_kind")
            if v == "blocked" and bk in ("form_unreachable", "rotation_locked_by_app"):
                v = "error"
                item_name = {
                    "form_unreachable": "执行错误（形态不可达·error·计入分母）",
                    "rotation_locked_by_app": "真实发现（应用锁定方向·error·计入分母）",
                }.get(bk, item_name)
            issues = "".join(render_issue(i, c["rel_dir"])
                             for i in (x.get("issues") or []) if isinstance(i, dict))
            rows.append(
                f"<tr><td style='white-space:nowrap'><span class='badge b-{v}'>{VERDICT_LABEL.get(v, v)}</span></td>"
                f"<td><b>{e(x.get('item_id'))}</b> {e(item_name)}"
                f"<div style='margin-top:3px'>{e(x.get('reason', ''))}</div>{issues}</td>"
                f"<td class='tok'>{fmt_ms(x.get('latency_ms'))}<br>{fmt_tokens(x.get('tokens'))}</td></tr>")
    else:
        rows.append("<tr><td colspan='3' style='color:var(--muted)'>尚未执行 LLM 判定（result.json 缺失）</td></tr>")

    gallery = "".join(
        f"<div class='shot'><a href='{e(c['rel_dir'])}/{e(x['screenshot'])}' target='_blank'>"
        f"<img src='{e(c['rel_dir'])}/{e(x['screenshot'])}' loading='lazy' alt='{e(x.get('name', ''))}'/></a>"
        f"<div class='cap'>{e(x.get('name', ''))}</div></div>"
        for x in c["captures"] if x.get("screenshot"))

    nav_txt = "".join(f"<li>{e(step)}</li>" for step in c["navigate"])
    scn_txt = "".join(f"<li>{e(s)}</li>" for s in c["scenarios"])
    rd_txt = "，".join(f"{k}: {fmt_ms(v)}" for k, v in sorted(c["round_durations"].items()) if v is not None) or "—"

    return f"""
<section class="case" id="case-{idx}">
  <div class="case-head"><h2>{e(c['case_id'])}</h2>
    <span class="badge b-{st}">{st_txt}</span>
    <span style="color:var(--muted);font-size:13px">{e(c['title'])}</span></div>
  <div class="case-meta">{''.join(f'<span>{m}</span>' for m in meta)}</div>
  <details class="blk"><summary>导航路径 / 场景 / 各轮耗时</summary>
    <div style="display:flex;gap:24px;flex-wrap:wrap;margin-top:6px">
      <div><b>导航</b><ol style="margin:4px 0 0 16px;padding:0">{nav_txt}</ol></div>
      <div><b>场景</b><ul style="margin:4px 0 0 16px;padding:0">{scn_txt}</ul></div>
      <div><b>各轮执行耗时</b><div style="margin-top:4px">{rd_txt}</div></div>
    </div></details>
  <table class="items"><thead><tr><th style="width:64px">判定</th><th>检测项与证据</th><th style="width:170px">耗时 / token</th></tr></thead>
  <tbody>{''.join(rows)}</tbody></table>
  {f"<details class='blk' open><summary>捕获截图（{len(c['captures'])}）</summary><div class='gallery'>{gallery}</div></details>" if gallery else ""}
</section>"""


def build_report(run_dir: str, title: str) -> str:
    cases_root = os.path.join(run_dir, "cases")
    case_dirs = sorted(d for d in glob.glob(os.path.join(cases_root, "*")) if os.path.isdir(d))
    cases = [collect_case(d) for d in case_dirs]

    top = load_json(os.path.join(run_dir, "03-ux-health-report.json")) or {}
    # E4（v2.2.23）口径：通过率分母只含实执行（executed）用例——门禁跳过/环境受阻
    # 不进分母；v2.2.34：形态不可达（error）计入分母；旧数据兼容分类见 _case_status
    executed_cases = [c for c in cases if _case_status(c["result"]) == "executed"]
    error_cases = [c for c in cases if _case_status(c["result"]) == "error"]
    gated_n = sum(1 for c in cases if _case_status(c["result"]) == "not_executed_gated")
    blocked_n = sum(1 for c in cases if _case_status(c["result"]) == "env_mismatch")
    error_n = len(error_cases)
    total = (sum(c["result"]["total"] for c in executed_cases if c["result"])
             + sum(c["result"]["total"] for c in error_cases if c["result"])) \
        or top.get("cases", 0)
    # v2.3.8 建议级：单列建议计数（存量 run result.json 无 advised 键 → 0）
    advised = sum((c["result"] or {}).get("advised", 0) for c in executed_cases if c["result"])
    blocked_items = sum((c["result"] or {}).get("blocked", 0) for c in cases)
    # v2.2.61：判定中断（调用失败占位）剔出通过率分母——infra 未完成非缺陷；
    # 滑动锚点全程未命中用例数（swipe_signals.log 聚合，配置错误指纹）
    interrupted_items = sum((c["result"] or {}).get("interrupted", 0) for c in cases)
    # v2.2.63：页面不符（导航未达）剔出分母——执行侧导航缺陷非 app 缺陷也非通过
    page_mismatch_items = sum((c["result"] or {}).get("page_mismatch", 0) for c in cases)
    swipe_warn_cases = sum(1 for c in cases if (c.get("swipe") or {}).get("all_fallback"))

    # v2.2.63 报告完整性断言：result.json 顶层计数 vs 逐项 verdict 重算——顶层是
    # llm_judge 聚合产物，局部重判/合并/中断任一环节漂移即两层失配（run-191002
    # 补判覆盖事故：顶层只剩 1 项、verdicts 却是另一套数）。失配 → 顶部 banner +
    # 控制台 INTEGRITY_WARN，不阻断渲染（verdicts 明细是唯一事实源）
    integrity_warnings = []
    for c in cases:
        r = c["result"]
        if not r or not isinstance(r.get("results"), list):
            continue
        rows_j = [x for x in r["results"] if isinstance(x, dict)]
        recompute = {
            "passed": sum(1 for x in rows_j if x.get("verdict") in
                          (("pass",) if r.get("schema_version") == "ux-judge.result/v1"
                           or r.get("skip_reason") == "test_data_insufficient" else ("pass", "skip"))),
            "failed": sum(1 for x in rows_j
                          if x.get("verdict") == "fail" and not x.get("interrupted")
                          and not bool(x.get("advisory"))),
            # v2.3.8 加固（A/B 实证发现）：顶层 failed/advised 是 v2.2.12 落盘口径
            # （advisory fail 剔出 failed、单列 advised）——重算必须同口径，否则
            # 每个含建议项的 run 都误报失配；存量 run 无 advisory 行，重算 0=顶层缺省 0
            "advised": sum(1 for x in rows_j
                           if x.get("verdict") == "fail" and not x.get("interrupted")
                           and bool(x.get("advisory"))),
            "skipped": sum(1 for x in rows_j if x.get("verdict") == "skip"),
            "interrupted": sum(1 for x in rows_j if x.get("interrupted")),
            "page_mismatch": sum(1 for x in rows_j if x.get("verdict") == "page_mismatch"),
        }
        for name, recomputed in recompute.items():
            stored = r.get(name, 0) if name != "passed" else r.get("passed")
            if recomputed != stored:
                integrity_warnings.append(f"{c['case_id']}.{name}: 顶层={stored} 重算={recomputed}")
                print(f"INTEGRITY_WARN: {c['case_id']}.{name} 顶层={stored} "
                      f"重算={recomputed}（以 verdicts 明细为准）")

    # v2.2.143 用例维度主口径（用户裁决 2026-10-27）：通过/问题/跳过与通过率按用例
    # 分账，展示层本地计算为权威（与「执行结果」分节同一归类源，页面内数字自洽；
    # 03 顶层 pass_rate 为检测项口径，v2.4.5 起不进 04 展示——两仓 llm_judge
    # 均不改）。补充健康模式（health_summary 在 03 顶层）沿用「通过率仅按 Adapt 项」
    # 裁决：用例按 Adapt 行归类（Health 附加行不计，复用 supplementary_health.partition）
    if "health_summary" in top:
        try:
            if __package__:
                from .supplementary_health import partition as _partition
            else:
                from supplementary_health import partition as _partition
        except ImportError:
            _partition = None
        clc_entries = []
        for c in cases:
            if not str(c["case_id"]).startswith("ADAPT-"):
                continue
            r = c["result"] or {}
            if r and _partition is not None:
                adapt_rows, _health_rows = _partition(r)
                if not adapt_rows:
                    continue  # 纯 Health 附加行用例，不入 Adapt 用例口径
                rows = [x for x in adapt_rows if isinstance(x, dict)]
                fr = dict(r)
                fr["results"] = adapt_rows
                fr["passed"] = sum(1 for x in rows if x.get("verdict") == "pass")
                fr["skipped"] = sum(1 for x in rows if x.get("verdict") == "skip")
                c = {"result": fr, "execution": c.get("execution") or {}}
            clc_entries.append(c)
    else:
        clc_entries = cases
    clc = case_level_counts(clc_entries)
    pass_rate = clc["pass_rate"]
    case_pass_n, case_fail_n = clc["pass"], clc["fail"]
    case_skip_n, case_pending_n = clc["skip"], clc["pending"]
    health_banner = ""
    if "health_summary" in top:
        adapt, health = top.get("adapt_summary", {}), top["health_summary"]
        _adv_n = health.get("advised", 0)
        health_banner = (f'<section class="card"><h2>适配内容与附加 UX检测</h2>'
                        f'<p>适配内容：通过 {adapt.get("pass", 0)} / 未通过 {adapt.get("fail", 0)}；'
                        f'UX检测：通过 {health.get("pass", 0)} / 未通过 {health.get("fail", 0)}'
                        + (f' / 建议修改 {_adv_n}' if _adv_n else '')
                        + f' / 受阻 {health.get("blocked", 0)}。</p>'
                        '<p>通过率与用例三色按适配内容项/用例计算（UX检测附加行不计入）；UX检测不计原问题召回；适配内容或 UX检测任一项失败则用例失败'
                        + ('；留白（UX-H-01）检出异常为建议修改级——不计失败、不入通过率分母（v2.3.8）' if _adv_n else '')
                        + '。下方原生检测项总计包含两类；未采集的检查不算通过。</p></section>')
    tokens_total = top.get("tokens_total") or {}
    judge_ms = sum(x.get("latency_ms") or 0
                   for c in executed_cases if c["result"]
                   for x in (c["result"].get("results") or []) if isinstance(x, dict))

    idx_map = {c["case_id"]: i for i, c in enumerate(cases)}
    adap = [c for c in cases if str(c["case_id"]).startswith("ADAPT-")]
    uxh = [c for c in cases if not str(c["case_id"]).startswith("ADAPT-")]

    # 问题用例明细表「关联issueID」列：02-test-cases.json 映射（缺失显示 — 不致命）
    tc2 = load_json(os.path.join(run_dir, "02-test-cases.json")) or {}
    issue_map = {}
    for _t in (tc2.get("adaptTestCases") or []) + (tc2.get("uxHealthTestCases") or []):
        if _t.get("issueId"):
            issue_map[_t.get("id")] = [str(_t["issueId"])]
        elif _t.get("issueIds"):
            issue_map[_t.get("id")] = [str(v) for v in _t["issueIds"]]

    failed_cases = [c for c in cases if case_outcome(c)[0] == "ux_fail"]
    adap_f = [c for c in failed_cases if str(c["case_id"]).startswith("ADAPT-")]
    uxh_f = [c for c in failed_cases if not str(c["case_id"]).startswith("ADAPT-")]

    def _fail_items(c):
        r = c["result"] or {}
        return [x for x in (r.get("results") or [])
                if isinstance(x, dict) and x.get("verdict") == "fail" and not x.get("interrupted")]

    def _fail_reason_cell(c):
        items = _fail_items(c)
        if not items:  # fail 徽章但 0 失败行 = 中断态（调用失败占位，不计分母）
            r = c["result"] or {}
            names = " / ".join(e(x.get("item_id") or "?") for x in (r.get("results") or [])
                               if isinstance(x, dict) and x.get("interrupted")) or "—"
            return f"<span class='int-note'>判定中断（调用失败·待重判，不计分母）：{names}</span>"
        parts = []
        for x in items:
            head = f"<b>{e(x.get('item_id'))}</b> {e(x.get('item_name', ''))}"
            issues = "".join(render_issue(i, c["rel_dir"])
                             for i in (x.get("issues") or []) if isinstance(i, dict))
            reason = (x.get("reason") or "").strip()
            if issues:  # 结构化证据块优先（含截图链接，与用例区段同源渲染）
                parts.append(head + issues)
            elif reason:
                clipped = re.sub(r"\s+", " ", reason)
                if len(clipped) > 200:
                    clipped = clipped[:200].rstrip() + "……（完整判定见用例区段）"
                parts.append(f"<div class='fail-reason' title='{e(reason)}'>{head}<br>{e(clipped)}</div>")
            else:
                parts.append(head)
        return "<br>".join(parts)

    def _fail_section(cid_list, sec_id, title, tbl_id_w):
        rows = []
        for c in cid_list:
            ids = issue_map.get(c["case_id"])
            rows.append(
                f"<tr><td style='white-space:nowrap'>"
                f"<a class='cid' href='#case-{idx_map[c['case_id']]}'>{e(c['case_id'])}</a></td>"
                f"<td>{e(c['title'] or '—')}</td>"
                f"<td class='fail-reason'>{_fail_reason_cell(c)}</td>"
                f"<td class='tok'>{e(', '.join(ids)) if ids else '—'}</td></tr>")
        if not rows:
            rows = ["<tr><td colspan='4' style='color:var(--muted)'>无问题用例</td></tr>"]
        n_int = sum(1 for c in cid_list if not _fail_items(c))
        note = (f"其中 {n_int} 例判定中断待重判（不计分母）" if n_int
                else "全部含失败判定行")
        return (
            f'<section class="case failtbl" id="{sec_id}">\n'
            f'  <div class="case-head"><h2>{title}（{len(cid_list)}）</h2>\n'
            f'    <span class="badge b-fail">FAIL × {len(cid_list)}</span>\n'
            f'    <span style="color:var(--muted);font-size:13px">{note} · 用例ID 点击跳转用例区段</span></div>\n'
            f'  <table class="items"><thead><tr>'
            f'<th style="width:{tbl_id_w}px">用例ID</th><th style="width:220px">用例名称</th>'
            f'<th>失败原因</th><th style="width:150px">关联issueID</th>'
            f'</tr></thead>\n  <tbody>{"".join(rows)}</tbody></table>\n'
            f'</section>\n')

    def _exec_section(entries, sec_id, title):
        buckets = {kind: [] for kind in OUTCOME_LABELS}
        for case in entries:
            buckets[case_outcome(case)[0]].append(case)
        rows = []
        for kind, label in OUTCOME_LABELS.items():
            if not buckets[kind]:
                continue
            color = "p-pass" if kind == "pass" else ("p-fail" if kind == "ux_fail" else "p-gated")
            if kind == "skip":
                # v2.3.4：跳过行按分类拆行（空分类不渲染）；行头悬停 = 分类说明
                # + 重测前置，药丸悬停 = 逐例真实 reason（title 让位 data-tip 深色
                # 浮层，避免双提示）
                cat_buckets = {}
                for c in buckets[kind]:
                    cat_buckets.setdefault(skip_category(c), []).append(c)
                for cat in SKIP_CATEGORY_ORDER:
                    members = cat_buckets.get(cat) or []
                    if not members:
                        continue
                    pills = "".join(
                        f'<a class="pill {color}" data-tip="{e(skip_case_reason(c))}" href="#case-{idx_map[c["case_id"]]}">{e(c["case_id"])}</a>'
                        for c in members)
                    rows.append(
                        f'<tr><td style="width:180px" data-tip="{e(SKIP_CATEGORY_TIPS[cat])}">'
                        f'跳过·{SKIP_CATEGORY_LABELS[cat]}（{len(members)}）</td>'
                        f'<td><div class="pillwrap">{pills}</div></td></tr>')
                continue
            pills = "".join(
                f'<a class="pill {color}" title="{e(case_outcome(c)[1])}" href="#case-{idx_map[c["case_id"]]}">{e(c["case_id"])}</a>'
                for c in buckets[kind])
            rows.append(f'<tr><td style="width:180px">{label}（{len(buckets[kind])}）</td><td><div class="pillwrap">{pills}</div></td></tr>')
        return (f'<section class="case" id="{sec_id}"><div class="case-head"><h2>{title}（{len(entries)}）</h2></div>'
                '<table class="items stat-tbl"><thead><tr><th>结果分类</th><th>用例</th></tr></thead>'
                f'<tbody>{"".join(rows)}</tbody></table></section>')

    exception_rows = []
    for case in cases:
        kind, reason = case_outcome(case)
        if kind not in ("execution_failure", "judgment_failure", "pending"):
            continue
        exception_rows.append(
            f'<tr><td><a href="#case-{idx_map[case["case_id"]]}">{e(case["case_id"])}</a></td>'
            f'<td>{OUTCOME_LABELS[kind]}</td><td>{e(reason)}</td></tr>')
    exception_section = (
        '<section class="case" id="execution-exceptions"><div class="case-head"><h2>执行与判定异常</h2></div>'
        '<p>以下为执行或判定流程问题，不作为有效UX缺陷展示；原始结果与统计口径保持不变。</p>'
        '<table class="items"><thead><tr><th>用例</th><th>分类</th><th>归因</th></tr></thead>'
        f'<tbody>{"".join(exception_rows)}</tbody></table></section>') if exception_rows else ""

    sections = "".join(render_case(c, i) for i, c in enumerate(cases))
    run_name = os.path.basename(os.path.abspath(run_dir))
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # v2.2.25 审计②：model 兜底取首个非空判定——首用例 gated（model='-'）/
    # det-skip（model=None）时旧代码显示 '-' 或空；results 为空时旧代码 IndexError
    model = top.get("model") or ""
    if not model:
        for c in cases:
            if not c["result"]:
                continue
            for x in (c["result"].get("results") or []):
                if isinstance(x, dict) and x.get("model") and x.get("model") != "-":
                    model = x["model"]
                    break
            if model:
                break

    integrity_banner = ""
    if integrity_warnings:
        integrity_banner = (
            '<div class="integrity"><b>⚠ 报告完整性警告（INTEGRITY_WARN）</b>：'
            '以下用例顶层计数与逐项 verdict 重算不一致（局部重判/合并历史漂移），'
            '指标展示以 verdicts 明细为唯一事实源：<br>'
            + "<br>".join(e(w) for w in integrity_warnings[:20])
            + (f"<br>…共 {len(integrity_warnings)} 条" if len(integrity_warnings) > 20 else "")
            + "</div>")

    # ---- v2.2.96 模板组装：侧栏 / 双卡 / 四部分区 ----
    adap_int = sum(1 for c in adap_f if not _fail_items(c))
    uxh_int = sum(1 for c in uxh_f if not _fail_items(c))
    _adap_k = f"含中断待重判 {adap_int} · " if adap_int else ""
    _uxh_k = f"含中断待重判 {uxh_int} · " if uxh_int else ""
    _int_sfx = f" · 待判定 {case_pending_n} 例不计分母" if case_pending_n else ""

    sidebar = (
        '<aside class="sidebar">\n'
        f'  <div class="side-brand">{e(title)}<small>{e(run_name)}</small></div>\n'
        '  <nav class="side-nav">\n'
        '    <a href="#sec-overview">一 · 总览</a>\n'
        '    <a href="#sec-results">二 · 执行结果</a>\n'
        '    <div class="sub">\n'
        f'      <a href="#exec-adapt">适配内容用例（{len(adap)}）</a>\n'
        f'      <a href="#exec-uxh">UX检测用例（{len(uxh)}）</a>\n'
        '    </div>\n'
        '    <a href="#sec-issues">三 · 问题用例明细</a>\n'
        # v2.3.12：问题明细导航子链接随目标显隐——空侧隐藏、两侧全空整组不渲染（杜绝死锚点）
        + ('    <div class="sub">\n'
           + (f'      <a href="#fail-tbl-adapt">适配内容问题（{len(adap_f)}）</a>\n' if adap_f else '')
           + (f'      <a href="#fail-tbl-uxh">UX检测问题（{len(uxh_f)}）</a>\n' if uxh_f else '')
           + '    </div>\n'
           if (adap_f or uxh_f) else '')
        + '    <a href="#sec-cases">四 · 全部用例明细</a>\n'
        + ('    <div class="sub"><a href="#case-0">从首例开始浏览 ↓</a></div>\n' if cases else '')
        + '  </nav>\n'
        '</aside>\n')

    # v2.3.12：问题用例卡零值绿显无跳转、有数红显带跳转（中断待重判计数源在
    # fail 列表内部——列表空时必为零，绿显副行只留「无问题」）
    def _problem_card(label, fail_list, anchor, pending_note):
        return (
            f'  <div class="metric"><div class="k">{label}</div>'
            + (f'<div class="v fail"><a class="jump" href="#{anchor}">{len(fail_list)}</a></div>'
               f'<div class="k">{pending_note}点击数字跳转明细表</div></div>\n'
               if fail_list else
               '<div class="v pass">0</div><div class="k">无问题</div></div>\n'))

    problem_cards = (_problem_card('适配内容问题用例', adap_f, 'fail-tbl-adapt', _adap_k)
                     + _problem_card('UX检测问题用例', uxh_f, 'fail-tbl-uxh', _uxh_k))

    # v2.3.12：LLM 耗时/token 两卡零值整卡不渲染（无判定 latency / 03 tokens_total
    # 为零或缺字段——与 0 同向 fail-safe；数据源 03 契约不变，纯显示层）
    _llm_cards = ""
    if judge_ms:
        _llm_cards += ('  <div class="metric"><div class="k">LLM 判定总耗时</div>'
                       f'<div class="v" style="font-size:18px">{fmt_ms(judge_ms)}</div></div>\n')
    if tokens_total.get("total_tokens"):
        _llm_cards += ('  <div class="metric"><div class="k">LLM token 消耗</div>'
                       f'<div class="v" style="font-size:18px">{fmt_tokens(tokens_total)}</div></div>\n')

    # v2.4.5 三色卡统一形式（用户裁决 2026-11-13）：标题带口径、副行只留一句
    # 口径说明——适配内容通过率 = 用例维度主口径（clc），健康模式仅 ADAPT 用例、
    # 非健康全部用例（即全部 ADAPT），两种模式同源同句；UX检测不计入本卡口径、
    # 单独卡片呈现。旧拆分行（UX判定未通过/执行失败或受阻）与检测项对照行退役：
    # 逐用例归因在「执行结果」表、形态错误明细在「执行与判定异常」分节。版本号
    # 记账与口径定义文案不进报告（2026-10-27 复议维持），全文在 CHANGELOG/SKILL.md。
    _triple_ext = ' / 待判定' if case_pending_n else ''
    _triple_ext_v = (f' / <span style="color:#d97706">{case_pending_n}</span>'
                     if case_pending_n else '')

    sec_overview_open = (
        '<section id="sec-overview" class="sec">\n'
        f'<h2 class="sec-title">一 · 总览<span class="cnt">实执行 {len(executed_cases)} / 生成 {len(cases)}'
        f' · 通过率 {pass_rate}%{_int_sfx}</span></h2>\n'
        + carrier_coverage_note(cases))

    sec_results = (
        '<section id="sec-results" class="sec">\n'
        f'<h2 class="sec-title">二 · 执行结果<span class="cnt">适配内容 {len(adap)} + UX检测 {len(uxh)}'
        f' = {len(cases)} 用例 · 按状态分列，药丸点击跳转用例区段 · 悬停看跳过分类与原因</span></h2>\n'
        + _exec_section(adap, "exec-adapt", "适配内容用例执行结果")
        + _exec_section(uxh, "exec-uxh", "UX检测用例执行结果")
        + '</section>\n')

    # v2.3.12：问题明细空侧折叠——无问题侧不渲染明细块（两侧全零=仅头部计数），
    # 跳转提示句仅在有可跳转目标时保留；「执行与判定异常」块独立可见性不受影响
    _issue_jump_hint = ' · 总览卡片数字点击跳转至此' if (adap_f or uxh_f) else ''
    sec_issues = (
        '<section id="sec-issues" class="sec">\n'
        f'<h2 class="sec-title">三 · 问题用例明细<span class="cnt">适配内容 {len(adap_f)} + UX检测 {len(uxh_f)}'
        f'{_issue_jump_hint}</span></h2>\n'
        + (_fail_section(adap_f, "fail-tbl-adapt", "适配内容问题用例明细", 178) if adap_f else '')
        + (_fail_section(uxh_f, "fail-tbl-uxh", "UX检测问题用例明细", 254) if uxh_f else '')
        + exception_section
        + '</section>\n')

    sec_cases_open = (
        '<section id="sec-cases" class="sec">\n'
        f'<h2 class="sec-title">四 · 全部用例明细<span class="cnt">{len(cases)} 例'
        f' · 含门禁跳过与中断态 · 依生成顺序排列</span></h2>\n')

    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>{e(title)} · {e(run_name)}</title><style>{CSS}</style></head>
<body><div class="layout">
{sidebar}<main class="wrap">
<header><h1>{e(title)}</h1>
<div class="sub">run：<b>{e(run_name)}</b> · 判定模型：<b>{e(model)}</b> · 生成时间：{now}
· hypium 引擎确定性执行 → 截图+布局树+检测项 prompt → 多模态 LLM 判定</div></header>
{integrity_banner}
{health_banner}
{sec_overview_open}<div class="metrics">
  <div class="metric"><div class="k">生成 / 实执行(测试用例)</div><div class="v">{len(cases)} / {len(executed_cases)}</div><div class="k">门禁跳过 {gated_n} · 环境受阻 {blocked_n} · 执行错误（形态·真实发现）{error_n}{' · ⚠ 滑动锚点异常 ' + str(swipe_warn_cases) if swipe_warn_cases else ''}</div></div>
  <div class="metric"><div class="k">检测项判定（实执行+形态错误）</div><div class="v">{total}</div><div class="k">不可达项 {blocked_items}（形态错误计入分母）{(' · 中断（待重判）' + str(interrupted_items) + ' 不计分母' if interrupted_items else '')}{(' · 页面不符（导航未达）' + str(page_mismatch_items) + ' 不计分母' if page_mismatch_items else '')}{(' · 建议修改 ' + str(advised) + '（留白建议级·不计失败）' if advised else '')}</div></div>
  <div class="metric"><div class="k">{'适配内容用例通过率（跳过用例剔出分母）' if 'health_summary' in top else '用例通过率（跳过用例剔出分母）'}</div><div class="v {'pass' if pass_rate >= 100 else 'fail'}">{pass_rate}%</div><div class="k">通过 {case_pass_n} / 计分 {clc['judged']}{(' · 待判定 ' + str(case_pending_n) + ' 例剔出') if case_pending_n else ''}</div></div>
  <div class="metric"><div class="k">通过 / 问题 / 跳过（适配内容用例）{_triple_ext}</div><div class="v" style="font-size:18px"><span style="color:var(--pass)">{case_pass_n}</span> / <span style="color:var(--fail)">{case_fail_n}</span> / <span style="color:var(--skip)">{case_skip_n}</span>{_triple_ext_v}</div><div class="k">适配内容通过率 {pass_rate}% · UX检测不计入，单独卡片呈现</div></div>
{problem_cards}{_llm_cards}</div>
</section>
{sec_results}
{sec_issues}
{sec_cases_open}{sections}</section>
<footer>multi-form-test-pipeline · report_builder.py 生成 · 截图为相对路径引用，请保留 run 目录整体查看</footer>
</main></div><script>{JS}</script></body></html>"""



# ==========================================================================
# goal-driven 分支集成段（v2.2.143 移植，2026-11-02）
#
# 保留 goal-driven 流程的收集职责：collect_run_report 校验 Case 与结果一致性
# （检查项集合、Case ID、verdict 域、判定采证路径），同步 02-test-cases.json
# 与 03-ux-health-report.json；main() 先收集校验再用上方 main 版 build_report
# 渲染 04。health_batch / test_generate_cases / test_prepare_regression 依赖
# 的 collect_run_report API 签名不变。
# ==========================================================================
from pathlib import Path

def read(path, default=None):
    return json.loads(path.read_text(encoding='utf-8-sig')) if path.is_file() else default


def write(path, value):
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(value, encoding='utf-8')
    tmp.replace(path)

def validate_page_binding(root, case_defs):
    """v2.5.2 B：页面身份门禁——workflow 读取器 G1/G2 前移到阶段 4/5 落盘前。

    读取器（test_backend.case_page_error）对每个带 routeId 的用例要求：路由可解析、
    page == route.targetPage、pageIdentity 为 dict 且 sourcePath == route.targetPage——
    缺一则回写整批 not_verified。生成侧（v2.5.2 A）已按路由 targetPage 落键，本门
    拦截采证/判定期间对 page/pageIdentity 的改动与删除；读取器双处校验的模板层由
    collect_run_report 末尾的 02 镜像重写从 case.json 生成，故单点校验 case_defs 即
    覆盖模板与实例两层。HEALTH 用例（无 routeId）豁免；unavailable 占位出厂自带
    身份照常校验。读取器的 issue.pages 归属校验属账本侧事实，pipeline 无账本不复刻。
    compilation-source.json 缺省（历史 run / 无生成产物的夹具）时跳过——真实 run
    必带（write_bundle 落盘）。
    """
    source = read(root / 'compilation-source.json')
    if not isinstance(source, dict) or not isinstance(source.get('routes'), list):
        return
    routes = {r.get('routeId'): r for r in source['routes'] if isinstance(r, dict)}
    bound = [c for c in case_defs if c.get('routeId')]
    # v2.5.2 B 存量兼容：pageIdentity 全员缺席 = 前代生成（v2.5.2 前无此键）——跳过
    # 门禁，历史 run 照旧可重渲染/重收集（读取器在回写侧照旧拦，行为同 v2.5.2 前）；
    # 只要有一例在场（v2.5.2+ 出厂对全部 routeId 用例落键）即按新契约严格校验全员——
    # 半修补态（agent 手工补过部分 case）落严格模式，漏补者现形。
    if bound and not any('pageIdentity' in c for c in bound):
        return
    errors = []
    for case in case_defs:
        rid = case.get('routeId')
        if not rid:
            continue  # HEALTH 用例无 routeId——豁免
        route = routes.get(rid)
        if route is None:
            errors.append(f"{case.get('caseId')}：routeId {rid} 不在 compilation-source 路由表")
            continue
        target = route.get('targetPage')
        identity = case.get('pageIdentity')
        if not target:
            errors.append(f"{case.get('caseId')}：路由 {rid} 缺少 targetPage")
        elif (case.get('page') != target or not isinstance(identity, dict)
              or identity.get('sourcePath') != target):
            errors.append(f"{case.get('caseId')}：page/pageIdentity.sourcePath 与路由 {rid} 的目标页不一致")
    if errors:
        raise ValueError('页面身份门禁：' + '；'.join(errors))

# v2.5.12 登录状态落盘门禁：SKILL.md「前置登录卡/登录状态记录」（阶段 1 契约）的
# 机械执行。生效日以 run 根名时间戳划界（run_naming 六形态正典保证新 run 目录名含
# <YYYYMMDD>-<HHMMSS>；无时间戳/生效日前的存量 run 一律警告放行）——不留 --allow
# 类逃生旗：2026-11-25 RecipesOrigin 会话实证 11/11 run 零判定零落盘，纸面契约对
# 「跳过判定」无约束力，且判定缺位在 11-06（多发）/11-25（漏发）两方向各翻车一次。
LOGIN_GATE_EFF = '20261126'
# card/reason 一致性矩阵：对齐 SKILL.md「登录状态记录」契约的 reason 枚举，防「随手
# 写 no_login_cases」的 checkbox 合规骗闸。runtime_auth_walls（v2.5.12 新增）＝发卡
# 判定漏识别、本 run 运行时撞 auth_required 登录墙的如实记法。矩阵漂移报警器 =
# tests/test_login_choice_gate.py。
LOGIN_FIRED_REASONS = {'uncertain_fallback', 'first_run', 'reset_since_last_confirmation'}
LOGIN_SKIPPED_REASONS = {'no_login_cases', 'epoch_intact', 'session_confirmed', 'runtime_auth_walls'}
_RUN_TS_RE = re.compile(r'(\d{8})-(\d{6})')


def validate_login_choice(root, complete, auth_required_n):
    """v2.5.12：登录状态落盘门禁（collect_run_report 落盘前硬闸，v2.5.2 B 同位序）。

    「每个 run 收尾必须落 login-choice.json，未落盘不得收尾 run」此前零机械执行——
    本闸机械执行之：completed 而缺文件，或记录与本 run 终态矛盾 → 硬报错零写入
    （02/03/04/run-state 均不落盘）。「缺文件」对 interrupted/半成品汇总降为 stderr
    警告（v2.4.3 判定本就把「无记录」按保守回退发卡，闸门不补刀）；已落痕记录的形
    状/矩阵错误不论收尾与否均硬报错（垃圾记录尽早暴露）。闸门绝不代写
    login-choice.json——代写＝伪造判定。校验三层：①存在且为 JSON 对象；②card/
    reason 一致性矩阵；③reason=no_login_cases 而 auth_required_n>0 的矛盾检查
    （计数由调用方经 skip_category 与 03/04 跳过分类同源口径内存完成，零额外读取
    零 token）——运行时撞登录墙即证明发卡判定漏识别，拒收尾逼出 runtime_auth_walls
    如实记录，下轮判定据此保守发卡。存量扁平形状 {"choice": ...} 按「本 run 发过
    卡」对待（v2.4.3 兼容条款）。
    """
    ts = _RUN_TS_RE.findall(root.name)
    eff = bool(ts) and ts[-1][0] >= LOGIN_GATE_EFF
    path = root / 'login-choice.json'
    if not eff:
        if not path.is_file():
            print('[login-choice] 生效日（%s）前的存量 run 缺 login-choice.json：'
                  '警告放行' % LOGIN_GATE_EFF, file=sys.stderr)
        return
    if not path.is_file():
        if complete:
            raise ValueError(
                '登录状态落盘门禁：run 根缺 login-choice.json，不得 completed 收尾——'
                '请先按 SKILL.md「前置登录卡」做发卡判定，再按「登录状态记录」契约落盘'
                '（不发卡同样落痕：card=skipped + reason 枚举 + devices），然后重跑收尾')
        print('[login-choice] 本次汇总未收尾（存在 pending 用例），login-choice.json '
              '未落盘——收尾轮将硬校验', file=sys.stderr)
        return
    try:
        data = read(path)
    except ValueError:  # json.JSONDecodeError / UnicodeDecodeError 均为 ValueError 子类
        raise ValueError('登录状态落盘门禁：login-choice.json 不是合法 JSON——请按'
                         '「登录状态记录」契约修正后重跑收尾')
    if not isinstance(data, dict):
        raise ValueError('登录状态落盘门禁：login-choice.json 不是 JSON 对象——请按'
                         '「登录状态记录」契约修正后重跑收尾')
    if 'card' not in data and 'choice' in data:
        return  # v2.4.3 存量扁平形状：按「本 run 发过卡」对待
    card = data.get('card')
    reason = data.get('reason')
    valid = ((card == 'fired' and reason in LOGIN_FIRED_REASONS)
             or (card == 'skipped' and reason in LOGIN_SKIPPED_REASONS))
    if not valid:
        raise ValueError(
            '登录状态落盘门禁：card=%r 与 reason=%r 组合不合法——fired 只配 '
            '%s，skipped 只配 %s' % (card, reason, sorted(LOGIN_FIRED_REASONS),
                                     sorted(LOGIN_SKIPPED_REASONS)))
    if complete and card == 'skipped' and reason == 'no_login_cases' and auth_required_n:
        raise ValueError(
            '登录状态落盘门禁：reason=no_login_cases 与本 run 结果矛盾——实际含 '
            '%d 例 auth_required 跳过，运行时撞登录墙说明发卡判定漏识别。请如实改记 '
            'reason=runtime_auth_walls（下轮判定将按保守回退发卡）后重跑收尾'
            % auth_required_n)

def ensure_summary_fields(folder, result):
    """v2.2.143 移植适配：ux-judge v1 汇总字段缺失时按明细重算补齐（幂等）。

    真实判定产物自带 total/passed/failed/skipped（schema_version=ux-judge.result/v1），
    main 版 build_report 对 executed 用例硬读这些键，缺失会 KeyError；最小构造
    fixture / 中间态产物走此补全。口径与 v1 一致：passed 只计 pass（skip 不并入，
    与「跳过项不拖累用例」裁决一致）。已齐备时原样返回，不写盘。"""
    rows = [x for x in (result.get('results') or []) if isinstance(x, dict)]
    if not rows or all(k in result for k in ('total', 'passed', 'failed', 'skipped')):
        return result
    result['total'] = len(rows)
    result['passed'] = sum(1 for x in rows if x.get('verdict') == 'pass')
    # v2.3.8 建议级：advisory fail 不计 failed，单列 advised（与 ux-judge v2.2.12
    # 汇总口径一致）；仅在补全缺失字段时写入，已齐备产物原样返回不回改
    result['failed'] = sum(1 for x in rows if x.get('verdict') == 'fail'
                           and not x.get('interrupted') and not x.get('advisory'))
    result['advised'] = sum(1 for x in rows if x.get('verdict') == 'fail'
                            and not x.get('interrupted') and bool(x.get('advisory')))
    result['skipped'] = sum(1 for x in rows if x.get('verdict') == 'skip')
    result.setdefault('schema_version', 'ux-judge.result/v1')
    write(folder / 'result.json', json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    return result

def collect_run_report(run_dir):
    root = Path(run_dir).resolve()
    cases = []
    case_defs = []
    for folder in sorted((root / 'cases').iterdir()):
        if not (folder / 'case.json').is_file():
            continue
        case = read(folder / 'case.json')
        result = read(folder / 'result.json')
        if result:
            result = ensure_summary_fields(folder, result)
        unavailable = case.get('executionBinding', {}).get('status') == 'unavailable'
        status = 'blocked' if unavailable else 'pending'
        if result and result.get('judgment_status') == 'completed':
            items = result.get('results', [])
            expected = {x['itemId'] for x in case['detectionItems']}
            actual = {x.get('item_id') for x in items}
            if actual != expected or len(items) != len(expected):
                raise ValueError('结果检查项与 Case 不一致：' + folder.name)
            if result.get('case_id') != folder.name:
                raise ValueError('结果 Case ID 不一致：' + folder.name)
            verdicts = {item['verdict'] for item in items}
            if not verdicts <= {'pass', 'fail', 'skip', 'blocked'}:
                raise ValueError('未知判定：' + folder.name)
            # v2.3.8 建议级：advisory 行（UX-H-01 留白）不构成 case 失败——
            # 仅含建议项的 Health 用例 status=pass（interrupted 占位仍按原
            # 口径计 fail，语义不变）
            has_real_fail = any(item.get('verdict') == 'fail' and not item.get('advisory')
                                for item in items)
            status = ('fail' if has_real_fail else 'blocked' if 'blocked' in verdicts
                      else 'skip' if 'skip' in verdicts else 'pass')
            if status in ('pass', 'fail'):
                captures = read(folder / 'captures.json', [])
                if not isinstance(captures, list) or not captures:
                    raise ValueError('判定缺少采证：' + folder.name)
                for capture in captures:
                    for field in ('screenshot', 'layout_tree'):
                        path = (folder / capture.get(field, '')).resolve()
                        if not path.is_relative_to(folder.resolve()) or not path.is_file() or not path.stat().st_size:
                            raise ValueError('判定证据不存在或路径越界：' + folder.name)
                    read((folder / capture['layout_tree']).resolve())
        cases.append(dict(caseId=folder.name, issueId=case.get('issueId'), routeId=case.get('routeId'),
                          status=status, result=result, unavailable=unavailable))
        case_defs.append(case)
    complete = bool(cases) and all(c['status'] != 'pending' for c in cases)
    report = dict(total_cases=len(cases), executed_cases=sum(c['result'] is not None for c in cases),
                  execution_complete=complete, run_state='completed' if complete else 'interrupted',
                  cases=cases, execution_flow='agent-goal-v1')
    report['generated'] = len(cases)
    report['case_summaries'] = [dict(c['result'] or {}, case_dir=str(root/'cases'/c['caseId']),
                                     case_id=c['caseId'], case_name=c['caseId']) for c in cases]
    pass_n = sum(c['status'] == 'pass' for c in cases)
    judged_n = sum(c['status'] in {'pass','fail'} for c in cases)
    report['pass_rate'] = round(pass_n / judged_n * 100, 1) if judged_n else None
    report['tokens_total'] = {key: sum((c['result'] or {}).get('tokens', {}).get(key, 0) for c in cases)
                              for key in ('prompt_tokens', 'completion_tokens', 'total_tokens')}
    report.update({name+'_cases': sum(c['status'] == name for c in cases)
                   for name in ('pass', 'fail', 'skip', 'blocked', 'pending')})
    # v2.2.144 移植接线：健康行分区汇总（main 版由 llm_judge 聚合写入，该写入方文件
    # 在本线已删，故在 03 的最终写入方 collect_run_report 补写）。健康行在本线位于
    # 独立 HEALTH Case 的 case.json supplementaryHealth 标记，partition 需带 case
    # 参数（main 为裸 result 调用——两线架构差）。无健康行（纯 Adapt run）不写，
    # 口径不变；有健康行时按 main 语义将 pass_rate 重写为 Adapt 项维度口径。
    if __package__:
        from .supplementary_health import partition, summary
    else:
        from supplementary_health import partition, summary
    adapt_rows, health_rows = [], []
    for case, c in zip(case_defs, cases):
        adapt, health = partition(c['result'] or {}, case)
        adapt_rows.extend(r for r in adapt if isinstance(r, dict))
        health_rows.extend(r for r in health if isinstance(r, dict))
    if health_rows:
        report['adapt_summary'] = summary(adapt_rows)
        report['health_summary'] = summary(health_rows)
        denominator = report['adapt_summary']['pass'] + report['adapt_summary']['fail']
        report['pass_rate'] = round(report['adapt_summary']['pass'] / denominator * 100, 1) if denominator else 0
    # v2.5.2 B：页面身份门禁先于落盘——违规硬报错，02/03/run-state 零写入，错误暴露
    # 在阶段 4/5（health_batch 与 report_builder 均经 collect_run_report）而非回写侧
    # （实战回写侧修复 = 三轮手工补数据，最贵位置）。
    validate_page_binding(root, case_defs)
    # v2.5.12：登录状态落盘门禁（「登录状态记录」契约的机械执行）——同 v2.5.2 B
    # 位序，先于 02/03/04/run-state 落盘，违规零写入。auth_required 计数经 skip_category
    # 与 03/04 跳过分类同源（含 login_wall 信号与存量自由文本关键词兜底——报告说有
    # 登录墙而记录说 no_login_cases 即矛盾），限 skip 终态、内存内零额外读取。
    validate_login_choice(root, complete,
                          sum(1 for c in cases if c['status'] == 'skip'
                              and skip_category(c) == 'auth_required'))
    # v2.2.150 移植接线：重写 02 时保留 generate_cases 落入的 testInput 溯源
    # （source=manifest/decisions 两态），随 run 存续到采集终态。
    cases_doc = dict(adaptTestCases=[read(root/'cases'/c['caseId']/'case.json') for c in cases if not read(root/'cases'/c['caseId']/'case.json').get('healthEvidenceSet')], uxHealthTestCases=[read(root/'cases'/c['caseId']/'case.json') for c in cases if read(root/'cases'/c['caseId']/'case.json').get('healthEvidenceSet')])
    prior = read(root/'02-test-cases.json')
    if isinstance(prior, dict) and prior.get('testInput') is not None:
        cases_doc['testInput'] = prior['testInput']
    write(root / '02-test-cases.json', json.dumps(cases_doc, ensure_ascii=False, indent=2)+'\n')
    write(root / '03-ux-health-report.json', json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    # v2.5.6 S1：04 随采集自动生成（同刻渲染，幂等 last-wins）。渲染先于 run-state
    # 落盘——渲染失败则状态不落，绝不制造 completed 无 04 的假终结（readTest run3
    # 实证：health_batch 阶段 4 收尾写 completed、阶段 5 漏跑无 04，缺口对下游不可
    # 见；同会话纪律句执行率 3/5）。health_batch 三处入口/中间调用与终态共用本函数，
    # mid-flight 半成品 04 属预期、终态覆盖；04 从此不再是「终结」标志，判终结一律
    # 看 run-state 终值。main() --out/--title 覆盖路径后渲染者胜，幂等不变。
    write(root / '04-ux-report.html', build_report(str(root), '一多适配 UX 健康检测报告'))
    # v2.5.0 C1：run 级 run-state.json 写入方——workflow read_run 以它为准覆盖 begin
    # 登记的状态（其 test_backend L286-292 校验值域 running/completed/interrupted），
    # 此前全仓无写入方、靠会话侧手写曾把未完成 run 误标 finished（Stretch7「run 2
    # 全绿仍起 run 3」实证）。值域对齐：completed / interrupted（'running' 由调用方
    # 起 run 时自写，汇总写入方只在 03 采集时落终态）；collect 幂等——增量汇总
    # 重写为当前真实状态，不以旧终态掩盖新中断。
    write(root / 'run-state.json', json.dumps({'run_state': report['run_state']},
                                              ensure_ascii=False, indent=2)+'\n')
    return report

def main(argv=None):
    """v2.2.143 融合入口：先 collect_run_report（goal-driven 校验 + 02/03 同步），
    再以上方 main 版 build_report 渲染 04 卡片报告（main 样式）。

    main 版原 main() 末尾的 contract_status 置 completed 逻辑随该模块删除一并
    移除——run_state 由 collect_run_report 按「全部用例非 pending」计算。"""
    ap = argparse.ArgumentParser(description="UX 检测可视化 HTML 报告生成器")
    ap.add_argument("--run-dir", required=True, help=".onemulti/output/run-xxx 目录")
    ap.add_argument("--out", default=None, help="输出 HTML 文件名（默认 run 目录下 04-ux-report.html）")
    ap.add_argument("--title", default="一多适配 UX 健康检测报告")
    args = ap.parse_args(argv)

    report = collect_run_report(args.run_dir)
    out = args.out or os.path.join(args.run_dir, "04-ux-report.html")
    html_text = build_report(args.run_dir, args.title)
    with open(out, "w", encoding="utf-8") as f:
        f.write(html_text)
    print(f"报告已生成: {out}（{len(html_text) / 1024:.0f} KB）")
    # 汇总行不含 cases/case_summaries（后者内嵌完整判定明细，体积大）
    print(json.dumps({k: v for k, v in report.items()
                      if k not in ("cases", "case_summaries")}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
