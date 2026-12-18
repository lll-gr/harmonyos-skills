"""UX-H-03 v4.20/v4.21 契约锚定（ux-judge 2.2.13）。

- v4.20 字号纯下限：8vp（组包 annotate_vp_px 自动附注 px 等值；
  density 缺失原文返回不换算）；100px 上限及 105/140/240 阈值表废止清零
- v4.21 排版排除项：③瀑布流/变高 ④滚动末态不满铺 ⑤悬浮衔接划界
  + 结构性正面判据在场
- v4.24 排除项⑥滚动容器内截断豁免在场（skip 注记「滚动容器内截断，
  单帧不可归因」+ 正面判据「内部挤压裁切」滚动容器外限定）
- 检测项名/objective 同步「大图小字」
- system.md 规则 6 无单位默认 vp 声明（v2.2.13，两分支）
"""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("h03c_judge", ROOT / "assets/hypium/llm_judge.py")
judge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(judge)

PROMPT = (ROOT / "assets/hypium/prompts/UX-H-03.md").read_text(encoding="utf-8")
SYSTEM = (ROOT / "assets/hypium/prompts/system.md").read_text(encoding="utf-8")


class FontFloorContractTests(unittest.TestCase):
    def test_floor_present_ceiling_retired(self):
        self.assertIn("8vp", PROMPT)
        for retired in ("100px", "105px", "140px", "240px"):
            self.assertNotIn(retired, PROMPT)

    def test_annotate_vp_px_converts_floor(self):
        out = judge.annotate_vp_px(PROMPT, 480)
        self.assertIn("8vp[≈24px@density480]", out)
        out500 = judge.annotate_vp_px(PROMPT, 500)
        self.assertIn("8vp[≈25px@density500]", out500)

    def test_missing_density_returns_unchanged(self):
        self.assertEqual(judge.annotate_vp_px(PROMPT, 0), PROMPT)


class LayoutExclusionContractTests(unittest.TestCase):
    def test_v421_exclusions_present(self):
        for kw in ("瀑布流/变高布局语义", "滚动容器末态不满铺", "悬浮衔接截断划界",
                   "滚动容器内截断豁免", "滚动容器内截断，单帧不可归因",
                   "结构性排版缺陷正面判据"):
            self.assertIn(kw, PROMPT)

    def test_item_renamed_with_floor_objective(self):
        data = json.loads((ROOT / "assets/hypium/ux_judge_prompts.json").read_text(encoding="utf-8"))
        h03 = next(x for x in data["items"] if x["id"] == "UX-H-03")
        self.assertIn("大图小字", h03["name"])
        self.assertIn("下限", h03["objective"])
        self.assertEqual(data["version"], "2.2.23")


class UnitlessDefaultVpContractTests(unittest.TestCase):
    def test_system_rule6_documents_unitless_default(self):
        self.assertIn("默认按 vp 口径处理", SYSTEM)
        self.assertIn("百分比/条目数/倍数/时长", SYSTEM)

    def test_unit_context_block_both_branches(self):
        measured = judge.unit_context_block([{"device_state": {"density": 320}}])
        self.assertIn("默认按 vp 口径处理", measured)
        missing = judge.unit_context_block([])
        self.assertIn("默认按 vp 口径处理", missing)


if __name__ == "__main__":
    unittest.main()
