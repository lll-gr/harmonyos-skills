"""Bind testing sources; pipeline cases and verdicts belong to the testing Skill.

Workflow supplies verification intent. External ADAPT facts are synchronized by
pipeline_sync; health checks and detailed evidence remain in the testing run.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import tempfile

from .ux_sync import ux_issue_unclosed


class BackendError(ValueError):
    pass


def read_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise BackendError(f"无法读取 {path.name}: {error}") from error
    if not isinstance(value, dict):
        raise BackendError(f"{path.name} 必须为 JSON 对象")
    return value


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=f".{path.name}-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def backend(om: Path, ledger: dict | None = None, batch: str | None = None) -> str:
    if ledger is not None:
        batch = batch or ledger["task"]["currentBatch"]
        selected = next((b.get("testBackend") for b in ledger["batches"] if b["batchId"] == batch), None)
        if selected is not None:
            if selected not in {"builtin", "pipeline"}:
                raise BackendError("batch.testBackend 只接受 builtin/pipeline")
            return selected
    path = om / "verification-config.json"
    value = read_json(path) if path.exists() else {"testBackend": "pipeline"}
    if set(value) != {"testBackend"} or value["testBackend"] not in {"builtin", "pipeline"}:
        raise BackendError("verification-config.json 只接受 testBackend=builtin/pipeline")
    return value["testBackend"]


def inside(root: Path, value: str) -> Path:
    """Read either relative path style without permitting roots or traversal."""
    if not isinstance(value, str) or not value or ":" in value:
        raise BackendError("产物路径必须是相对路径")
    relative = PureWindowsPath(value) if "\\" in value else PurePosixPath(value)
    if relative.anchor or ".." in relative.parts:
        raise BackendError("产物路径不得越界")
    path = root.joinpath(*relative.parts).resolve()
    if not path.is_relative_to(root.resolve()):
        raise BackendError("产物路径不得越界")
    return path


def digest(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def selected_issues(ledger: dict, batch: str) -> list[dict]:
    return [i for i in ledger["issues"] if i["batchId"] == batch and i["changeStatus"] == "modified"]


def input_digest(ledger: dict, batch: str) -> str:
    """Bind outer Issue scope and check identity, not editable SPEC text.

    验收文字（check 描述）属二轮 SPEC 可校准内容，不参与摘要：校准后旧
    run 摘要保持一致、结果仍可复用。范围与检查项标识（issueId/pages 与
    form/checkId/routeId 等）变化仍触发拒复用。status/reason 为回写字段，
    同样不参与。
    """
    fields = ("issueId", "batchId", "pages", "domain", "targetForms")
    return digest({"taskId": ledger["task"]["taskId"], "targetForms": ledger["task"]["targetForms"],
                   "issues": [{**{k: i.get(k) for k in fields}, "verification": [
                       {k: check[k] for k in ("form", "checkId", "routeId") if k in check}
                       for check in i.get("verification", [])]}
                              for i in sorted(selected_issues(ledger, batch), key=lambda i: i["issueId"])]})


def ux_input_digest(ledger: dict, batch: str) -> str:
    """Bind UX repair scope: the batch's uxIssues and stable scope fields.

    UX 修复验证轮独立于外层 Issue 循环，输入绑定 uxIssues 范围——外层
    Issue 清单变化不得使已登记的 UX 复验 run 失效（反之亦然）。
    UX 契约：verification 是跨轮重建字段（检测轮按检出覆盖、修复轮按
    复验结果全量回写且含通过项，见 verification-ux.md「检测结果落账」
    「UX 修复验证轮」），检查项组成与 form/routeId 组合同样随轮变化，
    摘要只冻结条目级稳定范围 issueId/pages/targetForms——否则 begin 后
    sync 按复验 run 重建 verification 即令 read 的摘要校验恒失败，把
    真实结果错误降级为 not_verified。
    """
    fields = ("issueId", "batchId", "pages", "targetForms")
    ux_issues = sorted((i for i in ledger.get("uxIssues", [])
                        if isinstance(i, dict) and i.get("batchId") == batch),
                       key=lambda i: i["issueId"])
    return digest({"taskId": ledger["task"]["taskId"], "targetForms": ledger["task"]["targetForms"],
                   "uxIssues": [{k: i.get(k) for k in fields} for i in ux_issues]})


def verification_routes(om: Path, ledger: dict) -> dict[str, dict]:
    """Resolve acceptance targets from the registered route map, never Issue text."""
    from .route_map import RouteMapError, load_route_map, validate_verification_routes
    try:
        route_path = inside(om, ledger["task"]["routeMap"])
        batches = {b["batchId"]: set(b["pages"]) for b in ledger["batches"]}
        route_map = load_route_map(str(route_path), required_batches=set(batches), batch_pages=batches)
        validate_verification_routes(route_map, ledger)
    except (RouteMapError, KeyError, TypeError) as error:
        raise BackendError(f"验收页面与路由无效: {error}") from error
    return {route["routeId"]: route for route in route_map["routes"]}


def case_page_error(case: dict, issues: dict[str, dict], routes: dict[str, dict]) -> str | None:
    """Validate generated Case targets without guessing or rewriting testing facts."""
    route = routes.get(case.get("routeId"))
    if route is None:
        return "测试用例缺少有效的验收 routeId"
    target = route["targetPage"]
    identity = case.get("pageIdentity")
    if case.get("page") != target or not isinstance(identity, dict) or identity.get("sourcePath") != target:
        return "测试用例 page/pageIdentity 与 routeId 的目标页不一致"
    for iid in case_issues(case):
        issue = issues.get(iid)
        if issue is None or target not in issue["pages"]:
            return "测试用例目标页不属于关联 Issue.pages"
        if route["batchId"] != issue["batchId"] or not any(
            check["routeId"] == case.get("routeId") for check in issue["verification"]
        ):
            return "测试用例路由不属于关联 Issue 的已确认验收项"
    return None


def plans(ledger: dict, batch: str) -> list[dict]:
    """Builtin-only plan keys; pipeline never uses these to generate or select cases."""
    return [{"issueId": i["issueId"], "form": p["form"], "checkId": p["checkId"]}
            for i in selected_issues(ledger, batch) for p in i.get("verification", [])]


def runs_for(index: dict, batch: str) -> list[dict]:
    """Issue 侧业务测试轮记录（entries 池；UX 修复验证轮隔离在 uxEntries，不在此池）。

    补测轮记录（data.isSupplementaryTest）与业务轮同池存放但不算业务轮：
    不进本函数，也就不参与轮次池、最新轮定位与整批刷新；补测闭环只走
    supplement-test-ledger.py write-back，报告历史经 supplement_test_runs_for 单独读取。
    """
    return [e for e in index["entries"] if e["type"] == "test_run"
            and e.get("data", {}).get("batchId") == batch
            and not e.get("data", {}).get("isSupplementaryTest")]


def supplement_test_runs_for(index: dict, batch: str) -> list[dict]:
    """补测轮记录（entries 池内带 isSupplementaryTest 标记者，与业务轮同池不同消费）。"""
    return [e for e in index["entries"] if isinstance(e, dict)
            and e.get("type") == "test_run" and e.get("data", {}).get("batchId") == batch
            and e.get("data", {}).get("isSupplementaryTest")]


def display_round(record: dict) -> int | None:
    """报告展示轮次：业务轮取 data.displayRound（旧记录回退 round），补测轮取 supplementTestRound。

    业务修复轮次（round，1..5）与展示轮次分离：补测在展示轴上占号后，后续
    业务复验的展示轮次仍沿同一轴顺延，不与既往补测轮同号。
    """
    data = record.get("data", {}) if isinstance(record, dict) else {}
    value = data.get("displayRound")
    if value is None and isinstance(record, dict):
        value = record.get("round")
    if value is None:
        value = data.get("supplementTestRound")
    return value if isinstance(value, int) else None


def next_display_round(index: dict, batch: str) -> int:
    """业务轮与补测轮共用的展示轮次轴取号（UX 修复轮独立命名空间，不计入）。"""
    rounds = [display_round(e) for e in index.get("entries", [])
              if isinstance(e, dict) and e.get("type") == "test_run"
              and e.get("data", {}).get("batchId") == batch]
    return 1 + max([r for r in rounds if r is not None] or [0])


def ux_runs_for(index: dict, batch: str) -> list[dict]:
    """UX 修复验证轮记录（uxEntries 池，与 entries 完全隔离、互不交叉）。"""
    return [e for e in index.get("uxEntries", []) if isinstance(e, dict)
            and e.get("type") == "test_run" and e.get("data", {}).get("batchId") == batch]


def _next_seq(index: dict) -> int:
    """跨 entries/uxEntries 全局递增的轮次序号，保证两池记录的新旧可比。"""
    seqs = [entry["data"]["seq"] for entry in [*index["entries"], *index.get("uxEntries", [])]
            if isinstance(entry, dict) and isinstance(entry.get("data"), dict)
            and isinstance(entry["data"].get("seq"), int)]
    return 1 + max(seqs or [0])


def active_runs(index: dict, batch: str) -> list[dict]:
    """The last contiguous backend session is authoritative, not today's config."""
    runs = runs_for(index, batch)
    if not runs:
        return []
    last = runs[-1]["data"]["backend"]
    start = len(runs) - 1
    while start > 0 and runs[start - 1]["data"]["backend"] == last:
        start -= 1
    return runs[start:]


def _require_regression_source(om: Path, index: dict, batch: str, run_dir: Path) -> None:
    """复验轮登记守卫：回归源未入账时整体拒绝登记，不留半成功状态。

    旧行为是先登记（占号+绑定 runDir）再投影、投影失败仅告警——登记与回写
    分裂会让展示轮次轴与执行顺序倒挂，且 runDir 不可重绑、号码不可重排，
    错误无法就地修复（run-B01-154048 案例）。本守卫把这类场景变成登记前的
    干净失败，引导先 read 源 run。源 run 本身是复验轮同样合法（链式复验），
    只要求其已入账；首测（无 regression.json）不受影响。仅约束 Issue 轮：
    UX 修复轮源在 uxEntries 池，沿用既有读取侧校验。
    """
    path = run_dir / "regression.json"
    if not path.is_file():
        return
    source = read_json(path).get("sourceRun")
    if not isinstance(source, str) or not source:
        return
    source_path = Path(source)
    if not source_path.is_absolute():
        return
    registered = [e for e in index["entries"] if isinstance(e, dict)
                  and e.get("type") == "test_run"
                  and e.get("data", {}).get("batchId") == batch
                  and isinstance(e.get("data", {}).get("runDir"), str)]
    if any(inside(om, e["data"]["runDir"]) == source_path.resolve() for e in registered):
        return
    raise BackendError(
        f"复验源 run 未入账：{source_path.name}。请先 read 源 run（--run-dir 指向该目录）"
        "再读本复验轮，保持登记顺序与执行顺序一致")


def begin(om: Path, ledger: dict, index: dict, round_number: int, run_dir: Path | None,
          repair_summary: str | None = None, ux_repair: bool = False) -> dict:
    batch = ledger["task"]["currentBatch"]
    routes = verification_routes(om, ledger)
    name = backend(om, ledger, batch)
    ux_issues = [i for i in ledger.get("uxIssues", [])
                 if isinstance(i, dict) and i.get("batchId") == batch
                 and ux_issue_unclosed(i)] if ux_repair else []
    if ux_repair:
        # UX 修复验证轮：独立于外层 Issue 循环，最多 3 轮，仅 pipeline。
        # 外层 Issue 可能全部 not_modified（跳过），不能以此拦截 UX 验证。
        if name != "pipeline":
            raise BackendError("UX 修复验证仅支持 pipeline")
        if not 1 <= round_number <= 3:
            raise BackendError("UX 修复轮次必须为 1..3")
        if not ux_issues:
            raise BackendError("当前批次没有可验证的 UX 检测问题")
    elif not selected_issues(ledger, batch):
        raise BackendError("当前批次没有已修改 Issue")
    if name == "builtin" and not plans(ledger, batch):
        raise BackendError("内置测试需要当前批次的验证计划")
    if not ux_repair:
        # round 是业务修复轮次（预算计数），不是报告展示轮次：补测在展示轴占号后，
        # 复验仍按“无修复续跑同号、有修复进下一业务轮”登记，展示轮次另由 displayRound 顺延。
        business_rounds = [e.get("round") for e in runs_for(index, batch)
                           if isinstance(e.get("round"), int)]
        latest_business = max(business_rounds) if business_rounds else 0
        expected_round = latest_business + 1 if repair_summary is not None else max(latest_business, 1)
        if round_number != expected_round:
            raise BackendError(f"Issue 业务修复轮次应为 {expected_round}（业务轮按 1..5 计数；"
                               "补测展示轮次由 displayRound 顺延，不要传入 --round）")
        if repair_summary is not None and expected_round > 5:
            raise BackendError("Workflow 修复轮次必须为 1..5")
    if repair_summary is not None and (name != "pipeline" or not repair_summary.strip()):
        raise BackendError("--repair-summary 只接受 pipeline 实际代码修复的非空说明")
    next(b for b in ledger["batches"] if b["batchId"] == batch)["testBackend"] = name
    data = {"backend": name, "batchId": batch,
            "inputDigest": ux_input_digest(ledger, batch) if ux_repair else input_digest(ledger, batch),
            "finished": False, "seq": _next_seq(index)}
    if ux_repair:
        data["uxRepair"] = True
    else:
        # 展示轮次与业务修复轮次（round）分离：补测占号后，后续业务复验的
        # 展示轮次仍沿同一轴顺延，round 本身仍按 1..5 计业务修复预算。
        data["displayRound"] = next_display_round(index, batch)
    data["routeDigest"] = digest(routes)
    if repair_summary:
        data["repairSummary"] = repair_summary.strip()
    if name == "pipeline":
        if run_dir is None:
            raise BackendError("pipeline 必须提供 multi-form-test-pipeline 创建的 --run-dir")
        run_dir = run_dir.resolve()
        if not run_dir.is_dir() or not run_dir.is_relative_to((om / "output").resolve()):
            raise BackendError("run-dir 必须是 .onemulti/output 下已有的运行目录")
        relative = run_dir.relative_to(om.resolve()).as_posix()
        bound = [e for e in [*index["entries"], *index.get("uxEntries", [])]
                 if e["type"] == "test_run"]
        clash = next((e for e in bound if e.get("data", {}).get("runDir") == relative), None)
        if clash is not None:
            channel = bool(clash.get("data", {}).get("uxRepair"))
            hint = ("UX 修复验证轮续跑用 read/collect --ux-repair" if channel and not ux_repair
                    else "Issue 轮续跑用 read/collect（不带 --ux-repair）" if not channel and ux_repair
                    else "续跑直接 read/collect")
            raise BackendError(f"run 已绑定到{'UX 修复验证轮' if channel else 'Issue 修复轮'}；"
                               f"{hint}，业务修复或对比请新建 run")
        data["runDir"] = relative
        if not ux_repair:
            _require_regression_source(om, index, batch, run_dir)
        # Bind only in Workflow's ledger/evidence; testing owns every run file.
    pool = index.setdefault("uxEntries", []) if ux_repair else index["entries"]
    prefix = "E-UX-TEST-RUN-" if ux_repair else "E-TEST-RUN-"
    ids = {e["evidenceId"] for e in [*index["entries"], *index.get("uxEntries", [])]}
    number = 1
    while f"{prefix}{number}" in ids:
        number += 1
    links = ([{"issueId": u["issueId"]} for u in ux_issues] if ux_repair
             else [{"issueId": i["issueId"]} for i in selected_issues(ledger, batch)])
    record = {"evidenceId": f"{prefix}{number}", "type": "test_run", "round": round_number,
              "links": links, "data": data}
    pool.append(record)
    return record


def case_issues(case: dict) -> set[str]:
    values = case.get("issueIds", []) or []
    if not isinstance(values, list):
        raise BackendError("用例 issueIds 必须为数组")
    values = [*values, case.get("issueId"), (case.get("chainSource") or {}).get("issueId")]
    return {v for v in values if isinstance(v, str) and v}


def case_name(summary: dict) -> str:
    # Fan-out instances keep the base id in case.json, but have their own directory.
    directory = PurePosixPath(str(summary.get("case_dir", "")).replace("\\", "/")).name
    return directory or str(summary.get("case_id") or summary.get("caseId") or "")


def item_status(summary: dict, row: dict) -> str:
    # pipeline 结果行不做 rejudge_conflict 特判：该字段不参与判断，状态一律
    # 按 verdict 值经下方通用映射推导，重判冲突行与普通行走同一通道。
    if row.get("interrupted"):
        return "not_verified"
    # Explicit prerequisite failures are not business verification failures.
    # Preserve the raw verdict separately for traceability.
    blocked = row.get("blocked_kind")
    if (summary.get("login_wall") and (blocked == "login_wall" or row.get("item_id") == "__login_wall__")) \
            or (summary.get("login_state_preempted") and (
                blocked == "login_state_preempted" or row.get("item_id") == "__login_state_preempted__")):
        return "not_verified"
    if row.get("verdict") == "skip":
        return "not_applicable"
    if summary.get("execution_status") != "executed":
        return "not_verified"
    # v2.3.8 建议级（与 run 报告 case_outcome 同口径）：advisory fail（UX-H-01
    # 留白）不构成失败——有效状态归 passed，原始 verdict 保留供展示「建议修改」。
    if row.get("verdict") == "fail" and bool(row.get("advisory")):
        return "passed"
    return {"pass": "passed", "fail": "failed"}.get(row.get("verdict"), "not_verified")


def detection_ids(values: object) -> set[str]:
    """Both library IDs and inline ADAPT objects are valid testing inputs."""
    if not isinstance(values, list):
        raise BackendError("detectionItems 必须为数组")
    ids = set()
    for value in values:
        key = value if isinstance(value, str) else value.get("itemId") if isinstance(value, dict) else None
        if not isinstance(key, str) or not key:
            raise BackendError("detectionItems 缺少字符串 ID 或对象 itemId")
        ids.add(key)
    return ids


def capture_paths(om: Path, case_dir: Path) -> list[str]:
    path = case_dir / "captures.json"
    if not path.is_file():
        return []
    try:
        captures = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise BackendError(f"{case_dir.name}/captures.json 无效") from error
    if not isinstance(captures, list):
        raise BackendError("captures.json 必须为数组")
    shots = set()
    for capture in captures:
        if not isinstance(capture, dict) or not capture.get("screenshot"):
            continue
        image = inside(case_dir, capture["screenshot"])
        if image.is_file() and image.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            shots.add(image.relative_to(om.resolve()).as_posix())
    return sorted(shots)


def read_run(om: Path, ledger: dict, record: dict) -> dict:
    """Read all external cases/items, preserving verdicts, skips and audit notes.

    Check source integrity and execution completeness, never rejudge domain
    thresholds. Preserve explicit source-check associations for Issue refresh.
    """
    data, batch = record["data"], record["data"]["batchId"]
    output = {"runDir": data["runDir"], "round": record["round"], "results": [], "warnings": [],
              "finished": bool(data.get("finished")), "interrupted": bool(data.get("interrupted")),
              "repairSummary": data.get("repairSummary"), "sourceNotes": [],
              "seq": data.get("seq"), "supplementTestRound": data.get("supplementTestRound"),
              "displayRound": display_round(record),
              "itemCounts": {"passed": 0, "failed": 0, "notVerified": 0, "notApplicable": 0}}
    try:
        expected_digest = (ux_input_digest(ledger, batch) if data.get("uxRepair")
                           else input_digest(ledger, batch))
        if data.get("inputDigest") and data["inputDigest"] != expected_digest:
            raise BackendError("任务或 UX 问题范围已变化，不能复用此 run" if data.get("uxRepair")
                               else "任务或 Issue 范围已变化，不能复用此 run")
        routes = verification_routes(om, ledger)
        if data.get("routeDigest") != digest(routes):
            raise BackendError("验收路由已变化或缺少冻结记录，不能复用此 run")
        root = inside(om, data["runDir"])
        state_path = inside(root, "run-state.json")
        if state_path.is_file():
            state = read_json(state_path).get("run_state")
            if state not in {"running", "completed", "interrupted"}:
                raise BackendError("测试结果的 run_state 缺失或无效")
            output["finished"] = state == "completed"
            output["interrupted"] = bool(data.get("interrupted")) or state == "interrupted"
        if output["interrupted"]:
            output["finished"] = False
        if (root / "regression.json").is_file():
            output["regression"] = read_json(inside(root, "regression.json"))
        cases_doc = read_json(root / "02-test-cases.json")
        coverage_path = root / "coverage-requirements.json"
        coverage = read_json(coverage_path).get("issues", []) if coverage_path.is_file() else []
        allowed = {i["issueId"] for i in selected_issues(ledger, batch)}
        issue_map = {i["issueId"]: i for i in selected_issues(ledger, batch)}
        if not data.get("inputDigest"):
            raise BackendError("测试结果缺少当前外层 Issue 来源，请重新读取本次结果目录")
        if data.get("casesDigest") and data["casesDigest"] != digest(cases_doc):
            raise BackendError("测试用例已变化，请重新 collect 后再交付")
        cases = {}
        for category in ("adaptTestCases", "uxHealthTestCases", "funcTestCases"):
            for case in cases_doc.get(category, []):
                cid = case.get("id")
                if not isinstance(cid, str) or not cid or cid in cases:
                    raise BackendError("用例 ID 缺失或重复")
                inside(root / "cases", cid)
                associated = case_issues(case)
                if not associated <= allowed or (category == "adaptTestCases" and not associated):
                    raise BackendError(f"{cid} 缺少本批 Issue 关联或含其他批次")
                cases[cid] = (case, category)
        if not cases:
            raise BackendError("multi-form-test-pipeline 尚未生成用例")
        report_path = root / "03-ux-health-report.json"
        if report_path.is_file():
            try:
                report = read_json(report_path)
            except BackendError:
                if data.get("reportDigest"):
                    raise
                report = {"case_summaries": []}
                output["sourceNotes"].append("03暂不可读取，使用已落盘单例结果，缺失项仍未验证")
            if data.get("reportDigest") and data["reportDigest"] != digest(report):
                raise BackendError("测试报告已变化，请重新 collect 后再交付")
            if not isinstance(report.get("case_summaries"), list):
                raise BackendError("测试报告缺少 case_summaries")
            output["reportDigest"] = digest(report)
        else:
            report = {"case_summaries": []}
            output["warnings"].append("测试报告缺失，尚无执行结果")
        summaries, instances, actual_cases = {}, {}, {}
        for summary in report["case_summaries"]:
            cid = case_name(summary)
            if not cid or cid in summaries:
                raise BackendError(f"报告用例 ID 缺失或重复: {cid}")
            case_dir = inside(root / "cases", cid)
            actual = read_json(case_dir / "case.json") if (case_dir / "case.json").is_file() else {}
            actual_cases[cid] = actual
            base = actual.get("instance_of", cid)
            if base not in cases or (case_issues(actual) and case_issues(actual) != case_issues(cases[base][0])):
                raise BackendError(f"报告包含未知用例或实例关联不一致: {cid}")
            summaries[cid] = summary
            if base != cid:
                instances.setdefault(base, []).append(cid)
        # Device-gate materialization is also part of the testing Skill's suite.
        # An instance with no result yet must not disappear behind another one's pass.
        for path in sorted((root / "cases").glob("*/case.json")):
            cid = path.parent.name
            actual = read_json(inside(root / "cases", f"{cid}/case.json"))
            actual_cases[cid] = actual
            base = actual.get("instance_of")
            if base is None:
                continue
            if base not in cases or (case_issues(actual) and case_issues(actual) != case_issues(cases[base][0])):
                raise BackendError(f"用例实例来源不一致: {cid}")
            if cid not in instances.setdefault(base, []):
                instances[base].append(cid)
        # --no-refresh leaves completed cases out of 03. Read their local result
        # directly, restricted to the current run's known cases and instances.
        local_sources, local_results = {}, set()
        if "regression" in output:
            local_sources["regression.json"] = digest(output["regression"])
        for base in cases:
            for cid in sorted(instances.get(base, [base])):
                case_dir = inside(root / "cases", cid)
                case_path = inside(case_dir, "case.json")
                if case_path.is_file():
                    actual = read_json(case_path)
                    actual_cases[cid] = actual
                    local_sources[f"{cid}/case.json"] = digest(actual)
                    if case_issues(actual) and case_issues(actual) != case_issues(cases[base][0]):
                        raise BackendError(f"用例来源不一致: {cid}")
                result_path = inside(case_dir, "result.json")
                if not result_path.is_file():
                    continue
                local_results.add(cid)
                try:
                    local = read_json(result_path)
                    local_sources[f"{cid}/result.json"] = digest(local)
                    if "total" not in local:
                        # A rerun started; don't reuse a stale 03 pass.
                        local = {"execution_status": "pending", "results": [],
                                 "reason": "单例已执行，尚未完成判定"}
                    if case_name(local) and case_name(local) != cid:
                        raise BackendError(f"单例结果 ID 与目录不一致: {cid}")
                    summaries[cid] = local
                except BackendError as error:
                    local_sources[f"{cid}/result.json"] = "invalid"
                    summaries[cid] = {"execution_status": "pending", "results": [],
                                      "reason": f"单例结果暂不可读取：{error}"}
        output["localDigest"] = digest(local_sources)
        if local_results and "测试报告缺失，尚无执行结果" in output["warnings"]:
            output["warnings"].remove("测试报告缺失，尚无执行结果")
            output["sourceNotes"].append("03尚未生成，已读取本run的单例result.json")
        if data.get("localDigest") and data["localDigest"] != output["localDigest"]:
            raise BackendError("单例测试产物已变化，请重新 collect 后再交付")
        output["templateCases"] = len(cases)
        for base, (case, category) in sorted(cases.items()):
            # Fan-out bases are templates, not an extra missing/passed execution.
            for cid in sorted(instances.get(base, [base])):
                summary = summaries.get(cid, {})
                rows = summary.get("results", [])
                if not isinstance(rows, list):
                    raise BackendError(f"{cid} results 必须为数组")
                shots = capture_paths(om, inside(root / "cases", cid))
                items, ids = [], set()
                for row in rows:
                    iid = row.get("item_id")
                    if not isinstance(iid, str) or not iid or iid in ids:
                        raise BackendError(f"{cid} 判定项缺少 ID 或重复")
                    ids.add(iid)
                    # Incremental reports contain completed cases before the whole run ends.
                    state = item_status(summary, row)
                    item = {"itemId": iid, "verdict": row.get("verdict"), "status": state,
                            "reason": row.get("reason"), "auditWarning": row.get("audit_warning")}
                    # UX 规范检测行契约：透传 item_name 与 issues（含 advisory 标志），
                    # 供 ux_sync 聚合检测项名并抑制纯建议性失败；advisory 行的有效
                    # 状态已归 passed（item_status），标志透传供报告渲染「建议修改」。
                    name = row.get("item_name")
                    if isinstance(name, str) and name:
                        item["itemName"] = name
                    if row.get("advisory"):
                        item["advisory"] = True
                    issues = [issue for issue in row.get("issues", []) if isinstance(issue, dict)]
                    if issues:
                        item["issues"] = issues
                    if not row.get("deterministic") and (row.get("model") not in (None, "", "-") or row.get("checks")):
                        item["method"] = "multimodal"
                    items.append(item)
                    metric = {"not_verified": "notVerified", "not_applicable": "notApplicable"}.get(state, state)
                    output["itemCounts"][metric] += 1
                states = [item["status"] for item in items]
                state = ("failed" if "failed" in states else "not_verified" if not states or "not_verified" in states
                         else "not_applicable" if all(s == "not_applicable" for s in states) else "passed")
                reason = None if state == "passed" else "；".join(dict.fromkeys(
                    str(item["reason"] or item["verdict"] or "未验证") for item in items if item["status"] != "passed"))
                if not states:
                    reason = str(summary.get("reason") or summary.get("execution_status") or "用例尚未执行")
                declared = summary.get("total")
                actual = actual_cases.get(cid, {})
                expected_ids = detection_ids(actual.get("detectionItems", case.get("detectionItems", [])))
                if state != "not_applicable" and (
                    (isinstance(declared, int) and declared != len(items)) or expected_ids - ids
                ):
                    if state != "failed":
                        state = "not_verified"
                    reason = "；".join(filter(None, (reason, "测试报告缺少用例检测项结果")))
                visual = any(i.get("method") == "multimodal" for i in items)
                if state == "passed" and visual and not shots:
                    state, reason = "not_verified", "测试判定引用的运行截图不可读取"
                target_case = actual or case
                binding_error = None
                if category == "adaptTestCases":
                    binding_error = case_page_error(case, issue_map, routes) or case_page_error(target_case, issue_map, routes)
                    if not binding_error and any(target_case.get(key) != case.get(key)
                                                 for key in ("routeId", "page", "pageIdentity")):
                        binding_error = "测试用例实例改变了原用例的页面或路由"
                    if binding_error:
                        state, reason = "not_verified", binding_error
                # Keep explicit case conditions; a multi-state case still has one final result.
                verify_states = actual.get("verifyStates", case.get("verifyStates", []))
                condition_source = (verify_states[0] if isinstance(verify_states, list)
                                    and len(verify_states) == 1 and isinstance(verify_states[0], dict) else {})
                conditions = {key: actual.get(key, case.get(key, condition_source.get(key)))
                              for key in ("orientation", "foldState")
                              if key in actual or key in case or key in condition_source}
                # Health 用例不绑定 Issue 验收路由（plan.routeId 为空）：页面归属
                # 直接取用例自身 page/pageIdentity 单独携带，不依赖 Issue 行的
                # plan 路由反查；ADAPT 行的绑定校验仍由 case_page_error 保证一致。
                page = target_case.get("page")
                if not isinstance(page, str) or not page:
                    page = (target_case.get("pageIdentity") or {}).get("sourcePath")
                result = {"caseId": cid, "instanceOf": base if cid != base else None,
                          "category": category, "issueIds": sorted(case_issues(case)),
                          "form": case.get("form", "—"), "checkId": cid,
                          "check": case.get("title") or case.get("expected_result") or cid,
                          "plan": {"form": case.get("form"), "checkId": cid,
                                   "routeId": case.get("routeId"),
                                   "targetPage": (target_case.get("pageIdentity") or {}).get("sourcePath"),
                                   "check": case.get("expected_result") or case.get("title"), **conditions},
                          "status": state, "reason": reason, "screenshots": shots, "items": items,
                          "page": page,
                          "pageIdentity": deepcopy(target_case.get("pageIdentity", {})),
                          "bindingError": binding_error,
                          "executionStatus": summary.get("execution_status", "pending"),
                          "verificationRefs": [
                              {k: deepcopy(ref[k]) for k in ("checkId", "checkKey", "sourceForms", "coverageTargetIds") if k in ref}
                              for ref in [target_case, *(verify_states if isinstance(verify_states, list) else [])]
                              if isinstance(ref, dict) and (ref.get("checkId") or ref.get("coverageTargetIds"))],
                          "resultSource": (f"cases/{cid}/result.json" if cid in local_results
                                           else "03-ux-health-report.json")}
                for ref in result["verificationRefs"]:
                    if not ref.get("sourceForms"):
                        forms = {form for req in coverage if req.get("issueId") in result["issueIds"]
                                 for target in req.get("targets", [])
                                 if target.get("id") in ref.get("coverageTargetIds", [])
                                 for form in target.get("sourceForms", [])}
                        if forms:
                            ref["sourceForms"] = sorted(forms)
                if summary.get("login_wall"):
                    result["executionBlock"] = "login_required_not_logged_in"
                elif summary.get("login_state_preempted"):
                    result["executionBlock"] = "login_state_preempted"
                elif summary.get("unreachable_reason"):
                    result["executionBlock"] = summary["unreachable_reason"]
                if visual and shots:
                    result["method"] = "multimodal"
                output["results"].append(result)
        output["casesDigest"] = digest(cases_doc)
        if (root / "04-ux-report.html").is_file():
            output["reportHref"] = (root / "04-ux-report.html").relative_to(om.resolve()).as_posix()
    except (BackendError, KeyError, TypeError, AttributeError, OSError) as error:
        output["warnings"].append(str(error))
        output["results"] = []
        output["itemCounts"] = {"passed": 0, "failed": 0, "notVerified": 0, "notApplicable": 0}
    return output


def read_runs(om: Path, ledger: dict, records: list[dict]) -> list[dict]:
    """Keep actual rounds separate; only an explicit Case regression carries coverage forward."""
    runs = []
    for record in records:
        run = read_run(om, ledger, record)
        for row in run["results"]:
            row.update(sourceRun=run["runDir"], sourceRound=run.get("displayRound") or run["round"])
            if run.get("reportHref"):
                row["sourceReportHref"] = run["reportHref"]
        run["effectiveResults"] = deepcopy(run["results"])
        regression = run.get("regression")
        if regression is not None:
            try:
                ids = regression.get("caseIds")
                if regression.get("schema") != "onemulti.regression/v1" \
                        or regression.get("mode") not in ("regression", "supplement", "retest") \
                        or not isinstance(ids, list) or not ids or any(not isinstance(cid, str) or not cid for cid in ids) \
                        or len(ids) != len(set(ids)):
                    raise BackendError("回归产物缺少有效的 mode/sourceRun/caseIds")
                if regression.get("mode") == "retest":
                    # 补测轮只消费本轮实际结果行：不绑定前轮、不继承、不补缺
                    # （sync 已隔离补测记录；报告历史按真实重验行展示）。
                    run["sourceNotes"].append(
                        f"补测轮 {len(ids)} 条 ADAPT 用例（子集结果，不继承前轮）")
                    runs.append(run)
                    continue
                source_path = Path(regression["sourceRun"])
                source = next((r for r in runs if source_path.is_absolute()
                               and inside(om, r["runDir"]) == source_path.resolve()), None)
                if source is None:
                    raise BackendError("回归 sourceRun 必须是本批已绑定的前轮 run")
                source_rows = {r["caseId"]: r for r in source["results"]
                               if r["category"] == "adaptTestCases"}
                actual = {r["caseId"] for r in run["results"] if r["category"] == "adaptTestCases"}
                if set(ids) - source_rows.keys() or actual - set(ids):
                    raise BackendError("回归用例范围与来源 run 或 caseIds 不一致")
                for row in run["results"]:
                    previous = source_rows.get(row["caseId"], {})
                    for ref in row.get("verificationRefs", []):
                        for old in previous.get("verificationRefs", []):
                            if not ref.get("sourceForms") and old.get("sourceForms") and (
                                ref.get("checkId"), ref.get("coverageTargetIds")
                            ) == (old.get("checkId"), old.get("coverageTargetIds")):
                                ref["sourceForms"] = deepcopy(old["sourceForms"])
                inherited = [deepcopy(r) for r in runs[-1]["effectiveResults"]
                             if r["category"] == "adaptTestCases" and r["caseId"] not in ids]
                for row in inherited:
                    row["carriedForward"] = True
                missing = []
                for cid in set(ids) - actual:
                    row = deepcopy(source_rows[cid])
                    row.update(status="not_verified", reason="本轮回归用例或结果不可读取", items=[],
                               screenshots=[], executionStatus="pending", sourceRun=run["runDir"],
                               sourceRound=run.get("displayRound") or run["round"])
                    missing.append(row)
                run["effectiveResults"] = sorted([*inherited, *run["results"], *missing],
                                                 key=lambda row: row["caseId"])
                run["sourceNotes"].append(f"本轮回归 {len(ids)} 条 ADAPT 用例；{len(inherited)} 条沿用前轮结果及来源，未重新执行")
            except (BackendError, KeyError, TypeError, ValueError) as error:
                run["warnings"].append(str(error))
        runs.append(run)
    return runs


def report_projection(om: Path, ledger: dict, index: dict) -> tuple[dict, dict, dict]:
    """Read bound raw sources for report details; never modify testing artifacts."""
    ledger, index = deepcopy(ledger), deepcopy(index)
    # Ignore old adapter mirrors in views; keep their on-disk records untouched.
    index["entries"] = [e for e in index["entries"] if not e["evidenceId"].startswith("E-EXT-")]
    info = {}
    for batch in ledger["batches"]:
        bid = batch["batchId"]
        active = active_runs(index, bid)
        supplement = supplement_test_runs_for(index, bid)
        if not active and not supplement:
            continue
        # 后端以最新记录为准：有业务轮看业务轮；补测轮为唯一测试记录时取自
        # 补测（补测回写恒为 pipeline）。配置与记录不一致不投影，防止把旧
        # 方式的结果混入新报告。
        name = (active[-1] if active else supplement[-1])["data"]["backend"]
        if batch.get("testBackend", name) != name:
            continue
        info[bid] = {"backend": name, "runs": []}
        ids = {i["issueId"] for i in selected_issues(ledger, bid)}
        if active:
            start = index["entries"].index(active[0])
            index["entries"] = [e for n, e in enumerate(index["entries"])
                                if not (any(l.get("issueId") in ids and "checkId" in l for l in e["links"])
                                        and (name == "pipeline" or n < start))]
        elif name == "pipeline":
            # 仅补测轮的批次同样以 run 投影为展示事实源，剔除旧逐检查项镜像。
            index["entries"] = [e for e in index["entries"]
                                if not any(l.get("issueId") in ids and "checkId" in l
                                           for l in e["links"])]
        if name == "pipeline":
            if active:
                info[bid]["runs"] = read_runs(om, ledger, active)
                from .pipeline_sync import project_display_latest
                notes, _, _ = project_display_latest(om, ledger, index, bid, active,
                                                     selected_issues(ledger, bid))
                latest = info[bid]["runs"][-1]
                latest["warnings"] = list(dict.fromkeys([*latest["warnings"], *notes]))
            # UX 修复验证轮报告（uxEntries 池）：与 Issue 轮同源读取，仅供
            # 报告引用；不参与 Issue 侧轮次与统计（两池隔离不变）。
            info[bid]["uxRuns"] = read_runs(om, ledger, ux_runs_for(index, bid))
            # 补测轮报告（entries 池内 isSupplementaryTest 标记）：与业务轮
            # 按总体展示轮次轴共同参与投影（project_display_latest），报告
            # 历史仍单独展示；不进业务 runs，不挤占业务轮次。
            info[bid]["supplementTestRuns"] = read_runs(om, ledger, supplement)
            # 统一展示池：业务轮与补测轮按全局 seq 合并，仅供报告层取"最新
            # 一轮"与轮次历史；业务轮池（runs）语义与轮次预算不受影响。
            info[bid]["displayRuns"] = sorted(
                [*info[bid]["runs"], *info[bid]["supplementTestRuns"]],
                key=lambda run: run.get("seq") if isinstance(run.get("seq"), int) else 0,
            )
    return ledger, index, info
