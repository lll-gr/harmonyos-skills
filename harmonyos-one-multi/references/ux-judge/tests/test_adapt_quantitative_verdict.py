"""v2.2.16 定量措辞硬判锚点（方案5·②，成对同批 = pipeline v2.4.7「pass 即终态」）。

起因 = CaseAdaptiveLayoutStretch5 会话（2026-11-16T06-32-06）实证：UI-005
检查项「两卡片等宽」，轮 1 判定器对 sm 390/555（差 42%）、md 955/1120
（差 15%）以「属正常边距/间隙分配范畴，视觉基本等宽」叙事性宽容放行
pass；执行侧从 pass 证据疑点自主发起修复 + 复验轮 2，用户连续两次质
疑「判 pass 为什么修第二轮」——pass 的语义必须唯一：该 fail 的第一轮
就 fail。本测试钉规则 10 关键句在场，防未来编辑静默丢纪律（B05 铁律：
明文纪律 = 遵守、无明文 = 违反；句锚套路同 test_h01_v417 / pipeline
test_run_finalization_discipline）。
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SYSTEM = ROOT / "assets/hypium/prompts/system.md"
PROMPTS = ROOT / "assets/hypium/ux_judge_prompts.json"


class QuantitativeVerdictRuleTests(unittest.TestCase):
    """规则 10：定量判据按 bounds 实测硬判，禁叙事性宽容放行。"""

    def test_rule10_header_and_verdict_semantics(self):
        # 定量判据 verdict 一律按 bounds 实测比对得出，不满足即 fail
        text = SYSTEM.read_text(encoding='utf-8')
        self.assertIn('定量措辞硬判（v2.2.16）', text)
        self.assertIn('verdict 一律按布局树 bounds 实测值与措辞数值比对得出', text)
        self.assertIn('比对不满足即 fail', text)

    def test_narrative_leniency_forbidden_for_quantitative(self):
        # 叙事性宽容措辞禁用于定量判据；只允许用于纯定性措辞检查项
        text = SYSTEM.read_text(encoding='utf-8')
        self.assertIn('视觉基本等宽', text)
        self.assertIn('属正常边距/间隙分配范畴', text)
        self.assertIn('叙事性宽容措辞放行定量判据', text)
        self.assertIn('叙事性宽容只适用于纯定性措辞检查项', text)

    def test_default_tolerance_table(self):
        # 默认容差表：等宽/等分 2% 带 2px 绝对下限；列数精确匹配；显式容差从措辞
        text = SYSTEM.read_text(encoding='utf-8')
        self.assertIn('宽度差 ≤ max(较宽一方 × 2%, 2px)', text)
        self.assertIn('绝对下限 2px 吸收小元素渲染取整噪声', text)
        self.assertIn('列数/行数/条目数 = 精确匹配（规则 7/8 已定）', text)
        self.assertIn('占比与尺寸上下限 = 按措辞数值硬判', text)
        self.assertIn('从措辞，默认表只在措辞未定时兜底', text)

    def test_prompts_json_version(self):
        # 规则配置版本随动
        data = json.loads(PROMPTS.read_text(encoding='utf-8'))
        self.assertEqual(data["version"], "2.2.23")


if __name__ == '__main__':
    unittest.main()
