"""UX-H-03 滚动容器事实机器注记回归（v4.21；v4.24 扩横向扫描/Grid/截断豁免）。

契约：
- 仅 UX-H-03 触发（不限截图张数——滚动序列末帧同样适用，与 v2.2.5
  单帧限定为有意设计差异）；其他检测项 → 空串
- 扫到滚动容器 → 注记注入：垂直（scrollable/Scroll/List/WaterFlow/Swiper
  或 Grid 精确匹配，高>屏高30%）/ 水平（宽>屏宽80% 且高<屏高20%）；
  容器类型+bounds / 条目节点计数（FlowItem×N 等）/ 列表终结标记（词表命中才写）
- GridRow/GridCol 是断点栅格不滚动——不得子串误命中（v4.24 Grid 精确匹配）
- 截断豁免判读（v4.24 排除项⑥）：滚动容器内截断判 skip 注记
  「滚动容器内截断，单帧不可归因」；正面判据「内部挤压裁切」限滚动容器外
- 无滚动容器 → 空串（非滚动页照常判定，不注入）
- 护栏：树缺失/不可读/退化（<10 可见节点）→ 空串
- 逃生阀 HYPIUM_H03_SCROLL_NOTE=0 → 空串
- judge_item 接线：UX-H-03 判定消息含【滚动容器事实】块；UX-H-06 既有
  【单帧滚动事实】注记零变化（回归锁定）
"""
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("h03n_judge", ROOT / "assets/hypium/llm_judge.py")
judge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(judge)

SCREEN = "[0,0][1216,2688]"  # 1216×2688：垂直阈值高>806.4


def _node(type_, bounds, scrollable=None, children=None, text=None):
    a = {"type": type_, "bounds": bounds, "visible": True}
    if scrollable is not None:
        a["scrollable"] = scrollable
    if text is not None:
        a["text"] = text
    return {"attributes": a, "children": children or []}


def _fillers(n, start_y=300):
    return [_node("Text", f"[0,{start_y + i * 20}][400,{start_y + i * 20 + 16}]")
            for i in range(n)]


def _tree(children):
    return {"attributes": {"type": "Root", "bounds": SCREEN, "visible": True},
            "children": children}


def _waterfall_tree(with_marker=True):
    cards = [
        _node("FlowItem", f"[0,{836 + i * 400}][560,{1236 + i * 400}]",
              children=[_node("Image", f"[0,{836 + i * 400}][560,{1079 + i * 400}]")])
        for i in range(3)]
    end = ([_node("Text", "[815,1991][1013,2030]", text="已经到达底部")]
           if with_marker else [])
    return _tree([_node("Scroll", "[0,261][1216,2688]", scrollable=True,
                        children=[_node("WaterFlow", "[0,261][1216,2688]",
                                        children=cards + end)] + _fillers(8))])


class H03ScrollNoteTests(unittest.TestCase):
    def _note(self, tmp, tree, name="tree.json", item_id="UX-H-03"):
        if tree is not None:
            Path(tmp, name).write_text(
                json.dumps(tree, ensure_ascii=False), encoding="utf-8")
            recs = [{"capture_id": "top", "screenshot": "s.png", "layout_tree": name}]
        else:
            recs = [{"capture_id": "top", "screenshot": "s.png"}]
        return judge._h03_scroll_container_note({"id": item_id}, recs, tmp)

    def test_full_facts_container_items_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            note = self._note(tmp, _waterfall_tree())
            self.assertIn("滚动容器事实", note)
            self.assertIn("WaterFlow", note)  # 容器类型（waterflow token 命中）
            self.assertIn("FlowItem×3", note)  # 条目节点计数
            self.assertIn("已经到达底部", note)  # 终结标记（词表命中）
            self.assertIn("不得判 fail", note)  # 判读指令
            self.assertIn("正面判据", note)

    def test_no_marker_omits_marker_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            note = self._note(tmp, _waterfall_tree(with_marker=False))
            self.assertIn("滚动容器事实", note)
            self.assertIn("FlowItem×3", note)
            self.assertNotIn("列表终结标记：Text", note)  # 标记行省略（判读段固定文案可含「终结标记」一词）
            self.assertNotIn("已经到达底部", note)

    def test_no_scroll_container_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self._note(tmp, _tree(_fillers(12))), "")

    def test_multi_image_still_notes(self):
        # 与 v2.2.5 单帧限定的有意设计差异：多帧（滚动序列）同样注入；
        # 条目计数取各帧最大——两帧各 FlowItem×3 不得虚增为 ×6（排除项④按
        # 条目数归因，虚增会反向阻断豁免）
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "tree.json").write_text(
                json.dumps(_waterfall_tree(), ensure_ascii=False), encoding="utf-8")
            recs = [{"capture_id": "a", "screenshot": "a.png", "layout_tree": "tree.json"},
                    {"capture_id": "b", "screenshot": "b.png", "layout_tree": "tree.json"}]
            note = judge._h03_scroll_container_note({"id": "UX-H-03"}, recs, tmp)
            self.assertIn("滚动容器事实", note)
            self.assertIn("FlowItem×3", note)
            self.assertNotIn("FlowItem×6", note)
            self.assertIn("单帧最大", note)

    def test_horizontal_container_scanned(self):
        # v4.24：水平滚动容器（宽>屏宽80% 且高<屏高20%）进注记——横向条带
        # 的视口边缘截断是截断豁免的典型误报形态
        strip = _tree([_node("List", "[0,300][1216,400]", scrollable=True,
                             children=_fillers(10, start_y=310))])
        with tempfile.TemporaryDirectory() as tmp:
            note = self._note(tmp, strip)
            self.assertIn("水平滚动容器 type=List", note)
            self.assertIn("滚动容器内截断，单帧不可归因", note)

    def test_grid_exact_match_gridrow_excluded(self):
        # v4.24：Grid 精确匹配（t=="grid"）——GridRow/GridCol 是断点栅格
        # 不滚动、GridItem 是条目，子串 "grid" 会三者全误命中，必须排除
        grid = _tree([_node("Grid", "[0,261][1216,2688]",
                           children=_fillers(10, start_y=400))])
        with tempfile.TemporaryDirectory() as tmp:
            note = self._note(tmp, grid, name="grid.json")
            self.assertIn("垂直滚动容器 type=Grid", note)
        row = _tree([_node("GridRow", "[0,261][1216,2688]",
                           children=_fillers(10, start_y=400))])
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self._note(tmp, row, name="row.json"), "")

    def test_truncation_exemption_wording(self):
        # v4.24 排除项⑥：截断豁免判读句 + 正面判据「内部挤压裁切」滚动容器外限定
        with tempfile.TemporaryDirectory() as tmp:
            note = self._note(tmp, _waterfall_tree())
            self.assertIn("排除项③④⑥", note)
            self.assertIn("滚动容器内截断，单帧不可归因", note)
            self.assertIn("不得以截图目视「被裁」为由", note)
            self.assertIn("滚动容器外的卡片内部挤压裁切", note)

    def test_other_item_or_guards_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self._note(tmp, _waterfall_tree(), item_id="UX-H-06"), "")
            self.assertEqual(self._note(tmp, None), "")  # 无树
            Path(tmp, "bad.json").write_text("{not json", encoding="utf-8")
            bad = [{"capture_id": "top", "screenshot": "s.png", "layout_tree": "bad.json"}]
            self.assertEqual(
                judge._h03_scroll_container_note({"id": "UX-H-03"}, bad, tmp), "")
            thin = _tree([_node("Scroll", "[0,261][1216,2688]", scrollable=True)])
            self.assertEqual(self._note(tmp, thin, name="thin.json"), "")  # 退化树 1<10
            old = os.environ.get("HYPIUM_H03_SCROLL_NOTE")
            os.environ["HYPIUM_H03_SCROLL_NOTE"] = "0"
            try:
                self.assertEqual(self._note(tmp, _waterfall_tree(), name="good.json"), "")
            finally:
                if old is None:
                    os.environ.pop("HYPIUM_H03_SCROLL_NOTE", None)
                else:
                    os.environ["HYPIUM_H03_SCROLL_NOTE"] = old

    def test_judge_item_injects_h03_note_and_keeps_h06(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            Image.new("RGB", (20, 40)).save(Path(tmp) / "shot.png")
            Path(tmp, "tree.json").write_text(
                json.dumps(_waterfall_tree(), ensure_ascii=False), encoding="utf-8")
            selected = [{"capture_id": "top", "screenshot": "shot.png",
                         "layout_tree": "tree.json"}]
            fake = Mock(model="offline")
            fake.timeout_for.return_value = 120
            fake.request_params.return_value = {"max_tokens": 8192, "temperature": 0,
                                                "enable_thinking": False}
            fake.chat.return_value = (json.dumps({
                "verdict": "pass", "reason": "瀑布流末态不满铺不构成缺陷证据",
                "issues": [], "checks": []}), {}, [])
            fake.parse_json_answer = json.loads
            judge.judge_item(fake, tmp, {
                "id": "UX-H-03", "prompt": "test",
                "_explicit_captures": selected}, selected)
            messages = fake.chat.call_args[0][0]
            user_text = messages[1]["content"][0]["text"]
            self.assertIn("滚动容器事实", user_text)
            self.assertIn("FlowItem×3", user_text)
            # UX-H-06 同树单图：既有【单帧滚动事实】注记零变化（回归锁定）
            fake2 = Mock(model="offline")
            fake2.timeout_for.return_value = 120
            fake2.request_params.return_value = {"max_tokens": 8192, "temperature": 0,
                                                 "enable_thinking": False}
            fake2.chat.return_value = (json.dumps({
                "verdict": "pass", "reason": "单帧+可滚动容器，按 pass 处理",
                "issues": [], "checks": []}), {}, [])
            fake2.parse_json_answer = json.loads
            judge.judge_item(fake2, tmp, {
                "id": "UX-H-06", "prompt": "test",
                "_explicit_captures": selected}, selected)
            text2 = fake2.chat.call_args[0][0][1]["content"][0]["text"]
            self.assertIn("单帧滚动事实", text2)
            self.assertNotIn("滚动容器事实（UX-H-03", text2)


if __name__ == "__main__":
    unittest.main()
