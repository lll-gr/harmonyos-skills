# -*- coding: utf-8 -*-
"""UX 修复复验模式回归（v2.5.0，成对同批 ux-judge 2.2.17 建议级条目传播）。

契约 = workflow references/verification-ux.md「UX 修复验证的输入契约」：test-input.json
携带 uxIssueIds（无 issueIds/isHealth）→ UX 门接管，门失败硬失败不回退（防 UX 复验
静默跑成全量适配——复验轮本无 ADAPT 用例可跑）。用例 = 每条 uxIssue × 每个目标
形态（UXR-<uxIssueId>-<form> 确定性 caseId，workflow 证据 ID E-UX-VERIFY-* 依赖
其稳定）；检测项 = 本轮采证可证据化的 UX-H 全集（三固定采证点覆盖 page_top/
page_views，键盘/弹窗/同区滚动对不挂载，review F1 措辞）；healthEvidenceSet 占位
无 schema 键（review F4 红线——防被 run 内补充健康挂载误认领）；issueIds=[] 且无
issueId/chainSource（workflow reader UX 桶只要求 ⊆ 外层 Issue）；单批次校验（F6）；
run-state.json 写入方（C1，兼修 Stretch7 手写 finished 痛点——值域与其读取方对齐）；
零 ADAPT 分区容差（C2：无补充健康标记 → 不写 adapt_summary/pass_rate 重写）与 04
零 ADAPT 渲染；annotate 透传 uxIssues（review F2：断点标注副本是 UX 门的 decisions
输入，丢 uxIssues 则门必炸）。

v2.5.4 增补：设备绑定断点级——targetForms 直译断点（tablet→lg / foldable→md /
phone→sm，家族态表同 ADAPT），ADAPT 分配器找可达载体，检出问题的设备即可复验
自己检出的问题（起因 = 2026-11-19 sample_ux_problem_5 会话：foldable 在 lg 档
检出的 UX 问题落账 tablet 形态，形态池绑定致同设备无法复验）。
"""
from copy import deepcopy
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from assets.hypium.annotate_decisions import annotate
from assets.hypium.generate_cases import compile_ux_repair
from assets.hypium.generate_cases import main as generate_cases_main
from assets.hypium.report_builder import build_report, collect_run_report
from assets.hypium.test_input import load_ux_test_input, load_test_input

APP = dict(bundleName="test.uxr", abilityName="EntryAbility")

UX_RULES = [
    dict(id="UX-H-01", advisory=True, name="页面留白检查",
         evidenceRequirements=[dict(role="page_top", min=1)]),
    dict(id="UX-H-02", name="滚动区域检查",
         evidenceRequirements=[dict(role="before_scroll", min=1), dict(role="after_scroll", min=1)]),
    dict(id="UX-H-03", name="大图小字检查",
         evidenceRequirements=[dict(role="page_views", min=1)]),
    dict(id="UX-H-04", name="键盘遮挡检查",
         evidenceRequirements=[dict(role="before_keyboard", min=1), dict(role="keyboard_shown", min=1)]),
    dict(id="UX-H-05", name="弹出框遮挡检查",
         evidenceRequirements=[dict(role="popup_open", min=1)]),
    dict(id="UX-H-06", name="页面重叠遮挡检查",
         evidenceRequirements=[dict(role="page_views", min=1)]),
]

UX_REGISTRY = dict(
    breakpoint_form_scope=dict(phone=["sm"], foldable=["md", "lg"], tablet=["lg"]),
    breakpoint_models={
        "TestPhone": dict(deviceType="phone", productModels=["TP100"],
                          breakpoints={"sm": [dict(orientation="portrait")]}),
        "TestTablet": dict(deviceType="tablet", productModels=["TT100"],
                           breakpoints={"lg": [dict(orientation="landscape")]}),
        "TestFold": dict(deviceType="foldable", productModels=["TF100"],
                         breakpoints={"md": [dict(orientation="portrait", foldState="expanded")],
                                      "lg": [dict(orientation="landscape", foldState="full")]}),
    },
)

DEVICES = [dict(sn="SN-PHONE", product="TestPhone", model="TP100"),
           dict(sn="SN-TAB", product="TestTablet", model="TT100")]

FOLD_DEVICES = [dict(sn="SN-FOLD", product="TestFold", model="TF100")]

ROUTES = [
    dict(routeId="R-SET", targetPage="pages/SettingPage.ets", batchId="B06",
         steps=[dict(action="open", expectPage="SettingPage")]),
    dict(routeId="R-SET-ALT", targetPage="pages/SettingPage.ets", batchId="B06"),
    dict(routeId="R-BILL", targetPage="pages/BillPage.ets", batchId="B07",
         steps=[dict(action="open", expectPage="BillPage")]),
]


def ux_issue(issue_id="B06-UX-001", batch_id="B06", page="pages/SettingPage.ets",
             forms=("phone", "foldable"), verification=True):
    entry = dict(issueId=issue_id, batchId=batch_id, pages=[page],
                 targetForms=list(forms), problem="页面留白", source="ux_health",
                 rootCause="两侧留白 21%", proposal="", plannedFiles=[page],
                 changeStatus="pending", verification=[])
    if verification:
        entry["verification"] = [dict(form="phone", checkId="HEALTH-src1", routeId="R-SET",
                                       check="留白检查", status="failed", reason="两侧留白 21%")]
    return entry


def compile_default(ux_ids=("B06-UX-001",), issue=None):
    decisions = dict(schemaVersion=4, issues=[],
                     uxIssues=[issue if issue is not None else ux_issue()])
    return compile_ux_repair(decisions, deepcopy(ROUTES), deepcopy(DEVICES),
                             ["SN-PHONE", "SN-TAB"], APP, list(ux_ids),
                             deepcopy(UX_REGISTRY), deepcopy(UX_RULES))


class CompileUxRepairTests(unittest.TestCase):
    def test_case_shape_and_mounted_items(self):
        result = compile_default()
        self.assertEqual([c["caseId"] for c in result["cases"]],
                         ["UXR-B06-UX-001-phone", "UXR-B06-UX-001-foldable"])
        phone = result["cases"][0]
        # workflow read_run：uxHealthTestCases 桶只要求 issueIds ⊆ 外层本批 Issue
        # （空集合法）；issueId/chainSource 不得在场（外层关联校验会拒 UX ID）。
        self.assertEqual(phone["issueIds"], [])
        self.assertNotIn("issueId", phone)
        self.assertNotIn("chainSource", phone)
        # F4 红线：healthEvidenceSet 占位仅 sourceCaseIds:[]，无 schema 键
        self.assertEqual(phone["healthEvidenceSet"], {"sourceCaseIds": []})
        self.assertEqual(phone["form"], "phone")
        self.assertEqual(phone["page"], "pages/SettingPage.ets")
        self.assertEqual(phone["pageIdentity"], {"sourcePath": "pages/SettingPage.ets", "state": ""})
        self.assertEqual(phone["routeId"], "R-SET")  # verification routeId 优先
        self.assertEqual(phone["device_sn"], "SN-PHONE")
        self.assertEqual(phone["evidence_schema"], "ux-judge.evidence/v1")
        self.assertEqual([p["id"] for p in phone["capturePoints"]],
                         ["page-top", "view-2", "view-bottom"])
        # F1：本轮采证可证据化的全集——键盘/弹窗/滚动对不挂载，非字面全量
        self.assertEqual([i["itemId"] for i in phone["detectionItems"]],
                         ["UX-H-01", "UX-H-03", "UX-H-06"])
        by_id = {i["itemId"]: i for i in phone["detectionItems"]}
        self.assertEqual(by_id["UX-H-01"]["evidence"], {"page_top": ["page-top"]})
        self.assertEqual(by_id["UX-H-03"]["evidence"],
                         {"page_views": ["page-top", "view-2", "view-bottom"]})
        # 断点不可达（fixture 无 foldable 设备，md 无载体）：unavailable 占位
        # （blocked → not_verified → uxIssue 保持未闭环）
        foldable = result["cases"][1]
        self.assertEqual(foldable["executionBinding"]["status"], "unavailable")
        self.assertNotIn("device_sn", foldable)

    def test_breakpoint_level_binding(self):
        # v2.5.4：tablet 问题直译 lg 断点，仅连折叠屏（可达 lg）即可复验——
        # 检出问题的设备形态不必匹配账本形态；deviceState 姿态随设备 states。
        decisions = dict(schemaVersion=4, issues=[],
                         uxIssues=[ux_issue(forms=("tablet",))])
        result = compile_ux_repair(decisions, deepcopy(ROUTES), deepcopy(FOLD_DEVICES),
                                   ["SN-FOLD"], APP, ["B06-UX-001"],
                                   deepcopy(UX_REGISTRY), deepcopy(UX_RULES))
        case = result["cases"][0]
        self.assertEqual(case["caseId"], "UXR-B06-UX-001-tablet")
        self.assertEqual(case["form"], "tablet")  # 账本形态不动（workflow 同步兼容）
        self.assertEqual(case["device_sn"], "SN-FOLD")  # 折叠屏承接 lg 档复验
        self.assertEqual(case["deviceState"]["breakpoint"], "lg")
        self.assertEqual(case["deviceState"]["orientation"], "landscape")
        self.assertNotIn("executionBinding", case)
        self.assertEqual(result["coverage"]["requestedBreakpoints"], ["lg"])

    def test_breakpoint_unavailable_reason(self):
        # 无可达断点（md）→ unavailable 占位照旧（防伪造红线），reason 换断点口径
        foldable = compile_default()["cases"][1]
        self.assertEqual(foldable["executionBinding"]["status"], "unavailable")
        self.assertIn("无可达 md 断点", foldable["executionBinding"]["reason"])
        self.assertNotIn("device_sn", foldable)

    def test_deterministic_case_ids(self):
        first = compile_default()
        second = compile_default()
        self.assertEqual([c["caseId"] for c in first["cases"]],
                         [c["caseId"] for c in second["cases"]])

    def test_route_priority_chain(self):
        # verification routeId 指向错页 → 跳过；批次内按页反查兜底
        issue = ux_issue(verification=None)
        result = compile_default(issue=issue)
        self.assertEqual(result["cases"][0]["routeId"], "R-SET")  # 同批反查命中 R-SET，无 steps 的 R-SET-ALT 被排除
        # 跨批次反查兜底：条目批次无该页路由时取文件序首个可用路由
        issue = ux_issue(issue_id="B08-UX-001", batch_id="B08",
                         page="pages/BillPage.ets", forms=("tablet",), verification=None)
        result = compile_default(ux_ids=("B08-UX-001",), issue=issue)
        self.assertEqual(result["cases"][0]["routeId"], "R-BILL")

    def test_no_usable_route_rejected(self):
        issue = ux_issue(page="pages/Nowhere.ets", verification=None)
        with self.assertRaises(ValueError) as ctx:
            compile_default(issue=issue)
        self.assertIn("无可用路由", str(ctx.exception))

    def test_input_validation(self):
        cases = [
            (ux_issue(forms=("phone", "phone")), ("B06-UX-001",), "targetForms"),
            (ux_issue(forms=()), ("B06-UX-001",), "targetForms"),
            (dict(issueId="X", pages=["p.ets"]), ("X",), "targetForms"),
            (ux_issue(page=None), ("B06-UX-001",), "pages"),
        ]
        for issue, ux_ids, fragment in cases:
            with self.assertRaises(ValueError) as ctx:
                compile_default(ux_ids=ux_ids, issue=issue)
            self.assertIn(fragment, str(ctx.exception))
        with self.assertRaises(ValueError) as ctx:
            compile_default(ux_ids=("NOPE-UX-001",))
        self.assertIn("找不到", str(ctx.exception))

    def test_rules_contract_gate(self):
        broken = [r for r in deepcopy(UX_RULES) if r["id"] != "UX-H-05"]
        decisions = dict(uxIssues=[ux_issue()])
        with self.assertRaises(ValueError) as ctx:
            compile_ux_repair(decisions, deepcopy(ROUTES), deepcopy(DEVICES),
                             ["SN-PHONE", "SN-TAB"], APP, ["B06-UX-001"],
                             deepcopy(UX_REGISTRY), broken)
        self.assertIn("UX-H-01 至 UX-H-06", str(ctx.exception))
        # 计划角色无法支撑任何检测项（全部要求专项采集）→ 生成期拒绝
        alien = [dict(id="UX-H-01", evidenceRequirements=[dict(role="popup_open", min=1)])] + \
                [dict(r, evidenceRequirements=[dict(role="popup_open", min=1)]) for r in UX_RULES[1:]]
        with self.assertRaises(ValueError) as ctx:
            compile_ux_repair(decisions, deepcopy(ROUTES), deepcopy(DEVICES),
                             ["SN-PHONE", "SN-TAB"], APP, ["B06-UX-001"],
                             deepcopy(UX_REGISTRY), alien)
        self.assertIn("无法支撑", str(ctx.exception))

    def test_result_bundle_shape(self):
        result = compile_default()
        self.assertEqual(result["coverage"]["requestedForms"], ["foldable", "phone"])
        self.assertEqual(result["coverageRequirements"], {"issues": []})
        self.assertEqual(result["source"]["selectedIssues"], [])
        self.assertEqual(result["source"]["uxIssues"][0]["issueId"], "B06-UX-001")
        self.assertIn("UX 修复复验", result["source"]["policy"])
        self.assertEqual([d["sn"] for d in result["devices"]], ["SN-PHONE", "SN-TAB"])


class ProjectLayout:
    """UX 门工程布局：<proj>/.onemulti/{decisions.breakpoint.json,output/{route-map.json,run-*}}。"""

    def __init__(self, root):
        self.root = Path(root)
        self.proj = self.root / "proj"
        self.onemulti = self.proj / ".onemulti"
        self.output = self.onemulti / "output"
        self.output.mkdir(parents=True)
        self.decisions_path = self.onemulti / "decisions.breakpoint.json"
        self.route_map_path = self.output / "route-map.json"
        self.decisions = dict(schemaVersion=4,
                              issues=[dict(issueId="I-1", pages=["pages/SettingPage.ets"],
                                           targetForms=["phone"], problem="p")],
                              uxIssues=[ux_issue(), ux_issue("B07-UX-004", "B07",
                                                             "pages/BillPage.ets", ("tablet",))])
        self.decisions_path.write_text(json.dumps(self.decisions, ensure_ascii=False), encoding="utf-8")
        self.route_map_path.write_text(json.dumps(dict(routes=ROUTES), ensure_ascii=False), encoding="utf-8")
        self.registry_path = self.root / "registry.json"
        self.registry_path.write_text(json.dumps(UX_REGISTRY, ensure_ascii=False), encoding="utf-8")
        self.devices_path = self.root / "devices.json"
        self.devices_path.write_text(json.dumps(dict(devices=DEVICES), ensure_ascii=False), encoding="utf-8")
        self.prompts_path = self.root / "ux_judge_prompts.json"
        self.prompts_path.write_text(json.dumps(dict(items=UX_RULES), ensure_ascii=False), encoding="utf-8")

    def make_run(self, doc):
        # v2.5.8：run 根名合规（run 命名闸门）——序号式 uxr 形态，批内唯一
        self._seq = getattr(self, "_seq", 0) + 1
        run = self.output / ("run-uxr-B06-20261124-{:06d}".format(self._seq))
        run.mkdir()
        (run / "workflow-input").mkdir()
        (run / "workflow-input" / "test-input.json").write_text(
            json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        return run


UX_INPUT = dict(schema_version="onemulti.test-input/v1", uxIssueIds=["B06-UX-001"],
                decisions=".onemulti/decisions.breakpoint.json",
                routeMap=".onemulti/output/route-map.json")


class UxInputGateTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.layout = ProjectLayout(self._tmp.name)
        self.run = self.layout.make_run(deepcopy(UX_INPUT))

    def tearDown(self):
        self._tmp.cleanup()

    def test_missing_file_and_non_ux_doc_pass_through(self):
        empty = Path(tempfile.mkdtemp(dir=self.layout.output))
        self.assertEqual(load_ux_test_input(empty), (None, None))
        issue_doc = dict(schema_version="onemulti.test-input/v1", issueIds=["I-1"],
                         decisions=".onemulti/decisions.breakpoint.json",
                         routeMap=".onemulti/output/route-map.json")
        run2 = self.layout.make_run(issue_doc)
        self.assertEqual(load_ux_test_input(run2), (None, None))
        # issue 门不受 UX 门影响（行为零变化）
        manifest, reason = load_test_input(run2)
        self.assertIsNone(reason)
        self.assertEqual(manifest["issueIds"], ["I-1"])

    def test_valid_manifest(self):
        manifest, reason = load_ux_test_input(self.run)
        self.assertIsNone(reason)
        self.assertEqual(manifest["uxIssueIds"], ["B06-UX-001"])
        self.assertEqual(manifest["batchId"], "B06")
        self.assertEqual(manifest["decisions"], self.layout.decisions_path)
        self.assertEqual(manifest["routeMap"], self.layout.route_map_path)

    def test_mutual_exclusion_hard_fail(self):
        for key, value in (("issueIds", ["I-1"]), ("isHealth", True)):
            doc = deepcopy(UX_INPUT)
            doc[key] = value
            run = self.layout.make_run(doc)
            manifest, reason = load_ux_test_input(run)
            self.assertIsNone(manifest)
            self.assertIn("不得携带 {}".format(key), reason)

    def test_invalid_ids_and_unknown_hard_fail(self):
        for ids, fragment in (([], "为空"), (["B06-UX-001", "B06-UX-001"], "重复"),
                              (["GHOST-UX-001"], "找不到")):
            doc = deepcopy(UX_INPUT)
            doc["uxIssueIds"] = ids
            run = self.layout.make_run(doc)
            manifest, reason = load_ux_test_input(run)
            self.assertIsNone(manifest)
            self.assertIn(fragment, reason)

    def test_cross_batch_rejected(self):
        doc = deepcopy(UX_INPUT)
        doc["uxIssueIds"] = ["B06-UX-001", "B07-UX-004"]  # F6：跨批次拒绝
        run = self.layout.make_run(doc)
        manifest, reason = load_ux_test_input(run)
        self.assertIsNone(manifest)
        self.assertIn("单批次", reason)

    def test_invalid_batch_id_rejected(self):
        # F6 收紧：batchId 必须唯一且为非空字符串——非字符串/空值拒绝
        for bad in (123, ""):
            self.layout.decisions["uxIssues"][0]["batchId"] = bad
            self.layout.decisions_path.write_text(
                json.dumps(self.layout.decisions, ensure_ascii=False), encoding="utf-8")
            manifest, reason = load_ux_test_input(self.run)
            self.assertIsNone(manifest)
            self.assertIn("有效 batchId", reason)

    def test_missing_ux_issues_array_rejected(self):
        self.layout.decisions["uxIssues"] = None
        self.layout.decisions_path.write_text(json.dumps(self.layout.decisions), encoding="utf-8")
        manifest, reason = load_ux_test_input(self.run)
        self.assertIsNone(manifest)
        self.assertIn("uxIssues", reason)


class MainFlowTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.layout = ProjectLayout(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def _main(self, run, argv_extra=()):
        argv = ["--phase", "case", "--output", str(run),
                "--sn", "SN-PHONE", "SN-TAB", "--bundle", "test.uxr",
                "--registry", str(self.layout.registry_path),
                "--devices", str(self.layout.devices_path), "--skip-check"]
        argv.extend(argv_extra)
        stdout = io.StringIO()
        import assets.hypium.generate_cases as gc
        with mock.patch.object(gc, "ux_prompts_path", return_value=self.layout.prompts_path):
            with contextlib.redirect_stdout(stdout):
                rc = generate_cases_main(argv)
        return rc, stdout.getvalue()

    def test_ux_main_flow(self):
        run = self.layout.make_run(deepcopy(UX_INPUT))
        rc, out = self._main(run)
        self.assertEqual(rc, 0)
        payload = json.loads(out.strip().splitlines()[-1])
        self.assertTrue(payload["uxRepair"])
        self.assertEqual(payload["cases"], 2)  # phone + foldable（foldable 无设备 → unavailable 占位）
        doc = json.loads((run / "02-test-cases.json").read_text(encoding="utf-8"))
        self.assertEqual(doc["adaptTestCases"], [])  # 零 ADAPT 桶（workflow UX 通道按桶消费）
        self.assertEqual(len(doc["uxHealthTestCases"]), 2)
        self.assertEqual(doc["testInput"],
                         {"source": "manifest", "mode": "ux-repair", "uxIssueIds": ["B06-UX-001"]})
        case = json.loads((run / "cases" / "UXR-B06-UX-001-phone" / "case.json").read_text(encoding="utf-8"))
        self.assertEqual(case["routeId"], "R-SET")
        self.assertEqual([i["itemId"] for i in case["detectionItems"]], ["UX-H-01", "UX-H-03", "UX-H-06"])

    def test_ux_gate_hard_fail_no_fallback_no_write(self):
        doc = deepcopy(UX_INPUT)
        doc["uxIssueIds"] = ["GHOST-UX-001"]
        run = self.layout.make_run(doc)
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            rc, _ = self._main(run)
        self.assertEqual(rc, 1)
        self.assertIn("拒绝启动", stderr.getvalue())
        # 硬失败零写入：run 根仍只有 workflow-input（不回退 CLI 现状路生成任何东西）
        self.assertEqual({p.name for p in run.iterdir()}, {"workflow-input"})
        self.assertEqual({p.name for p in (run / "workflow-input").iterdir()}, {"test-input.json"})

    def test_ux_mode_rejects_issue_ids_flag(self):
        # 范围锁死对齐 issue 模式收窄纪律：--issue-ids 在 UX 复验轮语义不存在
        run = self.layout.make_run(deepcopy(UX_INPUT))
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            rc, _ = self._main(run, argv_extra=["--issue-ids", "I-1"])
        self.assertEqual(rc, 1)
        self.assertIn("--issue-ids", stderr.getvalue())


def build_judged_run(root, compile_result, pending=False):
    """把 compile_ux_repair 产物装配成已判定 run（含 advisory 建议级行）。"""
    run = Path(root) / ".onemulti" / "output" / "run-uxr"
    cases = deepcopy(compile_result["cases"])
    for case in cases:
        folder = run / "cases" / case["caseId"]
        (folder / "screenshots").mkdir(parents=True, exist_ok=True)  # 幂等：增量补齐判定时重入
        (folder / "layout_trees").mkdir(parents=True, exist_ok=True)
        (folder / "case.json").write_text(json.dumps(case, ensure_ascii=False, indent=2), encoding="utf-8")
        captures = []
        for point in case["capturePoints"]:
            shot = folder / "screenshots" / (point["id"] + ".png")
            shot.write_bytes(b"png")
            tree = folder / "layout_trees" / (point["id"] + ".json")
            tree.write_text(json.dumps({"nodes": []}), encoding="utf-8")
            captures.append(dict(capture_id=point["id"], name=point["id"],
                                screenshot="screenshots/" + point["id"] + ".png",
                                layout_tree="layout_trees/" + point["id"] + ".json"))
        (folder / "captures.json").write_text(json.dumps(captures), encoding="utf-8")
        if pending or case.get("executionBinding", {}).get("status") == "unavailable":
            continue  # unavailable 用例现实中无判定产物（blocked 占位）
        rows = []
        for item in case["detectionItems"]:
            row = dict(item_id=item["itemId"], item_name=item["itemId"], verdict="pass", reason="通过")
            if item["itemId"] == "UX-H-01":  # 建议级行：fail + advisory（ux-judge 2.2.17 条目传播）
                row = dict(item_id="UX-H-01", item_name="页面留白检查", verdict="fail",
                           reason="两侧留白 21%", advisory=True,
                           issues=[dict(type="页面留白", description="两侧留白 21%", advisory=True)])
            rows.append(row)
        result = dict(execution_status="executed", total=len(rows),
                      passed=sum(r["verdict"] == "pass" for r in rows),
                      failed=sum(r["verdict"] == "fail" for r in rows), skipped=0,
                      judgment_status="completed", case_id=case["caseId"], results=rows)
        (folder / "result.json").write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    doc = dict(adaptTestCases=[], uxHealthTestCases=cases,
               testInput={"source": "manifest", "mode": "ux-repair", "uxIssueIds": ["B06-UX-001"]})
    (run / "02-test-cases.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    return run


class RunStateAndReportTests(unittest.TestCase):
    """C1 run-state.json 写入方 + C2 零 ADAPT 分区容差 + 04 零 ADAPT 渲染。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.compile_result = compile_default()

    def tearDown(self):
        self._tmp.cleanup()

    def test_run_state_completed_and_c2_partition_tolerance(self):
        run = build_judged_run(self._tmp.name, self.compile_result)
        report = collect_run_report(run)
        # C1：run-state.json 与 workflow 读取方值域对齐（test_backend L289 校验集）
        state = json.loads((run / "run-state.json").read_text(encoding="utf-8"))
        self.assertEqual(state, {"run_state": "completed"})
        self.assertEqual(report["run_state"], "completed")
        # C2：零 ADAPT 分区容差——无补充健康标记 → 不写 adapt_summary、pass_rate 用例级不重写
        self.assertNotIn("adapt_summary", report)
        self.assertNotIn("health_summary", report)
        # 建议级 fail（advisory）不构成用例失败：UXR 两例均 pass（foldable 为 blocked 占位）
        self.assertEqual(report["pass_cases"], 1)
        self.assertEqual(report["blocked_cases"], 1)
        self.assertEqual(report["pass_rate"], 100.0)
        # 02 重写保留 UX 复验 testInput 溯源，桶归属不变
        doc = json.loads((run / "02-test-cases.json").read_text(encoding="utf-8"))
        self.assertEqual(doc["adaptTestCases"], [])
        self.assertEqual(doc["testInput"]["mode"], "ux-repair")
        # 04 零 ADAPT 渲染（实施期验证项）：空 adaptTestCases 桶不得崩
        html = build_report(run, "UX 修复复验报告")
        self.assertIn("UXR-B06-UX-001-phone", html)

    def test_run_state_interrupted_when_pending(self):
        run = build_judged_run(self._tmp.name, self.compile_result, pending=True)
        report = collect_run_report(run)
        state = json.loads((run / "run-state.json").read_text(encoding="utf-8"))
        self.assertEqual(state, {"run_state": "interrupted"})  # 未完成 run 不得标 completed
        self.assertEqual(report["run_state"], "interrupted")
        # 增量收尾幂等：补齐判定后重写为 completed（不以旧终态掩盖新中断的反向同样成立）
        build_judged_run(self._tmp.name, self.compile_result, pending=False)
        report = collect_run_report(run)
        state = json.loads((run / "run-state.json").read_text(encoding="utf-8"))
        self.assertEqual(state, {"run_state": "completed"})


class AnnotatePassthroughTests(unittest.TestCase):
    """review F2：断点标注副本透传 uxIssues——副本是 UX 门的 decisions 输入，丢键门必炸。"""

    def test_annotate_preserves_ux_issues_verbatim(self):
        issue = ux_issue()
        doc = dict(schemaVersion=4,
                   issues=[dict(issueId="I-1", pages=["pages/SettingPage.ets"],
                                targetForms=["phone"], problem="p",
                                verification=[dict(form="phone", checkId="C1", check="sm 下档留白")])],
                   uxIssues=[issue])
        out, _audit = annotate(doc)
        self.assertEqual(out["uxIssues"], [issue])  # 逐字透传，零改写
        self.assertEqual(doc["uxIssues"], [issue])  # 源零改动


if __name__ == "__main__":
    unittest.main()
