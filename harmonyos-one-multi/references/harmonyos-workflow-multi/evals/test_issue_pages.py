"""Issue 页面范围及逐页验收的核心与 CLI 回归，不运行设备。"""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from run_evals import ROOT, fixture

sys.path.insert(0, str(ROOT / "scripts"))
from onemulti.ledger import validate_ledger
from onemulti.route_map import RouteMapError, validate_verification_routes
from onemulti.test_backend import read_json, write_json


class IssuePagesTests(unittest.TestCase):
    def setUp(self):
        self.ledger = fixture()
        self.issue = self.ledger["issues"][0]
        self.page = self.issue["pages"][0]
        self.other = "entry/src/main/ets/pages/Other.ets"

    def two_pages(self):
        self.issue["pages"].append(self.other)
        self.ledger["batches"][0]["pages"].append(self.other)
        check = deepcopy(self.issue["verification"][0])
        check.update(checkId="other", routeId="R-OTHER")
        self.issue["verification"].append(check)
        return {"schemaVersion": 1, "routes": [
            {"routeId": check["routeId"], "batchId": "B01", "targetPage": page,
             "steps": [{"stepId": "S01", "action": "launch", "desc": "进入测试页面", "target": "entry/EntryAbility"}]}
            for page, check in zip(self.issue["pages"], self.issue["verification"])
        ], "unresolved": []}

    def test_new_pages_schema_is_valid(self):
        self.assertEqual(validate_ledger(self.ledger), [])

    def test_fresh_installer_uses_the_current_ledger_schema(self):
        spec = importlib.util.spec_from_file_location("pages_installer", ROOT / "scripts/install-to-project.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory(prefix="workflow-pages-install-") as tmp:
            installer.initialize_ledger(tmp)
            initial = read_json(Path(tmp) / "decisions.json")
            self.assertEqual(initial["schemaVersion"], 4)
            self.assertEqual(validate_ledger(initial), [])

    def test_old_schema_is_rejected(self):
        self.ledger["schemaVersion"] = 3
        self.assertTrue(validate_ledger(self.ledger))

    def test_old_page_fields_are_rejected_even_with_pages_present(self):
        for field, value in (("page", self.page), ("affectedPages", [self.page])):
            ledger = deepcopy(self.ledger)
            ledger["issues"][0][field] = value
            self.assertTrue(any("未知字段" in error for error in validate_ledger(ledger)))

    def test_pages_must_be_nonempty_unique_and_at_most_three(self):
        for value in (None, [], [""], [self.page, self.page], [self.page] * 4, "Index", [{}]):
            ledger = deepcopy(self.ledger)
            ledger["issues"][0]["pages"] = value
            self.assertTrue(validate_ledger(ledger), value)
        routes = self.two_pages()
        third = "entry/src/main/ets/pages/Third.ets"
        self.issue["pages"].append(third)
        self.ledger["batches"][0]["pages"].append(third)
        self.assertEqual(validate_ledger(self.ledger), [])
        # The structural range is valid; a separate route check still catches missing acceptance.
        with self.assertRaises(RouteMapError):
            validate_verification_routes(routes, self.ledger)

    def test_unregistered_and_cross_batch_pages_are_rejected(self):
        self.issue["pages"].append(self.other)
        self.assertTrue(validate_ledger(self.ledger))
        other_batch = deepcopy(self.ledger["batches"][0])
        other_batch.update(batchId="B02", pages=[self.other], status="pending", specConfirmed=False)
        self.ledger["batches"].append(other_batch)
        self.assertTrue(any("属于批次 B02" in error for error in validate_ledger(self.ledger)))

    def test_empty_verification_is_rejected(self):
        self.issue["verification"] = []
        self.assertTrue(any("非空对象数组" in error for error in validate_ledger(self.ledger)))

    def test_two_pages_with_distinct_routes_are_valid(self):
        routes = self.two_pages()
        self.assertEqual(validate_ledger(self.ledger), [])
        validate_verification_routes(routes, self.ledger)

    def test_equal_check_count_cannot_hide_missing_page(self):
        routes = self.two_pages()
        self.issue["verification"][1]["routeId"] = "R-B01"
        self.assertEqual(validate_ledger(self.ledger), [])
        with self.assertRaisesRegex(RouteMapError, "缺少验收项"):
            validate_verification_routes(routes, self.ledger)

    def test_route_target_outside_issue_pages_is_rejected(self):
        routes = self.two_pages()
        self.issue["pages"] = [self.page]
        with self.assertRaises(RouteMapError):
            validate_verification_routes(routes, self.ledger)

    def test_unavailable_page_still_requires_plan_and_cannot_pass(self):
        routes = self.two_pages()
        route = routes["routes"][1]
        route.update(steps=[], unavailableReason="缺少授权登录条件")
        validate_verification_routes(routes, self.ledger)
        self.issue["verification"][1].update(status="passed", reason=None)
        with self.assertRaisesRegex(RouteMapError, "不可执行路径不得标记 passed"):
            validate_verification_routes(routes, self.ledger)

    def test_default_formal_validator_checks_registered_routes(self):
        routes = self.two_pages()
        self.issue["verification"][1]["routeId"] = "R-B01"
        with tempfile.TemporaryDirectory(prefix="workflow-formal-pages-") as tmp:
            project = Path(tmp)
            om = project / ".onemulti"
            write_json(om / "decisions.json", self.ledger)
            write_json(om / "output/route-map.json", routes)
            write_json(om / "evidence/index.json", {
                "schemaVersion": 3, "taskId": self.ledger["task"]["taskId"], "entries": [],
            })
            command = [sys.executable, str(ROOT / "scripts/validate-state.py"), str(project)]
            failed = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(failed.returncode, 2, failed.stdout + failed.stderr)
            self.assertIn("缺少验收项", failed.stderr)
            self.issue["verification"][1]["routeId"] = "R-OTHER"
            write_json(om / "decisions.json", self.ledger)
            passed = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(passed.returncode, 0, passed.stdout + passed.stderr)
            self.assertEqual(json.loads(passed.stdout)["status"], "valid")

    def test_builtin_preflight_cannot_bypass_page_coverage(self):
        spec = importlib.util.spec_from_file_location("pages_preflight", ROOT / "scripts/verification/preflight.py")
        preflight = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(preflight)
        routes = self.two_pages()
        self.issue["verification"][1]["routeId"] = "R-B01"
        with tempfile.TemporaryDirectory(prefix="workflow-preflight-pages-") as tmp:
            project = Path(tmp)
            write_json(project / ".onemulti/output/route-map.json", routes)
            batch, _, plans = preflight.validate_boundary(self.ledger)
            with self.assertRaisesRegex(ValueError, "缺少验收项"):
                preflight.validate_route(project, self.ledger, batch, plans)


if __name__ == "__main__":
    unittest.main()
