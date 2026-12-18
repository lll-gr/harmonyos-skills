import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("evidence_judge", ROOT / "assets/hypium/llm_judge.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class EvidenceTests(unittest.TestCase):
    def test_unresolved_selection_rejected(self):
        with self.assertRaisesRegex(ValueError, "must be resolved"):
            m._select_captures({"id": "X"}, [{"name": "initial"}])

    def test_partial_rejudge_retains_other_items_order_tokens_and_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            library = {i["id"]: i for i in json.loads(Path(m.DEFAULT_PROMPTS_FILE).read_text(encoding="utf-8"))["items"]}
            ids = [f"UX-H-{i:02}" for i in range(1, 7)]
            (root / "case.json").write_text(json.dumps({"caseId": "C", "evidence_schema": "ux-judge.evidence/v1", "capturePoints": [{"id": "a", "description": "before"}, {"id": "b", "description": "after"}], "detectionItems": [{"itemId": iid, "evidence": {r["role"]: (["b"] if r["role"] == "after_scroll" else ["a", "b"][:max(1, r.get("min", 1))]) for r in library[iid]["evidenceRequirements"]}} for iid in ids]}), encoding="utf-8")
            (root / "shot.png").write_bytes(b"image")
            (root / "after.png").write_bytes(b"after image")
            captures = root / "captures.json"
            captures.write_text(json.dumps([{"capture_id": "a", "screenshot": "shot.png"}, {"capture_id": "b", "screenshot": "after.png"}]), encoding="utf-8")
            (root / "judgments").mkdir()
            old = []
            for item in ids:
                result = {"item_id": item, "verdict": "fail" if item == ids[1] else "pass", "reason": "original"}
                old.append(result)
                path = root / "judgments" / (item + ".json")
                path.write_text(json.dumps(result), encoding="utf-8")
                os.utime(path, (captures.stat().st_mtime + 1,) * 2)
            previous = {"total": 6, "results": old, "exec_result": {"execution_status": "executed"}, "tokens": {"prompt_tokens": 100, "completion_tokens": 10, "total_tokens": 110}}
            (root / "result.json").write_text(json.dumps(previous), encoding="utf-8")
            fake = Mock(model="test")
            fake.snapshot_usage.side_effect = [{"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}, {"prompt_tokens": 5, "completion_tokens": 2, "total_tokens": 7}]
            with patch.object(m, "judge_item", return_value={"item_id": ids[1], "verdict": "pass", "reason": "fixed"}) as call, patch.object(m, "needs_rejudge", return_value=False):
                out = m.judge_case(tmp, fake, only_items=[ids[1]], resume=False, det_skip=False)
            self.assertEqual(call.call_count, 1)
            self.assertEqual([r["item_id"] for r in out["results"]], ids)
            self.assertEqual(out["total"], 6)
            self.assertEqual(out["passed"], 6)
            self.assertEqual(out["tokens"]["total_tokens"], 117)
            self.assertEqual(out["exec_result"], previous["exec_result"])
            # Replaced evidence invalidates every old unselected item.
            os.utime(captures, (captures.stat().st_mtime + 20,) * 2)
            fake.snapshot_usage.side_effect = [{}, {}]
            with patch.object(m, "judge_item", return_value={"item_id": ids[1], "verdict": "pass", "reason": "new"}), patch.object(m, "needs_rejudge", return_value=False):
                out = m.judge_case(tmp, fake, only_items=[ids[1]], resume=False, det_skip=False)
            self.assertEqual(out["total"], 1)
            self.assertEqual(out["tokens"]["total_tokens"], 0)
