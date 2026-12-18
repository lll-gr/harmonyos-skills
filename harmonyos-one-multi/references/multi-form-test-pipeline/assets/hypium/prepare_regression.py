"""Prepare a clean regression run; never execute archived scripts or copy evidence.

v2.3.14 复验（平台形态）：调用方预创建仅含 workflow-input/test-input.json 的 run 根，
--output 指向该根，复验范围与意图取绑定输入（--issue-ids 免传，同传须与其 issueIds 完全
一致——复验 manifest 即本轮收窄范围，不支持再收窄），选择自动收窄为「含判定
失败（verdict=fail）用例的 Issue → 其全部用例」（v2.5.7 复验半径升级——修复是
代码级改动，同 Issue 兄弟断点共用同一实现，须修复后真机重验而非账面沿用修复
前旧证据；同 Issue 全用例进同一 run 使回写核算单一 source；skip/blocked/结果
未定兄弟一并进半径获得全新判定——「不猜」纪律不变：不猜的是 verdict，选中
是 Issue 成员制；无 fail 用例的 Issue 不进半径）。--case-ids 显式覆盖，须属于
所选 Issue——显式含复验半径之外的用例（所属 Issue 全部无 fail）时打一行中性
stderr 提示，不阻断：定向复验（修复影响面收窄子集 / skip 补测 / 用户指令）
为合法用途，纯 pass 证据不构成修复触发「pass 即终态」v2.4.7（提示触发面随
v2.5.7 收窄到半径之外——半径内子集显式含非 fail 兄弟零提示），02 记 testInput
溯源（source=manifest + isHealth 生效布尔，形状与 generate_cases manifest 路一致），
UX检测按绑定输入语义执行。绑定输入解析复用 test_input.load_test_input（同一契约；
不正确时硬报错，复验无 CLI 现状路可退）。
裸会话：--issue-ids 直传，无绑定输入（standalone）语义不变（02 不记 testInput）；
Issue 半径与 --case-ids 规则与复验形态一致。result.json 缺失或不可读的用例：
属 fail-Issue 的随半径进、获得全新判定（blocked 无判定即此形态），其余不选中；
一律进 unresolved_case_ids 报告（不猜源 verdict）。
v2.5.5：回归 run 根从源 run 带入 device-registry.json（阶段 2 硬纪律的接线目标；SN 级
per_device 注入只存在于 run 副本）；源注册表缺失/损坏 → stderr 警告不阻断，返回 registryCopied。
v2.5.9 断点补测模式（supp）：--supplement-breakpoints（或 test-input.json supplementBreakpoints，
同义键同传须完全一致）在场即接管——补测 = 执行欠账的补跑，不是重新生成：半径 = 源 run
「判定含 skip」或「结果未定」的 adapt 用例且用例 verifyStates 断点全部 ∈ 声明集合（多状态
用例部分命中即整例不进——执行会连带跑未声明断点），选中用例**原名**复制 case.json（caseId
不重算，名字跨轮稳定），只补执行+判定；run 只含声明断点用例，其他断点零触碰。写前两道
（方案成立前提）：①注册表预检——run 根有效注册表（预创建根补录副本优先，否则源 run 副本）
须为每个声明断点存在授权设备行（sn_registry→breakpoint_form_scope），否则报错附补录指引
（v2.5.5 纪律句）零写入；②绑定重算——选中用例不沿用首测「无设备快照」（executionBinding=
unavailable 会再次 skip），按有效注册表 + 断点约束离线确定性重算 device_sn/form/carrier/
carrierProfile + deviceState（basis=supp-registry-refresh 标记来源；运行时探测可覆盖），
caseId 与绑定字段解耦。isHealth 补测缺省 true（补测断点页面首次执行，UX-H 检测跟采证走
不得静默关掉；显式 false 合法，打 stderr 警告留痕）。（v2.5.9）声明断点无 skip/未定用例 → 报错
（零写入，附源 run 该断点用例清单）；--case-ids 可显式收窄（越出 skip/未定集合打中性
提示不阻断）；不接受 --issue-ids（一次一轮次，fail-loud）。

v2.5.13 补测轮模式（isSupplementaryTest manifest，方案9/方案11）：账本驱动的欠账补跑——
workflow 扫账本 verification[].status（not_verified/not_applicable）重建 test-input.json
交接（isSupplementaryTest: true + issueIds 可空，空 = 无需补测：R0 固定话术走 stdout、
原因行走 stderr，exit 4 零写入，不建 run）。有源/无源由开发侧按源 run 定位判定
（方案11）：有源走本命令 --run-dir <源run>（本段半径）；无源（曾跳过多模态、无业务
run）走 generate_cases 实例化（无源路见该文件）。半径 = 范围 Issue（issueIds 非空即
该集合；空已在入口 R0 拒绝）→ 剔 changeStatus=not_modified → status 非 passed/failed
的检查项 → 命中源 run 非健康 adapt 用例（Issue 集合含目标 Issue ∧ checkId 相等 ∧ 形态
约束）；用例在源 run 跑没跑过不影响入选（点名作废可复活已 pass 用例；账本落后时可能
多跑，是「不漏」的有意取舍）。isHealth 交接值即生效值（用户裁决 2026-11-28：缺省
false、非布尔 false + 警告；不再继承源 run，有源/无源同规则）。绑定看现有绑定不看
源 run 判定：带 executionBinding 或无 device_sn → 重算（supp 同款离线重算），无设备
覆盖剔除并告警（欠账保留）；可用绑定原样保留。--issue-ids 拒（一次一轮次）；
--case-ids 只能收窄。目标检查项全部映射不上源 run 用例（R4）→ 报错指引改走
generate_cases 无源路（--fresh-first-run 豁免兄弟守卫）。regression.json
mode="retest"；run 根名第六形态 run-supp-<批次>-<ts>（与断点补测同前缀、不带断点段）。
main() 补测硬门先于命名闸（输入不正确先报具体原因）；R0 判空亦先于命名闸（空
issueIds 先于根名报错）。
"""
import argparse
import importlib.util
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from uuid import uuid4

try:
    from .test_input import (load_test_input, load_supplementary_test_input,
                             NOTHING_TO_RETEST_MESSAGE, NOTHING_TO_RETEST_EXIT)
except ImportError:
    try:
        from test_input import (load_test_input, load_supplementary_test_input,
                                NOTHING_TO_RETEST_MESSAGE, NOTHING_TO_RETEST_EXIT)
    except ImportError:  # 测试 spec 加载：按路径加载同目录模块
        _spec = importlib.util.spec_from_file_location(
            "prepare_regression_test_input", Path(__file__).resolve().parent / "test_input.py")
        _module = importlib.util.module_from_spec(_spec)
        _spec.loader.exec_module(_module)
        load_test_input = _module.load_test_input
        load_supplementary_test_input = _module.load_supplementary_test_input
        NOTHING_TO_RETEST_MESSAGE = _module.NOTHING_TO_RETEST_MESSAGE
        NOTHING_TO_RETEST_EXIT = _module.NOTHING_TO_RETEST_EXIT

try:
    from .run_naming import validate_run_name, reval_name, supp_name
except ImportError:
    try:
        from run_naming import validate_run_name, reval_name, supp_name
    except ImportError:  # 测试 spec 加载：按路径加载同目录模块
        _spec2 = importlib.util.spec_from_file_location(
            "prepare_regression_run_naming", Path(__file__).resolve().parent / "run_naming.py")
        _module2 = importlib.util.module_from_spec(_spec2)
        _spec2.loader.exec_module(_module2)
        validate_run_name, reval_name = _module2.validate_run_name, _module2.reval_name
        supp_name = _module2.supp_name


class NothingToRetest(Exception):
    """v2.5.13 补测轮 R0/R3（方案11）：无需补测（issueIds 空 / 半径内无未结论检查项）。

    与「输入不正确」（ValueError，exit 1）语义不同：这是合法交接下的正常终局，命令层
    以固定话术走 stdout（Agent 原样回复用户）+ 原因行走 stderr、exit 4 零写入退出。
    Exception 子类（非 ValueError）——调用方 except (ValueError, OSError) 不得吞掉，
    main 中本类捕获须排在其前。
    """


def _case_failed(case_dir):
    """读用例 result.json 判定是否判定失败；缺失/不可读/无可判定结构返回 None（结果未定，不猜）。"""
    path = case_dir / "result.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    results = data.get("results")
    if isinstance(results, list):
        return any(isinstance(item, dict) and item.get("verdict") == "fail" for item in results)
    return None


def _case_has_skip(case_dir):
    """v2.5.9 补测半径：读用例 result.json 判定是否含 skip 判定（执行欠账标记）。

    缺失/不可读/无可判定结构返回 False——「结果未定」由 _case_failed 返回 None 单独
    表达（两口径合并即补测半径：skip ∨ 未定）。
    """
    path = case_dir / "result.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return False
    if not isinstance(data, dict):
        return False
    results = data.get("results")
    if isinstance(results, list):
        return any(isinstance(item, dict) and item.get("verdict") == "skip" for item in results)
    return False


_EMULATOR_SN_RE = re.compile(r"^(?:(?:\d{1,3}\.){3}\d{1,3}:\d{1,5}|emulator-\w+)$")


def _rebind_supplement_case(case, rows, scope):
    """v2.5.9 补测绑定重算（离线确定性）：按注册表行重算设备绑定字段，caseId 不动。

    匹配口径 deviceType 级：sn_registry 行的 deviceType（breakpoint_form_scope）覆盖
    用例全部断点即候选；sourceTargetForms 交集优先（生成侧形态约束的离线对应），
    交集空退回任意覆盖行、注册表顺序第一条命中（确定性，不掷骰子）。可用绑定与
    生成器同形 = 无 executionBinding 键 + 顶层 device_sn/form/carrier/carrierProfile +
    deviceState；carrier 按模拟器 SN 形态启发（host:port / emulator-*——v2.4.0
    「SN 永不作模拟器身份」的离线近似，运行时探测可覆盖）；carrierProfile 离线
    不可知留空（生成侧该值来自探测期 profile 匹配，与生成器 fallback 同形）；
    deviceState 取首个 verifyState 的 breakpoint/orientation/foldState，
    basis = supp-registry-refresh 标记来源差异（审计可辨「名字说没设备却跑了」）。
    """
    bps = {vs.get("breakpoint") for vs in case.get("verifyStates") or [] if isinstance(vs, dict)}
    covering = [(sn, dt) for sn, dt in rows if bps <= scope.get(dt, set())]
    forms = [f for f in (case.get("sourceTargetForms") or []) if isinstance(f, str)]
    preferred = [row for row in covering if row[1] in forms]
    pool = preferred or covering
    if not pool:
        raise ValueError("补测绑定重算失败：注册表无覆盖断点 {} 的授权设备行".format(sorted(bps)))
    sn, device_type = pool[0]
    case.pop("executionBinding", None)   # 可用绑定 = 无该键（与生成器同形）
    verify_states = [vs for vs in case.get("verifyStates") or [] if isinstance(vs, dict)]
    first = verify_states[0] if verify_states else {}
    # 断点取首个非空声明（多状态用例首个状态缺断点时不落 None；半径已保证全集 ⊆ 声明）
    breakpoint = next((vs.get("breakpoint") for vs in verify_states if vs.get("breakpoint")), None)
    device_state = {"breakpoint": breakpoint,
                    "basis": "supp-registry-refresh", "verification": "candidate"}
    for key in ("orientation", "foldState"):
        if key in first:
            device_state[key] = first[key]
    case.update(device_sn=sn, form=device_type,
                carrier="emulator" if _EMULATOR_SN_RE.match(sn) else "real",
                carrierProfile="")
    case["deviceState"] = device_state


def _prepare_supplementary_test(source, output, manifest, issue_ids, case_ids, warnings):
    """v2.5.13 补测轮（isSupplementaryTest）：账本驱动的欠账补跑，源 run 必带。

    半径（方案9 裁决「方案1 账本驱动」，不漏优先）：范围 Issue（交接 issueIds 集合；
    空已在入口按 R0 拒绝——NothingToRetest，空 = 无需补测）→ 剔 changeStatus=
    not_modified → 目标 = status 不是 passed/failed 的检查项 → 命中 = 源 run 非健康
    adapt 用例的 Issue 集合（issueId+issueIds）含目标 Issue ∧ case.checkId 相等 ∧
    （sourceTargetForms 为空或目标 form 在其中）。用例在源 run 跑没跑过（pass/fail/
    skip/未定）不影响入选——点名作废可复活已 pass 用例；账本落后时可能多跑已结论
    用例，是「不漏」的有意取舍。目标检查项全部映射不上源 run 用例（R4）→ 报错指引
    改走 generate_cases 无源路；部分映射不上维持跑 + 告警（未映射 Issue 可另起无源
    补测 run）。isHealth 交接值即生效值（用户裁决 2026-11-28）：缺省 false、非布尔
    false + 警告，不再读源 run 02（有源/无源同规则）。
    绑定看现有绑定不看源 run 判定（review 改定——有可用绑定的欠账不得改写成离线近似）：
    带 executionBinding 或无顶层 device_sn → 重算（首测「无设备快照」unavailable 会再次
    skip），重算无设备覆盖则剔除并告警（欠账保留，下次再补）；其余原绑定不动。
    """
    if issue_ids:
        raise ValueError("补测轮范围以绑定输入 issueIds 为准（空列表 = 无需补测），"
                         "不接受 --issue-ids（一次一轮次）")
    # R0：issueIds 空 = 无需补测（SKILL 规则要求调用方先看 issueIds、不建 run 不跑命令；
    # 此处库层兜底，话术与退出码由 main 落实）。先于一切读取与写动作，零写入。
    if not manifest["issueIds"]:
        raise NothingToRetest("补测轮 issueIds 为空列表（空 = 无需补测），不建 run")
    try:
        decisions = json.loads(Path(manifest["decisions"]).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise ValueError("补测轮账本无法读取: {}".format(exc))
    issues = decisions.get("issues") if isinstance(decisions, dict) else None
    if not isinstance(issues, list):
        raise ValueError("补测轮账本缺少 issues 数组: {}".format(manifest["decisions"]))
    # isHealth 交接值即生效值（v2.5.13 裁决 2026-11-28）：闸门已落实生效布尔（缺省
    # false），不再读源 run 02——有源/无源同规则，不依赖源 run。非布尔警告由闸门
    # 携带，此处补发进 warnings 留痕。
    is_health = manifest["isHealth"]
    if manifest.get("isHealthWarning"):
        warnings.append(manifest["isHealthWarning"])
    # 范围 Issue：issueIds 即该集合（闸门已校验存在于账本；空已在入口按 R0 拒绝）
    wanted = set(manifest["issueIds"])
    scope_issues = [(i.get("issueId"), i) for i in issues
                    if isinstance(i, dict) and i.get("issueId") in wanted]
    scope_ids = sorted({iid for iid, _ in scope_issues})
    # changeStatus=not_modified 的 Issue 剔除：验证内容未变、账本即终态，无补测对象
    active, skipped_not_modified = [], []
    for iid, issue in scope_issues:
        if issue.get("changeStatus") == "not_modified":
            skipped_not_modified.append(iid)
        else:
            active.append((iid, issue))
    if skipped_not_modified:
        warnings.append("补测轮剔除 changeStatus=not_modified 的 Issue（不进半径）: "
                        + ", ".join(sorted(skipped_not_modified)))
    # 目标检查项：status 不是 passed/failed 即欠账（账本四种取值外的写法也按欠账处理——
    # 重跑无害，账本修正归 workflow 侧；已结论项不进半径）。硬分支：verification 非
    # 列表、项非对象、checkId/form 缺失一律报错（不猜账本结构）。
    targets = []
    for iid, issue in active:
        verification = issue.get("verification")
        if not isinstance(verification, list):
            raise ValueError("补测轮账本 Issue {} 的 verification 必须是数组".format(iid))
        for item in verification:
            if not isinstance(item, dict):
                raise ValueError("补测轮账本 Issue {} 的 verification 项必须是 JSON 对象".format(iid))
            check_id, form = item.get("checkId"), item.get("form")
            if (not isinstance(check_id, str) or not check_id.strip()
                    or not isinstance(form, str) or not form.strip()):
                raise ValueError("补测轮账本 Issue {} 的检查项缺少有效的 checkId/form".format(iid))
            if item.get("status") in ("passed", "failed"):
                continue
            targets.append((iid, form, check_id))
    # 源 run 非健康 adapt 用例池（健康类照旧跳过）；判定状态只用于 unresolved 上报，
    # 不影响入选（账本驱动半径与源 run 判定解耦）。
    pool = {}
    for path in sorted((source / "cases").glob("*/case.json")):
        case = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(case, dict):
            raise ValueError(f"Case 必须是 JSON 对象: {path}")
        if (case.get("healthEvidenceSet") or case.get("category") in ("health", "ux-health")
                or path.parent.name.startswith("HEALTH-")):
            continue
        ids = case.get("issueIds") or []
        ids = [ids] if isinstance(ids, str) else ids
        if not isinstance(ids, list) or any(not isinstance(value, str) for value in ids):
            raise ValueError(f"issueIds 必须是字符串列表: {path}")
        if case.get("issueId"):
            if not isinstance(case["issueId"], str):
                raise ValueError(f"issueId 必须是字符串: {path}")
            ids = [*ids, case["issueId"]]
        case_id = path.parent.name
        failed = _case_failed(path.parent)
        if failed is None:
            state = "未定"
        elif _case_has_skip(path.parent):
            state = "skip"
        elif failed:
            state = "fail"
        else:
            state = "pass"
        pool[case_id] = (case, state, set(ids))
    # 命中判定（一个用例可命中多项；命中与源 run 判定状态无关）
    radius, case_hits, hit = {}, {}, set()
    for iid, form, check_id in targets:
        for case_id, (case, state, ids) in pool.items():
            if iid not in ids or case.get("checkId") != check_id:
                continue
            forms = [f for f in (case.get("sourceTargetForms") or []) if isinstance(f, str)]
            if forms and form not in forms:
                continue
            radius[case_id] = case
            case_hits.setdefault(case_id, set()).add((iid, form, check_id))
            hit.add((iid, form, check_id))
    # 未映射检查项：按 Issue 分两文案告警（Issue 不在源 run = 跨批/run 后新增；
    # Issue 在源 run = 该检查项没有对应用例，验证内容已变更）。只告警不阻断——
    # 未映射项是账本欠账但源 run 无法承接的交集，如实上报由人工/上游收口。
    unmapped = [t for t in targets if t not in hit]
    if unmapped:
        issues_in_run = set()
        for case, state, ids in pool.values():
            issues_in_run.update(ids)
        by_issue = {}
        for iid, form, check_id in unmapped:
            by_issue.setdefault(iid, []).append("{}@{}".format(check_id, form))
        lines = []
        for iid in sorted(by_issue):
            cause = ("Issue 不在源 run（跨批交接或 run 之后新增）" if iid not in issues_in_run
                     else "该检查项没有对应用例（验证内容已变更）")
            lines.append("{}（{}）: {}".format(iid, cause, ", ".join(sorted(by_issue[iid]))))
        warnings.append("补测轮未映射检查项（不进半径，请人工核对；未映射 Issue 不在源 run 的，"
                        "可对该部分另起无源补测 run：generate_cases --output <新预创建根>）: "
                        + "；".join(lines))
        if (source / "regression.json").is_file():
            warnings.append("源 run 根下有 regression.json（它本身是复验/补测 run）且存在未映射检查项——"
                            "补测半径按账本 × 源 run 用例映射圈定，建议改用该批次首测 run 作源")
    # 注册表（绑定重算依据；预创建根补录副本优先，否则源 run 副本——与 supp 同款）
    supplied = output / "device-registry.json" if output.exists() else None
    effective_registry = (supplied if supplied is not None and supplied.is_file()
                          else source / "device-registry.json")
    try:
        registry_text = effective_registry.read_text(encoding="utf-8-sig")
        registry = json.loads(registry_text)
        if not isinstance(registry, dict):
            raise ValueError("注册表非 JSON 对象")
    except (OSError, ValueError) as exc:
        raise ValueError("补测轮需要 device-registry.json（绑定重算依据）但无法读取: {}（{}）。"
                         "源 run 注册表缺失时可在预创建 run 根放置补录副本（device-registry.json）后重试；"
                         "副本损坏请先修复".format(effective_registry, exc))
    sn_registry = registry.get("sn_registry")
    if not isinstance(sn_registry, dict) or not sn_registry:
        raise ValueError("补测轮的 device-registry.json 缺少 sn_registry 授权设备表: "
                         + str(effective_registry))
    scope = {k: set(v) for k, v in (registry.get("breakpoint_form_scope") or {}).items()
             if isinstance(v, list)}
    rows = list(sn_registry.items())
    # 绑定：看现有绑定不看源 run 判定。重算无设备覆盖 → 剔除并告警（欠账保留）。
    dropped, rebound_ids, kept_ids = [], [], []
    for case_id in sorted(radius):
        case = radius[case_id]
        if "executionBinding" not in case and case.get("device_sn"):
            kept_ids.append(case_id)      # 可用绑定原样保留（产物 case.json 与源零改动）
            continue
        try:
            _rebind_supplement_case(case, rows, scope)
        except ValueError as exc:
            del radius[case_id]
            case_hits.pop(case_id, None)
            dropped.append(case_id)
            warnings.append("补测轮用例 {} 无设备可绑定，本轮剔除（欠账保留，下次再补）: {}".format(case_id, exc))
            continue
        rebound_ids.append(case_id)
    # 命中为零零写入（分三种原因说人话）：目标全映射不上（R4 指引无源路）/ 命中全被
    # 剔除 / 无目标（R3）。R3 两支是合法交接下的正常终局（NothingToRetest，exit 4 话术），
    # R4 与剔除是报错（exit 1）。
    if not radius:
        if targets:
            detail = ("全部映射不上源 run 用例（账本欠账与源 run 用例对不上）——源 run 无法承接时"
                      "改走无源路：generate_cases --output <该 run 根> --sn … --bundle … "
                      "--fresh-first-run（零写入）" if not dropped
                      else "命中用例全部因无设备可绑定被剔除（{}）——请先补录设备（预创建 run 根 "
                           "device-registry.json）再补测".format(", ".join(sorted(dropped))))
            raise ValueError("补测轮目标检查项" + detail + "；未映射/剔除清单见 warnings")
        if not active:
            raise NothingToRetest("补测轮范围 Issue 全部 changeStatus=not_modified（验证内容未变、"
                                  "账本即终态），无补测对象: " + ", ".join(sorted(skipped_not_modified)))
        raise NothingToRetest("补测轮范围内没有未结论检查项（全部 passed/failed，无欠账）")
    # --case-ids 只能收窄（点名被剔除/半径外用例均拒——补测轮不做定向复测豁免）
    if case_ids:
        selected = list(dict.fromkeys(case_ids))
        unknown = sorted(set(selected) - set(radius))
        if unknown:
            raise ValueError("补测轮 --case-ids 只能收窄补测半径（账本未结论检查项映射的用例），"
                             "以下不在半径内（含被剔除用例）: " + ", ".join(unknown))
    else:
        selected = sorted(radius)
    if not selected:
        raise ValueError("补测轮 --case-ids 收窄后为空，零写入")
    # 形态断言（闸门兜底防回归）：选中用例必是源 run 非健康 adapt 用例且至少命中一个目标项
    for cid in selected:
        if not case_hits.get(cid):
            raise ValueError("补测轮形态断言失败（用例未命中任何目标检查项，零写入）: " + cid)
    # 展开写入（与 reval/supp 尾部同款清单与顺序；重入根先清旧产物）
    if output.exists():
        for name in ("cases", "scripts", "02-test-cases.json", "regression.json",
                     "coverage-requirements.json", "regression-source.json",
                     "device-registry.json"):
            leftover = output / name
            if leftover.is_dir():
                shutil.rmtree(leftover)
            elif leftover.exists():
                leftover.unlink()
    output.mkdir(parents=True, exist_ok=True)
    for case_id in selected:
        path = output / "cases" / case_id / "case.json"
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(radius[case_id], ensure_ascii=False, indent=2), encoding="utf-8")
    scripts = source / "scripts"
    if scripts.is_dir():
        shutil.copytree(scripts, output / "scripts", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    payload = dict(adaptTestCases=[radius[cid] for cid in selected], uxHealthTestCases=[],
                   testInput={"source": "manifest", "issueIds": list(manifest["issueIds"]),
                              "isSupplementaryTest": True, "isHealth": is_health})
    (output / "02-test-cases.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    # regression.json 与复验同键集（onemulti.regression/v1），只换 mode="retest"——
    # 读取器按 mode 放行/隔离（workflow 侧对齐项），本仓不消费该值。
    (output / "regression.json").write_text(json.dumps(dict(
        schema="onemulti.regression/v1", mode="retest",
        sourceRun=str(source), issueIds=sorted(set(manifest["issueIds"])),
        caseIds=selected, manifest=True), ensure_ascii=False, indent=2), encoding="utf-8")
    requirements_doc = source / "coverage-requirements.json"
    if requirements_doc.is_file():
        shutil.copy2(requirements_doc, output / "coverage-requirements.json")
    # 注册表回写：有效注册表（预创建根补录副本优先语义，同 supp）
    (output / "device-registry.json").write_text(registry_text, encoding="utf-8")
    return dict(output=str(output), cases=len(selected), case_ids=selected,
                excluded_case_ids=sorted(set(pool) - set(selected)),
                unresolved_case_ids=sorted(cid for cid in selected if pool[cid][1] == "未定"),
                mode="retest", scopeIssueIds=scope_ids,
                targetChecks=[{"issueId": t[0], "form": t[1], "checkId": t[2]} for t in targets],
                unmappedChecks=[{"issueId": t[0], "form": t[1], "checkId": t[2]} for t in unmapped],
                skippedNotModifiedIssueIds=sorted(skipped_not_modified),
                droppedNoDeviceCaseIds=sorted(dropped),
                reboundCaseIds=sorted(rebound_ids), keptBindingCaseIds=sorted(kept_ids),
                manifest=True, isHealth=is_health,
                warnings=warnings, registryCopied=True,
                scripts_available=any(p.is_file() for p in (output / "scripts").rglob("*") if p.suffix in (".py", ".ps1", ".sh", ".cmd", ".bat", ".js", ".mjs")),
                executed=False)


def prepare(source, issue_ids=None, case_ids=None, output=None, supplement_breakpoints=None):
    """准备回归 run，返回结果字典（不执行任何设备或判定动作）。

    返回含 output/cases/case_ids/excluded_case_ids/unresolved_case_ids/manifest/
    isHealth/warnings/registryCopied/scripts_available/executed。manifest 路额外把 testInput 记入 02。
    v2.5.9 supp 模式（supplement_breakpoints 在场即接管，early-return 自包含块——
    reval/裸会话路径零触碰）：另返回 mode="supplement" 与 supplementBreakpoints；
    registryCopied 恒 true（预检已强制有效注册表，预创建根补录副本优先于源 run 副本）。
    v2.5.13 补测轮模式（isSupplementaryTest manifest，预创建 run 根必带、无 CLI 同义键，
    early-return 自包含块——supp/reval/裸会话三路径零触碰）：另返回 mode="retest" 与
    scopeIssueIds/targetChecks/unmappedChecks/skippedNotModifiedIssueIds/
    droppedNoDeviceCaseIds/reboundCaseIds/keptBindingCaseIds；半径/绑定/isHealth 语义
    见 _prepare_supplementary_test docstring（isHealth 交接值即生效值，源 02 不读）。
    """
    source = Path(source).resolve()
    if not (source / "cases").is_dir():
        raise ValueError("原 run 缺少 cases 目录")
    output = Path(output).resolve() if output else source.parent / (datetime.now().strftime("run-%Y%m%d-%H%M%S-") + uuid4().hex[:8])
    if output == source or source in output.parents:
        raise ValueError("回归目录不能位于原 run 内")
    manifest, warnings = None, []
    supp_declared = sorted(set(supplement_breakpoints)) if supplement_breakpoints else None
    if output.exists():
        if not output.is_dir():
            raise FileExistsError(str(output))
        entries = {entry.name for entry in output.iterdir()}
        if "workflow-input" not in entries or not (output / "workflow-input").is_dir():
            raise FileExistsError("输出目录已存在且不是仅含 workflow-input/ 的预创建 run 根: " + str(output))
        # v2.4.1 修 4：允许上次准备中途失败的原参重入——多余条目须全部是准备产物
        # （含旧版 regression-source.json），且 cases 内无任何采证产物；否则拒绝覆盖。
        stale = entries - {"workflow-input", "cases", "scripts", "02-test-cases.json",
                           "regression.json", "coverage-requirements.json", "regression-source.json",
                           "device-registry.json"}
        if stale:
            raise FileExistsError("预创建 run 根含未知内容（" + ", ".join(sorted(stale)) + "）: " + str(output))
        if (output / "cases").is_dir():
            evidence = sorted({p.parent.name for p in (output / "cases").glob("*/*") if p.name != "case.json"})
            if evidence:
                raise FileExistsError("回归 run 根已含采证产物（" + ", ".join(evidence) + "），拒绝覆盖: " + str(output))
        if not (output / "workflow-input" / "test-input.json").is_file():
            raise ValueError("预创建 run 根缺少 workflow-input/test-input.json: " + str(output))
        manifest, reason = load_test_input(output)
        if manifest is None:
            raise ValueError("绑定输入不正确（复验不走 CLI 现状路，请修复后重试）: " + str(reason))
        if manifest.get("isHealthWarning"):
            warnings.append(manifest["isHealthWarning"])
        # v2.5.9 supp manifest（supplementBreakpoints 同义键）：CLI 同传须完全一致
        # （同 --issue-ids 与 issueIds 纪律），绑定输入为准。
        if manifest.get("supplementBreakpoints") is not None:
            if supp_declared is not None and set(supp_declared) != set(manifest["supplementBreakpoints"]):
                raise ValueError("--supplement-breakpoints 与绑定输入 supplementBreakpoints 不一致；"
                                 "补测断点以绑定输入为准，同传须与其完全一致")
            supp_declared = list(manifest["supplementBreakpoints"])
    if supp_declared is not None:
        # v2.5.9 断点补测模式（early-return 自包含块——reval/裸会话路径零触碰）：
        # 补测 = 执行欠账的补跑（不是重新生成）——源 run skip/未定用例原名复用、
        # 只补执行+判定；run 只含声明断点用例，其他断点零触碰。
        if issue_ids:
            raise ValueError("断点补测以 supplementBreakpoints 为半径，不接受 --issue-ids（一次一轮次）")
        if manifest is not None and "supplementBreakpoints" not in manifest:
            raise ValueError("--supplement-breakpoints 与绑定输入形态不匹配：预创建根 test-input.json 为"
                             "其他轮次形态（issueIds/batchId），补测须用 supplementBreakpoints manifest"
                             "或不预创建绑定输入（CLI 直跑）")
        declared = set(supp_declared)
        # isHealth 缺省 true（补测断点页面首次执行，UX-H 检测跟采证走不得静默关掉；
        # 显式 false 合法，打警告留痕）
        is_health = manifest["isHealth"] if manifest is not None else True
        if is_health is False:
            warnings.append("isHealth=false：补测断点页面将首次执行且无 UX 覆盖（UX-H 检测跟采证走，"
                            "确认有意关闭；v2.5.9）")
        # 注册表预检（写前，方案成立前提①）：有效注册表 = 预创建根补录副本优先，否则
        # 源 run 副本；须为每个声明断点存在授权设备行（sn_registry→breakpoint_form_scope）。
        supplied = output / "device-registry.json" if output.exists() else None
        effective_registry = (supplied if supplied is not None and supplied.is_file()
                              else source / "device-registry.json")
        try:
            supp_registry_text = effective_registry.read_text(encoding="utf-8-sig")
            registry = json.loads(supp_registry_text)
            if not isinstance(registry, dict):
                raise ValueError("注册表非 JSON 对象")
        except (OSError, ValueError) as exc:
            raise ValueError("断点补测需要 device-registry.json（断点预检与绑定重算依据）但无法读取: {}（{}）。"
                             "源 run 注册表缺失时可在预创建 run 根放置补录副本（device-registry.json）后重试；"
                             "副本损坏请先修复".format(effective_registry, exc))
        sn_registry = registry.get("sn_registry")
        if not isinstance(sn_registry, dict) or not sn_registry:
            raise ValueError("断点补测的 device-registry.json 缺少 sn_registry 授权设备表: "
                             + str(effective_registry))
        scope = {k: set(v) for k, v in (registry.get("breakpoint_form_scope") or {}).items()
                 if isinstance(v, list)}
        missing = sorted(bp for bp in declared
                         if not any(bp in scope.get(dt, set()) for dt in sn_registry.values()))
        if missing:
            raise ValueError("补测注册表预检失败：声明断点 " + ", ".join(missing)
                             + " 在 device-registry.json 无授权设备行（sn_registry→breakpoint_form_scope）: "
                             + str(effective_registry)
                             + "。请先补录设备（sn_registry 增 SN→deviceType 行并核对断点范围），"
                               "或以含该设备的补录注册表在预创建 run 根放置副本（device-registry.json）后重试；"
                               "采证前把 device_registry_path 指向该有效注册表（v2.5.5 纪律：先把注册表指向有效再开工）")
        rows = list(sn_registry.items())
        # 半径（工单 §1.2）：源 run「判定含 skip」或「结果未定」的 adapt 用例，且用例
        # verifyStates 断点全部 ∈ 声明集合（多状态用例部分命中即整例不进——执行会连带
        # 跑未声明断点，违反「只测对应断点」）。健康类照旧跳过；同断点内永远缺环境的
        # 用例拉进去幂等 skip + unresolved 如实上报（无害）。
        supp_pool, radius = {}, {}
        for path in sorted((source / "cases").glob("*/case.json")):
            case = json.loads(path.read_text(encoding="utf-8-sig"))
            if not isinstance(case, dict):
                raise ValueError(f"Case 必须是 JSON 对象: {path}")
            if (case.get("healthEvidenceSet") or case.get("category") in ("health", "ux-health")
                    or path.parent.name.startswith("HEALTH-")):
                continue
            bps = {vs.get("breakpoint") for vs in case.get("verifyStates") or [] if isinstance(vs, dict)}
            if not bps or not bps <= declared:
                continue
            case_id = path.parent.name
            failed = _case_failed(path.parent)
            has_skip = _case_has_skip(path.parent)
            if failed is None:
                state = "未定"
            elif has_skip:
                state = "skip"
            elif failed:
                state = "fail"
            else:
                state = "pass"
            supp_pool[case_id] = (case, state)
            if state in ("skip", "未定"):
                # 绑定重算（方案成立前提②）：不沿用首测「无设备快照」（unavailable 会
                # 再次 skip），按有效注册表 + 断点约束离线确定性重算；caseId 不动（名字
                # 保留首测身份，绑定字段反映本轮设备，二者解耦——basis 留痕解释审计）。
                _rebind_supplement_case(case, rows, scope)
                radius[case_id] = case
        if case_ids:
            selected = list(dict.fromkeys(case_ids))
            unknown = sorted(set(selected) - set(supp_pool))
            if unknown:
                raise ValueError("原 run 未找到 Case 或其断点不在声明集合内: " + ", ".join(unknown))
            outside = sorted(set(selected) - set(radius))
            if outside:
                print("[regression] 提示：显式指定的补测用例含 skip/结果未定之外的用例（%s）——"
                      "该断点用例在源 run 已有判定结论，请确认用途（用户指令定向复测；v2.5.9）。"
                      % ", ".join(outside), file=sys.stderr)
                for cid in outside:   # 定向复测同样要执行：补做绑定重算
                    _rebind_supplement_case(supp_pool[cid][0], rows, scope)
                    radius[cid] = supp_pool[cid][0]
        else:
            selected = sorted(radius)
            if not selected:
                listing = "; ".join("{}={}".format(cid, supp_pool[cid][1]) for cid in sorted(supp_pool))
                raise ValueError("声明断点在源 run 没有 skip/结果未定用例，无补测欠账（源 run 该断点用例清单: "
                                 + (listing or "无 adapt 用例") + "）")
        # 形态断言（闸门兜底防回归，工单 §4.1）：产物只含声明断点用例，违反零写入。
        for cid in selected:
            bps = {vs.get("breakpoint") for vs in radius[cid].get("verifyStates") or [] if isinstance(vs, dict)}
            if not bps or not bps <= declared:
                raise ValueError("补测形态断言失败（用例断点超出声明集合，零写入）: " + cid)
        excluded = sorted(set(supp_pool) - set(selected))
        # 展开写入（与 reval 尾部同款：全部校验完成后在 output 内直接展开；重入根先清旧产物）。
        if output.exists():
            for name in ("cases", "scripts", "02-test-cases.json", "regression.json",
                         "coverage-requirements.json", "regression-source.json",
                         "device-registry.json"):
                leftover = output / name
                if leftover.is_dir():
                    shutil.rmtree(leftover)
                elif leftover.exists():
                    leftover.unlink()
        output.mkdir(parents=True, exist_ok=True)
        for case_id in selected:
            path = output / "cases" / case_id / "case.json"
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps(radius[case_id], ensure_ascii=False, indent=2), encoding="utf-8")
        scripts = source / "scripts"
        if scripts.is_dir():
            shutil.copytree(scripts, output / "scripts", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        payload = dict(adaptTestCases=[radius[cid] for cid in selected], uxHealthTestCases=[],
                       testInput={"source": "manifest" if manifest is not None else "cli",
                                  "supplementBreakpoints": list(supp_declared), "isHealth": is_health})
        (output / "02-test-cases.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        (output / "regression.json").write_text(json.dumps(dict(
            schema="onemulti.regression/v1", mode="supplement",
            sourceRun=str(source), supplementBreakpoints=list(supp_declared),
            caseIds=selected, manifest=manifest is not None), ensure_ascii=False, indent=2), encoding="utf-8")
        requirements_doc = source / "coverage-requirements.json"
        if requirements_doc.is_file():
            shutil.copy2(requirements_doc, output / "coverage-requirements.json")
        # 注册表回写：有效注册表（预检已解析；补录副本通道语义，非补测模式维持 v2.5.5 拷源）。
        (output / "device-registry.json").write_text(supp_registry_text, encoding="utf-8")
        return dict(output=str(output), cases=len(selected), case_ids=selected,
                    excluded_case_ids=excluded,
                    unresolved_case_ids=sorted(cid for cid in selected if supp_pool[cid][1] == "未定"),
                    mode="supplement", supplementBreakpoints=list(supp_declared),
                    manifest=manifest is not None, isHealth=is_health,
                    warnings=warnings, registryCopied=True,
                    scripts_available=any(p.is_file() for p in (output / "scripts").rglob("*") if p.suffix in (".py", ".ps1", ".sh", ".cmd", ".bat", ".js", ".mjs")),
                    executed=False)
    if manifest is not None and manifest.get("isSupplementaryTest"):
        # v2.5.13 补测轮分派：isSupplementaryTest manifest（账本驱动欠账补跑）。补测
        # manifest 带 issueIds 键（可为空），必须在「issueIds 不在 manifest」形态护栏
        # 之前接走——否则空列表会误入复验路径报「至少指定一个 Issue ID」。
        return _prepare_supplementary_test(source, output, manifest, issue_ids, case_ids, warnings)
    if manifest is not None and "issueIds" not in manifest:
        # v2.5.9 形态不匹配护栏：平台首测 manifest（batchId）走 generate_cases；此前此处
        # 直接 KeyError 崩栈（不可读报错）。fail-loud 不变，只换成人话。
        raise ValueError("绑定输入形态不匹配：prepare_regression 消费 issueIds（Issue 复验）或 "
                         "supplementBreakpoints（断点补测）manifest；平台首测（batchId）走 generate_cases")
    if manifest is not None:
        if issue_ids and set(issue_ids) != set(manifest["issueIds"]):
            raise ValueError("--issue-ids 与绑定输入 issueIds 不一致；复验范围以绑定输入为准，同传须完全一致")
        requested = set(manifest["issueIds"])
    else:
        if not issue_ids:
            raise ValueError("无绑定输入时必须提供 --issue-ids")
        requested = set(issue_ids)
    if not requested:
        raise ValueError("至少指定一个 Issue ID")
    candidates, found = {}, set()
    failed_ids, unresolved = set(), []
    case_issues = {}
    for path in sorted((source / "cases").glob("*/case.json")):
        case = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(case, dict):
            raise ValueError(f"Case 必须是 JSON 对象: {path}")
        if case.get("healthEvidenceSet") or case.get("category") in ("health", "ux-health") or path.parent.name.startswith("HEALTH-"):
            continue
        ids = case.get("issueIds") or []
        ids = [ids] if isinstance(ids, str) else ids
        if not isinstance(ids, list) or any(not isinstance(value, str) for value in ids):
            raise ValueError(f"issueIds 必须是字符串列表: {path}")
        if case.get("issueId"):
            if not isinstance(case["issueId"], str):
                raise ValueError(f"issueId 必须是字符串: {path}")
            ids = [*ids, case["issueId"]]
        matched = requested.intersection(ids)
        if matched:
            case_id = path.parent.name
            candidates[case_id] = case
            found.update(matched)
            case_issues[case_id] = set(ids)
            failed = _case_failed(path.parent)
            if failed is None:
                unresolved.append(case_id)
            elif failed:
                failed_ids.add(case_id)
    if requested - found:
        raise ValueError("原 run 未找到 Issue: " + ", ".join(sorted(requested - found)))
    # v2.5.7 复验半径：含判定失败用例的 Issue → 其全部用例（成员制）。
    # 修复是代码级改动，同 Issue 兄弟断点共用同一实现，须修复后真机重验而非
    # 账面沿用修复前旧证据；skip/blocked/结果未定兄弟一并进半径获得全新判定
    # （「不猜」纪律不变：不猜的是 verdict，选中是 Issue 成员制）。
    # 无 fail 用例的 Issue 不进半径，其用例复验须 --case-ids 显式指定。
    fail_issues = set()
    for case_id in failed_ids:
        fail_issues.update(case_issues[case_id])
    if case_ids:
        selected = list(dict.fromkeys(case_ids))
        unknown = sorted(set(selected) - set(candidates))
        if unknown:
            raise ValueError("原 run 未找到 Case 或其不属于所选 Issue: " + ", ".join(unknown))
        # v2.4.7 中性提示（v2.5.7 起触发面收窄到复验半径之外）：显式指定所属
        # Issue 全部无 fail 的用例——定向复验皆合法用途，不阻断；堵的是「pass
        # 证据疑点当修复触发」——SKILL 测试职责边界「pass 即终态」。半径内子集
        # 显式（含非 fail 兄弟）＝合法收窄，零提示。
        outside = sorted(cid for cid in selected if not case_issues[cid] & fail_issues)
        if outside:
            print("[regression] 提示：显式指定的复验用例含复验半径之外的用例（%s）——"
                  "所属 Issue 在源 run 无判定失败用例，请确认用途（修复影响面复验 / "
                  "skip 用例补测 / 用户指令定向复验）；纯 pass 证据不构成修复触发"
                  "（SKILL「pass 即终态」，v2.4.7；v2.5.7 起含 fail 用例的 Issue "
                  "其全部用例自动进半径）。"
                  % ", ".join(outside), file=sys.stderr)
    else:
        selected = sorted(cid for cid in candidates if case_issues[cid] & fail_issues)
        if not selected:
            detail = ("；结果未定: " + ", ".join(sorted(unresolved))) if unresolved else ""
            raise ValueError("所选 Issue 在原 run 中没有判定失败的用例；复验无 fail 的 Issue 的用例请用 --case-ids 显式指定" + detail)
    excluded = sorted(set(candidates) - set(selected) - set(unresolved))
    # v2.4.1 修 4：弃 stage+rename 整目录改名（首战实测 Windows 对预创建 run 根间歇 WinError 5，
    # 且失败时 workflow-input 已搬入 stage、被 finally 清理连带销毁——manifest 被毁只能手工重建）。
    # 全部校验与选择完成后在 output 内直接展开；重入根先清掉仅剩的旧产物再整备。
    if output.exists():
        for name in ("cases", "scripts", "02-test-cases.json", "regression.json",
                     "coverage-requirements.json", "regression-source.json",
                     "device-registry.json"):
            leftover = output / name
            if leftover.is_dir():
                shutil.rmtree(leftover)
            elif leftover.exists():
                leftover.unlink()
    output.mkdir(parents=True, exist_ok=True)
    for case_id in selected:
        path = output / "cases" / case_id / "case.json"
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(candidates[case_id], ensure_ascii=False, indent=2), encoding="utf-8")
    scripts = source / "scripts"
    if scripts.is_dir():
        shutil.copytree(scripts, output / "scripts", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    payload = dict(adaptTestCases=[candidates[case_id] for case_id in selected], uxHealthTestCases=[])
    if manifest is not None:
        payload["testInput"] = {"source": "manifest", "issueIds": list(manifest["issueIds"]),
                                "isHealth": manifest["isHealth"]}
    (output / "02-test-cases.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    # v2.4.1 修 3：回归清单改产读取器契约 regression.json（onemulti.regression/v1），
    # regression-source.json 停写（首战读取器只认前者，旧 snake_case 清单系人工派生补写）。
    (output / "regression.json").write_text(json.dumps(dict(
        schema="onemulti.regression/v1", mode="regression",
        sourceRun=str(source), issueIds=sorted(requested), caseIds=selected,
        manifest=manifest is not None), ensure_ascii=False, indent=2), encoding="utf-8")
    # v2.4.1 修 1 配套：读取器按 sourceRun 逐 run 解析 coverage-requirements.json，回归 run
    # 自身行的 verificationRefs 溯源需要本 run 下的清单；源 run 有则原样带入（全量投影必为超集）。
    requirements_doc = source / "coverage-requirements.json"
    if requirements_doc.is_file():
        shutil.copy2(requirements_doc, output / "coverage-requirements.json")
    # v2.5.5：SKILL 阶段 2 硬纪律要求采证脚本接线「本 run 目录的 device-registry.json」——
    # 首轮 run 由生成器产出，回归 run 此前缺失，折叠/三折设备静默回退默认开合词表
    # （XT2 曾落 M右 弃用面致页面不可达、锚点超时，2026-11-20 实证）。副本取源 run 而非
    # 仓库表：SN 级 per_device 注入只存在于 run 副本（仓库表只有机型键），拷仓库表丢 SN
    # 标定；快照滞后为有意取舍（回归=复现源 run 环境，换设备走既有重绑纪律重跑生成）。
    registry_doc = source / "device-registry.json"
    registry_copied = False
    if registry_doc.is_file():
        try:
            json.loads(registry_doc.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as exc:
            print("[regression] 警告：源 run 的 device-registry.json 不可解析（%s），跳过拷贝；"
                  "采证前请把 device_registry_path 指向有效注册表（源 run 外的补录副本或"
                  "仓库 references/device-registry.json），否则软件开合回退默认命令。"
                  % exc, file=sys.stderr)
        else:
            shutil.copy2(registry_doc, output / "device-registry.json")
            registry_copied = True
    else:
        print("[regression] 警告：源 run 无 device-registry.json，回归 run 缺少注册表副本；"
              "采证前请把 device_registry_path 指向有效注册表（源 run 外的补录副本或"
              "仓库 references/device-registry.json），否则软件开合回退默认命令"
              "（XT2 会落 M右 弃用面，2026-11-20 实证）。", file=sys.stderr)
    return dict(output=str(output), cases=len(selected), case_ids=selected,
                excluded_case_ids=excluded, unresolved_case_ids=sorted(unresolved),
                manifest=manifest is not None,
                isHealth=manifest["isHealth"] if manifest is not None else None,
                warnings=warnings,
                registryCopied=registry_copied,
                scripts_available=any(p.is_file() for p in (output / "scripts").rglob("*") if p.suffix in (".py", ".ps1", ".sh", ".cmd", ".bat", ".js", ".mjs")),
                executed=False)


def _derive_batch(source):
    """v2.5.8 默认根名批次段：源 run compilation-source.json 的 selectedIssues.batchId
    唯一即该批次；多批/不可推导/段不合规回落 multi（方案1 配套规则：跨多批写 multi，
    不做语义校验）。批次进名不说谎——推导不出宁可 multi。"""
    try:
        doc = json.loads((Path(source) / "compilation-source.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return "multi"
    issues = doc.get("selectedIssues") if isinstance(doc, dict) else None
    batches = {i.get("batchId") for i in issues or []
               if isinstance(i, dict) and isinstance(i.get("batchId"), str) and i["batchId"].strip()}
    if len(batches) != 1:
        return "multi"
    batch = next(iter(batches))
    return batch if re.fullmatch(r"[A-Za-z0-9]{1,16}", batch) else "multi"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--issue-ids", nargs="+",
                        help="无绑定输入时必传；绑定输入在场时免传，同传须与其 issueIds 完全一致")
    parser.add_argument("--case-ids", nargs="+",
                        help="显式指定复验 Case，须属于所选 Issue，绕过失败收窄")
    parser.add_argument("--supplement-breakpoints", nargs="+", metavar="BP",
                        help="v2.5.9 断点补测模式：补测 = 执行欠账的补跑（源 run skip/未定用例原名复用，"
                             "只补执行+判定；run 只含声明断点用例，其他断点零触碰）。与 test-input.json "
                             "supplementBreakpoints 同义，同传须完全一致；不接受 --issue-ids")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    # v2.5.8 run 根名闸门：prepare_regression 产物一律 Issue 复验形态
    # run-reval-<批次>-<ts>（run_naming 正典）。--output 未提供时按源 run 批次生成
    # 合规默认名；被拒即教（报错附期望形态与可抄样例），零写入退出（闸门先于一切写动作）。
    # v2.5.9 补测模式产物 = 第五形态 run-supp-<批次>-<断点段>-<ts>（断点段 = 声明断点
    # 排序相连）；断点段字符规则同批次段，CLI 侧先行校验（防闸门报错时通道语义已走偏）。
    # v2.5.13 补测轮产物 = 第六形态 run-supp-<批次>-<ts>（与断点补测同前缀、不带断点段；
    # 无默认名函数——补测轮只能经预创建 run 根触发，--output 必传）。
    supp_cli = None
    if args.supplement_breakpoints:
        supp_cli = sorted(set(args.supplement_breakpoints))
        bad = [bp for bp in supp_cli if not re.fullmatch(r"[A-Za-z0-9]{1,16}", bp)]
        if bad:
            parser.exit(1, "--supplement-breakpoints 断点段须为字母数字 1~16 位（与 run 命名断点段同规）："
                        + repr(bad) + "\n")
    if args.output is not None:
        # v2.5.13 补测轮硬门先于命名闸：isSupplementaryTest 在场而不正确时先报输入的
        # 具体原因（防根名报错盖住真因——本入口同时承载复验/断点补测/补测轮三形态）；
        # 合法补测 manifest 即期望第六形态 retest。无补测意图（键缺席或 false）零变化。
        supp_manifest, supp_reason = load_supplementary_test_input(args.output)
        if supp_reason is not None:
            parser.exit(1, "test-input.json（补测轮）不正确: " + supp_reason + "\n")
        # R0 判空先于命名闸（SKILL 规则要求调用方先看 issueIds、不建 run 不跑命令；此处
        # 命令层兜底——空 issueIds 若先报根名错会盖住真因）。话术走 stdout（Agent 原样
        # 回复用户）、原因行走 stderr、exit 4 零写入（预创建根留给调用方处置）。
        if supp_manifest is not None and not supp_manifest["issueIds"]:
            print(NOTHING_TO_RETEST_MESSAGE)
            print("补测轮 issueIds 为空列表（空 = 无需补测），不建 run", file=sys.stderr)
            raise SystemExit(NOTHING_TO_RETEST_EXIT)
        # v2.5.9 闸门形态从「实际轮次形态」推导，不只看 CLI：manifest-only supp（预创建
        # 根 supp manifest、无 CLI 同传）是 prepare 层支持的正路，闸门不得比它窄——否则
        # 正名 run-supp-* 根被当 reval 误拒、run-reval-* 根混入 supp 产物漏拦。probe 只读
        # （load_test_input 对缺失/不合法输入返回 (None, reason) 不抛不写），形态判定
        # 失败仍留给 prepare 的既有报错（闸门不抢语义校验职责）。v2.5.13 增补测轮：
        # 合法补测 manifest 即 retest（probe 不再跑——补测 manifest 已被上方硬门认领）。
        gate_form = "supp" if supp_cli else "reval"
        if supp_manifest is not None:
            gate_form = "retest"
        elif supp_cli is None:
            probe, _ = load_test_input(args.output)
            if probe is not None and probe.get("supplementBreakpoints") is not None:
                gate_form = "supp"
        gate_err = validate_run_name(args.output.name, gate_form)
        if gate_err is not None:
            parser.exit(1, gate_err + "\n")
        output = args.output
    elif supp_cli:
        output = args.run_dir.parent / supp_name(_derive_batch(args.run_dir), supp_cli)
    else:
        output = args.run_dir.parent / reval_name(_derive_batch(args.run_dir))
    try:
        result = prepare(args.run_dir, args.issue_ids, args.case_ids, output,
                         supplement_breakpoints=args.supplement_breakpoints)
    except NothingToRetest as exc:
        # R0/R3（先于 ValueError 捕获——NothingToRetest 是 Exception 子类，顺序颠倒
        # 会被 except (ValueError, OSError) 吞成 exit 1）：固定话术走 stdout（Agent 原样
        # 回复用户）、原因行走 stderr、exit 4 零写入。
        print(NOTHING_TO_RETEST_MESSAGE)
        print(str(exc), file=sys.stderr)
        raise SystemExit(NOTHING_TO_RETEST_EXIT)
    except (ValueError, OSError) as exc:
        parser.exit(1, str(exc) + "\n")
    if result["isHealth"] is not None:
        print("健康检查指令 isHealth={}".format(result["isHealth"]), file=sys.stderr)
        for warning in result["warnings"]:
            print(warning, file=sys.stderr)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
