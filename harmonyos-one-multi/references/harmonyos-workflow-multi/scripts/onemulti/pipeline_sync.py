"""Refresh outer Issue.verification from read-only ADAPT results.

Only status/reason change. Test runs retain progress, cases and history; UX
health never becomes a second Issue list or a replacement acceptance plan.
"""
from copy import deepcopy
from pathlib import Path

from .test_backend import (BackendError, active_runs, backend, display_round, inside,
                           read_json, read_runs, selected_issues, supplement_test_runs_for,
                           ux_runs_for, verification_routes, write_json)

from .ux import sync_ux_issues

def match_check_coverage(iid: str, check: dict, target_page: str, associated: list[dict],
                         requirements: dict[str, list], default_source: str
                         ) -> tuple[list[dict], list[dict], set[str], set[str]]:
    """单个检查项的候选行筛选与对题覆盖核算（业务轮 refresh 与补测回写共用）。

    返回 (candidates, matched, covered, expected)：
    - candidates：plan 路由/目标页/页面一致且无 bindingError 的候选行；
    - expected：候选行激活其来源 run（缺省回退 default_source）为本检查项
      声明的覆盖目标，各来源目标取并集——行是否携带本检查项的证据不影响
      登记；matched/covered 为 refs 命中声明目标的行与覆盖到的目标并集。
    """
    candidates: list[dict] = []
    expected: set[str] = set()
    for row in associated:
        plan = row.get("plan", {})
        if row.get("bindingError") or plan.get("routeId") != check["routeId"]:
            continue
        if plan.get("targetPage") != target_page or row.get("pageIdentity", {}).get("sourcePath") != target_page:
            continue
        candidates.append(row)
        source = row.get("sourceRun", default_source)
        targets = [t for req in requirements.get(source, []) if req.get("issueId") == iid
                   for t in req.get("targets", [])]
        expected |= {t["id"] for t in targets
                     if t.get("checkId") == check["checkId"]
                     and t.get("routeId") == check["routeId"] and t.get("targetPage") == target_page
                     and check["form"] in t.get("sourceForms", [])}
    matched: list[dict] = []
    covered: set[str] = set()
    for row in candidates:
        refs = [ref for ref in row.get("verificationRefs", [])
                if ref.get("checkId") in (None, check["checkId"])
                and set(ref.get("coverageTargetIds", []) or []) & expected]
        if refs:
            matched.append(row)
            covered.update(tid for ref in refs
                           for tid in ref.get("coverageTargetIds", []) if tid in expected)
    return candidates, matched, covered, expected


def refresh_verification(om: Path, issues: list[dict], run: dict, *, ledger: dict) -> list[str]:
    """Match declared checks and coverage targets; testing owns its fingerprints.

    覆盖按检查项跨来源聚合：全部候选行（含 carriedForward 继承行，不论
    sourceRun 指向哪个 run）的覆盖贡献取并集，与该检查项声明的全部覆盖
    目标比对——复验结果天然多来源（供给收窄、声明全量沿用），证据与声明
    不要求同源；按来源分组核算会在拼装结果上产生必然缺口。
    """
    warnings = []
    routes = verification_routes(om, ledger)
    rows = run.get("effectiveResults", run.get("results", []))
    requirements = {}
    for source in {r.get("sourceRun", run.get("runDir")) for r in rows} - {None}:
        path = inside(om, source) / "coverage-requirements.json"
        try:
            requirements[source] = read_json(path).get("issues", []) if path.is_file() else []
        except BackendError as error:
            warnings.append(str(error))
            requirements[source] = []
    for issue in issues:
        iid = issue["issueId"]
        associated = [r for r in rows if r.get("category") == "adaptTestCases" and iid in r.get("issueIds", [])]
        if not issue.get("verification"):
            warnings.append(f"{iid} 缺少已确认的 verification，无法回写检查状态")
        for check in issue.get("verification", []):
            target_page = routes[check["routeId"]]["targetPage"]
            candidates, matched, covered, expected = match_check_coverage(
                iid, check, target_page, associated, requirements, run.get("runDir"))
            notes = []
            if not matched:
                notes.append(f"{iid}/{check['checkId']} 缺少页面、路由与检查项一致的测试结果")
            if expected and expected - covered:
                notes.append(f"{iid}/{check['checkId']} 缺少部分已声明覆盖目标的测试结果")
            if candidates and not expected:
                notes.append(f"{iid}/{check['checkId']} 缺少与原检查、路由及页面对应的覆盖目标")
            if matched and not all(row.get("carriedForward") for row in matched):
                notes.extend(run.get("warnings", []))
            statuses = [row["status"] for row in matched]
            status = ("failed" if "failed" in statuses else "not_verified" if notes or not statuses
                      or "not_verified" in statuses else "not_applicable"
                      if all(s == "not_applicable" for s in statuses) else "passed")
            # 保底线：已通过项不回退未验证——本轮缺少可核算覆盖时保留上轮
            # 通过结论，只有真实失败才推翻已验证成果；保留事件仍进 warnings。
            if status == "not_verified" and check.get("status") == "passed":
                status = "passed"
                notes.append(f"{iid}/{check['checkId']} 本轮缺少可核算覆盖，保留上轮已通过状态")
            reasons = [row.get("reason") or "测试尚未完成" for row in matched if row["status"] != "passed"]
            check.update(status=status, reason=None if status == "passed" else
                         "；".join(dict.fromkeys([*notes, *reasons])) or "测试尚未完成")
            warnings.extend(notes)
    return list(dict.fromkeys(warnings))


def _record_seq(entry: dict) -> int:
    """记录的时间序：data.seq（begin 登记时写入，跨池全局递增）。"""
    seq = (entry.get("data") or {}).get("seq")
    return seq if isinstance(seq, int) and seq > 0 else 0


def projection_record(index: dict, records: list[dict], batch: str) -> dict:
    """按时间取最新的 test_run 记录作为投影来源，不区分业务轮还是补测轮。

    以展示轮次轴比较（displayRound 优先，缺省回退 round/supplementTestRound，
    与 reporting._eff_round 同口径），同号时按 seq 时间序决胜。哪个轮最新
    就用哪个轮的产物投影——补测 write-back 落账后不再被旧业务轮覆盖。
    """
    pool = [*records, *supplement_test_runs_for(index, batch)]
    return max(pool, key=lambda record: (display_round(record) or 0, _record_seq(record)))


def _supplement_scoped_refresh(om: Path, issues: list[dict], run: dict, *, ledger: dict) -> list[str]:
    """补测轮是子集结果：只投影本轮有候选结果行的检查项（write-back 回写
    矩阵同口径）；无候选行的检查项保持账本原值，防止整批刷新把未重验项
    （含 not_applicable 占位）洗成 not_verified。"""
    snapshot = {(issue["issueId"], c.get("checkId")): deepcopy(c)
                for issue in issues for c in issue.get("verification", [])}
    warnings = refresh_verification(om, issues, run, ledger=ledger)
    routes = verification_routes(om, ledger)
    rows = run.get("effectiveResults", run.get("results", []))
    source = run.get("runDir")
    requirements = {}
    if source:
        path = inside(om, source) / "coverage-requirements.json"
        requirements = {source: read_json(path).get("issues", [])} if path.is_file() else {source: []}
    restored: set[str] = set()
    for issue in issues:
        iid = issue["issueId"]
        associated = [r for r in rows if r.get("category") == "adaptTestCases"
                      and iid in r.get("issueIds", [])]
        for position, check in enumerate(issue.get("verification", [])):
            route = routes.get(check["routeId"])
            if route is None:
                continue
            candidates, _, _, _ = match_check_coverage(
                iid, check, route["targetPage"], associated, requirements, source)
            if candidates:
                continue
            original = snapshot.get((iid, check.get("checkId")))
            if original is not None:
                issue["verification"][position] = original
                restored.add(f'{iid}/{check.get("checkId")}')
    scoped = []
    for warning in warnings:
        head = warning.split(" ", 1)[0] if isinstance(warning, str) else ""
        if "/" in head and head in restored:
            continue
        scoped.append(warning)
    return scoped


def project_display_latest(om: Path, ledger: dict, index: dict, batch: str,
                           records: list[dict], issues: list[dict]) -> tuple[list[str], dict, dict]:
    """取最新 test_run 投影 verification（渲染与同步共用）。

    返回 (warnings, run, target)。结果隔离：补测轮只消费本轮实际结果行
    （剔除回归继承的 carriedForward 行，与 write-back 同口径），不继承、
    不修改业务轮结果；业务轮按整批刷新（含沿用前轮的继承行）。
    """
    target = projection_record(index, records, batch)
    if target.get("round") is None or target["data"].get("isSupplementaryTest"):
        # target 选自业务轮池时已在 records 内（如旧记录缺 round），重复追加
        # 会使 read_runs 把同一 run 读取两次；只有补测池记录才需要并入。
        pool = records if any(target is record for record in records) else [*records, target]
        run = read_runs(om, ledger, pool)[-1]
        own_rows = [r for r in run.get("effectiveResults", run.get("results", []))
                    if r.get("category") == "adaptTestCases" and not r.get("carriedForward")]
        isolated = {**run, "results": own_rows, "effectiveResults": own_rows,
                    "warnings": list(run.get("warnings", []))}
        return _supplement_scoped_refresh(om, issues, isolated, ledger=ledger), isolated, target
    run = read_runs(om, ledger, records)[-1]
    return refresh_verification(om, issues, run, ledger=ledger), run, target


def sync_batch(om: Path, ledger: dict, index: dict, bid: str, *, interrupted: bool = False,
               resume: bool = False, ux_repair: bool = False) -> list[str]:
    if backend(om, ledger, bid) != "pipeline":
        return []
    # 轮次池隔离：UX 修复验证轮的证据在 index.uxEntries，Issue 轮在 index.entries；
    # 两池分别计数，互不挤占 latest 轮次（报告统计只读 Issue 侧）。
    records = ux_runs_for(index, bid) if ux_repair else active_runs(index, bid)
    issues = selected_issues(ledger, bid)
    if not records or records[-1]["data"]["backend"] != "pipeline":
        # Selecting a backend is not a test invocation. In particular, rendering
        # a basic-only batch must not erase failures or explicit user declines.
        return []
    if interrupted or resume:
        records[-1]["data"]["interrupted"] = interrupted
    warnings: list[str] = []
    if ux_repair:
        # UX 修复轮（begin 标记 uxRepair）：只同步 uxIssues，不刷新外层 Issue——
        # 其结果不含 ADAPT 用例，按外层口径刷新会把已通过结果洗成未验证。
        run = read_runs(om, ledger, records)[-1]
        warnings.extend(sync_ux_issues(om, ledger, index, run, bid))
        return warnings
    if interrupted or resume:
        # 显式中断/恢复读取针对刚绑定的业务 run，不按展示轴重新选择。
        run = read_runs(om, ledger, records)[-1]
        warnings = refresh_verification(om, issues, run, ledger=ledger)
    else:
        # 取最新 test_run（不区分业务轮/补测轮）投影：补测 write-back 落账
        # 后不再被旧业务轮覆盖。结果隔离——补测轮只投影本轮实际结果行，不
        # 修改业务轮结果；其 UX Health 经 write-back 新建+按断点覆盖通道落
        # 账，本同步不再聚合补测 run 的 Health 行。
        warnings, run, target = project_display_latest(om, ledger, index, bid, records, issues)
        if target.get("round") is None or target["data"].get("isSupplementaryTest"):
            return warnings
    # UX Health 每轮读取后都按最新覆盖同步 uxIssues（非 pipeline 或未开启
    # uxCheck 时读取器内部直接跳过）：显式读取轮优先；恢复/报告重放按跨池
    # seq 选 UX 通道最新轮——Issue 轮较新时检测快照随新一轮覆盖，UX 修复轮
    # 较新时重放修复回写（幂等），避免旧检测轮冲掉修复轮的回写状态。
    latest_ux = ux_runs_for(index, bid)
    if latest_ux and _record_seq(latest_ux[-1]) > _record_seq(records[-1]):
        run = read_runs(om, ledger, [latest_ux[-1]])[-1]
    warnings.extend(sync_ux_issues(om, ledger, index, run, bid))
    return warnings


def sync_project(om: Path, batch_ids: list[str] | None = None, *, interrupted: bool = False) -> list[str]:
    """Recovery/status/report entrypoint. Atomic, idempotent Workflow-only refresh."""
    from .ledger import validate_ledger
    from .reporting import validate_evidence
    from .ux import validate_ux_issues
    ledger_path, index_path = om / "decisions.json", om / "evidence/index.json"
    ledger, index = read_json(ledger_path), read_json(index_path)
    errors = validate_ledger(ledger)
    if errors or index.get("taskId") != ledger["task"]["taskId"]:
        raise BackendError("账本或任务来源无效: " + "; ".join(errors))
    original, original_index = deepcopy(ledger), deepcopy(index)
    warnings = []
    for batch in ledger["batches"]:
        if batch_ids is None or batch["batchId"] in batch_ids:
            warnings.extend(sync_batch(om, ledger, index, batch["batchId"], interrupted=interrupted))
    errors = validate_ledger(ledger)
    if errors:
        raise BackendError("; ".join(errors))
    ux_errors = validate_ux_issues(ledger)
    if ux_errors:
        raise BackendError("uxIssues 校验失败: " + "; ".join(ux_errors))
    if ledger != original or index != original_index:
        validate_evidence(index, ledger, om)
        if read_json(ledger_path) != original or read_json(index_path) != original_index:
            return list(dict.fromkeys([*warnings, "同步期间账本或证据已更新，本次未覆盖，请重试同步"]))
        try:
            if index != original_index:
                write_json(index_path, index)
            if ledger != original:
                write_json(ledger_path, ledger)
        except OSError:
            write_json(index_path, original_index)
            write_json(ledger_path, original)
            raise
    return list(dict.fromkeys(warnings))
