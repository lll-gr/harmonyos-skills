"""逐页测试绑定、回写与报告的端到端文件契约回归，不运行设备。"""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest

from run_evals import fixture

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from onemulti.pipeline_sync import refresh_verification
from onemulti.reporting import batch_model, render_requirement_table
from onemulti.test_backend import (begin, case_page_error, input_digest, read_run,
                                  read_json, verification_routes, write_json)


class PageBindingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="workflow-page-binding-")
        self.addCleanup(self.temp.cleanup)
        self.om = Path(self.temp.name)
        self.ledger = fixture()
        self.issue = self.ledger["issues"][0]
        self.first = self.issue["pages"][0]
        self.second = "entry/src/main/ets/pages/Other.ets"
        self.issue["pages"].append(self.second)
        self.ledger["batches"][0]["pages"].append(self.second)
        self.ledger["batches"][0]["testBackend"] = "pipeline"
        check = deepcopy(self.issue["verification"][0])
        check.update(checkId="other-layout", routeId="R-OTHER", check="第二页按钮完整可见")
        self.issue["verification"].append(check)
        self.routes = {"schemaVersion": 1, "routes": [
            {"routeId": check["routeId"], "batchId": "B01", "targetPage": page,
             "steps": [{"stepId": "S01", "action": "launch", "desc": "打开测试页面", "target": "entry/EntryAbility"}]}
            for check, page in zip(self.issue["verification"], self.issue["pages"])
        ], "unresolved": []}
        write_json(self.om / "output/route-map.json", self.routes)
        self.index = {"schemaVersion": 3, "taskId": self.ledger["task"]["taskId"], "entries": []}
        self.run_dir = self.om / "output/run-test"
        self.run_dir.mkdir()

    def prepare_run(self, *, omit_case=None, omit_target=None):
        cases, targets = [], []
        for number, (check, page) in enumerate(zip(self.issue["verification"], self.issue["pages"])):
            cid, tid = f"CASE-{number}", f"TARGET-{number}"
            key = f"testing-owned-key-{number}"
            if number != omit_target:
                targets.append({"id": tid, "checkKey": key, "checkId": check["checkId"],
                                "routeId": check["routeId"], "targetPage": page, "sourceForms": ["tablet"]})
            if number == omit_case:
                continue
            case = {"id": cid, "caseId": cid, "issueId": self.issue["issueId"],
                    "page": page, "pageIdentity": {"sourcePath": page, "state": ""},
                    "routeId": check["routeId"], "form": "tablet", "title": check["check"],
                    "expected_result": check["check"], "detectionItems": ["LAYOUT"],
                    "verifyStates": [{"id": "target", "checkId": check["checkId"], "checkKey": key,
                                      "coverageTargetIds": [tid], "sourceForms": ["tablet"]}]}
            cases.append(case)
            write_json(self.run_dir / f"cases/{cid}/case.json", case)
            write_json(self.run_dir / f"cases/{cid}/result.json", {
                "case_id": cid, "execution_status": "executed", "total": 1,
                "results": [{"item_id": "LAYOUT", "verdict": "pass", "reason": "合成契约测试", "deterministic": True}],
            })
        write_json(self.run_dir / "02-test-cases.json", {"adaptTestCases": cases})
        write_json(self.run_dir / "coverage-requirements.json", {"issues": [{"issueId": self.issue["issueId"], "targets": targets}]})
        write_json(self.run_dir / "run-state.json", {"run_state": "completed"})
        self.record = begin(self.om, self.ledger, self.index, 1, self.run_dir)

    def sync(self):
        run = read_run(self.om, self.ledger, self.record)
        notes = refresh_verification(self.om, [self.issue], run, ledger=self.ledger)
        return run, notes

    def update_cases(self, change):
        doc = read_json(self.run_dir / "02-test-cases.json")
        for case in doc["adaptTestCases"]:
            change(case)
            write_json(self.run_dir / f"cases/{case['id']}/case.json", case)
        write_json(self.run_dir / "02-test-cases.json", doc)

    def test_two_pages_both_checks_pass_with_explicit_binding(self):
        self.prepare_run()
        run, notes = self.sync()
        self.assertEqual(notes, [])
        self.assertEqual(len(run["results"]), 2)
        self.assertEqual([c["status"] for c in self.issue["verification"]], ["passed", "passed"])
        self.assertEqual({r["plan"]["targetPage"] for r in run["results"]}, set(self.issue["pages"]))

    def test_testing_fingerprint_format_does_not_control_result_binding(self):
        self.prepare_run()
        self.update_cases(lambda case: case["verifyStates"][0].update(checkKey="a1b2c3d4e5f6"))
        run, notes = self.sync()
        self.assertEqual(notes, [])
        self.assertEqual([c["status"] for c in self.issue["verification"]], ["passed", "passed"])
        self.assertTrue(all(row["verificationRefs"][0]["checkKey"] == "a1b2c3d4e5f6"
                            for row in run["results"]))

    def test_explicit_check_and_target_binding_needs_no_fingerprint(self):
        self.prepare_run()
        self.update_cases(lambda case: case["verifyStates"][0].pop("checkKey"))
        path = self.run_dir / "coverage-requirements.json"
        doc = read_json(path)
        for target in doc["issues"][0]["targets"]:
            target.pop("checkKey")
        write_json(path, doc)
        _, notes = self.sync()
        self.assertEqual(notes, [])
        self.assertEqual([c["status"] for c in self.issue["verification"]], ["passed", "passed"])

    def test_wrong_original_check_id_cannot_pass_via_test_fingerprint(self):
        self.prepare_run()
        self.update_cases(lambda case: case["verifyStates"][0].update(checkId="unrelated-check"))
        _, notes = self.sync()
        self.assertTrue(notes)
        self.assertEqual([c["status"] for c in self.issue["verification"]], ["not_verified", "not_verified"])

    def test_one_missing_target_within_a_check_still_blocks_that_check(self):
        self.prepare_run()
        path = self.run_dir / "coverage-requirements.json"
        doc = read_json(path)
        missing = deepcopy(doc["issues"][0]["targets"][0])
        missing["id"] = "TARGET-0-EXTRA"
        doc["issues"][0]["targets"].append(missing)
        write_json(path, doc)
        _, notes = self.sync()
        self.assertEqual(self.issue["verification"][0]["status"], "not_verified")
        self.assertEqual(self.issue["verification"][1]["status"], "passed")
        self.assertTrue(any("缺少部分已声明覆盖目标" in note for note in notes))

    def test_one_page_missing_does_not_inherit_other_page_pass(self):
        self.prepare_run(omit_case=1)
        _, notes = self.sync()
        self.assertEqual(self.issue["verification"][0]["status"], "passed")
        self.assertEqual(self.issue["verification"][1]["status"], "not_verified")
        self.assertTrue(notes)

    def test_missing_declared_target_remains_not_verified(self):
        self.prepare_run(omit_target=1)
        _, notes = self.sync()
        self.assertEqual(self.issue["verification"][1]["status"], "not_verified")
        self.assertTrue(any("缺少与原检查" in note for note in notes))

    def test_wrong_page_result_cannot_satisfy_original_check(self):
        self.prepare_run()
        import json
        path = self.run_dir / "cases/CASE-1/case.json"
        actual = json.loads(path.read_text(encoding="utf-8"))
        actual["page"] = self.first
        actual["pageIdentity"]["sourcePath"] = self.first
        write_json(path, actual)
        run, _ = self.sync()
        wrong = next(row for row in run["results"] if row["caseId"] == "CASE-1")
        self.assertTrue(wrong["bindingError"])
        self.assertEqual(wrong["status"], "not_verified")
        self.assertEqual(self.issue["verification"][1]["status"], "not_verified")

    def test_case_identity_requires_source_page_and_route_to_agree(self):
        self.prepare_run()
        routes = verification_routes(self.om, self.ledger)
        issue_map = {self.issue["issueId"]: self.issue}
        case = {"issueId": self.issue["issueId"], "routeId": "R-B01", "page": self.first,
                "pageIdentity": {"sourcePath": self.second}}
        self.assertIsNotNone(case_page_error(case, issue_map, routes))
        case["pageIdentity"]["sourcePath"] = self.first
        self.assertIsNone(case_page_error(case, issue_map, routes))
        case["routeId"] = "R-WRONG"
        self.assertIsNotNone(case_page_error(case, issue_map, routes))

    def test_input_freeze_includes_all_pages(self):
        original = input_digest(self.ledger, "B01")
        self.issue["pages"][1] = "entry/src/main/ets/pages/Another.ets"
        self.assertNotEqual(input_digest(self.ledger, "B01"), original)

    def test_changed_route_cannot_reuse_result(self):
        self.prepare_run()
        self.routes["routes"][0]["steps"][0]["desc"] = "修改后的导航步骤"
        write_json(self.om / "output/route-map.json", self.routes)
        run = read_run(self.om, self.ledger, self.record)
        self.assertEqual(run["results"], [])
        self.assertTrue(any("路由已变化" in note for note in run["warnings"]))

    def test_spec_text_calibration_keeps_run_reusable(self):
        self.prepare_run()
        self.issue["verification"][0]["check"] = "已校准的验收文字（约 1/2，每行 20-28 字）"
        run = read_run(self.om, self.ledger, self.record)
        # 摘要不冻结可二轮校准的验收文字：SPEC 文字调整后旧 run 仍可复用。
        self.assertEqual(len(run["results"]), 2)
        self.assertFalse(any("范围已变化" in note for note in run["warnings"]))

    def test_changed_check_identity_cannot_reuse_result(self):
        self.prepare_run()
        self.issue["verification"][0]["checkId"] = "renamed-check"
        run = read_run(self.om, self.ledger, self.record)
        self.assertEqual(run["results"], [])
        self.assertTrue(any("范围已变化" in note for note in run["warnings"]))

    def test_report_resolves_and_groups_both_pages_without_main_page(self):
        for check in self.issue["verification"]:
            check.update(status="not_verified", reason="multimodal_declined_by_user")
        model = batch_model(self.ledger, self.index, self.om, "B01")
        self.assertEqual({r["targetPage"] for r in model["requirementRows"]}, set(self.issue["pages"]))
        html = render_requirement_table(model["requirementRows"])
        self.assertIn("Index", html)
        self.assertIn("Other", html)
        self.assertNotIn("page", self.issue)


class RegressionCrossSourceAccountingTests(unittest.TestCase):
    """复验收窄 + 声明全量沿用 + 继承行：覆盖按检查项跨来源聚合核算。"""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="workflow-regression-accounting-")
        self.addCleanup(self.temp.cleanup)
        self.om = Path(self.temp.name)
        self.ledger = fixture()
        self.issue = self.ledger["issues"][0]
        self.page = self.issue["pages"][0]
        self.ledger["batches"][0]["testBackend"] = "pipeline"
        self.issue["verification"] = [
            {"form": "lg", "checkId": "tabs-lg-side", "routeId": "R-B01", "check": "lg 侧边页签不溢出",
             "status": "not_verified", "reason": "尚未执行"},
            {"form": "sm", "checkId": "tabs-sm-bottom", "routeId": "R-B01", "check": "sm 底部页签完整",
             "status": "not_verified", "reason": "尚未执行"},
        ]
        write_json(self.om / "output/route-map.json", {"schemaVersion": 1, "routes": [
            {"routeId": "R-B01", "batchId": "B01", "targetPage": self.page,
             "steps": [{"stepId": "S01", "action": "launch", "desc": "打开页面", "target": "entry/EntryAbility"}]},
        ], "unresolved": []})
        # 复验 run 的声明与源 run 相同（全量复制），两检查项共用路由与目标页。
        for run in ("run-first", "run-regression"):
            write_json(self.om / f"output/{run}/coverage-requirements.json", {"issues": [
                {"issueId": self.issue["issueId"], "targets": [
                    {"id": f"T-002-{check['form']}", "checkId": check["checkId"], "routeId": "R-B01",
                     "targetPage": self.page, "sourceForms": [check["form"]]}
                    for check in self.issue["verification"]]}]})

    def row(self, case_id, check_id, source, *, carried=False):
        form = next(c["form"] for c in self.issue["verification"] if c["checkId"] == check_id)
        row = {"caseId": case_id, "category": "adaptTestCases",
               "issueIds": [self.issue["issueId"]], "form": form, "status": "passed", "reason": None,
               "plan": {"form": form, "routeId": "R-B01", "targetPage": self.page},
               "pageIdentity": {"sourcePath": self.page}, "sourceRun": f"output/{source}",
               "verificationRefs": [{"checkId": check_id, "coverageTargetIds": [f"T-002-{form}"],
                                     "sourceForms": [form]}]}
        if carried:
            row["carriedForward"] = True
        return row

    def refresh(self, rows):
        run = {"runDir": "output/run-regression", "results": rows, "effectiveResults": rows}
        return refresh_verification(self.om, [self.issue], run, ledger=self.ledger)

    def test_sibling_carried_rows_cover_each_check_across_sources(self):
        rows = [self.row("002-lg", "tabs-lg-side", "run-regression"),
                self.row("002-sm", "tabs-sm-bottom", "run-first", carried=True)]
        notes = self.refresh(rows)
        self.assertEqual([c["status"] for c in self.issue["verification"]], ["passed", "passed"])
        self.assertEqual(notes, [])

    def test_prior_pass_survives_when_new_round_has_no_evidence(self):
        self.issue["verification"][1].update(status="passed", reason=None)
        notes = self.refresh([self.row("002-lg", "tabs-lg-side", "run-regression")])
        self.assertEqual([c["status"] for c in self.issue["verification"]], ["passed", "passed"])
        self.assertTrue(any("保留上轮已通过" in note for note in notes))

    def test_declared_but_uncovered_target_still_blocks_check(self):
        path = self.om / "output/run-regression/coverage-requirements.json"
        doc = read_json(path)
        doc["issues"][0]["targets"].append(
            {"id": "T-002-extra", "checkId": "tabs-lg-side", "routeId": "R-B01",
             "targetPage": self.page, "sourceForms": ["lg"]})
        write_json(path, doc)
        notes = self.refresh([self.row("002-lg", "tabs-lg-side", "run-regression")])
        self.assertEqual(self.issue["verification"][0]["status"], "not_verified")
        self.assertTrue(any("缺少部分已声明覆盖目标" in note for note in notes))


if __name__ == "__main__":
    unittest.main()
