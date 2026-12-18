#!/usr/bin/env python3
"""补测（supplement test）账本程序：查找圈定目标、作废置未验证、按补测 run
回写重验结果，作废后可按清单 restore 回滚。

只操作 Workflow 账本与 evidence，不执行测试、不创建 run、不改写测试目录。
回写只覆盖本轮作废且重验的检查项：
- 未指定页面/用例时，修改对象为非 pass/fail 用例；
- 用户点名页面/用例时，先修改账本，按点名范围作废（页面含其全部用例）。

plan/invalidate 与测试后端无关（pipeline/builtin 两种模式通用）；
write-back 读取 pipeline 补测 run 产物，仅支持 pipeline（builtin 重验
结果经现行 put-verification 回写，语义相同）。回写成功后作废清单标记
writtenBack（幂等：重复 write-back 与 restore 均被拒绝）。
"""
from __future__ import annotations

import argparse
import json
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from onemulti.ledger import validate_ledger
from onemulti.pipeline_sync import match_check_coverage, refresh_verification
from onemulti.test_backend import (BackendError, backend, digest, input_digest,
                                   inside, next_display_round, read_json,
                                   read_run, verification_routes, write_json)
from onemulti.reporting import validate_evidence
from onemulti.ux import validate_ux_issues
from onemulti.ux_sync import (_health_case, _merge, _page_routes, _row_page,
                              _ux_issue_page, _verification_check)

MANIFEST_SCHEMA = "onemulti.supplementTest/v1"
NON_SUPPLEMENT_STATUSES = ("passed", "failed")


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")


def _next_seq(index: dict) -> int:
    seqs = [e["data"]["seq"] for e in [*index["entries"], *index.get("uxEntries", [])]
            if isinstance(e, dict) and isinstance(e.get("data"), dict)
            and isinstance(e["data"].get("seq"), int)]
    return 1 + max(seqs or [0])


def _matches_breakpoint(check: dict, breakpoint: str) -> bool:
    """断点↔形态映射：lg→tablet、md→foldable(expanded)/tablet(portrait)、sm→phone/foldable(folded)。"""
    form, orientation = check.get("form"), check.get("orientation")
    if breakpoint == "sm":
        return form == "phone" or (form == "foldable" and check.get("foldState") == "folded")
    if breakpoint == "md":
        return form == "foldable" or (form == "tablet" and orientation == "portrait")
    if breakpoint == "lg":
        return form == "tablet" and orientation in (None, "landscape")
    return False  # xl 等账本形态枚举外断点：无匹配条目，圈定为空时按话术处理


def resolve_scope(ledger: dict, bid: str, args: argparse.Namespace) -> tuple[str, list[dict], list[dict]]:
    """返回 (模式, 目标检查项列表, 涉及的 issue 对象列表)。"""
    issues = [i for i in ledger["issues"] if i.get("batchId") == bid]
    if args.page:
        mode = "page"
        matched = [i for i in issues if args.page in (i.get("pages") or [])]
        if not matched:
            raise BackendError(f"页面不在批次 {bid} 的 issues.pages 中: {args.page}")
    elif args.issue_id:
        mode = "issue"
        matched = [i for i in issues if i.get("issueId") == args.issue_id]
        if not matched:
            raise BackendError(f"批次 {bid} 中不存在该 Issue: {args.issue_id}")
    elif args.breakpoint:
        mode = "breakpoint"
        matched = issues
    else:
        mode = "unspecified"
        matched = issues
    targets: list[tuple[dict, dict]] = []
    skipped_not_modified = False
    for issue in matched:
        if issue.get("changeStatus") == "not_modified":
            # not_modified 不参与补测：pipeline 补测范围明确剔除（永不重验），
            # 圈入只会作废后永不回写、结论必落 not_run。
            skipped_not_modified = True
            continue
        for check in issue.get("verification", []):
            if mode in ("page", "issue"):
                targets.append((issue, check))
            elif check.get("status") not in NON_SUPPLEMENT_STATUSES:
                if mode == "breakpoint" and not _matches_breakpoint(check, args.breakpoint):
                    continue
                targets.append((issue, check))
    if not targets:
        hint = ("；点名范围内 Issue 均为 not_modified，不参与补测（pipeline 补测范围剔除）"
                if skipped_not_modified else "")
        if mode == "breakpoint":
            raise BackendError(f"断点 {args.breakpoint} 没有待补测用例（相关用例均已判定，"
                               f"或该断点不在账本形态枚举内）；请改用其他断点或点名页面/用例{hint}")
        raise BackendError("账本中没有待补测用例（相关用例均已判定）；"
                           f"若要重验已有结论的用例请点名页面或用例{hint}")
    return mode, targets, matched


def _multimodal_reconfirm_required(ledger: dict, bid: str, reasons: list[str | None]) -> bool:
    """上次明确跳过多模态且未写入有效后端选择时，补测前必须重新确认。

    跳过选项不写 batch.testBackend/uxCheck；此时 backend() 会缺省到 pipeline，
    若直接补测等于把用户已跳过的多模态静默打开。重新确认并写入字段后才放行。
    """
    batch = next(b for b in ledger["batches"] if b.get("batchId") == bid)
    if batch.get("testBackend") in {"pipeline", "builtin"}:
        return False
    return any(reason == "multimodal_declined_by_user" for reason in reasons)


def _multimodal_reconfirm_message() -> str:
    return ("上次已明确跳过多模态测试；补测这些设备/视觉检查前，需先重新确认是否使用多模态"
            "（按 verification.md 同一选项卡）并写入 batch.testBackend/uxCheck，再作废补测；"
            "仍选择跳过则保持 not_verified/multimodal_declined_by_user，不进入补测")


def _target_view(targets: list[tuple[dict, dict]]) -> list[dict]:
    view: dict[str, dict] = {}
    for issue, check in targets:
        item = view.setdefault(issue["issueId"], {"issueId": issue["issueId"],
                                                  "pages": issue.get("pages") or [], "checks": []})
        item["checks"].append({"checkId": check.get("checkId"), "routeId": check.get("routeId"),
                               "form": check.get("form"), "status": check.get("status")})
    return list(view.values())


def plan(om: Path, ledger: dict, index: dict, bid: str, args: argparse.Namespace) -> dict:
    mode, targets, _ = resolve_scope(ledger, bid, args)
    statuses = [c.get("status") for _, c in targets]
    return {"batchId": bid, "mode": mode, "issueIds": sorted({i["issueId"] for i, _ in targets}),
            "checks": len(targets),
            "multimodalReconfirmRequired": _multimodal_reconfirm_required(
                ledger, bid, [c.get("reason") for _, c in targets]),
            "nextSupplementTestRound": next_display_round(index, bid),
            "byStatus": {s: statuses.count(s) for s in sorted(set(statuses))},
            "targets": _target_view(targets), "written": False}


def invalidate_targets(ledger: dict, targets: list[tuple[dict, dict]]) -> list[dict]:
    """账本作废方法：目标检查项置 not_verified，reason 注明原状态（重验作废）。

    这是显式作废，不是填写测试结果（pipeline 测试结果仍由读取器同步）。
    reason 文案与业务轮同风格：只陈述事实、不携带补测概念。
    清单记录 originalStatus/originalReason，供 restore 回滚与回写矩阵使用
    （无结果且原状态明确的检查项须恢复原结论）。
    """
    record = []
    for issue, check in targets:
        original = check.get("status") or "not_verified"
        original_reason = check.get("reason")
        check.update(status="not_verified",
                     reason=f"重验作废（原状态 {original}）")
        record.append({"issueId": issue["issueId"], "checkId": check.get("checkId"),
                       "routeId": check.get("routeId"), "form": check.get("form"),
                       "originalStatus": original, "originalReason": original_reason})
    return record


def invalidate(om: Path, ledger: dict, bid: str, args: argparse.Namespace) -> dict:
    mode, targets, _ = resolve_scope(ledger, bid, args)
    if _multimodal_reconfirm_required(ledger, bid, [c.get("reason") for _, c in targets]):
        raise BackendError(_multimodal_reconfirm_message())
    record = invalidate_targets(ledger, targets)
    tmp_dir = om / "evidence" / "tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    manifest = {"schema": MANIFEST_SCHEMA, "batchId": bid, "mode": mode,
                "createdAt": _utc_now(),
                "page": args.page, "issueId": args.issue_id, "breakpoint": args.breakpoint,
                "issueIds": sorted({r["issueId"] for r in record}), "targets": record}
    stamp = _utc_now()
    manifest_path = tmp_dir / f"supplement-test-{bid}-{stamp}.json"
    number = 1
    while manifest_path.exists():  # 同秒多次作废不互相覆盖
        manifest_path = tmp_dir / f"supplement-test-{bid}-{stamp}-{number}.json"
        number += 1
    write_json(manifest_path, manifest)
    _persist(om, ledger)
    return {"batchId": bid, "mode": mode, "invalidated": len(record),
            "issueIds": manifest["issueIds"], "manifest": manifest_path.relative_to(om).as_posix(),
            "written": True}


def _derive_batch_test_conclusion(ledger: dict, bid: str) -> str | None:
    """批次测试结论重算（口径同现行规则，uxIssues 不参与）。

    任一 failed → failed；存在 not_verified → not_run（结论未形成）；
    其余（全部 passed/not_applicable）→ passed。批次无检查项时返回 None（不改动）。
    not_modified 的 Issue 不参与：账本规定其检查项恒为 not_verified，
    pipeline 补测范围亦明确剔除，计入会把含 not_modified 批次的结论钉死在 not_run。
    """
    statuses = [c.get("status") for i in ledger["issues"] if i.get("batchId") == bid
                and i.get("changeStatus") != "not_modified"
                for c in i.get("verification", [])]
    if not statuses:
        return None
    if "failed" in statuses:
        return "failed"
    if "not_verified" in statuses:
        return "not_run"
    return "passed"


def _matched_targets(om: Path, ledger: dict, issues: list[dict], rows: list[dict],
                     run_relative: str) -> set[str]:
    """本轮有实际结果行命中的 checkId 集合（与 refresh_verification 共用对题核算）。

    行与检查项的对题条件：plan 路由/目标页/页面一致，且 verificationRefs 的
    checkId 显式相等（或缺省时按覆盖目标交集命中）。用于区分“重验了但未通过/
    未覆盖”与“本轮根本没有结果行”——后者按回写矩阵恢复或保持原状。
    """
    requirements: list[dict] = []
    path = inside(om, run_relative) / "coverage-requirements.json"
    if path.is_file():
        requirements = read_json(path).get("issues", [])
    routes = verification_routes(om, ledger)
    matched: set[str] = set()
    for issue in issues:
        iid = issue["issueId"]
        associated = [r for r in rows if iid in r.get("issueIds", [])]
        for check in issue.get("verification", []):
            route = routes.get(check["routeId"])
            if route is None:
                continue
            _, check_rows, _, _ = match_check_coverage(
                iid, check, route["targetPage"], associated,
                {run_relative: requirements}, run_relative)
            if check_rows:
                matched.add(check["checkId"])
    return matched


def _scoped_warnings(warnings: list[str], issues: list[dict], wanted: dict[str, set[str]]) -> list[str]:
    """只保留本轮补测范围内检查项的缺行告警。

    refresh 对整 Issue 刷新，作废集外检查项也会产生“缺少……测试结果”类
    告警；这些检查项随后按回写矩阵恢复原值，其缺行不属本轮问题，呈报
    只会造成误导。run 级告警（不含 iid/checkId 前缀）原样保留。
    """
    scoped = {f'{issue["issueId"]}/{cid}' for issue in issues
              for cid in wanted.get(issue["issueId"], set())}
    kept = []
    for warning in warnings:
        head = warning.split(" ", 1)[0] if isinstance(warning, str) else ""
        if "/" in head and head not in scoped:
            continue
        kept.append(warning)
    return kept


def write_back(om: Path, ledger: dict, index: dict, bid: str, args: argparse.Namespace) -> dict:
    if args.manifest is None or args.run_dir is None:
        raise BackendError("write-back 需要 --manifest 与 --run-dir")
    next_round = next_display_round(index, bid)
    if args.round is None:
        args.round = next_round
    elif args.round != next_round:
        raise BackendError(f"--round 与补测轮次推导不一致：本次补测轮次应为 {next_round}"
                           f"（展示轮次轴既有最大值 + 1，不允许缺省折叠或跳号）")
    manifest = read_json(args.manifest)
    if manifest.get("schema") != MANIFEST_SCHEMA or manifest.get("batchId") != bid:
        raise BackendError("作废清单无效或不属于当前批次")
    if manifest.get("writtenBack"):
        raise BackendError(f"作废清单已于第 {manifest.get('writtenBackRound')} 轮回写，"
                           "请勿重复 write-back（幂等保护）")
    if _multimodal_reconfirm_required(
            ledger, bid, [t.get("originalReason") for t in manifest["targets"]]):
        raise BackendError(_multimodal_reconfirm_message())
    if backend(om, ledger, bid) != "pipeline":
        raise BackendError("write-back 仅支持 pipeline 补测 run 产物；builtin 后端按内置说明"
                           "采证后，经 put-verification 只回写本轮重验的检查项")
    wanted = {t["issueId"]: {c["checkId"] for c in manifest["targets"] if c["issueId"] == t["issueId"]}
              for t in manifest["targets"]}
    issues = [i for i in ledger["issues"] if i["issueId"] in wanted and i.get("batchId") == bid]
    snapshot = {i["issueId"]: {c.get("checkId"): deepcopy(c) for c in i.get("verification", [])}
                for i in issues}
    root = args.run_dir.resolve()
    if not root.is_dir() or not root.is_relative_to((om / "output").resolve()):
        raise BackendError("结果目录必须是 .onemulti/output 下已有的目录")
    relative = root.relative_to(om.resolve()).as_posix()
    clash = next((e for e in index.get("entries", [])
                  if isinstance(e, dict) and e.get("type") == "test_run"
                  and isinstance(e.get("data"), dict)
                  and e["data"].get("runDir") == relative), None)
    if clash is not None:
        raise BackendError(f"结果目录已登记为 evidence {clash['evidenceId']}，请勿重复回写")
    # 冻结摘要只算一次：临时 record 与登记 record（register_evidence）复用同值；
    # 范围不变时与业务 begin 登记值恒等（input_digest 排除回写字段，探针已证）。
    frozen_digests = {"routeDigest": digest(verification_routes(om, ledger)),
                      "inputDigest": input_digest(ledger, bid)}
    # 轮次拆分：补测轮号不进业务 round 字段（round 恒为业务修复轮 1..5，补测
    # 轮号只存 data.supplementTestRound）；临时 record 必须携带冻结 digest，否则
    # 读取器会以“路由/范围已变化”拒绝本 run 并把全部目标静默洗成 not_verified。
    record = {"evidenceId": "supplement-test", "type": "test_run", "round": None, "links": [],
              "data": {"backend": "pipeline", "batchId": bid, "runDir": relative, "finished": True,
                       **frozen_digests}}
    run = read_run(om, ledger, record)
    rows = [r for r in run.get("effectiveResults", run.get("results", []))
            if r.get("category") == "adaptTestCases" and not r.get("carriedForward")]
    filtered = {**run, "results": rows, "effectiveResults": rows,
                "warnings": list(run.get("warnings", []))}
    warnings = _scoped_warnings(
        refresh_verification(om, issues, filtered, ledger=ledger), issues, wanted)
    # 回写矩阵（只更新本轮实际重验的检查项）：
    # - 有本轮结果行：落 refresh 新状态；reason 按业务轮同款填写逻辑（refresh
    #   已按判定写好：passed 无 reason，其余为结果原因与提示），不追加任何
    #   轮次标记——轮次归属由 evidence 记录，报告不区分补测概念；
    # - 无结果行且原状态明确（passed/failed）：恢复 originalStatus/originalReason，
    #   补测不允许在未实际重验时改变既有结论；
    # - 无结果行且原状态未明确：保持作废后的 not_verified（诚实欠账，不恢复）。
    # 点名范围之外的检查项恢复原值（refresh 按整 Issue 刷新）。
    matched_checks = _matched_targets(om, ledger, issues, rows, relative)
    origin = {(t["issueId"], t["checkId"]): t for t in manifest["targets"]}
    restored_outside = 0
    restored_unreverified = 0
    updated: list[str | None] = []
    for issue in issues:
        keep = wanted.get(issue["issueId"], set())
        for position, check in enumerate(issue.get("verification", [])):
            cid = check.get("checkId")
            if cid not in keep:
                issue["verification"][position] = snapshot[issue["issueId"]][cid]
                restored_outside += 1
                continue
            if cid in matched_checks or check.get("status") in ("passed", "failed", "not_applicable"):
                updated.append(check.get("status"))
                continue
            source_record = origin.get((issue["issueId"], cid))
            original_status = source_record.get("originalStatus") if source_record else None
            if original_status in NON_SUPPLEMENT_STATUSES:
                check["status"] = original_status
                check["reason"] = source_record.get("originalReason")
                restored_unreverified += 1
            else:
                issue["verification"][position] = snapshot[issue["issueId"]][cid]
    conclusion = _derive_batch_test_conclusion(ledger, bid)
    previous_conclusion = None
    if conclusion is not None:
        batch = next(b for b in ledger["batches"] if b.get("batchId") == bid)
        previous_conclusion = batch.get("testConclusion", "not_run")
        batch["testConclusion"] = conclusion
    ux_warnings, ux_created, ux_updated = sync_ux_issues_supplement_test(om, ledger, run, bid)
    register_evidence(index, bid, relative, args.round, manifest, frozen_digests)
    _persist(om, ledger, index)
    # 回写成功后消费清单（幂等）：标记 writtenBack，重复 write-back/restore 拒绝。
    manifest["writtenBack"] = True
    manifest["writtenBackRound"] = args.round
    manifest["writtenBackAt"] = _utc_now()
    try:
        write_json(args.manifest, manifest)
    except OSError:
        pass  # 清单标记失败不回滚账本；重复回写会被 runDir 查重兜底拦截
    return {"batchId": bid, "round": args.round, "reverified": len(updated),
            "counts": {s: updated.count(s) for s in sorted(set(updated))},
            "testConclusion": conclusion,
            "testConclusionPrevious": (previous_conclusion
                                       if previous_conclusion != conclusion else None),
            "restoredOutsideScope": restored_outside,
            "restoredUnreverified": restored_unreverified,
            "warnings": [*warnings, *ux_warnings],
            "uxIssuesCreated": ux_created, "uxIssuesUpdated": ux_updated, "written": True}


def sync_ux_issues_supplement_test(om: Path, ledger: dict, run: dict, bid: str) -> tuple[list[str], int, int]:
    """补测轮 UX 新建+按断点覆盖同步：同页不产生重复条目。

    - 仅统计 uxHealthTestCases 中 status=failed 的用例（advisory 建议项不计入）；
    - 无可用路由的页面不计入 uxIssues（仅告警暴露路由缺口）；
    - 页面无既有条目时新建条目（issueId 按本批现有序号顺延）；同页已有条目
      时不新建第二条，本轮失败用例按断点并入——断点相同（form 相同）的用例
      结果覆盖该断点既有条目，新断点追加为新增用例；problem/rootCause 与
      既有文本按出现顺序去重合并，targetForms 按合并后失败用例重算——多次
      补测同一页面不产生重复条目；
    - 本轮无失败/无 UX 结果时不改账：不移除、不降级、不标通过，补测检测
      不构成对既有条目的复验，也不产生假闭环。
    """
    batch = next((b for b in ledger.get("batches", []) if isinstance(b, dict)
                  and b.get("batchId") == bid), {})
    if batch.get("testBackend", "pipeline") != "pipeline" or not batch.get("uxCheck"):
        return [], 0, 0
    rows = [r for r in run.get("effectiveResults", run.get("results", []))
            if r.get("category") == "uxHealthTestCases"]
    warnings: list[str] = []
    if not rows:
        return warnings, 0, 0
    page_routes = _page_routes(om, ledger)
    batch_pages = set(batch.get("pages", [])) if isinstance(batch.get("pages"), list) else set()
    pages: dict[str, dict] = {}
    for row in rows:
        page = _row_page(row, page_routes)
        if not isinstance(page, str) or not page:
            warnings.append(f"UX 规范用例 {row.get('caseId')} 无法定位页面，未计入 uxIssues")
            continue
        if page not in batch_pages:
            warnings.append(f"UX 规范用例 {row.get('caseId')} 的页面 {page} 不属于批次 {bid}，未计入 uxIssues")
            continue
        case = _health_case(om, run, row)
        if case is None:
            continue
        entry = pages.setdefault(page, {"forms": set(), "cases": {}})
        if case["status"] == "failed":
            entry["forms"].add(case["form"])
        entry["cases"][(case["form"], case["caseId"])] = case
    ux_issues = ledger.setdefault("uxIssues", [])
    created = updated = 0
    for page, data in sorted(pages.items()):
        failing_cases = [c for c in sorted(data["cases"].values(), key=lambda c: (c["caseId"], c["form"]))
                         if c["status"] == "failed"]
        if not failing_cases:
            continue  # 无失败不处理：不移除、不降级、不闭环
        usable = next((r.get("routeId") for r in page_routes.get(page, [])
                       if r.get("batchId") == bid and r.get("steps")
                       and isinstance(r.get("routeId"), str)), None)
        if usable is None:
            warnings.append(f"UX 规范用例页面 {page} 无可用路由，未计入 uxIssues")
            continue
        new_checks = [_verification_check(c, usable) for c in failing_cases]
        new_problem = _merge([t for c in failing_cases for t in c["types"]])
        new_root_cause = _merge([d for c in failing_cases for d in c["descriptions"]])
        position = next((i for i, issue in enumerate(ux_issues) if isinstance(issue, dict)
                         and issue.get("batchId") == bid
                         and _ux_issue_page(issue) == page), None)
        if position is None:
            used = {i.get("issueId") for i in ux_issues if isinstance(i, dict)}
            number = 1
            while f"{bid}-UX-{number:03d}" in used:
                number += 1
            ux_issues.append({
                "issueId": f"{bid}-UX-{number:03d}", "batchId": bid, "pages": [page],
                "targetForms": sorted(data["forms"]),
                "problem": new_problem,
                "source": "ux_health",
                "rootCause": new_root_cause,
                "proposal": "", "plannedFiles": [page],
                "verification": new_checks,
                "changeStatus": "pending",
            })
            created += 1
        else:
            # 同页已有条目：断点相同（form 相同）的用例结果覆盖，新断点追加；
            # 问题与根因按出现顺序去重合并——多次补测同页不产生重复条目。
            target = ux_issues[position]
            new_forms = {check["form"] for check in new_checks}
            kept = [check for check in target.get("verification", [])
                    if isinstance(check, dict) and check.get("form") not in new_forms]
            merged = sorted([*kept, *new_checks],
                            key=lambda c: (str(c.get("form") or ""), str(c.get("checkId") or "")))
            target["verification"] = merged
            target["targetForms"] = sorted({check["form"] for check in merged
                                            if isinstance(check.get("form"), str)})
            # 按"；"分词后去重合并：整串去重会把同一问题在多轮补测中逐轮累积
            # （如"P1；T2；P1"），分词去重保证重复检出不再追加重复文本。
            target["problem"] = _merge([*target.get("problem", "").split("；"),
                                        *new_problem.split("；")])
            target["rootCause"] = _merge([*target.get("rootCause", "").split("；"),
                                          *new_root_cause.split("；")])
            updated += 1
    if created or updated:
        warnings.append(f"补测轮 UX 检测新建 {created} 条、按断点合并更新 {updated} 条 uxIssues"
                        f"（同页不产生重复条目）")
    return warnings, created, updated


def register_evidence(index: dict, bid: str, run_relative: str, round_number: int,
                      manifest: dict, frozen_digests: dict) -> dict:
    """登记补测 run 来源（冻结摘要由 write-back 统一计算传入，临时与登记 record 同值复用）。

    轮次拆分：evidence round 字段恒为 null（round 是业务修复轮 1..5 专用），
    补测轮号存 data.supplementTestRound，并同值写 data.displayRound（展示轮次
    轴顺延口径：该批展示轮次既有最大值 + 1）。登记 record 必须带 routeDigest +
    inputDigest，否则读取器拒绝复用本 run。isSupplementaryTest 标记使记录不进
    业务轮池（runs_for/active_runs 过滤）。
    """
    ids = {e["evidenceId"] for e in [*index["entries"], *index.get("uxEntries", [])]}
    number = 1
    while f"E-TEST-RUN-{number}" in ids:
        number += 1
    data = {"backend": "pipeline", "batchId": bid, "runDir": run_relative, "finished": True,
            "seq": _next_seq(index), **frozen_digests,
            "displayRound": round_number,
            "isSupplementaryTest": True, "supplementTestRound": round_number}
    record = {"evidenceId": f"E-TEST-RUN-{number}", "type": "test_run", "round": None,
              "links": [{"issueId": iid} for iid in manifest.get("issueIds", [])], "data": data}
    index["entries"].append(record)
    return record


def restore(om: Path, ledger: dict, bid: str, args: argparse.Namespace) -> dict:
    """按作废清单回滚：目标检查项恢复 originalStatus/originalReason。

    用途：invalidate 之后补测被拒或中止时，撤销作废、恢复账本（清单里原
    状态/原因齐备，纯数据回滚）。补测已 write-back 的清单不允许 restore，
    防止把重验结果冲掉。
    """
    if args.manifest is None:
        raise BackendError("restore 需要 --manifest（invalidate 输出的作废清单）")
    manifest = read_json(args.manifest)
    if manifest.get("schema") != MANIFEST_SCHEMA or manifest.get("batchId") != bid:
        raise BackendError("作废清单无效或不属于当前批次")
    if manifest.get("writtenBack"):
        raise BackendError(f"作废清单已于第 {manifest.get('writtenBackRound')} 轮回写，"
                           "补测结果已落账，请勿 restore")
    restored = 0
    missing: list[str] = []
    for target in manifest["targets"]:
        issue = next((i for i in ledger["issues"] if i["issueId"] == target["issueId"]
                      and i.get("batchId") == bid), None)
        check = next((c for c in issue.get("verification", [])
                      if c.get("checkId") == target["checkId"]), None) if issue else None
        if check is None:
            missing.append(f'{target["issueId"]}/{target["checkId"]}')
            continue
        if check.get("status") != "not_verified":
            raise BackendError(f'{target["issueId"]}/{target["checkId"]} 当前状态为 '
                               f'{check.get("status")}，不是作废态；若补测已回写请勿 restore')
        check["status"] = target.get("originalStatus") or "not_verified"
        check["reason"] = target.get("originalReason")
        restored += 1
    if missing:
        raise BackendError("作废清单中的目标已不在账本中: " + ", ".join(sorted(set(missing))))
    try:
        args.manifest.unlink()
    except OSError:
        pass  # 清单删除失败不阻断恢复；保留的清单重复 restore 会因非作废态被拒
    return {"batchId": bid, "restored": restored,
            "manifest": args.manifest.name, "written": True}


def _persist(om: Path, ledger: dict, index: dict | None = None,
             index_path: Path | None = None) -> None:
    errors = validate_ledger(ledger)
    if errors:
        raise BackendError("; ".join(errors))
    ux_errors = validate_ux_issues(ledger)
    if ux_errors:
        raise BackendError("uxIssues 校验失败: " + "; ".join(ux_errors))
    ledger_path = om / "decisions.json"
    if index is None:
        previous = read_json(ledger_path)
        try:
            write_json(ledger_path, ledger)
        except OSError:
            write_json(ledger_path, previous)
            raise
        return
    validate_evidence(index, ledger, om)
    index_path = index_path or (om / "evidence" / "index.json")
    previous_ledger, previous_index = read_json(ledger_path), read_json(index_path)
    try:
        write_json(index_path, index)
        write_json(ledger_path, ledger)
    except OSError:
        write_json(index_path, previous_index)
        write_json(ledger_path, previous_ledger)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("plan", "invalidate", "write-back", "restore"))
    parser.add_argument("project", nargs="?", default=".")
    parser.add_argument("--batch-id", help="批次；缺省为 task.currentBatch")
    parser.add_argument("--page", help="点名补测的页面（账本 issues.pages 成员）")
    parser.add_argument("--issue-id", help="点名补测的 Issue（用例组）")
    parser.add_argument("--breakpoint", help="按断点圈定欠账（sm/md/lg）；仅作查找/作废的过滤维度，不进入交接 JSON")
    parser.add_argument("--manifest", type=Path, help="invalidate 输出的作废清单；write-back/restore 必填")
    parser.add_argument("--run-dir", type=Path, help="补测 run 结果目录；write-back 必填")
    parser.add_argument("--round", type=int, help="补测轮次；缺省由程序自动创建（展示轮次轴既有最大 + 1），显式传入时校验一致")
    args = parser.parse_args()
    if sum(bool(v) for v in (args.page, args.issue_id, args.breakpoint)) > 1:
        print("ERROR: page/issue-id/breakpoint 只能指定一个；未指定即为全量欠账补测", file=sys.stderr)
        return 2
    om = Path(args.project).resolve() / ".onemulti"
    try:
        if not (om / "decisions.json").is_file():
            raise BackendError("ledger_missing: 当前工程没有 .onemulti 任务账本（decisions.json 不存在），"
                               "没有可接续的批次与用例，无法按补测处理；"
                               "请按 verification-supplement.md §1.2 话术 B 提示用户确认处理方式")
        ledger = read_json(om / "decisions.json")
        index = read_json(om / "evidence" / "index.json")
        errors = validate_ledger(ledger)
        if errors or index.get("taskId") != ledger["task"]["taskId"]:
            raise BackendError("账本无效或 evidence 不属于本任务: " + "; ".join(errors))
        bid = args.batch_id or ledger["task"]["currentBatch"]
        if not any(b["batchId"] == bid for b in ledger["batches"]):
            raise BackendError(f"批次不存在: {bid}")
        if args.action == "plan":
            print(json.dumps(plan(om, ledger, index, bid, args), ensure_ascii=False))
            return 0
        if args.action == "invalidate":
            print(json.dumps(invalidate(om, ledger, bid, args), ensure_ascii=False))
            return 0
        if args.action == "restore":
            result = restore(om, ledger, bid, args)
            _persist(om, ledger)
            print(json.dumps(result, ensure_ascii=False))
            return 0
        result = write_back(om, ledger, index, bid, args)
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except (BackendError, OSError, KeyError, TypeError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
