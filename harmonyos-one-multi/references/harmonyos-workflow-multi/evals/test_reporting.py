"""报告测试范围与结果来源回归；不构建应用或调用设备。"""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from run_evals import ROOT, fixture, write_routes

sys.path.insert(0, str(ROOT / "scripts"))
from onemulti.pipeline_sync import sync_project
from onemulti.reporting import (batch_model, conclusion_text, render,
                               render_batch_card, render_decisions, render_metrics,
                               summary_model, verification_label)
from onemulti.test_backend import read_json, write_json


class ReportScopeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="workflow-report-")
        self.addCleanup(self.temp.cleanup)
        self.om = Path(self.temp.name)
        self.ledger = fixture()
        write_routes(self.om, self.ledger)
        self.ledger["batches"][0]["testBackend"] = "pipeline"
        self.ledger["issues"][0]["verification"][0].update(
            status="not_verified", reason="multimodal_declined_by_user")
        self.index = {"schemaVersion": 3, "taskId": self.ledger["task"]["taskId"], "entries": [{
            "evidenceId": "E-base", "type": "command", "round": 1,
            "links": [{"issueId": "B01-UI-001"}],
            "data": {"phase": "step3_foundation", "exitCode": 0,
                     "argv": ["run-foundation.py", "--foundation-only", "--check-script", "check.py"]},
        }]}
        self.template = (ROOT / "assets/report/report-template.html").read_text(encoding="utf-8")

    def model(self):
        return batch_model(self.ledger, self.index, self.om, "B01")

    def test_basic_only_keeps_requirements_and_no_fictitious_pipeline_run(self):
        before = deepcopy((self.ledger, self.index))
        model = self.model()
        self.assertFalse(model["pipelineInvoked"])
        self.assertIsNone(model["testSource"])
        self.assertEqual(model["counts"]["testCases"], 0)
        self.assertEqual(model["counts"]["notVerifiedRequirements"], 1)
        self.assertEqual(len(model["rows"]), 1)
        self.assertEqual(verification_label(model["verificationState"], model), "基础验证通过")
        self.assertEqual(model["conclusion"], "failed")  # Device checks remain unverified.
        html = render(self.template, model)
        self.assertIn("按钮完整可见", html)
        self.assertIn("未进行多模态验证（用户跳过）", html)
        self.assertNotIn("测试报告缺失", html)
        self.assertEqual(before, (self.ledger, self.index))
        self.assertEqual(html, render(self.template, self.model()))

    def test_sync_without_run_preserves_failures_and_user_decline(self):
        for status, reason in (("failed", "实际失败"),
                               ("not_verified", "multimodal_declined_by_user"),
                               ("not_applicable", "不适用")):
            self.ledger["issues"][0]["verification"][0].update(status=status, reason=reason)
            write_json(self.om / "decisions.json", self.ledger)
            write_json(self.om / "evidence/index.json", self.index)
            before = (self.om / "decisions.json").read_bytes()
            sync_project(self.om)
            self.assertEqual(before, (self.om / "decisions.json").read_bytes())
            self.assertEqual(read_json(self.om / "evidence/index.json"), self.index)

    def test_missing_or_failed_foundation_never_becomes_basic_pass(self):
        for exit_code in (None, 1):
            if exit_code is None:
                self.index["entries"] = []
            else:
                self.setUp_foundation_failure()
            model = self.model()
            self.assertFalse(model["onlyMultimodalSkipped"])
            self.assertNotEqual(verification_label(model["verificationState"], model), "基础验证通过")

    def setUp_foundation_failure(self):
        self.index["entries"] = [{"evidenceId": "E-failed", "type": "command", "round": 1,
            "links": [{"issueId": "B01-UI-001"}],
            "data": {"phase": "framework_check", "exitCode": 1, "argv": ["node", "--check"]}}]

    def test_user_decline_does_not_hide_existing_device_failure(self):
        extra = deepcopy(self.ledger["issues"][0]["verification"][0])
        extra.update(checkId="failed-check", status="failed", reason="实际失败")
        self.ledger["issues"][0]["verification"].append(extra)
        model = self.model()
        self.assertEqual(model["verificationState"], "failed")
        self.assertFalse(model["onlyMultimodalSkipped"])
        self.assertIn("实际失败", render(self.template, model))

    def test_actual_run_retains_extra_cases_and_uncovered_requirement(self):
        # Exercise report aggregation after the raw-source reader. A health-only
        # pass does not satisfy the independently declared adaptation requirement.
        row = {"caseId": "HEALTH", "status": "passed", "issueIds": [],
               "category": "uxHealthTestCases", "items": []}
        source = {"backend": "pipeline", "runs": [{"round": 1, "finished": True,
                  "results": [row], "effectiveResults": [row]}]}
        with patch("onemulti.reporting.report_projection", return_value=(
                deepcopy(self.ledger), deepcopy(self.index), {"B01": source})):
            model = self.model()
        self.assertTrue(model["pipelineInvoked"])
        self.assertEqual(model["counts"]["testCases"], 1)
        self.assertEqual(model["counts"]["notVerifiedRequirements"], 1)
        self.assertEqual(model["verificationState"], "incomplete")
        self.assertFalse(model["onlyMultimodalSkipped"])
        html = render(self.template, model)
        self.assertIn("HEALTH", html)
        self.assertIn("按钮完整可见", html)

    def test_health_failure_stays_advisory_in_batch_statistics(self):
        # UX 检测结果不参与批次通过统计与 testConclusion（references/verification-ux.md）。
        self.ledger["issues"][0]["verification"][0].update(status="passed", reason=None)
        adapt = {"caseId": "ADAPT-1", "status": "passed", "issueIds": ["B01-UI-001"],
                 "category": "adaptTestCases", "items": []}
        health = {"caseId": "UX-H-01", "status": "failed", "issueIds": [],
                  "category": "uxHealthTestCases", "items": []}
        source = {"backend": "pipeline", "runs": [{"round": 1, "finished": True,
                  "results": [adapt, health], "effectiveResults": [adapt, health]}]}
        with patch("onemulti.reporting.report_projection", return_value=(
                deepcopy(self.ledger), deepcopy(self.index), {"B01": source})):
            model = self.model()
        self.assertEqual(model["conclusion"], "passed")
        self.assertEqual(model["verificationState"], "passed")
        self.assertEqual(model["counts"]["failed"], 0)
        self.assertEqual(model["counts"]["passed"], 1)
        self.assertEqual(model["counts"]["plans"], 1)
        self.assertEqual(model["counts"]["testCases"], 2)
        self.assertEqual(model["runtimeGroups"]["设备验证"]["failed"], 0)
        self.assertEqual([row["caseId"] for row in model["rows"]], ["ADAPT-1", "UX-H-01"])
        html = render(self.template, model)
        self.assertIn("UX-H-01", html)
        self.assertIn("健康检查", html)

    def test_advisory_health_fail_passes_like_run_report(self):
        # v2.3.8 建议级（与 run 报告 case_outcome 同口径）：advisory fail（UX-H-01
        # 留白）有效状态归 passed——报告「通过（附建议 N）」+ 检测项「建议修改
        # （不构成失败）」；真实失败仍主导，不影响批次统计（Health 不进结论）。
        from onemulti.test_backend import item_status
        summary = {"execution_status": "executed"}
        self.assertEqual(item_status(summary, {"item_id": "UX-H-01", "verdict": "fail",
                                               "advisory": True}), "passed")
        self.assertEqual(item_status(summary, {"item_id": "UX-H-02", "verdict": "fail"}), "failed")
        self.assertEqual(item_status(summary, {"item_id": "UX-H-03", "verdict": "fail",
                                               "advisory": True, "interrupted": True}), "not_verified")
        # pipeline 结果行不做 rejudge_conflict 特判：字段不参与判断，状态按
        # verdict 值映射——verdict=fail 的重判冲突行同样计 failed。
        self.assertEqual(item_status(summary, {"item_id": "UX-H-04", "verdict": "fail",
                                               "rejudge_conflict": "orig=fail rejudge=pass"}), "failed")
        self.ledger["issues"][0]["verification"][0].update(status="passed", reason=None)
        adapt = {"caseId": "ADAPT-1", "status": "passed", "issueIds": ["B01-UI-001"],
                 "category": "adaptTestCases", "items": []}
        health = {"caseId": "HEALTH-ADV", "status": "passed", "issueIds": [],
                  "category": "uxHealthTestCases",
                  "items": [{"itemId": "UX-H-01", "verdict": "fail", "advisory": True,
                             "status": "passed"}]}
        source = {"backend": "pipeline", "runs": [{"round": 1, "finished": True,
                  "results": [adapt, health], "effectiveResults": [adapt, health]}]}
        with patch("onemulti.reporting.report_projection", return_value=(
                deepcopy(self.ledger), deepcopy(self.index), {"B01": source})):
            model = self.model()
            html = render(self.template, model)
        self.assertEqual(model["counts"]["failed"], 0)
        self.assertIn("通过（附建议 1）", html)
        self.assertIn("建议修改（不构成失败）", html)

    def test_invoked_run_without_results_is_a_real_gap(self):
        source = {"backend": "pipeline", "runs": [{"round": 1, "finished": False, "results": []}]}
        with patch("onemulti.reporting.report_projection", return_value=(
                deepcopy(self.ledger), deepcopy(self.index), {"B01": source})):
            model = self.model()
        self.assertTrue(model["pipelineInvoked"])
        self.assertIn("测试报告缺失", conclusion_text(model))
        self.assertFalse(model["onlyMultimodalSkipped"])

    def test_summary_aggregates_unverified_requirements(self):
        self.ledger["batches"][0]["status"] = "completed"
        (self.om / "adaptation-report-B01.html").write_text("existing report")
        model = summary_model(self.ledger, self.index, self.om)
        self.assertEqual(model["counts"]["notVerifiedRequirements"], 1)
        self.assertEqual(model["counts"]["testCases"], 0)
        self.assertTrue(model["onlyMultimodalSkipped"])
        html = render(self.template, model)
        self.assertIn("未进行多模态验证（用户跳过）", html)
        self.assertNotIn("测试报告缺失", html)

    def test_replaced_decision_is_history_and_text_is_escaped(self):
        html = render_decisions([
            {"decisionId": "old", "summary": "多模态 <旧方案>"},
            {"decisionId": "new", "summary": "仅基础测试", "conflictsWith": ["old"]},
        ])
        self.assertIn("历史记录，已被后续决策调整：new", html)
        self.assertIn("&lt;旧方案&gt;", html)
        self.assertIn("仅基础测试", html)

    def test_user_summary_keeps_internal_counts_out_of_cards(self):
        self.ledger["batches"][0]["status"] = "completed"
        (self.om / "adaptation-report-B01.html").write_text("existing report")
        model = summary_model(self.ledger, self.index, self.om)
        card = render_batch_card(model["batches"][0])
        metrics = render_metrics(model)
        self.assertIn("1 个问题 · 1 个已修改 · 1 个修改文件", card)
        self.assertIn("设备上的显示与操作效果尚未验证", card)
        for internal in ("Pipeline", "验证要求", "运行态验证", "失败或阻塞", "要求未验证"):
            self.assertNotIn(internal, card + metrics)
        self.assertIn('<strong>0</strong><span>多模态发现问题</span>', metrics)
        self.assertIn('未执行（用户跳过）', metrics)
        self.assertIsNone(model["multimodal"]["detected"])
        # Presentation changes do not erase the outstanding acceptance check.
        self.assertEqual(model["counts"]["notVerifiedRequirements"], 1)


if __name__ == "__main__":
    unittest.main()
