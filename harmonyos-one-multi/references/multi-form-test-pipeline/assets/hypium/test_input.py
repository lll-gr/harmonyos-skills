"""按测试侧契约（onemulti.test-input/v1）探测并校验 run 级 test-input.json。

契约由测试侧定义并拥有：文件位于 <run>/workflow-input/test-input.json，
issueIds 为权威测试范围，decisions/routeMap 为相对工程根的文件地址，
isHealth 为可选布尔健康检查指令（v2.3.11：true=执行 UX检测，false/缺省=不执行）。
缺失或不正确一律视为没有——调用方走现状路，行为零变化。

v2.5.0 增设 UX 修复复验门（load_ux_test_input）：uxIssueIds 键在场即接管，
失败硬失败不回退（与 issue 模式回退语义相反，防 UX 复验静默跑成全量适配）。

v2.5.8 增平台首测形态：issueIds/uxIssueIds 均缺席而 batchId 在场——批次声明即
范围（decisions 中该批次全部 Issue），run 根名走 run-<批次>-<ts> 平台形态
（run_naming 正典；首测分治裁决：平台带批次号，裸会话不带）。issueIds 与
batchId 不得并存（一次一轮次）。

v2.5.9 增断点补测形态：issueIds/uxIssueIds/batchId 均缺席而 supplementBreakpoints
在场——断点声明即半径（prepare_regression supp 模式消费，generate_cases 不在补测轮
出现）；run 根名走 run-supp-<批次>-<断点段>-<ts> 第五形态。supplementBreakpoints 与
其余轮次键不得并存（一次一轮次）；补测形态 isHealth 缺省 true（其余形态 false）——
补测断点页面首次执行，UX-H 检测跟采证走不得静默关掉。

v2.5.13 增补测轮形态：isSupplementaryTest 键在场（恰为 true）即接管——账本驱动的
欠账补跑（workflow 未验证用例接续补验）：issueIds 键必须在场、允许空列表（空 =
无需补测，由消费端 R0 落实——不建 run 不跑命令）；decisions 必须指现行账本（任一
检查项带 breakpoint 键即断点标注副本，硬拒——副本 status 是标注时刻快照会过期，
按它圈半径会把已结论项当欠账）；isHealth 交接值即生效值（缺省 false、非布尔 false
+ 警告；有源/无源同规则，不依赖源 run，用户裁决 2026-11-28）。旧键 isRetest 一律
硬拒（已更名）。公开硬门 load_supplementary_test_input 供 generate_cases / prepare
main 预检：无补测意图（键缺席或 false）返回 (None, None) 行为零变化；在场而不正确
返回 reason，调用方拒绝启动。
"""
import json
import re
from pathlib import Path

SCHEMA_VERSION = "onemulti.test-input/v1"

# v2.5.13 补测轮 R0 固定话术与退出码（方案11）：issueIds 空 = 无需补测，不建 run
# 不跑命令；命令层兜底同款。话术走 stdout（Agent 原样回复用户），原因行走 stderr。
NOTHING_TO_RETEST_MESSAGE = "当前没有需要补测的内容，请您复核报告。"
NOTHING_TO_RETEST_EXIT = 4


def _load_platform_input(doc, run_dir):
    """v2.5.8 平台首测 manifest：batchId 批次声明 + decisions/routeMap 地址 + isHealth 可选布尔。

    范围 = decisions.issues 中 batchId == 声明批次的全部 Issue（非空）；batchId 段约束
    [A-Za-z0-9]{1,16} 与 run 命名正典批次段同规，load 期先行校验（防闸门报错时通道
    语义已走偏）。返回 (manifest | None, reason | None)，manifest 携 batchId /
    batchIssueIds / decisions / routeMap / isHealth（isHealthWarning 同 issue 门口径）。
    """
    batch = doc["batchId"].strip()
    if not re.fullmatch(r"[A-Za-z0-9]{1,16}", batch):
        return None, ("test-input.json batchId 须为字母数字 1~16 位（与 run 命名批次段同规）："
                      + repr(doc["batchId"]))
    project_root = Path(run_dir).parent.parent.parent
    resolved = {}
    for key in ("decisions", "routeMap"):
        ref = doc.get(key)
        if not isinstance(ref, str) or not ref.strip():
            return None, "test-input.json {} 地址缺失".format(key)
        resolved[key] = project_root / ref
        if not resolved[key].is_file():
            return None, "test-input.json {} 地址按工程根解析失败：{}".format(key, resolved[key])
    try:
        decisions = json.loads(resolved["decisions"].read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        return None, "test-input.json 指向的 decisions 文件无法解析：{}".format(exc)
    issues = decisions.get("issues") if isinstance(decisions, dict) else None
    if not isinstance(issues, list):
        return None, "test-input.json 指向的 decisions 文件缺少 issues 数组"
    batch_issues = [i.get("issueId") for i in issues
                    if isinstance(i, dict) and i.get("batchId") == batch
                    and isinstance(i.get("issueId"), str) and i.get("issueId").strip()]
    if not batch_issues:
        return None, "test-input.json batchId 批次在 decisions 中没有 Issue：" + batch
    # isHealth 同 issue 门口径：可选布尔；非布尔视为缺省（false）并携警告，不作废。
    is_health_raw = doc.get("isHealth")
    if is_health_raw is True or is_health_raw is False:
        is_health, warning = is_health_raw, None
    else:
        is_health = False
        warning = ("test-input.json isHealth 非布尔（{!r}），视为缺省：本 run 不执行健康检查"
                   .format(is_health_raw)) if "isHealth" in doc else None
    manifest = dict(batchId=batch, batchIssueIds=list(dict.fromkeys(batch_issues)),
                    decisions=resolved["decisions"], routeMap=resolved["routeMap"],
                    isHealth=is_health)
    if warning:
        manifest["isHealthWarning"] = warning
    return manifest, None


def _load_supplement_input(doc, run_dir):
    """v2.5.9 断点补测 manifest：supplementBreakpoints 断点声明（必填）+ decisions/routeMap 地址 + isHealth 可选。

    补测半径取自源 run 的 skip/未定用例（prepare_regression supp 模式按 supplementBreakpoints
    过滤），不在此门解析 Issue 清单——decisions/routeMap 仍按工程根解析并校验可解析
    （契约对称，携入 manifest 供溯源）。断点段约束 [A-Za-z0-9]{1,16} 与 run 命名断点段
    同规（run-supp-<批次>-<断点段>-<ts>）。
    isHealth 语义与 issue/platform 门不同（v2.5.9 裁决）：缺省 = true——补测断点页面
    将首次执行，UX-H 检测跟采证走、不得静默关掉；显式 false 合法（prepare 侧打 stderr
    警告留痕），非布尔视为缺省（true）并携警告。返回 (manifest | None, reason | None)，
    manifest 携 supplementBreakpoints（排序去重）/ decisions / routeMap / isHealth。
    """
    bps = doc.get("supplementBreakpoints")
    if (not isinstance(bps, list) or not bps
            or any(not isinstance(b, str) or not b.strip() for b in bps)):
        return None, "test-input.json supplementBreakpoints 缺失、为空或非字符串列表"
    cleaned = [b.strip() for b in bps]
    bad = [b for b in cleaned if not re.fullmatch(r"[A-Za-z0-9]{1,16}", b)]
    if bad:
        return None, ("test-input.json supplementBreakpoints 断点段须为字母数字 1~16 位（与 run 命名断点段同规）："
                      + repr(bad))
    if len(set(cleaned)) != len(cleaned):
        return None, "test-input.json supplementBreakpoints 不得重复"
    project_root = Path(run_dir).parent.parent.parent
    resolved = {}
    for key in ("decisions", "routeMap"):
        ref = doc.get(key)
        if not isinstance(ref, str) or not ref.strip():
            return None, "test-input.json {} 地址缺失".format(key)
        resolved[key] = project_root / ref
        if not resolved[key].is_file():
            return None, "test-input.json {} 地址按工程根解析失败：{}".format(key, resolved[key])
    try:
        decisions = json.loads(resolved["decisions"].read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        return None, "test-input.json 指向的 decisions 文件无法解析：{}".format(exc)
    issues = decisions.get("issues") if isinstance(decisions, dict) else None
    if not isinstance(issues, list):
        return None, "test-input.json 指向的 decisions 文件缺少 issues 数组"
    # v2.5.9 isHealth 缺省 true（补测 UX 覆盖防线；与 issue/platform 门 false 缺省相异）
    is_health_raw = doc.get("isHealth")
    if is_health_raw is True or is_health_raw is False:
        is_health, warning = is_health_raw, None
    else:
        is_health = True
        warning = ("test-input.json isHealth 非布尔（{!r}），视为缺省：本补测轮执行健康检查"
                   .format(is_health_raw)) if "isHealth" in doc else None
    manifest = dict(supplementBreakpoints=sorted(set(cleaned)), decisions=resolved["decisions"],
                    routeMap=resolved["routeMap"], isHealth=is_health)
    if warning:
        manifest["isHealthWarning"] = warning
    return manifest, None


def _load_supplementary_test(doc, run_dir):
    """v2.5.13 补测轮 manifest：isSupplementaryTest=true + issueIds（可空 = 无需补测）+ decisions/routeMap 地址。

    补测分两路（有源/无源由调用方按源 run 定位判定，半径一律取本 manifest 上游交接）：
    有源（源 run 可定位）→ prepare_regression 补测模式（复用源 run 用例与 scripts）；
    无源（曾跳过多模态、无业务 run）→ generate_cases 实例化（内存标注现行账本，范围
    Issue 全部检查项）。硬校验：isSupplementaryTest 恰为 true；与 batchId/uxIssueIds/
    supplementBreakpoints 互斥（一次一轮次）；issueIds 键必须在场、元素非空字符串
    不重复、**允许空列表**（空 = 无需补测，由消费端 R0 落实——不建 run 不跑命令）；
    decisions/routeMap 按工程根解析到真实文件；**decisions 指向断点标注副本即硬拒**——
    现行账本（workflow ledger.py 允许键）的检查项不带 breakpoint 键，带该键 =
    annotate_decisions 产物，其 status 只是标注时刻快照（会过期），按它圈半径会把
    已结论项当欠账、多跑用例；issueIds 都能在账本 issues 里找到。isHealth 交接值即
    生效值（用户裁决 2026-11-28：缺省 false、非布尔 false + isHealthWarning——不依赖
    源 run，有源/无源同规则）。返回 (manifest | None, reason | None)，manifest 携
    isSupplementaryTest=True / issueIds / decisions / routeMap / isHealth（生效布尔）。
    """
    if doc.get("isSupplementaryTest") is not True:
        return None, ("test-input.json isSupplementaryTest 须为布尔 true（补测轮交接）："
                      + repr(doc.get("isSupplementaryTest")))
    conflicts = [k for k in ("batchId", "uxIssueIds", "supplementBreakpoints") if k in doc]
    if conflicts:
        return None, ("test-input.json 不得同时携带 isSupplementaryTest 与 "
                      + "/".join(conflicts) + "（一次一轮次：补测轮用 isSupplementaryTest）")
    if "issueIds" not in doc:
        return None, "test-input.json 补测轮必须携带 issueIds 键（允许空列表 = 无需补测）"
    issue_ids = doc["issueIds"]
    if (not isinstance(issue_ids, list)
            or any(not isinstance(x, str) or not x.strip() for x in issue_ids)
            or len(set(issue_ids)) != len(issue_ids)):
        return None, "test-input.json issueIds 须为不重复的字符串列表（补测轮允许空列表）"
    project_root = Path(run_dir).parent.parent.parent
    resolved = {}
    for key in ("decisions", "routeMap"):
        ref = doc.get(key)
        if not isinstance(ref, str) or not ref.strip():
            return None, "test-input.json {} 地址缺失".format(key)
        resolved[key] = project_root / ref
        if not resolved[key].is_file():
            return None, "test-input.json {} 地址按工程根解析失败：{}".format(key, resolved[key])
    try:
        decisions = json.loads(resolved["decisions"].read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        return None, "test-input.json 指向的 decisions 文件无法解析：{}".format(exc)
    issues = decisions.get("issues") if isinstance(decisions, dict) else None
    if not isinstance(issues, list):
        return None, "test-input.json 指向的 decisions 文件缺少 issues 数组"
    # 副本硬拒（v2.5.13）：现行账本的检查项不带 breakpoint 键；带该键 = 断点标注副本
    # （annotate_decisions 产物，status 会过期——实测 B04 副本 27 条 not_verified vs
    # 现行账本 0 条）。机械拒绝，不猜「副本恰好还新鲜」。
    for issue in issues:
        for item in (issue.get("verification") if isinstance(issue, dict) else None) or []:
            if isinstance(item, dict) and "breakpoint" in item:
                return None, ("test-input.json decisions 指向断点标注副本（检查项带 breakpoint 键），"
                              "不是现行账本；补测半径按账本检查项 status 圈定，"
                              "请改指 .onemulti/decisions.json")
    known = {i.get("issueId") for i in issues if isinstance(i, dict)}
    unknown = sorted(x for x in issue_ids if x not in known)
    if unknown:
        return None, "test-input.json issueIds 在 decisions 文件中找不到：" + ", ".join(unknown)
    # isHealth：交接值即生效值（v2.5.13 裁决 2026-11-28：不依赖源 run，有源/无源同规则）；
    # 句式同 issue/platform 门——缺省 false；非布尔视为缺省并携警告，不作废。
    is_health_raw = doc.get("isHealth")
    if is_health_raw is True or is_health_raw is False:
        is_health, warning = is_health_raw, None
    else:
        is_health = False
        warning = ("test-input.json isHealth 非布尔（{!r}），视为缺省：本补测轮不执行 UX检测"
                   .format(is_health_raw)) if "isHealth" in doc else None
    manifest = dict(isSupplementaryTest=True, issueIds=list(issue_ids),
                    decisions=resolved["decisions"], routeMap=resolved["routeMap"],
                    isHealth=is_health)
    if warning:
        manifest["isHealthWarning"] = warning
    return manifest, None


def load_test_input(run_dir):
    """返回 (manifest | None, reason | None)；reason 仅在文件在场但不正确时给出。

    合法 manifest 满足：schema_version 认识；issueIds 非空不重复且全是字符串；
    decisions/routeMap 地址按工程根（run 位于 <工程>/.onemulti/output/ 下）解析到真实文件；
    issueIds 都能在 decisions 文件的 issues 里找到。任一不满足即不正确。
    isHealth 可选布尔（v2.3.11）不在此列：非布尔不构成不正确——视为缺省（false），
    返回的 manifest 恒携带 isHealth 生效布尔，非布尔原值时另携 isHealthWarning 警告。
    v2.5.8 平台首测形态：issueIds/uxIssueIds 均缺席而 batchId 在场时，manifest 改携
    batchId/batchIssueIds（范围 = decisions 中该批次全部 Issue），其余校验同款；
    issueIds 与 batchId 并存即不正确（一次一轮次）。
    v2.5.9 断点补测形态：issueIds/uxIssueIds/batchId 均缺席而 supplementBreakpoints 在场
    时走补测门（半径 = 源 run skip/未定用例 × 断点声明，prepare_regression 消费）；
    supplementBreakpoints 与其余三轮次键并存即不正确（一次一轮次）。isHealth 在补测
    形态缺省 true（其余形态缺省 false）。
    v2.5.13 补测轮形态：isRetest 键在场即不正确（旧键已更名为 isSupplementaryTest，
    请更新交接）；isSupplementaryTest 键在场且非 false 即转交补测轮门（isSupplementaryTest
    非布尔 true → 不正确；与 batchId/uxIssueIds/supplementBreakpoints 并存 → 不正确；
    issueIds 允许空列表 = 无需补测，由消费端 R0 落实）。false = 显式声明非补测，归既有门处置。
    """
    path = Path(run_dir) / "workflow-input" / "test-input.json"
    if not path.is_file():
        return None, None
    try:
        doc = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        return None, "test-input.json 无法解析：{}".format(exc)
    if not isinstance(doc, dict) or doc.get("schema_version") != SCHEMA_VERSION:
        return None, "test-input.json schema_version 缺失或不认识"
    # v2.5.13 补测轮（isSupplementaryTest）：旧键 isRetest 一律硬拒——补测轮交接键即轮次
    # 声明，名字错了不能猜（防 workflow 用旧名交接时静默落回既有轮次跑错）；新键在场且
    # 非 false 即转交补测轮核心校验（false = 显式声明非补测，归既有门处置，行为零变化）。
    if "isRetest" in doc:
        return None, "test-input.json 携带旧键 isRetest（已更名为 isSupplementaryTest），请更新交接后再试"
    if "isSupplementaryTest" in doc and doc["isSupplementaryTest"] is not False:
        return _load_supplementary_test(doc, run_dir)
    # v2.5.9 一次一轮次：supplementBreakpoints（断点补测）与 issueIds/uxIssueIds/batchId
    # 不得并存——补测是第三种复验形态，与其余轮次键互斥。
    if "supplementBreakpoints" in doc:
        conflicts = [k for k in ("issueIds", "uxIssueIds", "batchId") if k in doc]
        if conflicts:
            return None, ("test-input.json 不得同时携带 supplementBreakpoints 与 "
                          + "/".join(conflicts) + "（一次一轮次：补测用 supplementBreakpoints）")
    issue_ids = doc.get("issueIds")
    if issue_ids is None:
        # v2.5.8 平台首测形态：无 issueIds/uxIssueIds 而 batchId 在场——批次声明即范围；
        # 沿用本门「缺失或不正确一律视为没有」回退语义（不正确 → 调用方走现状路）。
        if "uxIssueIds" not in doc and isinstance(doc.get("batchId"), str) and doc["batchId"].strip():
            return _load_platform_input(doc, run_dir)
        # v2.5.9 断点补测形态：三轮次键均缺席而 supplementBreakpoints 在场——断点声明
        # 即半径（互斥已在上方预检拒绝，此处仅剩本门自身校验）。
        if ("uxIssueIds" not in doc and "batchId" not in doc
                and "supplementBreakpoints" in doc):
            return _load_supplement_input(doc, run_dir)
        return None, "test-input.json issueIds 缺失、为空或重复"
    if "batchId" in doc:
        # 一次一轮次：issueIds（Issue 复验）与 batchId（平台首测）不得并存。
        return None, "test-input.json 不得同时携带 issueIds 与 batchId（一次一轮次：复验用 issueIds，平台首测用 batchId）"
    if (not isinstance(issue_ids, list) or not issue_ids
            or any(not isinstance(x, str) or not x.strip() for x in issue_ids)
            or len(set(issue_ids)) != len(issue_ids)):
        return None, "test-input.json issueIds 缺失、为空或重复"
    project_root = Path(run_dir).parent.parent.parent
    resolved = {}
    for key in ("decisions", "routeMap"):
        ref = doc.get(key)
        if not isinstance(ref, str) or not ref.strip():
            return None, "test-input.json {} 地址缺失".format(key)
        resolved[key] = project_root / ref
        if not resolved[key].is_file():
            return None, "test-input.json {} 地址按工程根解析失败：{}".format(key, resolved[key])
    try:
        decisions = json.loads(resolved["decisions"].read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        return None, "test-input.json 指向的 decisions 文件无法解析：{}".format(exc)
    issues = decisions.get("issues") if isinstance(decisions, dict) else None
    if not isinstance(issues, list):
        return None, "test-input.json 指向的 decisions 文件缺少 issues 数组"
    known = {i.get("issueId") for i in issues if isinstance(i, dict)}
    unknown = sorted(x for x in issue_ids if x not in known)
    if unknown:
        return None, "test-input.json issueIds 在 decisions 文件中找不到：" + ", ".join(unknown)
    # v2.3.11 isHealth：可选布尔健康检查指令；非布尔视为缺省（false）并携警告，
    # 不触发 manifest 作废（issueIds 范围锁定不受影响）。
    is_health_raw = doc.get("isHealth")
    if is_health_raw is True or is_health_raw is False:
        is_health, warning = is_health_raw, None
    else:
        is_health = False
        warning = ("test-input.json isHealth 非布尔（{!r}），视为缺省：本 run 不执行健康检查"
                   .format(is_health_raw)) if "isHealth" in doc else None
    manifest = dict(issueIds=list(issue_ids), decisions=resolved["decisions"],
                    routeMap=resolved["routeMap"], isHealth=is_health)
    if warning:
        manifest["isHealthWarning"] = warning
    return manifest, None


def load_ux_test_input(run_dir):
    """v2.5.0 UX 修复复验输入门：schema 正确且 uxIssueIds 在场才接管，失败硬失败、不回退。

    与 issue 模式（load_test_input）的「缺失或不正确一律视为没有」回退语义相反：
    test-input.json schema 正确且携带 uxIssueIds 键即进入本门——此后任何不正确都
    返回 (None, reason)，调用方必须拒绝启动，不得走 CLI 现状路（UX 复验若回退全量
    适配 = 静默跑错轮次，且复验轮本就无 ADAPT 用例可跑）。文件缺失、不可解析、
    schema 不认识或不含 uxIssueIds 键返回 (None, None)——无法判定 UX 意图的文档
    归 issue 门处置（不可解析/schema 错在 issue 门同样是回退语义），行为零变化。

    硬校验（契约 = workflow references/verification-ux.md「UX 修复验证的输入契约」）：
    issueIds/isHealth 必须缺席（互斥，UX 复验以 uxIssueIds 为准）；uxIssueIds 非空
    不重复且全是字符串；decisions/routeMap 地址按工程根解析到真实文件；uxIssueIds
    都能在 decisions 的 uxIssues 里找到；命中条目 batchId 唯一且为非空字符串（UX 复验
    按单批次进行——workflow begin --ux-repair 以批次为单位登记，跨批次复验会把别批
    页面洗进本轮验证结果）。
    """
    path = Path(run_dir) / "workflow-input" / "test-input.json"
    if not path.is_file():
        return None, None
    try:
        doc = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None, None  # 无法判定 UX 意图——归 issue 门（其回退语义不变）
    if not isinstance(doc, dict) or doc.get("schema_version") != SCHEMA_VERSION:
        return None, None
    if "uxIssueIds" not in doc:
        return None, None
    # 互斥：issueIds / isHealth / batchId / supplementBreakpoints 必须缺席（workflow 契约
    # 「缺失即关闭，不以其他字段推断」；v2.5.8 batchId、v2.5.9 supplementBreakpoints 相继
    # 入互斥清单——一次一轮次，UX 复验以 uxIssueIds 为准；v2.5.13 补测轮两键
    # isSupplementaryTest / isRetest 续入——补测轮交接键同样是一次一轮次的轮次声明）
    for key in ("issueIds", "isHealth", "batchId", "supplementBreakpoints",
                "isSupplementaryTest", "isRetest"):
        if key in doc:
            return None, "UX 复验输入不得携带 {}（以 uxIssueIds 为准）".format(key)
    ids = doc.get("uxIssueIds")
    if (not isinstance(ids, list) or not ids
            or any(not isinstance(x, str) or not x.strip() for x in ids)
            or len(set(ids)) != len(ids)):
        return None, "uxIssueIds 缺失、为空或重复"
    project_root = Path(run_dir).parent.parent.parent
    resolved = {}
    for key in ("decisions", "routeMap"):
        ref = doc.get(key)
        if not isinstance(ref, str) or not ref.strip():
            return None, "test-input.json {} 地址缺失".format(key)
        resolved[key] = project_root / ref
        if not resolved[key].is_file():
            return None, "test-input.json {} 地址按工程根解析失败：{}".format(key, resolved[key])
    try:
        decisions = json.loads(resolved["decisions"].read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        return None, "test-input.json 指向的 decisions 文件无法解析：{}".format(exc)
    ux = decisions.get("uxIssues") if isinstance(decisions, dict) else None
    if not isinstance(ux, list):
        return None, "test-input.json 指向的 decisions 文件缺少 uxIssues 数组"
    known = {}
    for entry in ux:
        if isinstance(entry, dict) and isinstance(entry.get("issueId"), str):
            known[entry["issueId"]] = entry
    unknown = sorted(x for x in ids if x not in known)
    if unknown:
        return None, "uxIssueIds 在 uxIssues 中找不到：" + ", ".join(unknown)
    # 单批次校验（review F6）：命中条目 batchId 必须唯一且为非空字符串——
    # workflow begin --ux-repair 按批次登记，跨批次复验会把别批页面洗进本轮验证结果。
    batches = {e.get("batchId") for e in (known[x] for x in ids)}
    if len(batches) != 1 or not all(isinstance(b, str) and b.strip() for b in batches):
        return None, "uxIssueIds 跨批次或缺少有效 batchId（{}）——UX 复验按单批次进行".format(
            ", ".join(sorted(repr(b) for b in batches)))
    return dict(uxIssueIds=list(ids), batchId=next(iter(batches)),
                decisions=resolved["decisions"], routeMap=resolved["routeMap"]), None


def load_supplementary_test_input(run_dir):
    """v2.5.13 补测轮公开硬门：isSupplementaryTest 在场才接管（供 generate_cases / prepare main 预检）。

    语义同 UX 门（load_ux_test_input）：文件缺失、不可解析、schema 不认识、
    isSupplementaryTest 键不在场或为 false（显式声明非补测）返回 (None, None)——无补测
    意图的文档归既有门处置，行为零变化；键在场而不正确返回 (None, reason)，调用方必须
    拒绝启动，不得回退 CLI 现状路（补测轮回退全量适配/全批重生成 = 静默跑错轮次）。
    有源/无源由调用方按源 run 定位判定：有源走 prepare_regression --run-dir <源run>，
    无源（无业务 run）走 generate_cases 实例化（补测轮无源路）。旧键 isRetest 在场即
    reason（已更名）——workflow 用旧名交接时此门先给出人话，防静默落错通道。
    """
    path = Path(run_dir) / "workflow-input" / "test-input.json"
    if not path.is_file():
        return None, None
    try:
        doc = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None, None  # 无法判定补测意图——归既有门处置（回退语义不变）
    if not isinstance(doc, dict) or doc.get("schema_version") != SCHEMA_VERSION:
        return None, None
    if "isRetest" in doc:
        return None, "test-input.json 携带旧键 isRetest（已更名为 isSupplementaryTest），请更新交接后再试"
    if "isSupplementaryTest" not in doc or doc["isSupplementaryTest"] is False:
        return None, None
    return _load_supplementary_test(doc, run_dir)
