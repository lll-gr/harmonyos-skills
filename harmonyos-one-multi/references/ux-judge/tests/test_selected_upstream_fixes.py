import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("selected_judge", ROOT / "assets/hypium/llm_judge.py")
judge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(judge)


class SelectedUpstreamFixTests(unittest.TestCase):
    def test_valid_explicit_references_accept_arbitrary_capture_ids(self):
        answer = {"verdict": "fail", "issues": [{"capture_id": "focused-email", "screenshot": "screenshots/a.png"}]}
        judge.audit_capture_references(answer, [{"capture_id": "focused-email", "screenshot": "screenshots/a.png"}])
        self.assertNotIn("audit_warning", answer)

    def test_foreign_reference_warns_without_changing_verdict(self):
        answer = {"verdict": "pass", "reason": "正常 100px", "checks": [{"capture_id": "other-item"}], "audit_warning": "existing"}
        judge.audit_capture_references(answer, [{"capture_id": "selected"}])
        self.assertEqual(answer["verdict"], "pass")
        self.assertIn("existing", answer["audit_warning"])
        self.assertTrue(judge.needs_rejudge(answer))

    def test_capture_id_cannot_be_used_as_screenshot_path(self):
        answer = {"issues": [{"screenshot": "focused-email"}]}
        judge.audit_capture_references(answer, [{"capture_id": "focused-email", "screenshot": "screenshots/a.png"}])
        self.assertIn("invalid_capture_reference", answer["audit_warning"])

    def test_free_text_and_empty_references_are_not_guessed(self):
        answer = {"checks": [{"evidence": "initial screenshot", "screenshot": ""}]}
        judge.audit_capture_references(answer, [])
        self.assertNotIn("audit_warning", answer)

    def test_missing_density_does_not_invent_conversion(self):
        text = judge.unit_context_block([])
        self.assertIn("禁止根据机型", text)
        self.assertIn("返回 skip", text)
        measured = judge.unit_context_block([{"device_state": {"density": 320}}])
        self.assertIn("px = vp × 320/160", measured)
        self.assertNotIn("禁止根据机型", measured)

    def test_unitless_dimension_defaults_to_vp_both_branches(self):
        # v2.2.13 方案2：判据无单位数值（尺寸/间距/位置类）默认 vp——两分支都声明
        measured = judge.unit_context_block([{"device_state": {"density": 320}}])
        self.assertIn("默认按 vp 口径处理", measured)
        self.assertIn("百分比/条目数/倍数/时长", measured)
        missing = judge.unit_context_block([])
        self.assertIn("默认按 vp 口径处理", missing)

    def test_judge_item_audits_actual_selected_evidence(self):
        import json
        import tempfile
        from unittest.mock import Mock
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            Image.new("RGB", (20, 40)).save(Path(tmp) / "shot.png")
            selected = [{"capture_id": "top", "screenshot": "shot.png"}]
            fake = Mock(model="offline")
            fake.timeout_for.return_value = 120
            fake.request_params.return_value = {"max_tokens": 8192, "temperature": 0,
                                                "enable_thinking": False}
            fake.chat.return_value = (json.dumps({
                "verdict": "fail", "reason": "遮挡 20px",
                "issues": [{"screenshot": "foreign.png"}],
                "checks": [{"verdict": "fail", "evidence": "20px"}],
            }), {}, [])
            fake.parse_json_answer = json.loads
            result = judge.judge_item(fake, tmp, {
                "id": "UX-H-06", "prompt": "test", "_explicit_captures": selected,
            }, selected + [{"capture_id": "foreign", "screenshot": "foreign.png"}])
            self.assertIn("invalid_capture_reference", result["audit_warning"])
            self.assertTrue(judge.needs_rejudge(result))
            self.assertEqual(result["screenshots_used"], ["shot.png"])

    def test_existing_paths_from_different_frames_cannot_be_paired(self):
        captures = [
            {"capture_id": "a", "screenshot": "a.png", "layout_tree": "a.json"},
            {"capture_id": "b", "screenshot": "b.png", "layout_tree": "b.json"},
        ]
        for refs in [
            {"capture_id": "a", "screenshot": "b.png"},
            {"screenshot": "a.png", "layout_tree": "b.json"},
            {"capture_id": "a", "layout_tree": "b.json"},
        ]:
            with self.subTest(refs=refs):
                answer = {"verdict": "fail", "checks": [refs]}
                judge.audit_capture_references(answer, captures)
                self.assertEqual(answer["invalid_capture_references"][0]["field"], "capture_pair")
        answer = {"issues": [dict(captures[0])]}
        judge.audit_capture_references(answer, captures)
        self.assertNotIn("audit_warning", answer)

    def test_scroll_series_still_requires_original_area_threshold(self):
        # v4.22 决策表改版：锚点从旧散文措辞迁至决策表——第 4 行 fail 条件（高度阈值仍生效）
        # + 交叉核对句（滚动系列证实可滚后仍按第 3/4 行高度占比判定，不得跳过阈值）
        prompt = (ROOT / "assets/hypium/prompts/UX-H-02.md").read_text(encoding="utf-8")
        self.assertIn("滑动内容有变化，且垂直滚动组件高度 ≤ 屏高 50%", prompt)
        self.assertIn("按第 3/4 行依高度占比判定", prompt)
        self.assertNotIn("不得判 fail，pass", prompt)
