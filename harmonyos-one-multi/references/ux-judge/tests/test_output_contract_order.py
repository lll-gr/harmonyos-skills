"""system.md 输出契约键序（ux-judge 2.2.23 先证后判重排）+ 字号注记接线在位锚。

探针 probe-ef-20261126 定案：输出契约 verdict 先行 × 自回归 write-once 下，
结论字段在作业之前只能靠先验猜、发射后不可撤回（golden 2.20/2.21 两切面：
pass 侧带缺陷记账、字号 B 指标数字对比较反）。契约重排 = 把模板字段顺序
改成作业顺序（checks[{evidence→verdict}] → issues → verdict → reason），
遵从即键序——B/C 臂 102/102=100%、多 JSON 自纠 0 例（A 臂 0/102 + 2 例）。
本文件锚定：模板键序不回退、作业顺序条款在位、字号注记接线在位、
prompts 版本随 2.2.23 升位。
"""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("order_judge", ROOT / "assets/hypium/llm_judge.py")
judge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(judge)

SYSTEM = (ROOT / "assets/hypium/prompts/system.md").read_text(encoding="utf-8")
SRC = (ROOT / "assets/hypium/llm_judge.py").read_text(encoding="utf-8")


class TemplateOrderTests(unittest.TestCase):
    def test_checks_template_first_and_evidence_before_verdict(self):
        checks_line = next(ln for ln in SYSTEM.splitlines() if '"checks":[{' in ln)
        self.assertTrue(checks_line.lstrip().startswith('{"checks":[{'))
        self.assertLess(checks_line.index('"intent"'), checks_line.index('"evidence"'))
        self.assertLess(checks_line.index('"evidence"'), checks_line.index('"verdict"'))

    def test_top_level_verdict_after_issues(self):
        checks_line = next(ln for ln in SYSTEM.splitlines() if '"checks":[{' in ln)
        issues_line = next(ln for ln in SYSTEM.splitlines() if '"issues":[{' in ln)
        verdict_line = next(ln for ln in SYSTEM.splitlines()
                            if '"verdict":"pass|fail|skip","reason"' in ln)
        self.assertLess(SYSTEM.index(checks_line), SYSTEM.index(issues_line))
        self.assertLess(SYSTEM.index(issues_line), SYSTEM.index(verdict_line))

    def test_old_verdict_first_template_gone(self):
        self.assertNotIn('{"verdict":"pass|fail|skip","reason"', SYSTEM)

    def test_work_order_clause_present(self):
        self.assertIn("字段顺序即作业顺序（ux-judge 2.2.23）", SYSTEM)
        self.assertIn("从头重新输出一份完整 JSON（以最后一份为准）", SYSTEM)

    def test_verdict_summary_sentence(self):
        self.assertIn("总体 verdict 在 checks 全部写完后取其中最差（fail > skip > pass）", SYSTEM)


class WiringTests(unittest.TestCase):
    def test_font_note_function_and_call_sites(self):
        self.assertIn("def _h03_font_note(item: dict, recs: list, case_dir: str, "
                      "density: int = 0) -> str:", SRC)
        self.assertIn("h03_font_note = _h03_font_note(item, recs, case_dir, density)", SRC)
        self.assertIn('+ (h03_font_note + "\\n" if h03_font_note else "")', SRC)
        # 注记拼接次序：滚动容器注记 → 字号注记 → extra_context
        self.assertLess(SRC.index("+ (h03_scroll_note"), SRC.index("+ (h03_font_note"))
        self.assertLess(SRC.index("+ (h03_font_note"), SRC.index("+ (extra_context"))
        # 取注记在单位口径块之后（density 已定）
        self.assertLess(SRC.index("unit_txt = unit_context_block(recs, density)"),
                        SRC.index("h03_font_note = _h03_font_note"))

    def test_prompts_version_bumped(self):
        data = json.loads((ROOT / "assets/hypium/ux_judge_prompts.json").read_text(encoding="utf-8"))
        self.assertEqual(data["version"], "2.2.23")


if __name__ == "__main__":
    unittest.main()
