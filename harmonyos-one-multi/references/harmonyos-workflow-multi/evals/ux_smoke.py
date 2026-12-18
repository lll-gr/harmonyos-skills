"""UX 规范检测冒烟的夹具与检查项；由 run_evals.py 统一注册执行。

共享夹具与模板在 smoke_common.py；本模块只保留 UX 专属构造与检查。
覆盖 ux_sync 独立模块的落账语义：检测轮同页条目按轮覆盖、全通过移除；
修复轮仅回写 verification（复验结果全量重建、含通过项），复验全通过
闭环但条目保留在账本。
"""
from __future__ import annotations

import json
from pathlib import Path
import tempfile

from smoke_common import FIXTURE_PAGE, ROOT, TEMPLATE, fixture

from onemulti.ledger import (LedgerError, issue_by_id, issue_or_ux_by_id,
                              reject_test_mode_input, validate_ledger)
from onemulti.reporting import batch_model, render, validate_evidence
from onemulti.test_backend import (BackendError, active_runs, backend, begin,
                                   digest, input_digest, read_run, runs_for,
                                   ux_input_digest, ux_runs_for,
                                   verification_routes, write_json)
from onemulti.ux import (apply_ux_issue_patch, matrix_health_rows, sync_ux_issues,
                         ux_issue_unclosed, ux_repair_prompt, validate_ux_issues)

UX_PAGE = FIXTURE_PAGE
RUN_DIR = "output/run-x"


def ux_fixture() -> dict:
    ledger = fixture()
    ledger["batches"][0]["testBackend"] = "pipeline"
    ledger["batches"][0]["uxCheck"] = True
    return ledger


def prepare_ux_workspace(om: Path) -> None:
    """UX 冒烟共用工作区：route-map（R-B01 可执行）与 Health 判定截图。"""
    (om / "output").mkdir(parents=True, exist_ok=True)
    write_json(om / "output/route-map.json", {
        "schemaVersion": 1,
        "routes": [{"routeId": "R-B01", "batchId": "B01", "targetPage": UX_PAGE,
                    "steps": [{"stepId": "s1", "action": "launch", "target": "MainAbility",
                               "desc": "启动"}]}],
        "unresolved": [],
    })
    shots = om / RUN_DIR / "cases/UX-HEALTH-TEST-001/screenshots"
    shots.mkdir(parents=True)
    (shots / "s1.png").write_bytes(b"\x89PNG\r\n\x1a\n")
    # T-003 的用例 case.json：来源用例 ID 含 md 断点，form 判定为 foldable。
    write_json(om / RUN_DIR / "cases/UX-HEALTH-TEST-003/case.json", {
        "healthEvidenceSet": {"sourceCaseIds": ["ADAPT-MD-001"]}, "form": "—"})
    # 磁盘可读的 Health 用例（供 read_run/report_projection 出行）：T-001。
    write_json(om / RUN_DIR / "cases/UX-HEALTH-TEST-001/case.json", {
        "id": "UX-HEALTH-TEST-001", "issueIds": [], "page": UX_PAGE,
        "pageIdentity": {"sourcePath": UX_PAGE, "state": ""}, "form": "phone",
        "detectionItems": ["UX-H-03", "UX-H-01"]})
    write_json(om / RUN_DIR / "cases/UX-HEALTH-TEST-001/result.json", {
        "case_id": "UX-HEALTH-TEST-001", "execution_status": "executed", "total": 2,
        "results": [
            {"item_id": "UX-H-03", "item_name": "大图大字、页面布局问题", "verdict": "fail",
             "reason": "留白异常", "issues": [
                 {"type": "页面留白异常", "description": "折叠屏展开下主内容左右各留白50px"}]},
            {"item_id": "UX-H-01", "item_name": "页面留白检查", "verdict": "pass",
             "reason": None, "issues": []}]})
    write_json(om / RUN_DIR / "02-test-cases.json", {
        "uxHealthTestCases": [{"id": "UX-HEALTH-TEST-001", "issueIds": [], "page": UX_PAGE,
                               "pageIdentity": {"sourcePath": UX_PAGE, "state": ""},
                               "form": "phone", "detectionItems": ["UX-H-03", "UX-H-01"]}]})
    write_json(om / RUN_DIR / "run-state.json", {"run_state": "completed"})


def ux_run(round_number: int, *, clean: bool = False) -> dict:
    """构造一轮 UX Health 结果：H-01(phone) 首轮检出、clean 时复验通过；H-02(tablet) 恒通过。

    T-003(phone) 仅首轮出现且失败；T-004 仅复验轮出现且失败，用于验证最新覆盖。
    items 携带 read_run 的原始字段（verdict/itemName/issues），issues 为
    03 报告 verdict=fail 行的 {type, description}。
    """
    def item(item_id, name, verdict, reason=None, issues=None):
        return {"itemId": item_id, "itemName": name, "verdict": verdict,
                "status": "failed" if verdict == "fail" else "passed",
                "reason": reason, "issues": issues or []}

    results = [
        {"caseId": "UX-HEALTH-TEST-001", "category": "uxHealthTestCases", "issueIds": [],
         "page": None, "form": "phone", "status": "passed" if clean else "failed",
         "plan": {"routeId": "R-B01"},
         "screenshots": [f"{RUN_DIR}/cases/UX-HEALTH-TEST-001/screenshots/s1.png"],
         "items": [
             item("UX-H-03", "大图大字、页面布局问题",
                  "pass" if clean else "fail",
                  issues=[] if clean else [
                      {"type": "页面留白异常", "description": "折叠屏展开下主内容左右各留白50px"},
                      {"type": "布局拉伸异常", "description": "横屏 lg 档内容呈窄条状"}]),
             item("UX-H-01", "页面留白检查", "pass")]},
        {"caseId": "UX-HEALTH-TEST-002", "category": "uxHealthTestCases", "issueIds": [],
         "page": UX_PAGE, "form": "tablet", "status": "passed", "plan": {"routeId": "R-B02"},
         "items": [item("UX-H-05", "列表滚动检查", "pass")]},
    ]
    if not clean:
        results.append({
            "caseId": "UX-HEALTH-TEST-003", "category": "uxHealthTestCases", "issueIds": [],
            "page": UX_PAGE, "form": "phone", "status": "failed", "plan": {"routeId": "R-B01"},
            "screenshots": [f"{RUN_DIR}/cases/UX-HEALTH-TEST-001/screenshots/s1.png"],
            "items": [item("UX-H-06", "页面重叠遮挡检查", "fail", issues=[
                {"type": "元素遮挡", "description": "悬浮条遮挡列表首项"}])]})
    else:
        # 复验轮新增一个首轮未出现的失败用例：同页条目按最新内容覆盖。
        results.append({
            "caseId": "UX-HEALTH-TEST-004", "category": "uxHealthTestCases", "issueIds": [],
            "page": UX_PAGE, "form": "phone", "status": "failed", "plan": {"routeId": "R-B01"},
            "screenshots": [f"{RUN_DIR}/cases/UX-HEALTH-TEST-001/screenshots/s1.png"],
            "items": [item("UX-H-02", "图片文字规范检查", "fail", issues=[
                {"type": "字号超限", "description": "标题字号超出断点档建议上限"}])]})
    return {"round": round_number, "runDir": RUN_DIR, "results": results}


def check_ux_backend() -> None:
    """模式解析：本批 testBackend 字段优先，pipeline 批次叠加 uxCheck。"""
    with tempfile.TemporaryDirectory(prefix="workflow-smoke-") as temp:
        om = Path(temp)
        assert backend(om, ux_fixture(), "B01") == "pipeline"
        assert backend(om, fixture(), "B01") == "builtin"


def check_ux_lifecycle() -> None:
    """检出落账（最新覆盖）→ 同轮重读幂等 → 修复轮仅回写 verification → 全通过闭环保留条目。"""
    with tempfile.TemporaryDirectory(prefix="workflow-smoke-") as temp:
        om = Path(temp) / ".onemulti"
        prepare_ux_workspace(om)
        ledger = ux_fixture()
        index = {"schemaVersion": 3, "taskId": ledger["task"]["taskId"], "entries": []}

        # 全通过轮不落账：没有任何 fail 用例时不创建 uxIssues。
        all_pass = {"round": 1, "runDir": RUN_DIR, "results": [
            r for r in ux_run(1, clean=True)["results"]
            if r["caseId"] != "UX-HEALTH-TEST-004"]}
        clean_ledger = ux_fixture()
        clean_index = {"schemaVersion": 3, "taskId": clean_ledger["task"]["taskId"], "entries": []}
        assert not sync_ux_issues(om, clean_ledger, clean_index, all_pass, "B01")
        assert not clean_ledger["uxIssues"] and not clean_index["entries"]

        warnings = sync_ux_issues(om, ledger, index, ux_run(1), "B01")
        assert not warnings, warnings
        assert len(ledger["uxIssues"]) == 1, ledger["uxIssues"]
        entry = ledger["uxIssues"][0]
        # issue 修复轮检出：changeStatus 初始为 pending（未修复），不写证据。
        assert entry["issueId"] == "B01-UX-001" and entry["changeStatus"] == "pending"
        assert entry["pages"] == [UX_PAGE]
        # problem=type 合并；rootCause=description 合并；proposal 留给 AI 分析。
        assert entry["problem"] == "页面留白异常；布局拉伸异常；元素遮挡"
        assert "折叠屏展开下主内容左右各留白50px" in entry["rootCause"]
        assert "横屏 lg 档内容呈窄条状" in entry["rootCause"]
        assert entry["proposal"] == ""
        by_key = {(v["form"], v["checkId"]): v for v in entry["verification"]}
        # 初始化只记录 fail 用例；T-003 的 form 经 sourceCaseIds 断点判定为 foldable。
        assert set(by_key) == {("phone", "UX-HEALTH-TEST-001"), ("foldable", "UX-HEALTH-TEST-003")}
        assert entry["targetForms"] == ["foldable", "phone"]
        assert by_key[("phone", "UX-HEALTH-TEST-001")]["check"] == "大图大字、页面布局问题；页面留白检查"
        assert by_key[("foldable", "UX-HEALTH-TEST-003")]["reason"] == "悬浮条遮挡列表首项"
        assert not validate_ledger(ledger), validate_ledger(ledger)
        # 修复询问数据：从 uxIssues 读取全部问题。
        prompt = ux_repair_prompt(ledger, "B01")
        assert len(prompt) == 1 and prompt[0]["problem"] == entry["problem"]
        assert prompt[0]["failedChecks"] == 2 and prompt[0]["totalChecks"] == 2
        assert index["entries"] == [], "issue 修复轮不得登记 UX 证据"

        sync_ux_issues(om, ledger, index, ux_run(1), "B01")
        assert index["entries"] == [], "同轮重读仍不登记证据"

        # 用户选择进行 UX 修复：修复回写 modified 后，UX 修复验证轮（uxRepair 标记）
        # 只回写 verification 并登记证据，不重写 problem/rootCause/targetForms。
        entry["changeStatus"] = "modified"
        index.setdefault("uxEntries", []).append({
            "evidenceId": "E-UX-TEST-RUN-1", "type": "test_run", "round": 1,
            "links": [{"issueId": "B01-UX-001"}],
            "data": {"backend": "pipeline", "batchId": "B01", "inputDigest": "ux",
                     "uxCheck": True, "finished": False, "runDir": RUN_DIR, "uxRepair": True}})
        sync_ux_issues(om, ledger, index, ux_run(2, clean=True), "B01")
        assert len(ledger["uxIssues"]) == 1
        # 修复轮不刷新问题字段：problem/rootCause/targetForms 保持检测轮记录。
        assert entry["problem"] == "页面留白异常；布局拉伸异常；元素遮挡"
        assert "折叠屏展开下主内容左右各留白50px" in entry["rootCause"]
        assert entry["targetForms"] == ["foldable", "phone"], "修复轮不刷新 targetForms"
        # verification 按本轮复验全量重建（含通过项）：T-001/T-002 通过保留在列，
        # T-004 失败入列——通过不再出列，与检测轮"只记失败"不同。
        by_key = {(v["form"], v["checkId"]): v for v in entry["verification"]}
        assert set(by_key) == {("phone", "UX-HEALTH-TEST-001"),
                               ("tablet", "UX-HEALTH-TEST-002"),
                               ("phone", "UX-HEALTH-TEST-004")}
        assert by_key[("phone", "UX-HEALTH-TEST-001")]["status"] == "passed"
        assert by_key[("tablet", "UX-HEALTH-TEST-002")]["status"] == "passed"
        assert by_key[("phone", "UX-HEALTH-TEST-004")]["status"] == "failed"
        # 修复回写的 changeStatus 与 issueId 保留，不回退。
        assert entry["issueId"] == "B01-UX-001" and entry["changeStatus"] == "modified"
        assert not validate_ledger(ledger), validate_ledger(ledger)
        assert index["entries"] == [], "UX 修复轮证据只登记到 uxEntries，不混入 entries"
        # 池内 = begin 标记记录 1 + 截图 2（T-001/T-004）+ 验证结果 3（复验全量）。
        assert len(index["uxEntries"]) == 6, "UX 修复轮应登记截图与验证结果证据"
        records = {e["evidenceId"]: e for e in index["uxEntries"]
                   if e["evidenceId"].startswith("E-UX-RUN-")}
        assert set(records) == {"E-UX-RUN-2-UX-HEALTH-TEST-001-0",
                                "E-UX-RUN-2-UX-HEALTH-TEST-004-0"}
        assert records["E-UX-RUN-2-UX-HEALTH-TEST-004-0"]["links"] == [
            {"issueId": "B01-UX-001", "form": "phone", "checkId": "UX-HEALTH-TEST-004"}]
        # 验证结果按 issue 同格式登记（verification_result），最新覆盖；
        # 通过项同样登记（复验证据），不只记失败。
        verify = {e["evidenceId"]: e for e in index["uxEntries"]
                  if e["evidenceId"].startswith("E-UX-VERIFY-")}
        assert set(verify) == {"E-UX-VERIFY-B01-UX-001-phone-UX-HEALTH-TEST-001",
                               "E-UX-VERIFY-B01-UX-001-tablet-UX-HEALTH-TEST-002",
                               "E-UX-VERIFY-B01-UX-001-phone-UX-HEALTH-TEST-004"}
        assert verify["E-UX-VERIFY-B01-UX-001-phone-UX-HEALTH-TEST-001"]["data"]["status"] == "passed"
        result = verify["E-UX-VERIFY-B01-UX-001-phone-UX-HEALTH-TEST-004"]
        assert result["type"] == "verification_result" and result["round"] == 2
        assert result["links"] == [{"issueId": "B01-UX-001", "form": "phone",
                                    "checkId": "UX-HEALTH-TEST-004"}]
        assert result["data"]["status"] == "failed"
        assert result["data"]["reason"] == "标题字号超出断点档建议上限"
        validate_evidence(index, ledger, om)

        # 第 3 轮（UX 修复轮）该页全部通过：条目闭环但保留在账本（不移除），
        # 供报告展示"检出→修复→复验通过"；截图证据保留历史。
        all_pass_r3 = {"round": 3, "runDir": RUN_DIR, "results": [
            r for r in ux_run(3, clean=True)["results"]
            if r["caseId"] != "UX-HEALTH-TEST-004"]}
        sync_ux_issues(om, ledger, index, all_pass_r3, "B01")
        assert len(ledger["uxIssues"]) == 1, "复验全通过条目闭环但保留在账本"
        assert not ux_issue_unclosed(entry), "复验全通过即闭环"
        by_status = {(v["form"], v["checkId"]): v["status"] for v in entry["verification"]}
        assert by_status == {("phone", "UX-HEALTH-TEST-001"): "passed",
                             ("tablet", "UX-HEALTH-TEST-002"): "passed"}
        assert not validate_ledger(ledger), validate_ledger(ledger)
        # 验证结果证据随最新复验翻新为通过；截图 test_run 保留历史。
        verify = {e["evidenceId"]: e for e in index["uxEntries"]
                  if e["evidenceId"].startswith("E-UX-VERIFY-")}
        assert set(verify) == {"E-UX-VERIFY-B01-UX-001-phone-UX-HEALTH-TEST-001",
                               "E-UX-VERIFY-B01-UX-001-tablet-UX-HEALTH-TEST-002"}
        assert all(e["data"]["status"] == "passed" for e in verify.values())
        assert any(e["evidenceId"].startswith("E-UX-RUN-") for e in index["uxEntries"])
        validate_evidence(index, ledger, om)
        # 闭环条目保留在账本（报告仍渲染），但不再进入修复询问。
        assert ux_repair_prompt(ledger, "B01") == []
        assert ux_repair_prompt(ledger, "B01") == []


def check_ux_read_rows() -> None:
    """read_run 行契约：Health 行自带页面与 item_name/issues，advisory 失败不计入落账。

    此前冒烟直接构造 run dict，未覆盖 read_run 的行组装，导致三处字段缺口
    （行缺 page、item 缺 item_name/issues）逃过回归。
    """
    with tempfile.TemporaryDirectory(prefix="workflow-smoke-") as temp:
        om = Path(temp) / ".onemulti"
        prepare_ux_workspace(om)
        ledger = ux_fixture()
        index = {"schemaVersion": 3, "taskId": ledger["task"]["taskId"], "entries": []}

        def health_case(cid, token, items):
            return {"id": cid, "caseId": cid, "issueIds": [], "page": UX_PAGE,
                    "pageIdentity": {"sourcePath": UX_PAGE, "state": ""},
                    "form": "—", "detectionItems": [item[0] for item in items],
                    "healthEvidenceSet": {"sourceCaseIds": [f"ADAPT-{token}-001"]}}

        # advisory-only 失败（md 档→foldable）：按聚合口径视为通过，不落账。
        advisory_items = [
            ("UX-H-01", "页面留白检查", "fail", [
                {"type": "页面留白异常", "description": "居中限宽留白偏大", "advisory": True}]),
            ("UX-H-03", "大图小字、页面布局问题", "pass", [])]
        # 真实失败（lg 档→tablet）：非 advisory issue 计入落账，skip 项排除。
        actual_items = [
            ("UX-H-06", "页面重叠&遮挡问题", "fail", [
                {"type": "边缘裁切", "description": "底部末行被屏幕底边截断", "advisory": None}]),
            ("UX-H-02", "页面上下滑动区域检查", "skip", [])]
        cases = {"UX-READ-01": health_case("UX-READ-01", "MD", advisory_items),
                 "UX-READ-02": health_case("UX-READ-02", "LG", actual_items)}
        results = {"UX-READ-01": advisory_items, "UX-READ-02": actual_items}

        run_dir = om / RUN_DIR
        for cid, case in cases.items():
            write_json(run_dir / f"cases/{cid}/case.json", case)
            write_json(run_dir / f"cases/{cid}/result.json", {
                "case_id": cid, "execution_status": "executed",
                "total": len(results[cid]),
                "results": [{"item_id": iid, "item_name": name, "verdict": verdict,
                             "reason": f"{name}判定原文", "issues": issues}
                            for iid, name, verdict, issues in results[cid]]})
        write_json(run_dir / "02-test-cases.json", {"uxHealthTestCases": list(cases.values())})
        write_json(run_dir / "run-state.json", {"run_state": "completed"})

        record = begin(om, ledger, index, 1, run_dir)
        run = read_run(om, ledger, record)
        assert not run["warnings"], run["warnings"]
        rows = {row["caseId"]: row for row in run["results"]}
        # Health 行不依赖 plan.routeId，自带页面与检测项名/明细。
        assert all(row["page"] == UX_PAGE for row in rows.values())
        assert rows["UX-READ-02"]["items"][0]["itemName"] == "页面重叠&遮挡问题"
        assert rows["UX-READ-02"]["items"][0]["issues"][0]["advisory"] is None

        warnings = sync_ux_issues(om, ledger, index, run, "B01")
        assert not any("无法定位页面" in note for note in warnings), warnings
        entry = ledger["uxIssues"][0]
        assert entry["targetForms"] == ["tablet"], "advisory-only 用例不得计入 targetForms"
        by_id = {v["checkId"]: v for v in entry["verification"]}
        assert set(by_id) == {"UX-READ-02"}, "只落账真实失败用例"
        assert by_id["UX-READ-02"]["check"] == "页面重叠&遮挡问题；页面上下滑动区域检查"
        assert by_id["UX-READ-02"]["reason"] == "底部末行被屏幕底边截断"
        assert not validate_ledger(ledger), validate_ledger(ledger)


def check_ux_report() -> None:
    """报告兼容性：携带 uxIssues 的账本可正常建模与渲染；矩阵行仍可跨轮归并。

    UX 规范检测节按账本 uxIssues 渲染（uxCheck=true 且 pipeline）；Issue 侧
    统计与 latest run 不受 UX 修复轮（含历史 entries 内 uxRepair 记录）影响。
    """
    with tempfile.TemporaryDirectory(prefix="workflow-smoke-") as temp:
        om = Path(temp) / ".onemulti"
        prepare_ux_workspace(om)
        ledger = ux_fixture()
        index = {"schemaVersion": 3, "taskId": ledger["task"]["taskId"], "entries": [
            {"evidenceId": "E-TEST-RUN-1", "type": "test_run", "round": 1,
             "links": [{"issueId": "B01-UI-001"}],
             "data": {"backend": "pipeline", "batchId": "B01", "inputDigest": "smoke",
                      "uxCheck": True, "finished": False, "runDir": RUN_DIR}},
        ]}
        assert not sync_ux_issues(om, ledger, index, ux_run(1), "B01")
        # 让磁盘 run 可被 read_run 校验通过（inputDigest/routeDigest 与账本一致）。
        index["entries"][0]["data"]["inputDigest"] = input_digest(ledger, "B01")
        index["entries"][0]["data"]["routeDigest"] = digest(verification_routes(om, ledger))

        model = batch_model(ledger, index, om, "B01")
        html = render(TEMPLATE, model)
        assert html, "携带 uxIssues 的账本必须能正常渲染报告"
        assert "UX 规范检测" in html and "B01-UX-001" in html, "UX 节按账本 uxIssues 渲染"
        assert 'id="ux-issue-B01-UX-001"' in html
        ux_models = model["uxIssues"]
        assert len(ux_models) == 1 and ux_models[0]["issueId"] == "B01-UX-001"
        assert ux_models[0]["planRows"], "planRows 汇 Issue 侧 Health 检测行"
        validate_evidence(index, ledger, om)

        # 跨轮 Health 矩阵：同页面保留最新轮结果与 caseId，无页面键行独立保留。
        rows = matrix_health_rows([
            {"round": 1, "results": [
                {"caseId": "H-A", "category": "uxHealthTestCases", "page": UX_PAGE,
                 "form": "phone", "status": "failed"},
                {"caseId": "H-B", "category": "uxHealthTestCases", "page": None,
                 "form": "tablet", "status": "passed"}]},
            {"round": 2, "results": [
                {"caseId": "H-C", "category": "uxHealthTestCases", "page": UX_PAGE,
                 "form": "phone", "status": "passed"},
                {"caseId": "H-D", "category": "adaptTestCases", "page": UX_PAGE,
                 "status": "passed"}]},
        ])
        assert sorted(r["caseId"] for r in rows) == ["H-B", "H-C"], rows

        plain = fixture()
        plain["batches"][0]["testBackend"] = "pipeline"
        plain_index = {"schemaVersion": 3, "taskId": plain["task"]["taskId"], "entries": []}
        assert sync_ux_issues(om, plain, plain_index, ux_run(1), "B01") == []
        assert plain_index["entries"] == []
        assert "UX 规范检测" not in render(TEMPLATE, batch_model(plain, plain_index, om, "B01")), \
            "未开启 uxCheck 不渲染 UX 节"


def check_ux_run_isolation() -> None:
    """轮次池隔离：entries 只算 Issue 轮，uxEntries 只算 UX 修复轮；begin 分池登记。"""
    with tempfile.TemporaryDirectory(prefix="workflow-smoke-") as temp:
        om = Path(temp) / ".onemulti"
        prepare_ux_workspace(om)
        ledger = ux_fixture()
        index = {"schemaVersion": 3, "taskId": ledger["task"]["taskId"], "entries": [
            {"evidenceId": "E-TEST-RUN-1", "type": "test_run", "round": 1,
             "links": [{"issueId": "B01-UI-001"}],
             "data": {"backend": "pipeline", "batchId": "B01", "inputDigest": "smoke",
                      "finished": False, "runDir": RUN_DIR, "seq": 1}},
        ], "uxEntries": [
            {"evidenceId": "E-UX-TEST-RUN-1", "type": "test_run", "round": 1,
             "links": [{"issueId": "B01-UX-001"}],
             "data": {"backend": "pipeline", "batchId": "B01", "inputDigest": "ux",
                      "finished": True, "runDir": "output/run-ux-1", "uxRepair": True,
                      "seq": 2}},
        ]}
        # 分池读取互不交叉：Issue 轮与 UX 修复轮各在自己的池内计数。
        assert [e["evidenceId"] for e in runs_for(index, "B01")] == ["E-TEST-RUN-1"]
        assert [e["evidenceId"] for e in ux_runs_for(index, "B01")] == ["E-UX-TEST-RUN-1"]
        assert [e["evidenceId"] for e in active_runs(index, "B01")] == ["E-TEST-RUN-1"]

        # begin --ux-repair 登记：记录进 uxEntries，entries 不变，data 带 seq。
        sync_ux_issues(om, ledger, index, ux_run(1), "B01")
        ledger["uxIssues"][0]["changeStatus"] = "modified"
        (om / "output/run-ux-2").mkdir(parents=True, exist_ok=True)
        record = begin(om, ledger, index, 2, om / "output/run-ux-2", ux_repair=True)
        assert record["evidenceId"] == "E-UX-TEST-RUN-2"
        assert record["data"]["seq"] == 3, "seq 自现有最大值继续递增"
        # UX 修复轮的输入绑定 uxIssues 范围，不与外层 Issue 摘要混用。
        assert record["data"]["inputDigest"] != input_digest(ledger, "B01")
        assert len(index["entries"]) == 1, "UX begin 不得写入 entries"
        ux_pool_runs = [e for e in index["uxEntries"] if e["type"] == "test_run"]
        assert [e["evidenceId"] for e in ux_pool_runs] == ["E-UX-TEST-RUN-1", "E-UX-TEST-RUN-2"]
        assert index["uxEntries"][-1]["data"]["runDir"] == "output/run-ux-2"
        # runDir 跨池查重：同目录不能再绑定，报错提示实际绑定通道。
        try:
            begin(om, ledger, index, 3, om / "output/run-ux-2", ux_repair=True)
        except BackendError:
            pass
        else:
            raise AssertionError("runDir 跨池重复绑定必须被拒绝")
        try:
            begin(om, ledger, index, 1, om / "output/run-ux-2")
        except BackendError as error:
            assert "--ux-repair" in str(error), f"报错须提示 UX 通道: {error}"
        else:
            raise AssertionError("Issue 通道不得复用 UX run")


def check_ux_repair_digest() -> None:
    """UX 修复轮摘要跨轮稳定：checkId/check 重建不影响，范围字段变化仍敏感。

    复现会话缺陷：begin 记录摘要后 sync_batch 按复验 run 重建 verification
    （checkId 从检测轮 HEALTH-* 换成复验轮 UXR-*），read 重算摘要必须仍匹配，
    否则真实 pass 结果被降级 not_verified；issueIds/pages/targetForms 等
    真实范围变化时摘要必须变化。
    """
    with tempfile.TemporaryDirectory(prefix="workflow-smoke-") as temp:
        om = Path(temp) / ".onemulti"
        prepare_ux_workspace(om)
        ledger = ux_fixture()
        index = {"schemaVersion": 3, "taskId": ledger["task"]["taskId"],
                 "entries": [], "uxEntries": []}
        # 检测轮落账：verification 携带检测轮 HEALTH-* checkId。
        sync_ux_issues(om, ledger, index, ux_run(1), "B01")
        entry = ledger["uxIssues"][0]
        entry["changeStatus"] = "modified"
        recorded = ux_input_digest(ledger, "B01")  # begin 时点记录的摘要
        # 模拟 begin 后 sync 的复验重建：checkId/check 换成 UXR 轮内容、状态翻新。
        entry["verification"] = [
            {"form": check["form"], "checkId": "UXR-B01-UX-001-tablet",
             "routeId": check["routeId"], "check": "B01-UX-001 · UX 修复复验",
             "status": "not_verified", "reason": "用例尚未执行"}
            for check in entry["verification"]]
        assert ux_input_digest(ledger, "B01") == recorded, \
            "checkId/check/status/reason 的跨轮重建不得改变摘要"
        # 复验全量回写改变 verification 组成（含通过项、条目闭环保留）：
        # 组成与 form/routeId 组合同样是跨轮重建字段，不得改变摘要。
        entry["verification"] = [{"form": "phone", "checkId": "UXR-B01-UX-001-phone",
                                  "routeId": "R-B01", "check": "B01-UX-001 · 复验",
                                  "status": "passed", "reason": None}]
        assert ux_input_digest(ledger, "B01") == recorded, \
            "verification 组成的跨轮重建不得改变摘要"
        # 真实范围变化（pages/targetForms/条目增删）必须改变摘要。
        entry["pages"] = ["entry/src/main/ets/pages/Other.ets"]
        assert ux_input_digest(ledger, "B01") != recorded
        entry["pages"] = [UX_PAGE]
        entry["targetForms"] = ["phone"]
        assert ux_input_digest(ledger, "B01") != recorded
        entry["targetForms"] = ["foldable", "phone"]
        ledger["uxIssues"].append({**entry, "issueId": "B01-UX-002"})
        assert ux_input_digest(ledger, "B01") != recorded


def check_ux_direct_read() -> None:
    """无历史 run 记录时直接 read --run-dir：begin 补登记后池别名同步，不崩溃、不错靶。

    覆盖三条路径：空池 Issue 首读（原 IndexError）、非空池读新目录（原错靶
    旧记录）、空池 UX 修复轮首读（原 IndexError）。
    """
    import subprocess
    import sys

    cli = ROOT / "scripts" / "verification" / "test-backend.py"

    with tempfile.TemporaryDirectory(prefix="workflow-smoke-") as temp:
        project = Path(temp)
        om = project / ".onemulti"
        prepare_ux_workspace(om)
        ledger = ux_fixture()
        write_json(om / "decisions.json", ledger)
        write_json(om / "evidence/index.json",
                   {"schemaVersion": 3, "taskId": ledger["task"]["taskId"], "entries": []})

        def run_cli(*argv: str) -> int:
            done = subprocess.run(
                [sys.executable, "-X", "utf8", str(cli), *argv, str(project)],
                capture_output=True, text=True, encoding="utf-8", errors="replace")
            if done.returncode != 0:
                raise AssertionError(f"CLI 失败 ({argv}): {done.stdout}{done.stderr}")
            return done.returncode

        # 1) 空池首读：read 直接补登记并回写，不得在 pool[-1] 崩溃。
        run_cli("read", "--run-dir", str(om / RUN_DIR))
        index = json.loads((om / "evidence/index.json").read_text(encoding="utf-8"))
        assert [e["evidenceId"] for e in index["entries"] if e.get("type") == "test_run"] == \
            ["E-TEST-RUN-1"], index["entries"]
        assert index["entries"][-1]["data"]["runDir"] == RUN_DIR

        # 2) 非空池读新目录：新记录成为本轮目标（不错靶旧记录）。
        import shutil
        shutil.copytree(om / RUN_DIR, om / "output/run-y")
        run_cli("read", "--run-dir", str(om / "output/run-y"))
        index = json.loads((om / "evidence/index.json").read_text(encoding="utf-8"))
        runs = [e for e in index["entries"] if e.get("type") == "test_run"]
        assert [e["data"]["runDir"] for e in runs] == [RUN_DIR, "output/run-y"]

        # 3) 空池 UX 修复轮首读：--ux-repair 补登记进 uxEntries，同样不崩溃。
        shutil.copytree(om / RUN_DIR, om / "output/run-z")
        run_cli("read", "--ux-repair", "--round", "1", "--run-dir", str(om / "output/run-z"))
        index = json.loads((om / "evidence/index.json").read_text(encoding="utf-8"))
        ux_runs = [e for e in index.get("uxEntries", []) if e.get("type") == "test_run"]
        assert [e["data"]["runDir"] for e in ux_runs] == ["output/run-z"]
        assert len([e for e in index["entries"] if e.get("type") == "test_run"]) == 2, \
            "UX 首读不得写入 entries"


def check_ux_validate_state() -> None:
    """排查校验覆盖 uxEntries：结构/链接/路径校验纳入 UX 池，跨池 evidenceId 唯一。"""
    import subprocess
    import sys

    validator = ROOT / "scripts" / "validate-state.py"
    with tempfile.TemporaryDirectory(prefix="workflow-smoke-") as temp:
        om = Path(temp) / ".onemulti"
        prepare_ux_workspace(om)
        ledger = ux_fixture()
        index = {"schemaVersion": 3, "taskId": ledger["task"]["taskId"], "entries": [
            {"evidenceId": "E-TEST-RUN-1", "type": "test_run", "round": 1,
             "links": [{"issueId": "B01-UI-001"}],
             "data": {"backend": "pipeline", "batchId": "B01", "inputDigest": "smoke",
                      "finished": False, "runDir": RUN_DIR, "seq": 1}},
        ], "uxEntries": []}
        assert not sync_ux_issues(om, ledger, index, ux_run(1), "B01")
        index["uxEntries"].insert(0, {
            "evidenceId": "E-UX-TEST-RUN-1", "type": "test_run", "round": 1,
            "links": [{"issueId": "B01-UX-001"}],
            "data": {"backend": "pipeline", "batchId": "B01", "inputDigest": "ux",
                     "finished": False, "runDir": RUN_DIR, "uxRepair": True, "seq": 2}})
        write_json(om / "decisions.json", ledger)
        write_json(om / "evidence/index.json", index)

        def run_validator() -> str:
            done = subprocess.run(
                [sys.executable, "-X", "utf8", str(validator), str(Path(temp))],
                capture_output=True, text=True, encoding="utf-8", errors="replace")
            return (done.stdout + done.stderr).strip()

        output = run_validator()
        assert '"status": "valid"' in output, output
        # 反例一：uxEntries 内 evidenceId 与 entries 重复（跨池唯一）。
        index["uxEntries"].append({**index["entries"][0], "round": 1})
        write_json(om / "evidence/index.json", index)
        assert "evidenceId 缺失或重复" in run_validator()
        del index["uxEntries"][-1]
        # 反例二：UX 截图证据越出 output/ run 产物。
        shot = om / "evidence" / "B01" / "round-1" / "shot.png"
        shot.parent.mkdir(parents=True, exist_ok=True)
        shot.write_bytes(b"\x89PNG\r\n\x1a\n")
        index["uxEntries"].append({
            "evidenceId": "E-UX-RUN-9-BAD-0", "type": "test_run", "round": 1,
            "links": [{"issueId": "B01-UX-001", "form": "phone",
                       "checkId": "UX-HEALTH-TEST-001"}],
            "path": "evidence/B01/round-1/shot.png"})
        write_json(om / "evidence/index.json", index)
        assert "UX 截图必须位于 output/ run 产物内" in run_validator()
        del index["uxEntries"][-1]
        write_json(om / "evidence/index.json", index)
        assert '"status": "valid"' in run_validator()


def check_ux_repair_unexecuted() -> None:
    """UX 复验无报告：未闭环条目用例降级 not_verified，不保留检测轮 failed。"""
    with tempfile.TemporaryDirectory(prefix="workflow-smoke-") as temp:
        om = Path(temp) / ".onemulti"
        prepare_ux_workspace(om)
        ledger = ux_fixture()
        index = {"schemaVersion": 3, "taskId": ledger["task"]["taskId"],
                 "entries": [], "uxEntries": []}
        sync_ux_issues(om, ledger, index, ux_run(1), "B01")
        entry = ledger["uxIssues"][0]
        entry["changeStatus"] = "modified"
        index["uxEntries"].append({
            "evidenceId": "E-UX-TEST-RUN-1", "type": "test_run", "round": 1,
            "links": [{"issueId": "B01-UX-001"}],
            "data": {"backend": "pipeline", "batchId": "B01", "inputDigest": "ux",
                     "uxCheck": True, "finished": False, "runDir": RUN_DIR, "uxRepair": True}})

        # 场景一：复验用例存在但未执行（无 03 报告 → 行 not_verified）。
        pending_run = {"round": 1, "runDir": RUN_DIR, "results": [
            {"caseId": "UXR-B01-UX-001-tablet", "category": "uxHealthTestCases",
             "issueIds": [], "page": UX_PAGE, "form": "tablet", "status": "not_verified",
             "reason": "用例尚未执行；测试报告缺少用例检测项结果",
             "plan": {"routeId": "R-B01"}, "screenshots": [], "items": []}]}
        sync_ux_issues(om, ledger, index, pending_run, "B01")
        checks = {(v["form"], v["checkId"]): v for v in entry["verification"]}
        assert set(checks) == {("tablet", "UXR-B01-UX-001-tablet")}, checks
        assert checks[("tablet", "UXR-B01-UX-001-tablet")]["status"] == "not_verified"
        assert "尚未执行" in checks[("tablet", "UXR-B01-UX-001-tablet")]["reason"]
        assert ux_issue_unclosed(entry), "not_verified 条目仍是待验证，可再次复验"
        # 修复询问数据：未验证检查数单独计数，不与失败数混淆。
        prompt = ux_repair_prompt(ledger, "B01")
        assert prompt[0]["notVerifiedChecks"] == 1 and prompt[0]["failedChecks"] == 0
        assert not validate_ledger(ledger), validate_ledger(ledger)

        # 场景二：整轮无任何结果（read 失败/报告缺失）：既有 failed 用例降级。
        entry["verification"] = [
            {"form": "phone", "checkId": "UX-HEALTH-TEST-001", "routeId": "R-B01",
             "check": "留白", "status": "failed", "reason": "留白异常"}]
        warnings = sync_ux_issues(om, ledger, index,
                                  {"round": 2, "runDir": RUN_DIR, "results": []}, "B01")
        assert any("无对应测试报告" in note for note in warnings), warnings
        assert entry["verification"][0]["status"] == "not_verified"
        assert entry["verification"][0]["checkId"] == "UX-HEALTH-TEST-001", "降级不改键"
        assert ux_issue_unclosed(entry)
        assert index["entries"] == [], "UX 证据只落 uxEntries"
        validate_evidence(index, ledger, om)

        # 降级后的条目可再次进入修复轮（begin 选中）并闭环：复验通过条目
        # 保留在账本（不移除），verification 全为 passed。
        clean = {"round": 3, "runDir": RUN_DIR, "results": [
            {"caseId": "UXR-2", "category": "uxHealthTestCases", "issueIds": [],
             "page": UX_PAGE, "form": "phone", "status": "passed",
             "plan": {"routeId": "R-B01"}, "screenshots": [],
             "items": [{"itemId": "UX-H-01", "itemName": "页面留白检查",
                        "verdict": "pass", "status": "passed", "reason": None,
                        "issues": []}]}]}
        sync_ux_issues(om, ledger, index, clean, "B01")
        assert len(ledger["uxIssues"]) == 1, "复验通过后条目闭环但保留（不移除）"
        assert not ux_issue_unclosed(entry)
        assert entry["verification"][0]["status"] == "passed"
        validate_evidence(index, ledger, om)


def check_ux_guard() -> None:
    """测试方式字段防预写：bootstrap/put-batch 原始输入携带即拒绝。

    只检查原始输入——第四步写入的既有字段在后续 put-batch 合并时保留，
    不构成违规。
    """
    reject_test_mode_input([{"batchId": "B01", "pages": []}], "put-batch")
    for field in ("testBackend", "uxCheck"):
        try:
            reject_test_mode_input([{"batchId": "B01", field: "pipeline"}], "put-batch")
        except LedgerError:
            continue
        raise AssertionError(f"put-batch 携带 {field} 必须被拒绝")
    # 既有字段经合并保留：拒绝只针对原始输入，不在 normalize 阶段拦截。
    reject_test_mode_input([{"batchId": "B01", "pages": [], "note": "merged"}], "bootstrap")


def check_ux_validation() -> None:
    """uxIssues 与 issue 同构校验：结构、路由关联与修复阶段补丁白名单。"""
    with tempfile.TemporaryDirectory(prefix="workflow-smoke-") as temp:
        om = Path(temp) / ".onemulti"
        prepare_ux_workspace(om)
        ledger = ux_fixture()
        index = {"schemaVersion": 3, "taskId": ledger["task"]["taskId"], "entries": []}
        sync_ux_issues(om, ledger, index, ux_run(1), "B01")
        entry = ledger["uxIssues"][0]

        # 结构校验：在册条目通过；篡改 source/problem/路由即报错。
        assert not validate_ux_issues(ledger)
        routes = {"R-B01": {"routeId": "R-B01", "batchId": "B01",
                            "targetPage": UX_PAGE, "steps": [{"stepId": "s1"}]}}
        assert not validate_ux_issues(ledger, routes)
        broken = {**entry, "source": "manual"}
        ledger["uxIssues"][0] = broken
        assert validate_ux_issues(ledger), "source 非法必须报错"
        ledger["uxIssues"][0] = {**broken, "source": "ux_health", "problem": ""}
        assert validate_ux_issues(ledger), "problem 为空必须报错"
        ledger["uxIssues"][0] = entry
        bad_route = {"R-X": {"routeId": "R-X", "batchId": "B01", "targetPage": "other", "steps": []}}
        ledger["uxIssues"][0] = {**entry, "verification": [
            {**entry["verification"][0], "routeId": "R-X"}]}
        assert validate_ux_issues(ledger, bad_route), "路由不到达声明页面必须报错"
        ledger["uxIssues"][0] = entry

        # put-ux-issues 白名单：只能更新在册条目的 domain/rootCause/proposal。
        for payload in (
            {"issueId": "B01-UX-001", "problem": "篡改问题"},
            {"issueId": "B01-UX-999", "proposal": "不存在的条目"},
            {"issueId": "B01-UX-001", "proposal": "  "},
        ):
            try:
                apply_ux_issue_patch(ledger, [payload])
            except ValueError:
                continue
            raise AssertionError(f"非法补丁必须整体拒绝: {payload}")
        apply_ux_issue_patch(ledger, [{
            "issueId": "B01-UX-001", "domain": "布局",
            "rootCause": "底部按钮未避让安全区", "proposal": "使用安全区扩展"}])
        assert entry["proposal"] == "使用安全区扩展" and entry["domain"] == "布局"
        assert not validate_ux_issues(ledger, routes)

        # 未闭环判定：verification 含 failed 或 not_verified 为未闭环；空
        # verification 不应存在，防御性视为已闭环（不传入修复轮）；全通过
        # 不是未闭环。复验未执行的 not_verified 仍可再次进入修复循环。
        assert ux_issue_unclosed(entry)
        assert ux_issue_unclosed({"verification": [{"status": "not_verified"}]})
        assert not ux_issue_unclosed({"verification": []})
        assert not ux_issue_unclosed({"verification": [{"status": "passed"}]})

        # UX 修复验证轮（uxRepair 标记）：细化后的 rootCause 与检测轮记录的
        # problem 不被重写，只有 verification 按本轮复验全量重建（含通过项）。
        index.setdefault("uxEntries", []).append({
            "evidenceId": "E-UX-TEST-RUN-9", "type": "test_run", "round": 1,
            "links": [{"issueId": "B01-UX-001"}],
            "data": {"backend": "pipeline", "batchId": "B01", "inputDigest": "ux",
                     "uxCheck": True, "finished": False, "runDir": RUN_DIR, "uxRepair": True}})
        sync_ux_issues(om, ledger, index, ux_run(2, clean=True), "B01")
        assert entry["rootCause"] == "底部按钮未避让安全区", "修复轮不得重写细化根因"
        assert entry["problem"] == "页面留白异常；布局拉伸异常；元素遮挡", "修复轮不得重写 problem"
        by_key = {(v["form"], v["checkId"]): v["status"] for v in entry["verification"]}
        assert by_key == {("phone", "UX-HEALTH-TEST-001"): "passed",
                          ("tablet", "UX-HEALTH-TEST-002"): "passed",
                          ("phone", "UX-HEALTH-TEST-004"): "failed"}, \
            "verification 按本轮复验全量重建（含通过项）"
        assert not validate_ux_issues(ledger, routes)

        # 检测轮（无 uxRepair 标记）与修复轮落账逻辑不同：problem/rootCause
        # 随检测最新覆盖刷新——细化只发生在修复阶段，检测轮永远是检测原文。
        index["uxEntries"] = [e for e in index["uxEntries"] if e["evidenceId"] != "E-UX-TEST-RUN-9"]
        sync_ux_issues(om, ledger, index, ux_run(2, clean=True), "B01")
        assert entry["rootCause"] == "标题字号超出断点档建议上限", "检测轮刷新检测原文"
        assert entry["problem"] == "字号超限"

        # 账本核心类型级检查：uxIssues 非对象数组即拒绝。
        bad = ux_fixture()
        bad["uxIssues"] = {"B01": {}}
        assert validate_ledger(bad), "uxIssues 非数组必须报错"

        # UX 修复循环回写定位：transition-issue 走 issue_or_ux_by_id，
        # uxIssueId 可命中；验证专用入口 issue_by_id 仍拒绝 uxIssueId。
        assert issue_or_ux_by_id(ledger, "B01-UX-001") is entry
        assert issue_or_ux_by_id(ledger, ledger["issues"][0]["issueId"]) is ledger["issues"][0]
        try:
            issue_by_id(ledger, "B01-UX-001")
        except LedgerError:
            pass
        else:
            raise AssertionError("put-verification 等专用入口不得接受 uxIssueId")


UX_CHECKS = (
    ("ux-backend", check_ux_backend),
    ("ux-lifecycle", check_ux_lifecycle),
    ("ux-read-rows", check_ux_read_rows),
    ("ux-report", check_ux_report),
    ("ux-run-isolation", check_ux_run_isolation),
    ("ux-repair-unexecuted", check_ux_repair_unexecuted),
    ("ux-repair-digest", check_ux_repair_digest),
    ("ux-direct-read", check_ux_direct_read),
    ("ux-validate-state", check_ux_validate_state),
    ("ux-guard", check_ux_guard),
    ("ux-validation", check_ux_validation),
)
