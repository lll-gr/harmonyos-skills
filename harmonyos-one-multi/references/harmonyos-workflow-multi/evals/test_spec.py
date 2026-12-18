"""SPEC HTML 的范围、事实完整性、安全转义和只读契约回归。"""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from run_evals import ROOT, fixture, write_routes

sys.path.insert(0, str(ROOT / "scripts"))
from onemulti.spec import load_spec, spec_documents
from onemulti.test_backend import write_json


class SpecTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="workflow-spec-")
        self.addCleanup(self.temp.cleanup)
        self.om = Path(self.temp.name)
        self.ledger = fixture()
        self.ledger["task"].update(status="planning", confirmationMode="aggregate")
        self.ledger["batches"][0].update(status="pending", specConfirmed=False)
        self.issue = self.ledger["issues"][0]
        self.issue.update(changeStatus="pending")
        self.issue.pop("changedFiles")
        self.issue.pop("changeSummary")
        self.template = (ROOT / "assets/spec/spec-template.html").read_text(encoding="utf-8")
        destination = self.om / "assets/spec/spec-template.html"
        destination.parent.mkdir(parents=True)
        shutil.copy2(ROOT / "assets/spec/spec-template.html", destination)
        self.save()

    def save(self):
        write_json(self.om / "decisions.json", self.ledger)
        write_routes(self.om, self.ledger)

    def cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts/render-spec.py"), str(self.om), *args],
                              capture_output=True, text=True)

    def add_batch(self):
        page = "entry/src/main/ets/pages/Editor.ets"
        batch = deepcopy(self.ledger["batches"][0])
        batch.update(batchId="B02", pages=[page], predecessors=["B01"])
        issue = deepcopy(self.issue)
        issue.update(issueId="B02-H5-001", batchId="B02", pages=[page], plannedFiles=[page],
                     problem="编辑器表情横向越界", proposal="在内容容器内限制表情面板宽度")
        issue["verification"][0].update(checkId="editor-emoji", routeId="R-EDITOR", check="表情均在编辑器可用宽度内")
        self.ledger["batches"].append(batch)
        self.ledger["issues"].append(issue)
        self.save()

    def test_pending_spec_renders_without_evidence_or_test_outputs(self):
        result = self.cli("--batch-id", "B01")
        self.assertEqual(result.returncode, 0, result.stderr)
        html = (self.om / "spec-B01.html").read_text(encoding="utf-8")
        for text in (self.issue["problem"], self.issue["rootCause"], self.issue["proposal"]):
            self.assertIn(text, html)
        self.assertFalse((self.om / "evidence/index.json").exists())
        self.assertNotIn("基础验证通过", html)
        self.assertNotIn("确认并施工", html)
        self.assertNotIn("方案待确认", html)
        self.assertNotIn("方案已确认", html)

    def test_batch_and_aggregate_scope_and_output_files(self):
        self.add_batch()
        result = self.cli("--batch-id", "B01")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("编辑器表情横向越界", (self.om / "spec-B01.html").read_text(encoding="utf-8"))
        self.assertFalse((self.om / "spec-B02.html").exists())
        result = self.cli("--all-batches")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(json.loads(result.stdout)["outputs"]), 3)
        html = (self.om / "spec-review.html").read_text(encoding="utf-8")
        self.assertIn("按钮被截断", html)
        self.assertIn("编辑器表情横向越界", html)
        self.assertIn("前置批次：B01", html)

    def test_read_only_and_deterministic_even_when_evidence_is_unreadable(self):
        evidence = self.om / "evidence/index.json"
        evidence.parent.mkdir()
        evidence.write_text("not a usable evidence index")
        paths = [self.om / "decisions.json", self.om / "output/route-map.json", evidence]
        before = {path: path.read_bytes() for path in paths}
        first = self.cli("--all-batches")
        self.assertEqual(first.returncode, 0, first.stderr)
        html = (self.om / "spec-review.html").read_bytes()
        second = self.cli("--all-batches")
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(html, (self.om / "spec-review.html").read_bytes())
        self.assertEqual(before, {path: path.read_bytes() for path in paths})

    def test_html_is_escaped_without_recursive_placeholder_replacement(self):
        self.issue["problem"] = '<img src=x onerror="alert(1)"> {{TITLE}}'
        self.issue["rootCause"] = "源码中的 <Column> 约束"
        self.save()
        result = self.cli("--batch-id", "B01")
        self.assertEqual(result.returncode, 0, result.stderr)
        html = (self.om / "spec-B01.html").read_text(encoding="utf-8")
        self.assertNotIn('<img src=x onerror=', html)
        self.assertIn("&lt;img", html)
        self.assertIn("{{TITLE}}", html)
        self.assertIn("&lt;Column&gt;", html)

    def test_invalid_coverage_does_not_overwrite_existing_html(self):
        destination = self.om / "spec-B01.html"
        destination.write_text("previous valid spec")
        page = "entry/src/main/ets/pages/Other.ets"
        self.issue["pages"].append(page)
        self.ledger["batches"][0]["pages"].append(page)
        self.save()
        result = self.cli("--batch-id", "B01")
        self.assertEqual(result.returncode, 2)
        self.assertIn("缺少验收项", result.stderr)
        self.assertEqual(destination.read_text(encoding="utf-8"), "previous valid spec")

    def test_multiple_pages_are_visible_without_acceptance_details(self):
        page = "entry/src/main/ets/pages/Other.ets"
        self.issue["pages"].append(page)
        self.ledger["batches"][0]["pages"].append(page)
        check = deepcopy(self.issue["verification"][0])
        check.update(checkId="other", routeId="R-OTHER", check="第二页面验收描述")
        self.issue["verification"].append(check)
        self.save()
        routes = json.loads((self.om / "output/route-map.json").read_text(encoding="utf-8"))
        next(route for route in routes["routes"] if route["routeId"] == "R-OTHER")["targetPage"] = page
        write_json(self.om / "output/route-map.json", routes)
        ledger, lookup = load_spec(self.om)
        html = spec_documents(self.om, self.template, ledger, lookup, "B01")["spec-B01.html"]
        self.assertIn("Index、Other", html)
        self.assertNotIn("页面验收场景", html)
        self.assertNotIn("第二页面验收描述", html)
        self.assertNotIn("按钮完整可见", html)

    def test_empty_batch_is_not_reported_as_no_defects_found(self):
        self.ledger["issues"] = []
        write_json(self.om / "decisions.json", self.ledger)
        result = self.cli("--all-batches")
        self.assertEqual(result.returncode, 0, result.stderr)
        html = (self.om / "spec-review.html").read_text(encoding="utf-8")
        self.assertIn("暂无已登记问题", html)
        self.assertNotIn("扫描完成", html)
        self.assertNotIn("未发现问题", html)

    def test_unknown_batch_is_rejected(self):
        result = self.cli("--batch-id", "../outside")
        self.assertEqual(result.returncode, 2)
        self.assertFalse((self.om / "spec-review.html").exists())

    def test_planned_file_metrics_are_deduplicated_and_use_plans(self):
        duplicate = deepcopy(self.issue)
        duplicate.update(issueId="B01-UI-002", changeStatus="modified", changedFiles=["actual-only.ets"], changeSummary="已修改")
        self.ledger["issues"].append(duplicate)
        self.save()
        result = self.cli("--batch-id", "B01")
        self.assertEqual(result.returncode, 0, result.stderr)
        html = (self.om / "spec-B01.html").read_text(encoding="utf-8")
        self.assertIn('<strong>1</strong><span>计划修改文件</span>', html)
        self.assertNotIn("actual-only.ets", html)

    def test_internal_decisions_and_tools_are_not_displayed_or_changed(self):
        self.ledger["decisions"] = [
            {"decisionId": "D-OLD", "summary": "先生成首批 <旧选择>", "by": "user", "createdAt": "2026-11-13T00:00:00Z"},
            {"decisionId": "D-NEW", "summary": "先生成全部批次", "by": "user", "createdAt": "2026-11-13T00:01:00Z", "conflictsWith": ["D-OLD"]},
        ]
        self.save()
        before = (self.om / "decisions.json").read_bytes()
        result = self.cli("--all-batches")
        self.assertEqual(result.returncode, 0, result.stderr)
        html = (self.om / "spec-review.html").read_text(encoding="utf-8")
        for removed in ("范围说明与决策", "先生成首批", "先生成全部批次", 'type="search"', "打印方案", "window.print"):
            self.assertNotIn(removed, html)
        self.assertEqual(before, (self.om / "decisions.json").read_bytes())

    def test_installed_renderer_and_template_work_without_source_checkout(self):
        spec = importlib.util.spec_from_file_location("spec_installer", ROOT / "scripts/install-to-project.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        installed = self.om / "project with spaces/.onemulti"
        installer.copy_skill(str(ROOT), str(installed))
        self.assertEqual(installer.missing_runtime_files(str(installed)), [])
        write_json(installed / "decisions.json", self.ledger)
        write_routes(installed, self.ledger)
        result = subprocess.run([sys.executable, str(installed / "scripts/render-spec.py"),
                                 str(installed), "--batch-id", "B01"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("按钮被截断", (installed / "spec-B01.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
