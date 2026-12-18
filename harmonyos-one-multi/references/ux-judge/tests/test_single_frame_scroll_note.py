"""UX-H-06 单帧证据形态机器注记回归（v2.2.5）。

契约：
- 仅 UX-H-06 且证据截图恰好 1 张才触发；多图/其他检测项 → 空串
- 垂直/水平滚动容器识别（几何判据同检测项 6 情况 B）→ pass/照判分流指令在场
- 无滚动容器 → 反向收紧注记（单帧即全页，不得以「可能滚动移出」豁免）
- 护栏：树缺失/不可读/退化（<10 可见节点）→ 空串不注入（无机器事实不豁免）
- 逃生阀 HYPIUM_SINGLE_FRAME_SCROLL_NOTE=0 → 空串
- judge_item 接线：单图 UX-H-06 判定消息含【单帧滚动事实】块
"""
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("sf_judge", ROOT / "assets/hypium/llm_judge.py")
judge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(judge)

SCREEN = "[0,0][1216,2688]"  # 1216×2688：垂直阈值高>806.4，水平宽>972.8 且高<537.6


def _node(type_, bounds, scrollable=None, children=None):
    a = {"type": type_, "bounds": bounds, "visible": True}
    if scrollable is not None:
        a["scrollable"] = scrollable
    return {"attributes": a, "children": children or []}


def _fillers(n, start_y=300):
    return [_node("Text", f"[0,{start_y + i * 20}][400,{start_y + i * 20 + 16}]")
            for i in range(n)]


def _tree(children):
    return {"attributes": {"type": "Root", "bounds": SCREEN, "visible": True},
            "children": children}


VERTICAL_TREE = lambda: _tree([  # noqa: E731 主页滚动容器：高 2200 > 30% 屏高
    _node("Scroll", "[0,200][1216,2400]", scrollable=True, children=_fillers(12))])
HORIZONTAL_TREE = lambda: _tree([  # noqa: E731 Swiper 窄条：宽 1216>80%、高 200<20%
    _node("Swiper", "[0,2400][1216,2600]", children=_fillers(12, 2420))])


class SingleFrameScrollNoteTests(unittest.TestCase):
    def _note(self, tmp, tree, name="tree.json", imgs=None, item_id="UX-H-06"):
        if tree is not None:
            Path(tmp, name).write_text(
                json.dumps(tree, ensure_ascii=False), encoding="utf-8")
            recs = [{"capture_id": "top", "screenshot": "s.png", "layout_tree": name}]
        else:
            recs = [{"capture_id": "top", "screenshot": "s.png"}]
        return judge._single_frame_scroll_note(
            {"id": item_id}, imgs if imgs is not None else recs[:1], recs, tmp)

    def test_vertical_scroll_container_directs_pass_branch(self):
        with tempfile.TemporaryDirectory() as tmp:
            note = self._note(tmp, VERTICAL_TREE())
            self.assertIn("单帧滚动事实", note)
            self.assertIn("垂直滚动容器", note)
            self.assertIn("记 pass", note)
            self.assertIn("照常判定", note)  # 分流指令两类都在场

    def test_horizontal_scroll_container_directs_horizontal_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            note = self._note(tmp, HORIZONTAL_TREE())
            self.assertIn("水平滚动容器", note)
            self.assertIn("左/右边缘", note)

    def test_no_scroll_container_reverse_tightening(self):
        with tempfile.TemporaryDirectory() as tmp:
            note = self._note(tmp, _tree(_fillers(12)))
            self.assertIn("单帧即全页", note)
            self.assertIn("不得以「可能滚动移出」", note)

    def test_multi_image_or_other_item_no_note(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "tree.json").write_text(
                json.dumps(VERTICAL_TREE(), ensure_ascii=False), encoding="utf-8")
            recs = [{"capture_id": "a", "screenshot": "a.png", "layout_tree": "tree.json"},
                    {"capture_id": "b", "screenshot": "b.png", "layout_tree": "tree.json"}]
            self.assertEqual(judge._single_frame_scroll_note(
                {"id": "UX-H-06"}, recs, recs, tmp), "")  # 2 图 → 不触发
            self.assertEqual(judge._single_frame_scroll_note(
                {"id": "UX-H-01"}, recs[:1], recs, tmp), "")  # 非 UX-H-06 → 不触发

    def test_guards_missing_unreadable_degenerate_or_valve(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self._note(tmp, None), "")  # 无树
            Path(tmp, "bad.json").write_text("{not json", encoding="utf-8")
            bad = [{"capture_id": "top", "screenshot": "s.png", "layout_tree": "bad.json"}]
            self.assertEqual(judge._single_frame_scroll_note(
                {"id": "UX-H-06"}, bad, bad, tmp), "")  # 坏树
            thin = _tree([_node("Scroll", "[0,200][1216,2400]", scrollable=True)])
            self.assertEqual(self._note(tmp, thin, name="thin.json"), "")  # 退化树 3<10
            old = os.environ.get("HYPIUM_SINGLE_FRAME_SCROLL_NOTE")
            os.environ["HYPIUM_SINGLE_FRAME_SCROLL_NOTE"] = "0"
            try:
                self.assertEqual(self._note(tmp, VERTICAL_TREE(), name="good.json"), "")
            finally:
                if old is None:
                    os.environ.pop("HYPIUM_SINGLE_FRAME_SCROLL_NOTE", None)
                else:
                    os.environ["HYPIUM_SINGLE_FRAME_SCROLL_NOTE"] = old

    def test_judge_item_injects_note_for_single_image(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            Image.new("RGB", (20, 40)).save(Path(tmp) / "shot.png")
            Path(tmp, "tree.json").write_text(
                json.dumps(VERTICAL_TREE(), ensure_ascii=False), encoding="utf-8")
            selected = [{"capture_id": "top", "screenshot": "shot.png",
                         "layout_tree": "tree.json"}]
            fake = Mock(model="offline")
            fake.timeout_for.return_value = 120
            fake.request_params.return_value = {"max_tokens": 8192, "temperature": 0,
                                                "enable_thinking": False}
            fake.chat.return_value = (json.dumps({
                "verdict": "pass", "reason": "单帧+可滚动容器，按 pass 处理",
                "issues": [], "checks": []}), {}, [])
            fake.parse_json_answer = json.loads
            judge.judge_item(fake, tmp, {
                "id": "UX-H-06", "prompt": "test",
                "_explicit_captures": selected}, selected)
            messages = fake.chat.call_args[0][0]
            user_text = messages[1]["content"][0]["text"]
            self.assertIn("单帧滚动事实", user_text)
            self.assertIn("垂直滚动容器", user_text)


if __name__ == "__main__":
    unittest.main()
