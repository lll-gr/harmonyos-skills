import copy
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("explicit_judge", ROOT / "assets/hypium/llm_judge.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
LIBRARY = json.loads(Path(m.DEFAULT_PROMPTS_FILE).read_text(encoding="utf-8"))["items"]

class ExplicitEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads((ROOT / "references/explicit-evidence-example.json").read_text(encoding="utf-8"))
        self.captures = [
            {"capture_id": "home_top", "name": "01_initial", "tag": "wrong", "screenshot": "a.png"},
            {"capture_id": "home_scrolled", "name": "02_initial", "tag": "wrong", "screenshot": "b.png"}]

    def resolve(self, case=None, captures=None):
        case = self.case if case is None else case
        return m.resolve_explicit_evidence(case, m.normalize_detection_items(case["detectionItems"], LIBRARY), self.captures if captures is None else captures)

    def test_names_and_tags_do_not_select_evidence(self):
        pairs = self.resolve()
        selected = m._select_captures(dict(pairs[0][0], **pairs[0][1]), self.captures)
        self.assertEqual([x["screenshot"] for x in selected], ["a.png", "b.png"])
        self.assertEqual([x["evidence_roles"] for x in selected], [["before_scroll"], ["after_scroll"]])

    def test_legacy_input_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "evidence_schema"):
            self.resolve({"detectionItems": ["UX-H-01"]})

    def test_bad_references_and_duplicates(self):
        for mutation, message in [
            (lambda c, r: c["capturePoints"].append(c["capturePoints"][0]), "duplicate capturePoints"),
            (lambda c, r: r.append(r[0]), "duplicate captures"),
            (lambda c, r: r.pop(), "missing capture"),
            (lambda c, r: c["detectionItems"][0]["evidence"].update(after_scroll=["home_top"]), "distinct captures"),
            (lambda c, r: r[1].update(screenshot="a.png"), "distinct screenshot"),
            (lambda c, r: c["detectionItems"][0]["evidence"].update(after_scroll=[]), "after_scroll requires"),
            (lambda c, r: c["detectionItems"][0]["evidence"].update(unexpected=["home_top"]), "unknown evidence roles"),
            (lambda c, r: c.update(evidence_schema="future/v2"), "evidence_schema"),
        ]:
            c, r = copy.deepcopy(self.case), copy.deepcopy(self.captures)
            mutation(c, r)
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                self.resolve(c, r)

    def test_multiple_rules_can_share_one_capture(self):
        self.case["detectionItems"].extend([
            {"itemId": "UX-H-01", "evidence": {"page_top": ["home_top"]}},
            {"itemId": "UX-H-06", "evidence": {"page_views": ["home_top", "home_scrolled"]}}])
        self.assertEqual(len(self.resolve()), 3)

    def test_inline_rule_has_observations_role(self):
        self.case["detectionItems"] = [{"itemId": "CUSTOM", "checkpoints": ["visible"], "evidence": {"observations": ["home_top"]}}]
        self.assertEqual(len(self.resolve()[0][1]["_explicit_captures"]), 1)

    def test_public_schema_matches_example(self):
        import jsonschema
        schema = json.loads((ROOT / "references/evidence.schema.json").read_text(encoding="utf-8"))
        jsonschema.validate(self.case, schema)
        for record in self.captures:
            jsonschema.validate(record, schema["$defs"]["capture"])

    def test_cli_and_real_judge_path_no_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "case.json").write_text(json.dumps(self.case), encoding="utf-8")
            (root / "captures.json").write_text(json.dumps(self.captures), encoding="utf-8")
            for name in ["a.png", "b.png"]:
                (root / name).write_bytes(b"mock image")
            cmd = [sys.executable, str(ROOT / "assets/hypium/llm_judge.py"), "--case-dir", tmp, "--check-input"]
            done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertTrue(json.loads(done.stdout)["valid"])
            self.assertFalse((root / "result.json").exists())
            fake = Mock(model="test")
            fake.snapshot_usage.side_effect = [{}, {}]
            with patch.object(m, "judge_item", return_value={"item_id": "UX-H-02", "verdict": "pass", "reason": "ok"}) as call, patch.object(m, "needs_rejudge", return_value=False):
                result = m.judge_case(tmp, fake, det_skip=False)
            self.assertEqual(result["total"], 1)
            merged = call.call_args.args[2]
            self.assertEqual([r["capture_id"] for r in m._select_captures(merged, self.captures)], ["home_top", "home_scrolled"])
            # Missing evidence fails before judge_item, without overwriting prior output.
            prior = (root / "result.json").read_bytes()
            (root / "b.png").unlink()
            with patch.object(m, "judge_item") as call:
                with self.assertRaisesRegex(ValueError, "missing screenshot"):
                    m.judge_case(tmp, fake, resume=False, det_skip=False)
                call.assert_not_called()
            self.assertEqual((root / "result.json").read_bytes(), prior)
