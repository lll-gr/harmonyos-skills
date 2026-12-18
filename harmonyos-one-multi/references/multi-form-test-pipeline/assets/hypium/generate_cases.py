"""确定性生成 Adapt Cases；不生成执行计划、不操作应用、不调用模型。"""
import argparse
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

if __package__:
    from .device_capabilities import DEFAULT_REGISTRY, probe, preferred_devices, form_breakpoints, resolve
    from .issue_coverage import allocate, validate_cases
    from .annotate_decisions import annotate
    from .test_input import (load_test_input, load_ux_test_input, load_supplementary_test_input,
                             NOTHING_TO_RETEST_MESSAGE, NOTHING_TO_RETEST_EXIT)
    from .run_naming import validate_run_name
else:
    from device_capabilities import DEFAULT_REGISTRY, probe, preferred_devices, form_breakpoints, resolve
    from issue_coverage import allocate, validate_cases
    from annotate_decisions import annotate
    from test_input import (load_test_input, load_ux_test_input, load_supplementary_test_input,
                            NOTHING_TO_RETEST_MESSAGE, NOTHING_TO_RETEST_EXIT)
    from run_naming import validate_run_name



def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(name + " 必须为非空字符串")
    return value


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]


# v2.5.2 C：workflow 读取器 checkKey 公式快照——test_backend.verification_key（harmonyos
# workflow 定型代码）= 全长 sha256(json.dumps({"checkId","check","routeId","targetPage"},
# sort_keys=True, ensure_ascii=False))。与上方 12 位截断 digest 是两把钥匙：内部
# checkKey（digest([rid, checkId, check])）用于 detectionItems itemId 与覆盖计划，
# 读取器 checkKey 用于回写关联（pipeline_sync 按 checkKey == identity 匹配 targets）——
# 输入与长度均不同，不得复用。上游公式若变，test_page_identity_binding 公式快照钉先红。
def verification_check_key(check_id, check_text, route_id, target_page):
    return hashlib.sha256(json.dumps({"checkId": check_id, "check": check_text,
                                      "routeId": route_id, "targetPage": target_page},
                                     sort_keys=True, ensure_ascii=False).encode()).hexdigest()


SCROLL_CONTEXT_NOTE = "判定口径：页面可滚动时，处于视口边缘、滚动后即可完整可见的截断不算缺陷；仅当控件容器内部发生裁切（滚动无法恢复内容）时视为缺陷"
SCROLL_CONTEXT_TRIGGERS = ("完整", "截断")


def with_scroll_context(prompt):
    """v2.4.1 修 8：截断/完整性检查追加滚动判定口径，与 UX-H-06 滚动边缘语义对齐——
    首战 UI-002 曾因首屏视口底边把可滚动内容误判为截断（多烧一轮返工）。
    仅改判定 prompt；checkKey/expected_result 由原文计算，既有指纹与 caseId 不受影响。"""
    if any(word in prompt for word in SCROLL_CONTEXT_TRIGGERS):
        return prompt + "（" + SCROLL_CONTEXT_NOTE + "）"
    return prompt


def fallback_plans(issue):
    """无验证计划时，从形态范围及问题/修复描述构造检查，不预先判定通过。"""
    forms=issue.get('targetForms')
    if not isinstance(forms,list) or not forms or any(not isinstance(f,str) or f not in ('phone','foldable','tablet') for f in forms):
        raise ValueError(issue['issueId']+' 缺少有效 targetForms 测试范围')
    descriptions=[]
    for field,label in (('problem','原始问题'),('proposal','修复目标'),('expected_result','预期结果'),('expectedResult','预期结果')):
        value=issue.get(field)
        if value is None:
            continue
        if not isinstance(value,str):
            raise ValueError('回退检查的 '+field+' 必须为文本')
        if value.strip():
            descriptions.append(label+'：'+value.strip())
    if not descriptions:
        raise ValueError(issue['issueId']+' 缺少问题描述或修复目标，无法生成检查内容')
    check='根据以下原始要求检查修复是否正确，不预设通过。'+'；'.join(descriptions)
    shared={key:deepcopy(issue[key]) for key in ('breakpoint','breakpoints','orientation','foldState','deviceConstraint','entryTiming','sequenceId','sequenceOrder','verifyStates','routeId') if key in issue}
    return [dict(shared,form=form,check=check) for form in dict.fromkeys(forms)]


DECLARATION_FOLD_STATES = ("folded", "expanded", "unfolded", "full")


def validate_declarations(plan, raw_form, form_points, composites, location):
    """断点/姿态声明自洽校验（设备无关；只拦逻辑矛盾，物理组合留给执行期 matches 判定）。"""
    scope = composites[raw_form]["breakpoints"] if raw_form in composites else form_points[raw_form]
    base_form = composites[raw_form]["form"] if raw_form in composites else raw_form
    direct = plan.get("breakpoint")
    candidates = plan.get("breakpoints")
    fold_state = plan.get("foldState")
    orientation = plan.get("orientation")
    if direct is not None and not isinstance(direct, str):
        raise ValueError(location + ".breakpoint 必须为字符串")
    if candidates is not None and (not isinstance(candidates, list) or not candidates
                                   or any(not isinstance(bp, str) or not bp for bp in candidates)):
        raise ValueError(location + ".breakpoints 必须为非空字符串数组")
    if isinstance(candidates, list) and len(set(candidates)) != len(candidates):
        raise ValueError(location + ".breakpoints 不得重复")
    if direct is not None and candidates is not None:
        raise ValueError(location + "：breakpoint 与 breakpoints 互斥，仅可声明其一")
    if fold_state is not None and fold_state not in DECLARATION_FOLD_STATES:
        raise ValueError(location + ".foldState 值域为 folded/expanded/unfolded/full")
    if orientation is not None and orientation not in ("portrait", "landscape"):
        raise ValueError(location + ".orientation 值域为 portrait/landscape")
    if fold_state is not None and base_form != "foldable":
        raise ValueError(location + "：" + raw_form + " 不支持 foldState 声明（仅折叠形态可声明姿态）")
    fold_kind = plan.get("foldKind")
    if fold_kind is not None and fold_kind not in ("trifold", "wide"):
        raise ValueError(location + ".foldKind 值域为 trifold/wide（普通折叠不声明）")
    if fold_kind is not None and base_form != "foldable":
        raise ValueError(location + "：" + raw_form + " 不支持 foldKind 声明（仅折叠形态可声明家族）")
    terms = plan.get("breakpointTerms")
    if terms is not None and (not isinstance(terms, list) or not terms
                              or any(not isinstance(term, str) or not term.strip() for term in terms)):
        raise ValueError(location + ".breakpointTerms 必须为非空字符串数组")
    declared = [direct] if direct is not None else (candidates if candidates is not None else [])
    for bp in declared:
        if bp not in scope:
            raise ValueError(location + "：断点 " + bp + " 不在 " + raw_form + " 的断点范围（"
                             + "/".join(scope) + "）内；请核对文案断点或调整 form")
    if fold_state == "folded" and any(bp != "sm" for bp in declared):
        raise ValueError(location + "：folded 姿态与断点 "
                         + "/".join(bp for bp in declared if bp != "sm") + " 矛盾（折叠态仅可达 sm）")


def expand_declared_breakpoints(form, plan):
    """家族态表（v2.3.2）：声明 × form → [(断点, 姿态约束)]；零设备/registry 依赖（v2 核心）。

    优先级：M1 直译（breakpoint/breakpoints，姿态声明仍透传为约束）> 家族态表 > 形态默认档。
    统一模型：默认 = 该形态/家族在该方向的最大可达档——phone sm / tablet lg / 普通折叠 md /
    阔折叠·三折叠按方向 md/lg（竖屏在任何折叠设备上无 lg 物理态，竖格一律 md）。
    foldKind 为声明侧家族提示（annotate R4 文本探测；上游无该字段），只参与推导、不写入
    target 约束——派生出的 (断点, foldState, orientation) 组合已唯一指向对应设备态。
    unfolded 为宽集合声明词，永不写入 target 约束（设备 states 无该值，单值比较恒 false）。
    普通/阔折叠的 full 物理同态、归并展开系；三折叠 expanded=双屏档（横竖 md），
    与未声明态（竖 md/横 lg/未指 lg）分行。
    """
    orientation = plan.get("orientation")
    fold_state = plan.get("foldState")
    fold_kind = plan.get("foldKind")
    posture = {"orientation": orientation} if orientation else {}
    if fold_state and fold_state != "unfolded":
        posture["foldState"] = fold_state
    if "breakpoint" in plan or "breakpoints" in plan:  # M1：直译定断点，姿态声明仍透传为约束
        direct = [plan["breakpoint"]] if "breakpoint" in plan else list(plan["breakpoints"])
        return [(bp, dict(posture)) for bp in direct]
    if form == "phone":
        return [("sm", dict(posture))]  # 任意姿态/方向声明 → sm
    if form == "tablet":
        if orientation == "portrait":
            return [("md", dict(posture))]
        return [("lg", dict(posture))]  # 横屏或未指方向 = 最大可达档
    if fold_state == "folded":
        return [("sm", dict(posture))]  # 任意家族折叠态（外屏）
    if fold_kind == "trifold":
        if fold_state == "full":  # 全展：竖 md / 横 lg / 未指 lg
            if orientation == "portrait":
                return [("md", dict(posture))]
            return [("lg", dict(posture))]
        if fold_state in ("expanded", "unfolded"):  # 双屏：横竖 md
            return [("md", dict(posture))]
        if orientation == "portrait":  # 未声明态：竖 md / 横 lg / 未指 lg（最大可达档）
            return [("md", dict(posture))]
        return [("lg", dict(posture))]
    if fold_kind == "wide":
        # 内屏（展开系）与未声明态同行：竖 md / 横 lg / 未指 lg；full 物理同态归并
        if orientation == "portrait":
            return [("md", dict(posture))]
        return [("lg", dict(posture))]
    # 普通折叠（未声明家族）：展开系与未声明态横竖一律 md；full/unfolded 归并展开系
    return [("md", dict(posture))]



def validate_inputs(decisions, route_map, registry, issue_ids=None):
    """不探测设备、不写文件；校验 schema 门（v4）、所选 Issue 的 pages/检查定义和所有路由引用。"""
    if not isinstance(decisions, dict) or not isinstance(route_map, dict):
        raise ValueError("decisions.json 与 route-map.json 顶层必须为对象")
    if decisions.get("schemaVersion") != 4:
        raise ValueError("decisions.json schemaVersion 必须为 4（当前值：{!r}）；"
                         "v4 起 Issue 层 page/affectedPages 删除、改用必填 pages 数组，不兼容旧版本".format(
                             decisions.get("schemaVersion")))
    if not isinstance(decisions.get("issues"), list) or not decisions["issues"]:
        raise ValueError("decisions.issues 必须为非空数组")
    if any(not isinstance(i, dict) for i in decisions["issues"]):
        raise ValueError("issues 条目必须为对象")
    issues = {text(i.get("issueId"), "issueId"): i for i in decisions["issues"]}
    if len(issues) != len(decisions["issues"]):
        raise ValueError("issueId 重复")
    selected = list(issues) if issue_ids is None else issue_ids
    if (not isinstance(selected, list) or not selected or any(not isinstance(i, str) for i in selected)
            or len(set(selected)) != len(selected) or set(selected) - issues.keys()):
        raise ValueError("issueIds 为空、重复或包含未知 ID")
    routes = route_map.get("routes")
    if not isinstance(routes, list):
        raise ValueError("route-map.routes 必须为数组")
    if any(not isinstance(r, dict) for r in routes):
        raise ValueError("routes 条目必须为对象")
    by_route = {text(r.get("routeId"), "routeId"): r for r in routes}
    if len(by_route) != len(routes):
        raise ValueError("routeId 重复")
    for rid, route in by_route.items():
        if not isinstance(route.get("steps"), list) or not route["steps"]:
            raise ValueError("路由缺少 steps：" + rid)
        for index, step in enumerate(route["steps"]):
            if not isinstance(step, dict):
                raise ValueError(f"routes[{rid}].steps[{index}] 必须为对象")
            text(step.get("action"), f"routes[{rid}].steps[{index}].action")
    form_points = {f: form_breakpoints(f, registry) for f in registry["breakpoint_form_scope"]}
    composites = registry["breakpoint_composite_form_scope"]
    for name, rule in composites.items():
        if rule["form"] not in form_points or not rule["breakpoints"] or set(rule["breakpoints"]) - set(form_points[rule["form"]]):
            raise ValueError("设备表复合形态断点无效：" + name)
    prepared, missing = {}, []
    page_covered = {}
    def reference(value, location):
        rid = text(value, location)
        if rid not in by_route:
            missing.append(location + "：未找到路由 " + rid)
        return rid
    for iid in selected:
        issue = issues[iid]
        # v4（2.4.8）：pages 必填，取代旧 page/affectedPages；交接契约为 1–3 个不重复页面。
        pages = issue.get("pages")
        if (not isinstance(pages, list) or not pages or len(pages) > 3
                or any(not isinstance(p, str) or not p.strip() for p in pages)
                or len(set(pages)) != len(pages)):
            raise ValueError(iid + " pages 必须为 1–3 个不重复的非空页面（v4 必填，取代旧 page/affectedPages）")
        # v4（2.4.8）：残留字段门——schemaVersion=4 而 Issue 层仍带 page/affectedPages 时，
        # 下方用例 page 的防御性回退分支会静默复活「issue.page 压过路由 targetPage」的
        # v3 语义（交接明令删除的字段即不再被消费），fail-loud 拒绝。
        stale = [k for k in ("page", "affectedPages") if k in issue]
        if stale:
            raise ValueError(iid + " 含 v4 已删除字段：" + "、".join(stale)
                             + "（case.page 以路由 targetPage 为准，残留会静默覆盖页面归属，请删除后重发）")
        if "routeId" in issue:
            reference(issue["routeId"], f"issues[{iid}].routeId")
        if "verificationPlan" in issue:
            raise ValueError(iid + " 含旧版 verificationPlan 字段（v2.2.149 起由 verification 取代）；条目结构兼容，可将该数组整体改名为 verification 迁移")
        plans = issue.get("verification")
        if plans is None or plans == []:
            forms = issue.get("targetForms", [])
            if not isinstance(forms, list) or not forms or any(not isinstance(f, str) or f not in (*form_points, *composites) for f in forms):
                raise ValueError(iid + " targetForms 无效")
            fallback = deepcopy(issue)
            fallback["targetForms"] = ["phone"]
            template = fallback_plans(fallback)[0]
            plans = [dict(template, form=f) for f in dict.fromkeys(forms)]
        if not isinstance(plans, list) or not plans:
            raise ValueError(iid + " verification 无效")
        covered_pages = set()
        for index, plan in enumerate(plans):
            location = f"issues[{iid}].verification[{index}]"
            if not isinstance(plan, dict):
                raise ValueError(location + " 必须为对象")
            raw_form = plan.get("form")
            if not isinstance(raw_form, str) or raw_form not in (*form_points, *composites):
                raise ValueError(location + ".form 不在设备表中")
            rid = reference(plan.get("routeId", issue.get("routeId")), location + ".routeId")
            if rid in by_route:  # 未解析路由由下方 missing 汇总先报，不计入覆盖
                covered_pages.add(by_route[rid].get("targetPage", rid))
            text(plan.get("check"), location + ".check")
            if not isinstance(plan.get("checkId", ""), str):
                raise ValueError(location + ".checkId 必须为字符串")
            validate_declarations(plan, raw_form, form_points, composites, location)
        prepared[iid] = plans
        page_covered[iid] = covered_pages
    if missing:
        raise ValueError("输入路由引用校验失败：\n" + "\n".join(dict.fromkeys(missing)))
    # v4（2.4.8）：交接契约「每个声明页面至少一个用例」——pages 声明的每页必须能由
    # 某条 routeId 映射（路由 targetPage）到达；缺映射 = decisions 侧自相矛盾，
    # 生成期拒绝（否则该页静默无用例，验收时「未验证」且查不出成因）。verification
    # 与 fallback 两条路都汇聚在 prepared，故放在计划解析之后；路由缺失已由上方先报。
    for iid in selected:
        uncovered = [p for p in issues[iid]["pages"] if p not in page_covered[iid]]
        if uncovered:
            raise ValueError(iid + " pages 声明的页面未被任何 verification/fallback 的 routeId "
                             "映射（路由 targetPage），无法生成用例：" + "、".join(uncovered))
    return issues, selected, by_route, prepared, form_points, composites


def compile_input(decisions, route_map, devices, serials, app, issue_ids=None, registry=None):
    registry = read(DEFAULT_REGISTRY) if registry is None else registry
    issues, selected, by_route, prepared, form_points, composites = validate_inputs(decisions, route_map, registry, issue_ids)
    if not serials or any(not isinstance(s, str) or not s for s in serials) or len(set(serials)) != len(serials):
        raise ValueError("必须指定非空、唯一的授权设备 SN")
    if not isinstance(app, dict):
        raise ValueError("app 必须为对象")
    text(app.get("bundleName"), "bundleName")
    text(app.get("abilityName"), "abilityName")
    if not isinstance(devices, list) or any(not isinstance(d, dict) or not isinstance(d.get("sn"), str) or not d["sn"] for d in devices):
        raise ValueError("设备清单必须是包含非空 SN 的对象数组")
    if len({d.get("sn") for d in devices}) != len(devices):
        raise ValueError("设备清单 SN 重复")
    authorized = [deepcopy(d) for d in devices if d.get("sn") in serials]
    if {d["sn"] for d in authorized} != set(serials):
        raise ValueError("设备清单缺少指定授权 SN")
    # 接受现有探测清单，未匹配机型保留为无能力设备，不凭窗口猜测。
    # 设备模拟器重解析依赖探测时落盘的实测签名（emulatorSignature）——生成期零设备访问。
    def _stored_identity(d):
        identity = dict(product=d.get("product", ""), model=d.get("model", ""))
        if isinstance(d.get("emulatorSignature"), dict):
            identity["emulatorSignature"] = d["emulatorSignature"]
        return identity
    authorized = preferred_devices([resolve(d["sn"], _stored_identity(d), registry) for d in authorized])
    carrier_by_sn = {d["sn"]: d for d in authorized}
    requirements = []
    for iid in selected:
        issue = issues[iid]
        plans = prepared[iid]
        targets = []
        for index, plan in enumerate(plans):
            if not isinstance(plan, dict):
                raise ValueError(iid + " verification 条目必须为对象")
            raw_form = plan.get("form")
            form = composites[raw_form]["form"] if raw_form in composites else raw_form
            if form not in form_points:
                raise ValueError(iid + " form 必须为 phone/foldable/tablet")
            rid = text(plan.get("routeId", issue.get("routeId")), iid + ".routeId")
            if rid not in by_route:
                raise ValueError("未找到路由：" + rid)
            if not isinstance(by_route[rid].get("steps"), list) or not by_route[rid]["steps"]:
                raise ValueError("路由缺少 steps：" + rid)
            check = text(plan.get("check"), iid + ".check")
            if not isinstance(plan.get("checkId", ""), str):
                raise ValueError(iid + " checkId 必须为字符串")
            key = digest([rid, plan.get("checkId", ""), check])
            scope = composites[raw_form]["breakpoints"] if raw_form in composites else form_points[form]
            expanded = expand_declared_breakpoints(form, plan)
            if raw_form in composites:
                # composite：按基 form 映射后与 composite 断点表取交集；空交集 = 声明矛盾
                expanded = [(bp, posture) for bp, posture in expanded if bp in scope]
                if not expanded:
                    raise ValueError(iid + " verification[" + str(index) + "] 声明映射与复合形态 "
                                     + raw_form + " 的断点范围（" + "/".join(scope) + "）无交集")
            # 序列/时机字段透传（D1 拆条依赖 sequenceId/sequenceOrder；validate_cases 逐一比对）
            extras = {key: plan[key] for key in ("sequenceId", "sequenceOrder", "entryTiming") if key in plan}
            for bp, posture in expanded:
                targets.append(dict(id=f"v{index + 1}-{bp}", breakpoint=bp, **posture, **extras, checkKey=key, routeId=rid,
                                    checkId=plan.get("checkId", ""), sourceForms=[form], requirement=check,
                                    source=f"issues[{iid}].verification[{index}]"))
        requirements.append(dict(issueId=iid, targets=targets))
    # v2.4.1 修 1：workflow 读取器（pipeline_sync）逐 run 读 coverage-requirements.json 解析
    # verificationRefs 的 form 归属，此前该文件不存在、ref 退化为读取器猜侧（首战为人工派生补写）。
    # 全量投影（含无设备覆盖的 unavailable 目标——skip 用例的 ref 同样要能按 id 溯源 sourceForms）。
    # v2.5.2 C：投影加宽——读取器关联（pipeline_sync.refresh_verification）要求 targets
    # 携带 checkKey/checkId/routeId/targetPage，缺任一即「缺少逐页覆盖目标」整批
    # not_verified（2026-11-19 harmonybot 实战三轮手工补数据补的就是这四个字段）。
    # checkKey 用读取器公式快照（verification_check_key），非内部行的 12 位 checkKey。
    coverage_requirements = dict(issues=[dict(
        issueId=row["issueId"],
        targets=[dict(id=t["id"], checkId=t["checkId"], routeId=t["routeId"],
                      targetPage=by_route[t["routeId"]].get("targetPage", t["routeId"]),
                      checkKey=verification_check_key(
                          t["checkId"], t["requirement"], t["routeId"],
                          by_route[t["routeId"]].get("targetPage", t["routeId"])),
                      sourceForms=list(t["sourceForms"])) for t in row["targets"]])
        for row in requirements])
    coverage = allocate(requirements, authorized)
    cases = []
    units = list(coverage["assignments"])
    # unavailable 按 validate_cases 同口径分组：sequenceId 成员合成一个多状态 case（整序列占位），单目标各自独立。
    blocked_units = {}
    for row in coverage["unavailable"]:
        target = row["target"]
        key = ("sequence", target["sequenceId"]) if target.get("sequenceId") else ("single", target["id"])
        blocked_units.setdefault((row["issueId"], key), []).append(row)
    for (issue_id, _key), rows in blocked_units.items():
        # 同一目标可能先因单查失败、再被序列阻塞而重复入列；按 target id 去重保留首行（含更早的失败原因）。
        unique = {}
        for r in rows:
            unique.setdefault(r["target"]["id"], r)
        # 同一 sequenceOrder 可展开出多条 target（如 M1 breakpoints 数组 → md+lg）；
        # validate_cases 要求 case 状态 order 严格递增 → 同 order 合并为一个状态的多个覆盖目标。
        by_order = {}
        for r in unique.values():
            by_order.setdefault(r["target"].get("sequenceOrder", 0), []).append(r)
        reasons = list(dict.fromkeys(r["reason"] for r in unique.values()))
        states = [dict(required=group[0]["target"], targetIds=[r["target"]["id"] for r in group],
                       sourceForms=list(dict.fromkeys(f for r in group for f in r["target"]["sourceForms"])),
                       requirements=[r["target"]["requirement"] for r in group])
                  for _, group in sorted(by_order.items())]
        units.append(dict(issueId=issue_id, executionBinding=dict(status="unavailable", reason="；".join(reasons)),
                          states=states))
    for unit in units:
        state = unit["states"][0]
        target = state["required"]
        iid, rid, bp = unit["issueId"], target["routeId"], target["breakpoint"]
        slug = re.sub(r"[^A-Za-z0-9_.-]", "-", iid)[:48].strip(".-") or "issue"
        cid = f"ADAPT-{slug}-{bp}-{digest([iid, unit.get('device_sn'), sorted(state['targetIds'])])}"
        # 序列（前后对比）unit 含多个按 sequenceOrder 排好的状态，逐条产出 verifyStates；
        # 姿态/序列字段必须透传到 case，validate_cases 会逐一比对（丢失即「重新扇出或漏掉」）。
        check = "；".join(dict.fromkeys(req for row in unit["states"] for req in row["requirements"]))
        verify_states = [dict(id=f"state-{number + 1}", breakpoint=row["required"]["breakpoint"],
                              entryTiming=row["required"].get("entryTiming", "on_page"),
                              coverageTargetIds=row["targetIds"],
                              **{key: row["required"][key] for key in
                                 ("orientation", "foldState", "sequenceId", "sequenceOrder") if key in row["required"]})
                         for number, row in enumerate(unit["states"])]
        # v2.5.2 A：页面身份 pipeline 全权——生成期随路由 targetPage 落键（state 固定空串，
        # 采证/判定不得改动）。此前 pageIdentity 靠 agent 采证期自觉补写，实战漏填
        # （2026-11-19 harmonybot 会话）致 7/7 判定 pass 仍整批回写 not_verified；读取器
        # 要求 page 与 pageIdentity.sourcePath 皆 == 冻结路由 targetPage 且 02 模板与
        # case.json 实例全等——write_bundle 同源落盘，出厂即过全部校验。
        page = issues[iid].get("page", by_route[rid].get("targetPage", rid))
        case = dict(id=cid, caseId=cid, category="adapt", issueId=iid, routeId=rid, checkId=target.get("checkId", ""),
                    # v4（2.4.8）：Issue 层 page/affectedPages 已删除，case.page 唯一来源 = 路由
                    # targetPage（路由缺 targetPage 时退回 routeId）；issue.page 分支为防御性
                    # 保留——schema 门拒 v3 文档 + 残留字段门拒 page 键，正常路径不可达。
                    page=page,
                    pageIdentity=dict(sourcePath=page, state=""),
                    title=f"{iid} · {bp.upper()}", app_package=app["bundleName"],
                    sourceTargetForms=state["sourceForms"], expected_result=check, steps=[],
                    # v2.4.1 修 2：顶层 coverageTargetIds——读取器 verificationRefs 从
                    # [02 条目, *verify_states] 取 ref，顶层此前拿不到三态引用。
                    coverageTargetIds=list(dict.fromkeys(tid for row in unit["states"] for tid in row["targetIds"])),
                    verifyStates=verify_states,
                    evidence_schema="ux-judge.evidence/v1", capturePoints=[dict(id="observations", description="目标页面完成必要操作后的实际画面")],
                    detectionItems=[dict(itemId="adapt-" + target["checkKey"], name=target.get("checkId") or iid,
                                         prompt=with_scroll_context(check), evidence=dict(observations=["observations"]))],
                    test_steps=["自主到达目标页面并完成检查所需操作", "在目标断点采集截图和布局树"])
        if unit.get("executionBinding"):
            case["executionBinding"] = unit["executionBinding"]
        else:
            sn = unit["device_sn"]
            case.update(device_sn=sn, form=unit["form"],
                        carrier=unit.get("carrier", "real"),
                        carrierProfile=carrier_by_sn.get(sn, {}).get("profileKey", ""))
        case["deviceState"] = deepcopy(state.get("deviceState", {}))
        cases.append(case)
    validate_cases(coverage, cases)
    result = dict(cases=cases, coverage=coverage, coverageRequirements=coverage_requirements,
                  source=dict(schema="onemulti.case-generation/v1", selectedIssues=[deepcopy(issues[i]) for i in selected],
                              routes=[deepcopy(by_route[rid]) for rid in dict.fromkeys(t["routeId"] for r in requirements for t in r["targets"])],
                              app=deepcopy(app), serials=list(serials), formBreakpoints=deepcopy(form_points),
                              compositeFormBreakpoints=deepcopy(composites),
                              policy="断点直译→家族态表(最大可达档默认)→形态默认档；不读设备池；不推断业务操作和页面状态"),
                  registry=deepcopy(registry), devices=authorized)
    return result


UX_CAPTURE_POINTS = [
    dict(id="page-top", description="页面首屏原貌截图与布局树（未滚动，先于任何滚动操作采集）"),
    dict(id="view-2", description="向下滚动一屏后的页面截图与布局树"),
    dict(id="view-bottom", description="滚动至页面底部或内容末端后的截图与布局树"),
]
# 本轮采证可证据化的证据角色全集（v2.5.0）：三固定点覆盖 page_top / page_views
# 两角色；键盘（before_keyboard/keyboard_shown）、弹窗（popup_open）、同区滚动对
# （before_scroll/after_scroll）等专项采集不在 UX 复验计划内——相应检测项
# （UX-H-02/04/05）不挂载，非字面全量（review F1 措辞钉死）。
UX_PLAN_ROLES = dict(page_top=["page-top"], page_views=["page-top", "view-2", "view-bottom"])


def mounted_health_items(ux_rules):
    """本轮采证可证据化的 UX-H 检测项（v2.5.0，与 supplementary_health.select_health
    同一 evidenceRequirements 挂载闸）。

    requirements 角色全部落在计划角色（UX_PLAN_ROLES）内且计划张数 ≥ min 才挂载；
    形状校验与 select_health 同款。UX-H-01..06 必须齐全（同 select_health 契约），
    缺任一即兄弟 ux-judge 部署残缺——生成期拒绝，不静默少检。
    """
    if __package__:
        from .supplementary_health import HEALTH_IDS
    else:
        from supplementary_health import HEALTH_IDS
    rules = {r.get("id"): r for r in ux_rules
             if isinstance(r, dict) and r.get("id") in HEALTH_IDS}
    if set(rules) != HEALTH_IDS:
        raise ValueError("所选 ux-judge 必须提供 UX-H-01 至 UX-H-06 证据契约")
    items = []
    for rid in sorted(HEALTH_IDS):
        requirements = rules[rid].get("evidenceRequirements")
        if not requirements or any(not isinstance(r.get("role"), str) or not r["role"]
                                   or type(r.get("min")) is not int or r["min"] < 0
                                   for r in requirements):
            raise ValueError("无效证据契约：" + rid)
        binding = {r["role"]: list(UX_PLAN_ROLES[r["role"]]) for r in requirements
                   if r["role"] in UX_PLAN_ROLES}
        if len(binding) != len(requirements) or any(
                len(binding[r["role"]]) < r["min"] for r in requirements):
            continue
        items.append(dict(itemId=rid, evidence=binding))
    if not items:
        raise ValueError("UX 复验采证计划无法支撑任何 UX-H 检测项（检查 ux_judge_prompts.json evidenceRequirements）")
    return items


def _ux_route_candidates(issue, by_route, page):
    """UX 复验路由解析（确定性优先链，v2.5.0）。

    ① uxIssue.verification 条目携带的 routeId（ux_sync 由账本路由写入，天然同批
    同页）按声明序优先；② 路由表 targetPage == 页面锚且 steps 非空的候选——条目
    所在批次优先、其次全表，按路由文件序兜底。全部要求 targetPage 与页面锚一致：
    workflow _row_page 按 plan.routeId → 路由 targetPage 归页，错页路由会把复验
    结果记到别页 uxIssue 上。"""
    seen, ordered = set(), []

    def usable(route):
        return (isinstance(route, dict) and isinstance(route.get("steps"), list)
                and bool(route["steps"]) and route.get("targetPage") == page)

    for check in issue.get("verification") or []:
        rid = check.get("routeId") if isinstance(check, dict) else None
        if isinstance(rid, str) and rid in by_route and rid not in seen and usable(by_route[rid]):
            seen.add(rid)
            ordered.append(rid)
    batch = issue.get("batchId")
    for prefer_batch in (True, False):
        for rid, route in by_route.items():
            if rid in seen or not usable(route):
                continue
            if prefer_batch != (route.get("batchId") == batch):
                continue
            seen.add(rid)
            ordered.append(rid)
    return ordered


def compile_ux_repair(decisions, routes, devices, serials, app, ux_issue_ids, registry, ux_rules):
    """v2.5.0 UX 修复复验用例生成（确定性；不读外层 issues、不展开断点）。

    每条 uxIssue × 每个目标形态一例，caseId = UXR-<uxIssueId>-<form>（确定性，
    workflow 证据 ID E-UX-VERIFY-<uxIssueId>-<form>-<checkId> 依赖其稳定）。
    02 桶 = adaptTestCases 空 + uxHealthTestCases 全量（report_builder 按
    healthEvidenceSet 在场分桶，workflow read_run 的 UX 通道按桶消费）。
    """
    if not serials or any(not isinstance(s, str) or not s for s in serials) or len(set(serials)) != len(serials):
        raise ValueError("必须指定非空、唯一的授权设备 SN")
    if not isinstance(app, dict):
        raise ValueError("app 必须为对象")
    text(app.get("bundleName"), "bundleName")
    text(app.get("abilityName"), "abilityName")
    if not isinstance(devices, list) or any(not isinstance(d, dict) or not isinstance(d.get("sn"), str) or not d["sn"] for d in devices):
        raise ValueError("设备清单必须是包含非空 SN 的对象数组")
    if len({d.get("sn") for d in devices}) != len(devices):
        raise ValueError("设备清单 SN 重复")
    authorized = [deepcopy(d) for d in devices if d.get("sn") in serials]
    if {d["sn"] for d in authorized} != set(serials):
        raise ValueError("设备清单缺少指定授权 SN")

    def _stored_identity(d):
        identity = dict(product=d.get("product", ""), model=d.get("model", ""))
        if isinstance(d.get("emulatorSignature"), dict):
            identity["emulatorSignature"] = d["emulatorSignature"]
        return identity

    authorized = preferred_devices([resolve(d["sn"], _stored_identity(d), registry) for d in authorized])
    by_route = {}
    if isinstance(routes, dict):
        routes = routes.get("routes")  # route-map 文件形状 {"routes":[...]}（与 validate_inputs 同口径）
    if not isinstance(routes, list) or not routes:
        raise ValueError("route-map 缺少 routes 数组")
    for route in routes:
        rid = route.get("routeId") if isinstance(route, dict) else None
        if not isinstance(rid, str) or not rid or rid in by_route:
            raise ValueError("route-map routeId 缺失或重复：" + str(rid))
        by_route[rid] = route
    ux = decisions.get("uxIssues") if isinstance(decisions, dict) else None
    if not isinstance(ux, list):
        raise ValueError("decisions 缺少 uxIssues 数组（UX 复验以 uxIssues 为输入）")
    known = {}
    for entry in ux:
        if isinstance(entry, dict) and isinstance(entry.get("issueId"), str):
            known[entry["issueId"]] = entry
    ids = list(dict.fromkeys(ux_issue_ids))
    unknown = sorted(x for x in ids if x not in known)
    if unknown:
        raise ValueError("uxIssueIds 在 uxIssues 中找不到：" + ", ".join(unknown))
    # v2.5.4 断点级绑定：targetForms 直译断点（家族态表同 ADAPT：tablet→lg /
    # foldable→md / phone→sm），复用 ADAPT 分配器在授权设备里找可达该断点的载体
    # （真机优先、同设备多断点归并、姿态取自设备 states）——检出问题的设备即可
    # 复验自己检出的问题（起因 = 2026-11-19 sample_ux_problem_5 会话实证：foldable
    # 在 lg 档检出的 UX 问题落账 tablet 形态，形态池绑定致同设备永远无法复验）。
    # 形态合法性/非空由用例循环的原有校验拦截；断点块只转换合法形态，零目标
    # 不进分配器（缺席/非法 targetForms 不得在这里提前炸成别的错误）。
    form_breakpoint = {}
    for uid in ids:
        for form in (known[uid].get("targetForms") or []):
            if form in ("phone", "foldable", "tablet") and form not in form_breakpoint:
                form_breakpoint[form] = expand_declared_breakpoints(form, {})[0][0]
    bp_sources = {}
    for form, bp in form_breakpoint.items():
        bp_sources.setdefault(bp, []).append(form)
    bp_targets = [dict(id="UXR-BP-" + bp, breakpoint=bp,
                       source="uxIssue.targetForms 形态默认档（家族态表直译）",
                       sourceForms=sorted(bp_sources[bp]),
                       requirement="UX 复验 {} 断点".format(bp))
                  for bp in sorted(bp_sources)]
    bp_binding = {}
    if bp_targets:
        bp_plan = allocate([dict(issueId="UXR-FORM-COVERAGE", targets=bp_targets)], authorized)
        by_sn = {d["sn"]: d for d in authorized}
        for assignment in bp_plan["assignments"]:
            for row in assignment["states"]:
                bp_binding[row["required"]["breakpoint"]] = (by_sn[assignment["device_sn"]],
                                                             row["deviceState"])
    items = mounted_health_items(ux_rules)
    cases, used_routes = [], {}
    for uid in ids:
        issue = known[uid]
        forms = issue.get("targetForms")
        if (not isinstance(forms, list) or not forms
                or any(not isinstance(f, str) or f not in ("phone", "foldable", "tablet") for f in forms)
                or len(set(forms)) != len(forms)):
            raise ValueError(uid + " 缺少有效 targetForms（phone/foldable/tablet，不重复）")
        pages = issue.get("pages")
        page = pages[0] if isinstance(pages, list) and pages and isinstance(pages[0], str) and pages[0] else None
        if not page:
            raise ValueError(uid + " 缺少有效 pages 页面锚")
        candidates = _ux_route_candidates(issue, by_route, page)
        if not candidates:
            raise ValueError(uid + " 页面 " + page + " 无可用路由（含 steps 且 targetPage 一致），无法生成 UX 复验用例")
        rid = candidates[0]
        used_routes[rid] = None
        for form in forms:
            cid = "UXR-{}-{}".format(uid, form)
            case = dict(id=cid, caseId=cid, category="ux-repair",
                        # workflow read_run：uxHealthTestCases 桶只要求 issueIds ⊆ 外层
                        # 本批 Issue（空集合法，adapt 桶才要求非空）——UX 复验用例显式
                        # 空 issueIds，且不带 issueId/chainSource（外层 Issue 关联校验
                        # 会拒 UX ID）。
                        issueIds=[], routeId=rid, checkId=cid,
                        form=form, page=page, pageIdentity=dict(sourcePath=page, state=""),
                        title="{} · UX 修复复验".format(uid), app_package=app["bundleName"],
                        sourceTargetForms=[form],
                        expected_result="UX 修复复验：页面 {} 修复后按 UX-H 规则集复验（挂载 {}）".format(
                            page, "/".join(i["itemId"] for i in items)),
                        steps=[], coverageTargetIds=[], verifyStates=[],
                        evidence_schema="ux-judge.evidence/v1",
                        # 三固定点 = 采证地板与天花板（llm_judge resolve_explicit_evidence：
                        # 计划外 capture 拒收、引用缺失 capture 报错）——页面不足时以
                        # 实际到达的真实画面补足，三点必须全部落盘。
                        capturePoints=deepcopy(UX_CAPTURE_POINTS),
                        detectionItems=deepcopy(items),
                        test_steps=["按用例路由自主到达目标页面（routeId 对应 steps）",
                                    "按 capturePoints 计划采证：先未滚动截取 page-top，再滚动采 view-2 与 view-bottom；"
                                    "页面不足时以实际到达画面为准，三点必须全部落盘"],
                        # F4 红线：占位只携带 sourceCaseIds: []，不带 schema 键——防被
                        # run 内补充健康挂载（health_cases 按 schema 键认领）误当作
                        # HEALTH 用例；workflow form 判定链（sourceCaseIds[0] 断点 →
                        # case.json form）回退本用例的 form 字段。
                        healthEvidenceSet=dict(sourceCaseIds=[]))
            bp = form_breakpoint[form]
            if bp in bp_binding:
                # 同 ADAPT case 绑定通道：deviceState 携带姿态（orientation/
                # foldState），执行侧按此呈现断点（如折叠屏展开横屏 = lg）。
                device, state = bp_binding[bp]
                case.update(device_sn=device["sn"], carrier=device.get("carrier", "real"),
                            carrierProfile=device.get("profileKey", ""),
                            deviceState=deepcopy(state))
            else:
                # 断点不可达：按 ADAPT 同款 unavailable 占位（03 blocked →
                # workflow not_verified → uxIssue 保持未闭环，不伪造通过）。
                case["executionBinding"] = dict(
                    status="unavailable",
                    reason="无可达 {} 断点的授权设备（{} 形态 UX 复验；连接可达 {} 断点的真机或设备模拟器后重跑）".format(
                        bp, form, bp))
            cases.append(case)
    result = dict(cases=cases,
                  coverage=dict(requestedForms=sorted({c["form"] for c in cases}),
                                requestedBreakpoints=sorted(bp_sources),
                                requiredBreakpoints=[], alreadyCoveredBreakpoints=[],
                                assignments=[], unavailable=[]),
                  coverageRequirements=dict(issues=[]),
                  source=dict(schema="onemulti.case-generation/v1", selectedIssues=[],
                              uxIssues=[deepcopy(known[x]) for x in ids],
                              routes=[deepcopy(by_route[rid]) for rid in used_routes],
                              app=deepcopy(app), serials=list(serials),
                              policy="UX 修复复验：由 uxIssues 逐形态直生成（UXR-<uxIssueId>-<form>），"
                                     "不读外层 issues、不展开断点；检测项=本轮采证可证据化的 UX-H 全集"),
                  registry=deepcopy(registry), devices=authorized)
    return result


def write_bundle(output, result, test_input=None):
    output = Path(output).resolve()
    # v2.5.0 桶归属：与 report_builder 采集重写同口径——携带 healthEvidenceSet 的
    # 用例（常规 UX检测 / UX 复验占位）入 uxHealthTestCases 桶，其余入
    # adaptTestCases。ADAPT 用例无该键（行为零变化）；UX 复验用例带占位键全量
    # 入 UX 桶——workflow read_run/ux_sync 按桶消费，错桶 = UX 通道整体失明。
    cases_doc = dict(adaptTestCases=[c for c in result["cases"] if not c.get("healthEvidenceSet")],
                     uxHealthTestCases=[c for c in result["cases"] if c.get("healthEvidenceSet")])
    if test_input is not None:
        cases_doc["testInput"] = test_input
    files = {"coverage-plan.json": result["coverage"], "coverage-requirements.json": result["coverageRequirements"],
             "device-registry.json": result["registry"],
             "compilation-source.json": result["source"], "devices.json": dict(devices=result["devices"]),
             "02-test-cases.json": cases_doc}
    for case in result["cases"]:
        files[f"cases/{case['caseId']}/case.json"] = case
    if output.exists():
        # v2.2.150 绑定输入契约：允许调用方预创建仅含 workflow-input/ 的 run 根，
        # 此时直接写入（全部校验已于生成阶段完成，先于任何写入）。
        extra = {p.name for p in output.iterdir()} - {"workflow-input"}
        if extra == {"device-registry.json"}:
            # v2.5.13 补测轮预创建根常见误放（方案11）：注册表副本不被本命令读取
            # （注册表一律经 --registry 传入）——给专属指引，不说笼统的「拒绝覆盖」。
            raise FileExistsError(
                "预创建 run 根内的 device-registry.json 不被 generate_cases 读取（本命令注册表"
                "一律经 --registry 传入）：请移出该副本，或改传 --registry <该副本>："
                + str(output / "device-registry.json"))
        if extra:
            raise FileExistsError("输出目录已存在，拒绝覆盖：" + str(output))
        for relative, value in files.items():
            path = output / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".case-generation-", dir=output.parent))
    try:
        for relative, value in files.items():
            path = stage / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.rename(stage, output)
    finally:
        if stage.exists():
            shutil.rmtree(stage)


def default_output(decisions_path):
    from datetime import datetime
    from uuid import uuid4
    source = Path(decisions_path).resolve()
    workspace = next((parent for parent in source.parents if parent.name == ".onemulti"), None)
    workspace = workspace if workspace is not None else source.parent / ".onemulti"
    return workspace / "output" / (datetime.now().strftime("run-%Y%m%d-%H%M%S-") + uuid4().hex[:8])


def judge_check_command():
    """兄弟 ux-judge 判定器脚本路径（三技能同目录部署契约，与 main assemble_judge_config 同款推导）。"""
    skill_root = Path(__file__).resolve().parents[2]
    return skill_root.parent / "ux-judge" / "assets" / "hypium" / "llm_judge.py"


def ux_prompts_path():
    """兄弟 ux-judge 的 UX-H 规则契约文件（同 judge_check_command 部署契约；v2.5.0
    UX 复验用例按其 evidenceRequirements 挂载检测项）。"""
    return judge_check_command().with_name("ux_judge_prompts.json")


def check_judge_config(skip=False):
    """阶段一判定配置自检（main v2.2.145 移植；v2.2.153 两段式）。

    段一：llm_judge.py --check-config 纯格式校验（execute_model 双形态
    合法性，零网络、无需 env）。
    段二：assemble_judge_config.py --resolve-check 密钥可解析校验——
    inline 形态直过；平台指针形态做宿主自证 + name/base_url 匹配。
    两段式保「带病不采证」：密钥可解析问题在采证前暴露，不再拖到
    首个判定 HTTP 失败。判定配置唯一事实源为兄弟 ux-judge 根
    config.yaml（main v2.2.147 契约；本线不存储、不拷贝）。
    任一段 rc≠0 → exit 3 在阶段一拦截并透传原因；兄弟判定器或组装
    脚本缺失同样 exit 3。--skip-check 为脚本层逃生口（测试/特殊场景）。
    """
    if skip:
        return
    judge = judge_check_command()
    if not judge.is_file():
        print("[config] 兄弟目录 ux-judge 判定器缺失（{}）——三技能需同目录部署".format(judge), file=sys.stderr)
        raise SystemExit(3)
    assembler = Path(__file__).resolve().with_name("assemble_judge_config.py")
    if not assembler.is_file():
        print("[config] 组装脚本缺失（{}）——skill 安装不完整".format(assembler), file=sys.stderr)
        raise SystemExit(3)
    proc = subprocess.run([sys.executable, str(judge), "--check-config"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        print("[config] 判定配置自检未过——判定配置缺失或未填值（唯一事实源为兄弟目录 ux-judge 根 config.yaml）：", file=sys.stderr)
        relayed = "\n".join(part for part in (proc.stdout.strip(), proc.stderr.strip()) if part)
        if relayed:
            print(relayed, file=sys.stderr)
        print("按 stderr 指引修复后重跑；不得带病继续采证。", file=sys.stderr)
        raise SystemExit(3)
    proc2 = subprocess.run([sys.executable, str(assembler), "--resolve-check"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc2.returncode != 0:
        print("[config] 判定配置密钥不可解析（两段式闸段二未过）——按指引修复后重跑：", file=sys.stderr)
        relayed2 = "\n".join(part for part in (proc2.stdout.strip(), proc2.stderr.strip()) if part)
        if relayed2:
            print(relayed2, file=sys.stderr)
        print("不得带病继续采证。", file=sys.stderr)
        raise SystemExit(3)
    else:
        # v2.4.6 禁用知情提示（非阻断）：段二成功 payload 于指针形态携带
        # model_enabled；false = 当前判定模型在平台配置中已禁用——密钥解析
        # 不受 enabled 约束（禁用只拦新组装候选池），判定照常执行。仅此
        # 情形多一行 stderr 供 agent 转述（同会话首次），true/缺字段时
        # 输出与旧版逐字节一致。
        try:
            payload = json.loads(proc2.stdout or "")
        except ValueError:
            payload = None
        if isinstance(payload, dict) and payload.get("model_enabled") is False:
            print("[config] 提示：当前判定模型在平台配置中处于禁用状态"
                  "（不影响判定执行）；如需换模型可随时提出。", file=sys.stderr)


def generate_ux_repair(args, manifest):
    """v2.5.0 UX 修复验证轮生成入口（main 的 UX 门分支调用，CLI 参数语义不变）。"""
    registry, decisions, routes = read(args.registry), read(manifest["decisions"]), read(manifest["routeMap"])
    devices = read(args.devices) if args.devices else probe(args.sn, registry)
    prompts = ux_prompts_path()
    if not prompts.is_file():
        raise ValueError("兄弟目录 ux-judge 缺少 UX-H 规则契约文件（{}）——三技能需同目录部署".format(prompts))
    rules = read(prompts).get("items")
    if not isinstance(rules, list):
        raise ValueError("ux_judge_prompts.json 缺少 items 数组：" + str(prompts))
    result = compile_ux_repair(decisions, routes, devices["devices"], args.sn,
                               dict(bundleName=args.bundle, abilityName=args.ability),
                               manifest["uxIssueIds"], registry, rules)
    test_input = {"source": "manifest", "mode": "ux-repair", "uxIssueIds": list(manifest["uxIssueIds"])}
    write_bundle(args.output, result, test_input)
    print(json.dumps(dict(phase="case", output=str(Path(args.output).resolve()), cases=len(result["cases"]),
                          executed=False, uxRepair=True), ensure_ascii=False))
    return 0


def _generate_supplementary_test(args, manifest):
    """v2.5.13 补测轮无源实例化（方案11 R2）：范围 Issue 锁死 issueIds，按首测成本生成。

    有源/无源由开发侧按源 run 定位判定（supplement.md「有源/无源」）：有源走
    prepare_regression --run-dir <源run> --output <该 run 根>（复用源 run 用例与
    scripts）；无源（曾跳过多模态、无业务 run）走本函数——无源可复用，范围 Issue
    的全部检查项只能按首测实例化。判定顺序（任一步失败零写入）：R0 空 issueIds →
    固定话术 exit 4；--issue-ids 拒（fail-loud，一次一轮次）；命名闸（retest 第六
    形态）+ multi 批次段拒（补测轮按单批次进行，workflow 回写按批校验）；范围 =
    issueIds ∩ 根名批次段、剔 changeStatus=not_modified（空 → R3 exit 4）；R5 兄弟
    守卫（有源 run 指引 / --fresh-first-run 显式豁免，含 issueIds 扇入）→ 内存标注
    现行账本 → validate_inputs → probe → compile_input → write_bundle。不写
    regression.json、不落标注副本（decisions 指现行账本，字节不动）；02 记 testInput
    （source=manifest + issueIds + isSupplementaryTest: true + isHealth 生效布尔）。
    """
    # R0：issueIds 空 = 无需补测（SKILL 规则要求调用方先看 issueIds、不建 run 不跑命令；
    # 此处命令层兜底）。话术走 stdout（Agent 原样回复用户）、原因行走 stderr、exit 4。
    if not manifest["issueIds"]:
        print(NOTHING_TO_RETEST_MESSAGE)
        print("补测轮 issueIds 为空列表（空 = 无需补测），不建 run", file=sys.stderr)
        return NOTHING_TO_RETEST_EXIT
    if args.issue_ids:
        print("test-input.json（补测轮）不接受 --issue-ids：范围以绑定 issueIds 锁死（一次一轮次）",
              file=sys.stderr)
        return 1
    # 命名闸（第六形态 run-supp-<批次>-<ts>，被拒即教零写入）；批次段 = 根名第 3 段，
    # multi 拒——补测轮按单批次进行（回写按批校验），跨批应拆轮次。
    gate_err = validate_run_name(args.output.name, "retest")
    if gate_err is not None:
        print(gate_err, file=sys.stderr)
        return 1
    batch = args.output.name.split("-")[2]
    if batch == "multi":
        print("补测轮按单批次进行（workflow 回写按批校验）：run 根名批次段不得为 multi："
              + args.output.name, file=sys.stderr)
        return 1
    # 范围：issueIds ∩ 根名批次段（跨批/缺 batchId 不可证在本批，拒——不猜）；剔
    # changeStatus=not_modified（验证内容未变、账本即终态）；剔后为空 → R3（话术 exit 4）。
    decisions = read(manifest["decisions"])
    issues = decisions.get("issues") if isinstance(decisions, dict) else None
    if not isinstance(issues, list):
        raise ValueError("补测轮账本缺少 issues 数组: " + str(manifest["decisions"]))
    by_id = {}
    for issue in issues:
        if isinstance(issue, dict) and isinstance(issue.get("issueId"), str):
            by_id[issue["issueId"]] = issue
    beyond = sorted(iid for iid in manifest["issueIds"]
                    if by_id.get(iid, {}).get("batchId") != batch)
    if beyond:
        raise ValueError("issueIds 越出批次 {}（补测轮按单批次进行，以 run 根名批次段为准）：{}"
                         .format(batch, ", ".join(beyond)))
    active = [iid for iid in manifest["issueIds"]
              if by_id[iid].get("changeStatus") != "not_modified"]
    skipped = sorted(set(manifest["issueIds"]) - set(active))
    if skipped:
        print("补测轮剔除 changeStatus=not_modified 的 Issue（不进半径）: " + ", ".join(skipped),
              file=sys.stderr)
    if not active:
        print(NOTHING_TO_RETEST_MESSAGE)
        print("补测轮范围 Issue 全部 changeStatus=not_modified（验证内容未变、账本即终态），"
              "无补测对象: " + ", ".join(skipped), file=sys.stderr)
        return NOTHING_TO_RETEST_EXIT
    scope = list(dict.fromkeys(active))
    # R5 兄弟守卫（先于 probe 与一切生成写动作，零写入）：范围 Issue 在兄弟 run 已有
    # 用例（含 issueIds 扇入）→ 有源路径优先；仅「源 run 无法承接（prepare 报全部映射
    # 不上）/ workflow 判定不可作补测源（中断 run）」显式 --fresh-first-run 豁免。
    if not args.fresh_first_run:
        overlap = _history_overlap(args.output, set(scope), include_fanin=True)
        if overlap:
            samples = "; ".join("{}: {}".format(name, "/".join(ids))
                                for name, ids in sorted(overlap.items())[:3])
            print("generate_cases 补测轮兄弟守卫拒绝启动：范围 Issue 在兄弟 run 已有用例（"
                  + samples + (" 等" if len(overlap) > 3 else "")
                  + "）。有源 run → prepare_regression --run-dir <源run> --output <该 run 根>"
                    "（复用用例与 scripts）；源 run 无法承接（全部映射不上）或 workflow 判定"
                    "不可作补测源（中断 run）→ 显式 --fresh-first-run 豁免（零写入）", file=sys.stderr)
            return 1
    # 内存标注现行账本（首测同款必经路，方案11 F5）：现行账本检查项不带 breakpoint，
    # 不标注会落形态默认档测错断点；annotate 返回副本，工程 decisions.json 字节不变。
    decisions, _audit = annotate(decisions)
    if args.decisions is not None or args.route_map is not None:
        print("已探测到 test-input.json（补测轮）：采用绑定范围与地址（忽略 --decisions/--route-map）",
              file=sys.stderr)
    if manifest.get("isHealthWarning"):
        print(manifest["isHealthWarning"], file=sys.stderr)
    routes = read(manifest["routeMap"])
    registry = read(args.registry)
    validate_inputs(decisions, routes, registry, scope)
    devices = read(args.devices) if args.devices else probe(args.sn, registry)
    result = compile_input(decisions, routes, devices["devices"], args.sn,
                           dict(bundleName=args.bundle, abilityName=args.ability), scope, registry)
    test_input = {"source": "manifest", "issueIds": list(manifest["issueIds"]),
                  "isSupplementaryTest": True, "isHealth": manifest["isHealth"]}
    write_bundle(args.output, result, test_input)
    print(json.dumps(dict(phase="case", output=str(Path(args.output).resolve()),
                          cases=len(result["cases"]), executed=False,
                          isHealth=manifest["isHealth"], isSupplementaryTest=True,
                          batchId=batch, scopeIssueIds=scope,
                          skippedNotModifiedIssueIds=skipped), ensure_ascii=False))
    return 0


def _history_overlap(output, wanted, include_fanin=False):
    """v2.5.9 历史预检（CLI 裸路硬兜）：扫描将写入目录的兄弟 run-* 根，返回 {run 名: 排序交集}。

    只读兄弟 run 的 02-test-cases.json adaptTestCases[].issueId（形态无关：平台/裸/
    reval/supp/uxr 根均 run-* 前缀；目标目录自身排除；无法解析的 02 跳过——预检只拦
    「明知有历史仍裸跑重生成」，不猜不可读的历史）。轮次声明路（manifest 在场）不经
    本函数——轮次已声明，预检只拦 CLI 裸路绕过（工单 §4.2）。v2.5.13 补测轮无源路
    例外（方案11 R5）：传 include_fanin=True 时并集用例 issueIds 扇入——源 run 用例
    可经 issueIds 携带目标 Issue 而非 issueId 主键；CLI 裸路默认 False，行为不变。
    """
    overlap = {}
    if not wanted:
        return overlap
    target = Path(output).resolve()
    for run_dir in sorted(p for p in target.parent.glob("run-*") if p.is_dir()):
        if run_dir.resolve() == target:
            continue
        doc_path = run_dir / "02-test-cases.json"
        if not doc_path.is_file():
            continue
        try:
            doc = json.loads(doc_path.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            continue
        cases = doc.get("adaptTestCases") if isinstance(doc, dict) else None
        ids = ({c.get("issueId") for c in cases if isinstance(c, dict)}
               if isinstance(cases, list) else set())
        if include_fanin and isinstance(cases, list):
            ids |= {i for c in cases if isinstance(c, dict)
                    for i in (c.get("issueIds") or []) if isinstance(i, str)}
        hit = sorted(wanted & ids)
        if hit:
            overlap[run_dir.name] = hit
    return overlap


def main(argv=None):
    parser = argparse.ArgumentParser(description="只生成 Case；执行与判定交给当前 Agent")
    parser.add_argument("--phase", choices=("case",), default="case")
    parser.add_argument("--decisions", type=Path)
    parser.add_argument("--route-map", type=Path)
    parser.add_argument("--sn", required=True, nargs="+")
    parser.add_argument("--bundle", required=True)
    parser.add_argument("--ability", default="EntryAbility")
    parser.add_argument("--issue-ids", nargs="+")
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--devices", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--skip-check", action="store_true", help="跳过阶段一判定配置自检（脚本层逃生口）")
    parser.add_argument("--fresh-first-run", action="store_true",
                        help="v2.5.9 历史预检豁免：CLI 裸路首测与兄弟 run 的 Issue 重叠时默认拒绝启动"
                             "（补测走 prepare_regression --supplement-breakpoints，修复复验走 test-input "
                             "issueIds）；确要全新首测（Issue 集全新或有意重跑）显式豁免。"
                             "v2.5.13 补测轮无源路同样受兄弟守卫拦（有源 run 应走 prepare_regression）；"
                             "仅「源 run 无法承接 / workflow 判定不可作补测源（中断 run）」时显式豁免")
    args = parser.parse_args(argv)
    check_judge_config(args.skip_check)
    try:
        # v2.5.0 UX 复验门：uxIssueIds 在场即 UX 修复验证轮。与 issue 模式「缺失或
        # 不正确一律视为没有」的回退语义相反：本门失败硬报错拒绝启动（exit 1），
        # 不回退 CLI 现状路——UX 复验回退全量适配 = 静默跑错轮次，且复验轮无
        # ADAPT 用例可跑。非 UX 输入（无 uxIssueIds 键）本门直通，行为零变化。
        ux_manifest, ux_reason = load_ux_test_input(args.output) if args.output else (None, None)
        if ux_reason is not None:
            print("test-input.json（UX 复验）不正确，拒绝启动（不回退全量适配）：" + ux_reason, file=sys.stderr)
            return 1
        if ux_manifest is not None:
            # 范围锁死对齐 issue 模式收窄纪律：UX 复验范围以 uxIssueIds 为准，
            # --issue-ids 语义不存在——不静默忽略（fail-loud，防误以为收窄生效）。
            if args.issue_ids:
                print("test-input.json（UX 复验）不接受 --issue-ids：复验范围以 uxIssueIds 锁死", file=sys.stderr)
                return 1
            # v2.5.8 run 根名闸门：UX 复验 = run-uxr-<批次>-<ts>（run_naming 正典），
            # 被拒即教（报错附期望形态与可抄样例），零写入退出。
            gate_err = validate_run_name(Path(args.output).name, "uxr")
            if gate_err is not None:
                print(gate_err, file=sys.stderr)
                return 1
            return generate_ux_repair(args, ux_manifest)
        # v2.5.13 补测轮门（isSupplementaryTest，方案11 R2）：无源实例化。有源/无源由
        # 开发侧按源 run 定位判定（supplement.md「有源/无源」）：有源走 prepare_regression
        # --run-dir <源run> --output <该 run 根>（复用源 run 用例与 scripts）；无源（曾
        # 跳过多模态、无业务 run）走本命令按首测成本实例化——范围 Issue 锁死 issueIds，
        # 与「全批重生成」红线不同（13:50 实录是不带补测交接的裸重生成）。键不在场
        # (None, None) 行为零变化；旧键 isRetest 同拒——防 workflow 用旧名交接时静默落回
        # CLI 现状路跑成全量首测。
        supp_manifest, supp_reason = load_supplementary_test_input(args.output) if args.output else (None, None)
        if supp_reason is not None:
            print("test-input.json（补测轮）不正确，拒绝启动（不回退 CLI 现状路）：" + supp_reason, file=sys.stderr)
            return 1
        if supp_manifest is not None:
            return _generate_supplementary_test(args, supp_manifest)
        # 测试侧契约（onemulti.test-input/v1，v2.2.150）：run 根绑定输入在场且合法即生效，
        # 范围锁死为其 issueIds，decisions/routeMap 改按文件内地址读取；缺失或不正确
        # （schema 错、issueIds 空或重复、地址解析失败、ID 在 decisions 中找不到）一律
        # 走 CLI 现状路，行为零变化。v2.3.11 isHealth：可选布尔健康检查指令（true=执行，
        # false/缺省=不执行），非布尔不触发作废——视为缺省（false）并 stderr 警告。
        # 绑定流程：调用方预创建仅含 workflow-input/ 的 run 根并写入
        # <run>/workflow-input/test-input.json，再传 --output <该 run 根>。
        # v2.5.8 增平台首测形态（batchId 声明，无 issueIds/uxIssueIds）：范围 = 该批次
        # 全部 Issue，run 根名走平台形态 run-<批次>-<ts>；绑定轮次根名一律过闸门
        # （被拒即教，零写入）。
        manifest, reason = load_test_input(args.output) if args.output else (None, None)
        if manifest:
            if manifest.get("supplementBreakpoints") is not None:
                # v2.5.9：补测 manifest（supplementBreakpoints）走 prepare_regression supp 通道，
                # generate_cases 不在补测轮出现——fail-loud 防静默跑错轮次（全批重生成即
                # 13:50 实录：SN 入 hash 名字漂移 + 已判用例白跑）。
                print("test-input.json 携带 supplementBreakpoints（断点补测）：走 prepare_regression "
                      "--supplement-breakpoints 通道（源 run skip/未定用例原名复用零重生成，只补执行+判定，"
                      "run 只含声明断点用例）；generate_cases 不在补测轮出现", file=sys.stderr)
                return 1
            # v2.5.8 run 根名闸门：平台首测（batchId）= run-<批次>-<ts>；Issue 复验
            # （issueIds）= run-reval-<批次>-<ts>；被拒即教，零写入（闸门先于任何生成写动作）。
            gate_form = "platform" if manifest.get("batchId") is not None else "reval"
            gate_err = validate_run_name(Path(args.output).name, gate_form)
            if gate_err is not None:
                print(gate_err, file=sys.stderr)
                return 1
            if args.decisions is not None or args.route_map is not None:
                print("已探测到 test-input.json：采用绑定范围与地址（忽略 --decisions/--route-map）；"
                      "健康检查指令 isHealth={}".format(manifest["isHealth"]), file=sys.stderr)
            if manifest.get("isHealthWarning"):
                print(manifest["isHealthWarning"], file=sys.stderr)
            if manifest.get("batchId") is not None:
                # v2.5.8 平台首测形态：范围 = 声明批次的全部 Issue；--issue-ids 只能收窄
                # （同 issue 门收窄纪律），02 testInput 溯源记 batchId + 批次绑定全范围。
                decisions_path, route_map_path = manifest["decisions"], manifest["routeMap"]
                issue_ids = list(manifest["batchIssueIds"])
                if args.issue_ids:
                    beyond = sorted(set(args.issue_ids) - set(issue_ids))
                    if beyond:
                        raise ValueError("issueIds 超出批次 {} 的绑定范围：".format(manifest["batchId"]) + ", ".join(beyond))
                    issue_ids = list(dict.fromkeys(args.issue_ids))
                test_input = {"source": "manifest", "batchId": manifest["batchId"],
                              "issueIds": list(manifest["batchIssueIds"]),
                              "isHealth": manifest["isHealth"]}
            else:
                decisions_path, route_map_path, issue_ids = manifest["decisions"], manifest["routeMap"], list(manifest["issueIds"])
                if args.issue_ids:
                    beyond = sorted(set(args.issue_ids) - set(issue_ids))
                    if beyond:
                        raise ValueError("issueIds 超出 test-input 绑定范围：" + ", ".join(beyond))
                    issue_ids = list(dict.fromkeys(args.issue_ids))
                test_input = {"source": "manifest", "issueIds": list(manifest["issueIds"]),
                              "isHealth": manifest["isHealth"]}
        else:
            if reason:
                print("test-input.json 不正确，走现状路：" + reason, file=sys.stderr)
            if args.decisions is None or args.route_map is None:
                raise ValueError("未探测到有效的 test-input.json，且未提供 --decisions/--route-map")
            decisions_path, route_map_path, issue_ids = args.decisions, args.route_map, args.issue_ids
            test_input = {"source": "decisions"}
            # v2.5.8 run 根名闸门：CLI 现状路 = 裸会话首测形态 run-<ts>[-hex8]
            # （default_output 产物天然合规）；带 --output 的自命名须同形，被拒即教，零写入。
            if args.output is not None:
                gate_err = validate_run_name(args.output.name, "bare")
                if gate_err is not None:
                    print(gate_err, file=sys.stderr)
                    return 1
        registry, decisions, routes = read(args.registry), read(decisions_path), read(route_map_path)
        validate_inputs(decisions, routes, registry, issue_ids)
        # v2.5.9 历史预检（CLI 裸路硬兜，工单 §4.2）：堵「同 Issue 已有 run 却走裸 CLI
        # 重生成」绕过——补测走 prepare_regression supp 通道（原名复用零重生成、断点半径；
        # 13:50 平板上線后全批重生成→SN 入 hash 名字漂移+已判用例白跑的实录即此闸要堵的
        # 形态），修复复验走 test-input issueIds（Issue 半径重验）。CLI 首测仅在全新 Issue
        # 集上合法；与兄弟 run 的 Issue 重叠须显式 --fresh-first-run 豁免（先于 probe 与
        # 一切生成写动作，零写入退出）。
        if test_input.get("source") == "decisions" and not args.fresh_first_run:
            target = args.output or default_output(decisions_path)
            wanted = set(issue_ids) if issue_ids else {
                i.get("issueId") for i in decisions.get("issues") or []
                if isinstance(i, dict) and i.get("issueId")}
            overlap = _history_overlap(target, wanted)
            if overlap:
                samples = "; ".join("{}: {}".format(name, "/".join(ids))
                                    for name, ids in sorted(overlap.items())[:3])
                print("generate_cases 历史预检拒绝启动：本次将生成的 Issue 在兄弟 run 已有用例（"
                      + samples + (" 等" if len(overlap) > 3 else "")
                      + "）。断点补测 → prepare_regression --supplement-breakpoints <断点>（原名复用"
                      "零重生成，只补执行+判定；run 只含声明断点用例）；修复后复验 → 预创建 run 根 "
                      "workflow-input/test-input.json 带 issueIds（Issue 半径重验）；确要全新首测 → "
                      "显式 --fresh-first-run 豁免重跑本命令（v2.5.9；零写入）", file=sys.stderr)
                return 1
        devices = read(args.devices) if args.devices else probe(args.sn, registry)
        result = compile_input(decisions, routes, devices["devices"], args.sn,
                               dict(bundleName=args.bundle, abilityName=args.ability), issue_ids, registry)
        output = args.output or default_output(decisions_path)
        write_bundle(output, result, test_input)
        print(json.dumps(dict(phase="case", output=str(output.resolve()), cases=len(result["cases"]),
                              executed=False, isHealth=manifest["isHealth"] if manifest else None),
                         ensure_ascii=False))
        return 0
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
