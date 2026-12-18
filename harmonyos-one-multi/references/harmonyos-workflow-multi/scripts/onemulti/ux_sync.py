"""UX 规范检测（Health）独立同步模块：落账、证据、展示模型与修复询问数据。

本模块是 UX 通道的唯一领域逻辑载体，与 test_backend/ledger/reporting 等
共享模块解耦（仅依赖标准库），避免上游同步合并时 UX 代码被覆盖丢失：

- 写路径 ``sync_ux_issues``：每轮 pipeline 结果读取后同步到账本 ``uxIssues``，
  按轮次区分两种落账逻辑——检测轮（issue 修复轮）按最新覆盖记录问题
  （条目唯一创建入口，全通过页面移除条目）；UX 修复验证轮（uxRepair 标记）
  只回写既有条目的 verification（按复验结果全量重建，通过项保留在列），
  不重写问题字段、不移除条目——复验全通过即闭环但条目保留在账本，供
  报告展示"检出→修复→复验通过"；本轮无该页可读结果时既有用例降级为
  not_verified（复验未执行不等于问题仍在）。UX 证据写入
  evidence/index.json 的 ``uxEntries`` 字段（与 Issue 侧 ``entries`` 隔离，
  轮次计数互不挤占）：截图仅修复轮经 ``record_ux_evidence`` 登记；验证
  结果证据每轮同步后按最新覆盖重建（防止检测覆盖 verification 键后旧
  记录悬空）。
- 读路径 ``matrix_health_rows`` / ``ux_evidence_screenshots`` /
  ``ux_issue_models``：批次报告的展示模型与截图视图。
- ``ux_repair_prompt``：批次修复循环出口的文字提示询问数据，逐条列出
  decisions.json ``uxIssues`` 中当前未闭环的 UX 检测问题。

账本核心（ledger.validate_ledger）只把 ``uxIssues`` 当作可选顶层键，条目
内容校验由本模块的 ``validate_ux_issues`` 承担。
"""
from __future__ import annotations

import base64
import json
import mimetypes
from copy import deepcopy
from pathlib import Path

IMAGE_MIMES = {"image/png", "image/jpeg", "image/webp", "image/gif"}
HEALTH_SOURCE_FORMS = (("sm", "phone"), ("md", "foldable"), ("lg", "tablet"))


def _read_json(path: Path) -> dict:
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except OSError as error:
        raise ValueError(f"无法读取 {path}: {error}") from error
    except json.JSONDecodeError as error:
        raise ValueError(f"JSON 解析失败 {path}: {error}") from error
    if not isinstance(data, dict):
        raise ValueError(f"{path} 顶层必须是 JSON 对象")
    return data


def _inside(root: Path, relative: str) -> Path:
    target = (root / relative).resolve()
    if not target.is_relative_to(root.resolve()):
        raise ValueError(f"路径越界: {relative}")
    return target


def _page_routes(om: Path, ledger: dict) -> dict[str, list[dict]]:
    """route-map 中按页面归组的路由；读取失败返回空表。"""
    reference = (ledger.get("task") or {}).get("routeMap")
    if not isinstance(reference, str) or not reference:
        return {}
    try:
        routes = _read_json(_inside(om, reference)).get("routes", [])
    except ValueError:
        return {}
    grouped: dict[str, list[dict]] = {}
    for route in routes:
        if isinstance(route, dict) and isinstance(route.get("targetPage"), str):
            grouped.setdefault(route["targetPage"], []).append(route)
    return grouped


def _merge(values: list) -> str:
    """按出现顺序去重合并，保留检测原文。"""
    return "；".join(dict.fromkeys(v for v in values if isinstance(v, str) and v.strip()))


def _ux_issue_page(issue: dict) -> str | None:
    """uxIssue 的归属页面：pages 首个元素（按页 upsert，天然单页）。"""
    pages = issue.get("pages")
    if isinstance(pages, list):
        return next((p for p in pages if isinstance(p, str) and p), None)
    return None


def _health_form(om: Path, run: dict, case_id, fallback) -> str:
    """Health 用例的 form：用例目录 case.json 的 healthEvidenceSet 首个来源 ID 断点优先。

    断点映射 sm→phone、md→foldable、lg→tablet；无断点回退 case.json 的 form，
    再退回行内模板 form。仅 uxHealthTestCases 使用。
    """
    run_dir = run.get("runDir")
    if not isinstance(run_dir, str) or not run_dir or not isinstance(case_id, str) or not case_id:
        return fallback
    try:
        data = _read_json(_inside(om, f"{run_dir}/cases/{case_id}/case.json"))
    except ValueError:
        return fallback
    evidence = data.get("healthEvidenceSet")
    source_ids = evidence.get("sourceCaseIds") if isinstance(evidence, dict) else None
    first = source_ids[0] if isinstance(source_ids, list) and source_ids else None
    if isinstance(first, str) and first:
        lowered = first.lower()
        for token, form in HEALTH_SOURCE_FORMS:
            if token in lowered:
                return form
    form = data.get("form")
    return form if isinstance(form, str) and form else fallback


def _verification_check(case: dict, route_id) -> dict:
    """由 Health 用例聚合结果构建一条 verification 条目。"""
    status = case["status"] if case["status"] in {
        "passed", "failed", "not_verified", "not_applicable"} else "not_verified"
    return {
        "form": case["form"], "checkId": case["caseId"], "routeId": route_id,
        "check": case["check"], "status": status,
        "reason": None if status == "passed" else
        (_merge(case["descriptions"]) or "UX 规范检测未通过"
         if status == "failed" else
         "用例本轮不适用" if status == "not_applicable" else
         (case.get("reason") or "用例判定尚未完成")),
    }


def _row_page(row: dict, page_routes: dict) -> str | None:
    """解析用例行所属页面：pageIdentity 路径优先，缺省回退 routeId → targetPage。"""
    page = row.get("page")
    if page:
        return page
    route_id = (row.get("plan") or {}).get("routeId")
    if isinstance(route_id, str):
        for candidates in page_routes.values():
            route = next((r for r in candidates if r.get("routeId") == route_id), None)
            if route is not None:
                return route.get("targetPage")
    return None


def _run_is_ux_repair(index: dict, run: dict) -> bool:
    """判定本轮 run 是否为 UX 修复验证：uxEntries 池内以 uxRepair 标记的 test_run 记录。"""
    run_dir = run.get("runDir")
    if not isinstance(run_dir, str) or not run_dir:
        return False
    return any(
        isinstance(entry, dict) and entry.get("type") == "test_run"
        and isinstance(entry.get("data"), dict)
        and entry["data"].get("runDir") == run_dir and entry["data"].get("uxRepair")
        for entry in index.get("uxEntries", [])
    )


def _health_case(om: Path, run: dict, row: dict) -> dict | None:
    """把一行 Health 结果聚合为用例结论；caseId/form 无效时返回 None。

    聚合口径：case status=failed 才计入失败；其内 verdict=fail 行的 issues 中
    advisory!=true 的 type/description 收集为明细；失败明细全部为 advisory 时
    视为通过；无 issues 明细的旧产物回退检测项名/原因。
    """
    case_id = row.get("caseId")
    if not isinstance(case_id, str) or not case_id:
        return None
    form = _health_form(om, run, case_id, row.get("form"))
    if not isinstance(form, str) or form in {"", "—"}:
        return None
    items = [item for item in row.get("items", []) if isinstance(item, dict)]
    failing = [item for item in items if item.get("verdict") == "fail"]
    statuses = [item.get("status") for item in items]
    case_status = ("failed" if any(s == "failed" for s in statuses)
                   else "not_verified" if not statuses or "not_verified" in statuses
                   else "not_applicable" if statuses and all(s == "not_applicable" for s in statuses)
                   else "passed")
    names = [item["itemName"] for item in items
             if isinstance(item.get("itemName"), str) and item["itemName"]]
    types, descriptions, has_issues = [], [], False
    for item in failing:
        for issue in item.get("issues", []):
            if not isinstance(issue, dict):
                continue
            has_issues = True
            if issue.get("advisory") is True:
                continue
            if issue.get("type"):
                types.append(str(issue["type"]))
            if issue.get("description"):
                descriptions.append(str(issue["description"]))
    if not has_issues:
        types = names or [item.get("reason") or "UX 规范检测未通过" for item in failing]
        descriptions = [item.get("reason") or "UX 规范检测未通过" for item in failing]
    if case_status == "failed" and has_issues and not types and not descriptions:
        case_status = "passed"
    reason = row.get("reason") if case_status in {"not_verified", "not_applicable"} else None
    return {"caseId": case_id, "form": form, "status": case_status,
            "check": _merge(names) or f"UX 规范检测用例 {case_id}",
            "types": types, "descriptions": descriptions, "reason": reason}


def sync_ux_issues(om: Path, ledger: dict, index: dict, run: dict, bid: str) -> list[str]:
    """把 UX Health 的按页发现同步到 uxIssues，按轮次区分两种落账逻辑。

    检测结果落账（issue 修复轮，无 uxRepair 标记）＝记录问题：
    - 条目的唯一创建入口；同页条目每轮用最新内容覆盖
      problem/rootCause/targetForms/verification（检测快照随代码演进）；
      issueId/changeStatus/proposal/domain 保留既有值。
    - 本轮该页全部通过时移除条目；无失败但未全通过（未验证等）保持原状。
    - 无可用路由的页面不计入 uxIssues（仅告警暴露路由缺口），
      不产生空 verification 的残缺条目。

    验证结果回写（UX 修复验证轮，uxRepair 标记）＝验证已记录的问题：
    - 只更新既有条目的 verification：按本轮复验结果全量重建（本轮不适用
      项除外）——失败标 failed、未执行标 not_verified、通过标 passed
      （通过项保留在列，展示修复生效的检查）。检测用例随证据集生成、
      caseId 不保证跨轮稳定，故不能冻结 checkId 只改 status/reason。
    - 条目不移除：复验全通过即闭环（verification 全为 passed），条目保留
      在账本供报告展示"检出→修复→复验通过"的完整轨迹；检测轮"全通过
      移除条目"的工作清单语义不适用于修复轮。
    - 本轮无该页可读结果（无测试报告/读取失败/用例未执行）时，既有
      verification 条目降级为 not_verified，不保留检测轮的 failed——
      复验未执行不等于问题仍在，未验证才是当前真实状态。
    - 不新建条目、不刷新 problem/rootCause/targetForms——它们是检测轮
      记录的问题与修复定位锚，rootCause 可能已被 put-ux-issues 细化。

    创建时 changeStatus=pending；证据只在 UX 修复验证轮登记（截图 test_run
    与验证结果 verification_result，均写入 index.uxEntries，与 Issue 侧
    entries 隔离、轮次计数互不挤占）；issue 修复轮不写 evidence。
    """
    batch = next((b for b in ledger.get("batches", []) if isinstance(b, dict)
                  and b.get("batchId") == bid), {})
    if batch.get("testBackend", "pipeline") != "pipeline" or not batch.get("uxCheck"):
        return []
    is_ux_repair_round = index is not None and _run_is_ux_repair(index, run)
    rows = [r for r in run.get("effectiveResults", run.get("results", []))
            if r.get("category") == "uxHealthTestCases"]
    warnings: list[str] = []
    if not rows:
        if not is_ux_repair_round:
            return []
        # UX 修复验证轮整轮无结果（无测试报告/读取失败）：本批未闭环条目
        # 的用例降级为 not_verified，不保留检测轮 failed 充当当前状态。
        warnings.append("UX 复验无对应测试报告，未闭环条目的用例记为未验证")
        _downgrade_unvisited(ledger.setdefault("uxIssues", []), {}, bid)
        record_ux_evidence(om, index, ledger, run, bid)
        return warnings
    page_routes = _page_routes(om, ledger)
    batch_pages = set(batch.get("pages", [])) if isinstance(batch.get("pages"), list) else set()
    pages: dict[str, dict] = {}
    for row in rows:
        page = _row_page(row, page_routes)
        if not isinstance(page, str) or not page:
            warnings.append(f"UX 规范用例 {row.get('caseId')} 无法定位页面，未计入 uxIssues")
            continue
        if page not in batch_pages:
            warnings.append(
                f"UX 规范用例 {row.get('caseId')} 的页面 {page} 不属于批次 {bid}，未计入 uxIssues")
            continue
        case = _health_case(om, run, row)
        if case is None:
            continue
        entry = pages.setdefault(page, {"forms": set(), "cases": {}})
        if case["status"] == "failed":
            entry["forms"].add(case["form"])
        entry["cases"][(case["form"], case["caseId"])] = case

    ux_issues = ledger.setdefault("uxIssues", [])
    for page, data in sorted(pages.items()):
        cases = sorted(data["cases"].values(), key=lambda c: (c["caseId"], c["form"]))
        failing_cases = [case for case in cases if case["status"] == "failed"]
        position = next((i for i, issue in enumerate(ux_issues) if isinstance(issue, dict)
                         and issue.get("batchId") == bid and _ux_issue_page(issue) == page), None)
        usable = next((r.get("routeId") for r in page_routes.get(page, [])
                       if r.get("batchId") == bid and r.get("steps")
                       and isinstance(r.get("routeId"), str)), None)

        if is_ux_repair_round:
            # 验证结果回写：只更新既有条目的 verification，不新建、
            # 不刷新 problem/rootCause/targetForms（检测轮记录的问题）。
            if position is None:
                continue
            # 复验结果按实际状态全量回写（含通过项；本轮不适用项无判定不入列）。
            ordered = [case for case in sorted(data["cases"].values(),
                                               key=lambda c: (c["caseId"], c["form"]))
                       if case["status"] != "not_applicable"]
            if not ordered:
                # 本轮全部不适用：无可读复验判定，保留既有 verification。
                continue
            if usable is None:
                warnings.append(f"UX 修复验证：页面 {page} 无可用路由，保留既有 verification")
                continue
            # 条目不移除：复验全通过即闭环（verification 全为 passed），条目
            # 保留在账本供报告展示"检出→修复→复验通过"；检测轮"全通过移除"
            # 的工作清单语义不适用于修复轮。
            ux_issues[position]["verification"] = [
                _verification_check(case, usable) for case in ordered]
            continue

        # 检测结果落账（issue 修复轮）：无可用路由的页面不计入 uxIssues。
        if usable is None:
            warnings.append(f"UX 规范用例页面 {page} 无可用路由，未计入 uxIssues")
            continue
        if not failing_cases:
            # 本轮该页全部通过（或无有效问题）：移除既有条目；无条目则无事。
            if cases and all(case["status"] == "passed" for case in cases) and position is not None:
                del ux_issues[position]
            continue
        problem = _merge([t for case in failing_cases for t in case["types"]])
        root_cause = _merge([d for case in failing_cases for d in case["descriptions"]])
        verification = [_verification_check(case, usable) for case in failing_cases]
        if position is None:
            used = {i.get("issueId") for i in ux_issues if isinstance(i, dict)}
            number = 1
            while f"{bid}-UX-{number:03d}" in used:
                number += 1
            ux_issues.append({
                "issueId": f"{bid}-UX-{number:03d}", "batchId": bid, "pages": [page],
                "targetForms": sorted(data["forms"]), "problem": problem,
                "source": "ux_health", "rootCause": root_cause, "proposal": "",
                "plannedFiles": [page], "verification": verification, "changeStatus": "pending",
            })
        else:
            # 最新覆盖：问题、根因、形态与 verification 刷新为本轮检测内容；
            # issueId/changeStatus/proposal/domain 保留（修复状态与 AI 方案不回退）。
            ux_issues[position].update({
                "targetForms": sorted(data["forms"]), "problem": problem,
                "rootCause": root_cause, "plannedFiles": [page], "verification": verification,
            })
    if is_ux_repair_round:
        _downgrade_unvisited(ux_issues, pages, bid)
        record_ux_evidence(om, index, ledger, run, bid, page_routes=page_routes)
    else:
        # 检测轮同样重建 UX 验证结果证据：verification 按最新检测覆盖后，
        # 旧键的证据记录须同步重建，避免悬空链接（与账本最新覆盖语义一致）。
        _rebuild_ux_verify_entries(index, ledger, bid, run.get("round"))
    return warnings


def _downgrade_unvisited(ux_issues: list, pages: dict, bid: str) -> None:
    """UX 修复轮：本轮无可读复验结果的未闭环条目，既有 failed 用例降级 not_verified。

    页面未出现在 pages 中即无报告/用例未执行/无法定位页面；复验未执行
    不等于问题仍在，未验证才是当前真实状态。
    """
    visited = set(pages)
    for issue in ux_issues:
        if not isinstance(issue, dict) or issue.get("batchId") != bid:
            continue
        if _ux_issue_page(issue) in visited or not ux_issue_unclosed(issue):
            continue
        for check in issue.get("verification", []):
            if isinstance(check, dict) and check.get("status") == "failed":
                check.update(status="not_verified",
                             reason="UX 复验无对应测试报告，用例未执行")


def validate_ux_issues(ledger: dict, routes: dict | None = None) -> list[str]:
    """uxIssues 条目的 UX 侧自校验（账本核心只把它当可选顶层键）。

    routes 在场时一并校验 verification 路由：routeId 存在、批次匹配、到达
    声明页面、不可执行路径不得标记 passed。
    """
    errors: list[str] = []
    for index, issue in enumerate(ledger.get("uxIssues") or []):
        if not isinstance(issue, dict):
            errors.append(f"uxIssues[{index}] 必须是对象")
            continue
        issue_id = issue.get("issueId", f"#{index}")
        pages = issue.get("pages")
        if not isinstance(pages, list) or not pages \
                or not all(isinstance(p, str) and p for p in pages):
            errors.append(f"uxIssues[{issue_id}].pages 必须是非空页面路径数组")
        if issue.get("source") != "ux_health":
            errors.append(f"uxIssues[{issue_id}].source 必须是 ux_health")
        for key in ("problem", "rootCause"):
            if not isinstance(issue.get(key), str) or not issue.get(key):
                errors.append(f"uxIssues[{issue_id}].{key} 必须是非空字符串")
        if not isinstance(issue.get("verification"), list) or not issue.get("verification"):
            errors.append(f"uxIssues[{issue_id}].verification 必须是非空数组")
        if routes is not None:
            declared_pages = {p for p in pages if isinstance(p, str) and p}
            for plan in issue.get("verification", []):
                if not isinstance(plan, dict):
                    continue
                route_id = plan.get("routeId")
                route = routes.get(route_id)
                if (
                    route is None
                    or route.get("batchId") != issue.get("batchId")
                    or route.get("targetPage") not in declared_pages
                ):
                    errors.append(
                        f"uxIssues[{issue_id}]/{plan.get('form')}/"
                        f"{plan.get('checkId')}->{route_id}"
                    )
                elif not route.get("steps") and plan.get("status") == "passed":
                    errors.append(f"uxIssues[{issue_id}]/{route_id}: 不可执行路径不得标记 passed")
    return errors


def ux_issue_unclosed(issue: dict) -> bool:
    """条目是否未闭环：verification 含 failed 或 not_verified。

    无可用路由的页面不计入 uxIssues（检测轮即跳过），条目必有非空
    verification；空 verification 视为已闭环（不传入修复轮）。复验未执行
    的 not_verified 条目仍是待验证状态，须能再次进入 UX 修复循环；复验
    全通过的条目在修复轮保留在账本（闭环不移除），不再进入修复输入。
    """
    checks = issue.get("verification")
    if not isinstance(checks, list) or not checks:
        return False
    return any(isinstance(check, dict) and check.get("status") in {"failed", "not_verified"}
               for check in checks)


UX_PATCH_FIELDS = ("domain", "rootCause", "proposal")


def apply_ux_issue_patch(ledger: dict, patches: list, batch_id: str | None = None) -> None:
    """修复阶段更新在册 uxIssue 的领域分析字段（domain/rootCause/proposal）。

    只允许更新已落账的条目：创建与轮次回写由 test-backend 读取器自动维护，
    本入口不接受凭空新建，防止伪造 UX 问题或绕过检测落账。更新后立即做
    UX 结构自校验，非法补丁整体拒绝、不落盘。
    """
    ux_issues = ledger.get("uxIssues")
    if not isinstance(ux_issues, list):
        raise ValueError("账本 uxIssues 必须是数组")
    by_id = {issue.get("issueId"): issue for issue in ux_issues if isinstance(issue, dict)}
    for patch in patches:
        if not isinstance(patch, dict):
            raise ValueError("uxIssues 补丁必须是对象")
        issue_id = patch.get("issueId")
        target = by_id.get(issue_id) if isinstance(issue_id, str) else None
        if target is None:
            raise ValueError(f"uxIssue 不存在或未落账: {issue_id!r}；条目由 UX 检测读取器创建")
        if batch_id and target.get("batchId") != batch_id:
            raise ValueError(f"uxIssue {issue_id} 不属于批次 {batch_id}")
        unknown = set(patch) - {"issueId", *UX_PATCH_FIELDS}
        if unknown:
            raise ValueError(
                f"put-ux-issues 只允许更新 {list(UX_PATCH_FIELDS)}，收到: {sorted(unknown)}")
        for field in UX_PATCH_FIELDS:
            if field in patch:
                value = patch[field]
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(f"{issue_id}.{field} 必须是非空字符串")
                target[field] = value
    errors = validate_ux_issues(ledger)
    if errors:
        raise ValueError("; ".join(errors))


def ux_repair_prompt(ledger: dict, bid: str) -> list[dict]:
    """修复询问的展示数据：当前批未闭环 UX 检测问题（复验全通过的闭环条目不再询问）。

    供批次修复循环出口的文字提示使用；无未闭环问题时返回空列表，不发起询问。
    闭环条目保留在账本供报告展示，但不构成修复请求。
    """
    items: list[dict] = []
    for issue in ledger.get("uxIssues") or []:
        if not isinstance(issue, dict) or issue.get("batchId") != bid:
            continue
        if not ux_issue_unclosed(issue):
            continue
        checks = [v for v in issue.get("verification", []) if isinstance(v, dict)]
        items.append({
            "issueId": issue.get("issueId"),
            "page": _ux_issue_page(issue),
            "problem": issue.get("problem", ""),
            "rootCause": issue.get("rootCause", ""),
            "targetForms": sorted(f for f in issue.get("targetForms", []) if isinstance(f, str)),
            "failedChecks": sum(1 for v in checks if v.get("status") == "failed"),
            "notVerifiedChecks": sum(1 for v in checks if v.get("status") == "not_verified"),
            "totalChecks": len(checks),
        })
    return items


def record_ux_evidence(om: Path, index: dict, ledger: dict, run: dict, bid: str,
                       page_routes: dict | None = None) -> int:
    """UX 修复验证轮的证据登记：截图 test_run + 验证结果 verification_result。

    全部写入 index.uxEntries（UX 通道专用池），与 Issue 侧 entries 隔离，
    轮次计数互不挤占。截图 links 形如
    ``{issueId: <uxIssueId>, form, checkId: <用例 caseId>}``，只写 uxIssue
    verification 中实际存在的键；evidenceId 按轮次+用例+序号确定性生成，
    重复读取幂等、保留历史。``page_routes`` 可传入调用方已计算的分组路由，
    避免同一轮内重复解析 route-map。

    验证结果与 issue 侧同格式（type=verification_result，单链接
    ``{issueId, form, checkId}``，data 含 status/reason）；evidenceId 确定性
    （E-UX-VERIFY-<uxIssueId>-<form>-<checkId>），每轮重建本批条目——已移除
    的检查/条目对应记录一并清除，保证证据链接始终命中在册计划键（与账本
    最新覆盖语义一致）。
    """
    round_number = run.get("round")
    entries = index.setdefault("uxEntries", [])
    existing_ids = {entry.get("evidenceId") for entry in entries}
    ux_by_page = {_ux_issue_page(issue): issue for issue in ledger.get("uxIssues", [])
                  if isinstance(issue, dict) and issue.get("batchId") == bid
                  and _ux_issue_page(issue)}
    if page_routes is None:
        page_routes = _page_routes(om, ledger)
    rows = [row for row in run.get("effectiveResults", run.get("results", []))
            if row.get("category") == "uxHealthTestCases"]
    added = 0
    for row in rows:
        ux_issue = ux_by_page.get(_row_page(row, page_routes))
        if not ux_issue:
            continue
        case_id = row.get("caseId")
        if not isinstance(case_id, str) or not case_id:
            continue
        # 与 verification 条目同口径推导 form，保证键匹配与 links 一致。
        form = _health_form(om, run, case_id, row.get("form"))
        key = (form, case_id)
        if key not in {(check.get("form"), check.get("checkId"))
                       for check in ux_issue.get("verification", [])}:
            continue
        link = {"issueId": ux_issue["issueId"], "form": form, "checkId": case_id}
        for number, path in enumerate(row.get("screenshots", [])):
            evidence_id = f"E-UX-RUN-{round_number}-{case_id}-{number}"
            if evidence_id in existing_ids:
                continue
            entries.append({"evidenceId": evidence_id, "type": "test_run",
                            "round": round_number, "links": [deepcopy(link)], "path": path})
            existing_ids.add(evidence_id)
            added += 1
    _rebuild_ux_verify_entries(index, ledger, bid, round_number)
    return added


def _rebuild_ux_verify_entries(index: dict, ledger: dict, bid: str, round_number) -> None:
    """按 verification_result 格式重建本批 UX 验证结果证据（最新覆盖，uxEntries 池）。"""
    prefix = f"E-UX-VERIFY-{bid}-UX-"
    index["uxEntries"] = [
        entry for entry in index.get("uxEntries", [])
        if not (isinstance(entry, dict) and isinstance(entry.get("evidenceId"), str)
                and entry["evidenceId"].startswith(prefix))
    ]
    for issue in ledger.get("uxIssues", []):
        if not isinstance(issue, dict) or issue.get("batchId") != bid:
            continue
        for check in issue.get("verification", []):
            if not isinstance(check, dict):
                continue
            index["uxEntries"].append({
                "evidenceId": f"E-UX-VERIFY-{issue['issueId']}-{check.get('form')}-{check.get('checkId')}",
                "type": "verification_result", "round": round_number,
                "links": [{"issueId": issue["issueId"], "form": check.get("form"),
                           "checkId": check.get("checkId")}],
                "data": {"status": check.get("status"), "reason": check.get("reason")},
            })


def ux_evidence_screenshots(entries: list, om_root: Path, ux_ids: set) -> list:
    """evidence 中链接到 uxIssues 的 test_run 条目截图视图，供报告画廊精选。"""
    result = []
    root = om_root.resolve()
    for entry in entries:
        if entry.get("type") != "test_run" or not isinstance(entry.get("path"), str):
            continue
        if not any(isinstance(link, dict) and link.get("issueId") in ux_ids
                   for link in entry.get("links", [])):
            continue
        target = (root / entry["path"]).resolve()
        if not target.is_relative_to(root) or not target.is_file():
            continue
        mime = mimetypes.guess_type(target.name)[0]
        if mime not in IMAGE_MIMES:
            continue
        result.append({
            "evidenceId": entry["evidenceId"], "fileKey": str(target),
            "round": entry.get("round"), "links": entry.get("links", []),
            "src": f"data:{mime};base64,{base64.b64encode(target.read_bytes()).decode('ascii')}",
        })
    return result


def matrix_health_rows(runs: list) -> list:
    """跨轮收集 UX Health 用例行，供批次报告“测试结果”矩阵使用。

    并入本会话全部轮次的 Health 用例；相同页面出现多轮检测时，仅保留
    最新一轮的结果与 caseId（runs 按轮次升序，后一轮覆盖前一轮）。
    无法定位页面的行按 caseId 独立保留，不参与合并；非 Health 行不混入。
    """
    selected: dict = {}
    for run in runs:
        for row in run.get("effectiveResults", run.get("results", [])):
            if not isinstance(row, dict) or row.get("category") != "uxHealthTestCases":
                continue
            page = row.get("page")
            key = page if isinstance(page, str) and page else f"#{row.get('caseId')}"
            selected[key] = row
    return [selected[key] for key in sorted(selected)]


def ux_issue_models(ledger: dict, batch_id: str, all_rows: list) -> list:
    """批次报告的 uxIssues 展示模型：本批条目 + 按页关联的 Health 用例行。

    是否展示由调用方以 ``batch.uxCheck`` 判定；本函数不做门槛过滤。
    """
    health_rows = [row for row in all_rows if row.get("category") == "uxHealthTestCases"]
    models: list = []
    for ux_issue in ledger.get("uxIssues", []):
        if ux_issue.get("batchId") != batch_id:
            continue
        page = _ux_issue_page(ux_issue)
        rows_for_page = [row for row in health_rows if row.get("page") == page]
        models.append({**deepcopy(ux_issue), "planRows": rows_for_page})
    return models
