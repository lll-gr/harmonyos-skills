# -*- coding: utf-8 -*-
"""fabricated-geometry 审计放开回归（v2.2.4）

实证来源 run-20261030-120407-f99c5392 cases/ADAPT-B01-UI-002-md-8c4d9aefc271
（adapt 栅格宽度检查，qwen3.8-max）：
MD 断点（709.3vp/2128px）下判定 fail，reason/checks 自引 DOM 全宽数据
（GridCol [0,285][2128,1980]、Column [48,309][2080,1911] 两侧实际留白
(48+48)/2128≈4.5%），却声称「左右各留白约 354px（占比 16.6%）」——
354 恰为 LG span=8 公式理论值 (2128−2128×8/12)/2≈354.7，先算后证的
确认偏差；像素级复核白卡实际边界 x=48~2078。原审计因 item_id == "UX-H-01"
限定未覆盖 adapt 类，fail 静默进入报告。

守卫语义（标警不否决 + A6 强制重判，与 unsubstantiated-fail 同型）：
- 路径A（放开 item 限定）：fail 且留白声称 >10% 且自引宽体容器
  （宽≥50%屏宽）两侧留白 ≤10% → 编造矛盾
- 路径B：fail 且自引 bounds 不在实际发送的布局树文本中 → 编造坐标
  （零误报：树文本以 "[x1,y1][x2,y2]" 原样子串匹配）
- 不触发：真实缺陷（自引 bounds 在树中且与留白声称自洽）；pass/skip；
  无树文本（路径B无从核验，路径A可独立工作）
"""

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("fga_judge", ROOT / "assets/hypium/llm_judge.py")
judge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(judge)

SCREEN_W = 2128  # captures device_state.display_width（本 run 实测）

# 本案实际发送的压缩树文本节选（布局树 JSON 原样子串）
TREE = ('—— capture_id=observations ——\n'
        '[{"type": "GridRow", "bounds": "[0,285][2128,1980]"}, '
        '{"type": "GridCol", "bounds": "[0,285][2128,1980]"}, '
        '{"type": "Scroll", "key": "ticket_reserve", "bounds": "[0,285][2128,1980]"}, '
        '{"type": "Column", "bounds": "[48,309][2080,1911]"}]')

# 本案判定原文节选（responses/adapt-f847f452eed6.json）
CASE_REASON = ("设备断点宽度 709.3vp 处于 MD 区间（600-840vp），按修复目标 GridCol span 应为 12（全宽），"
               "但截图显示内容区左右各留白约 354px（占比 16.6%），未占满整页宽度，与 MD 全宽预期不符")
CASE_CHECKS = [
    {"intent": "GridCol span 在 sm/md 为 12、lg 为 8，offset 在 lg 为 2（居中）",
     "verdict": "fail",
     "evidence": ("DOM 中 GridCol bounds=[0,285][2128,1980] 虽全宽，但其内部 Column bounds=[48,309][2080,1911] "
                  "显示内容并未利用全部 GridCol 宽度……左右留白各 (2128-1418)/2≈355px")},
    {"intent": "SM/MD 保持全宽",
     "verdict": "fail",
     "evidence": "截图清晰显示内容区未占满屏幕宽度，左右存在显著灰色背景留白（估算各约 350px+，占屏宽 16%+）"},
]


def _ans(reason=CASE_REASON, checks=None, verdict="fail"):
    return {"verdict": verdict, "reason": reason,
            "checks": CASE_CHECKS if checks is None else checks}


class PathATests(unittest.TestCase):
    """路径A：留白声称 vs 自引宽体容器矛盾（item 限定放开）"""

    def test_case_replica_adapt_flags(self):
        # 案例复刻：adapt 类（原 item_id 限定下不审）→ 命中
        ans = _ans()
        judge.audit_judgment(ans, item_id="adapt-f847f452eed6",
                             screen_w=SCREEN_W, layout_tree_text=TREE)
        self.assertIn("fabricated-geometry", (ans.get("audit_warning") or "").split(","))

    def test_ux_h01_still_flags(self):
        # 存量 UX-H-01 行为不回归
        ans = _ans()
        judge.audit_judgment(ans, item_id="UX-H-01", screen_w=SCREEN_W)
        self.assertIn("fabricated-geometry", (ans.get("audit_warning") or "").split(","))

    def test_no_screen_w_skips_path_a(self):
        # 屏宽不可得 → 不审计（无从证伪），路径B仍可独立核验（本案 bounds 均真实）
        ans = _ans()
        judge.audit_judgment(ans, item_id="adapt-f847f452eed6",
                             screen_w=0, layout_tree_text=TREE)
        self.assertNotIn("fabricated-geometry", (ans.get("audit_warning") or "").split(","))

    def test_pass_verdict_ignored(self):
        ans = _ans(verdict="pass")
        judge.audit_judgment(ans, item_id="adapt-f847f452eed6",
                             screen_w=SCREEN_W, layout_tree_text=TREE)
        self.assertNotIn("fabricated-geometry", (ans.get("audit_warning") or "").split(","))


class PathBTests(unittest.TestCase):
    """路径B：自引 bounds 存在性核验（编造坐标检测，零误报）"""

    def test_fabricated_bounds_flag(self):
        # 自引树中不存在的 bounds（虚构 [354,285][1774,1980]）→ 编造坐标
        checks = [{"intent": "SM/MD 保持全宽", "verdict": "fail",
                   "evidence": "内容区 bounds=[354,285][1774,1980] 左右各留白 354px，未全宽"}]
        ans = _ans(checks=checks)
        judge.audit_judgment(ans, item_id="adapt-x", screen_w=SCREEN_W,
                             layout_tree_text=TREE)
        self.assertIn("fabricated-geometry", (ans.get("audit_warning") or "").split(","))

    def test_no_tree_text_skips_path_b(self):
        # 无树文本：路径B无从核验不触发（窄口径护栏）
        checks = [{"intent": "SM/MD 保持全宽", "verdict": "fail",
                   "evidence": "内容区 bounds=[354,285][1774,1980] 左右各留白 354px，未全宽"}]
        ans = _ans(checks=checks)
        judge.audit_judgment(ans, item_id="adapt-x", screen_w=SCREEN_W)
        self.assertNotIn("fabricated-geometry", (ans.get("audit_warning") or "").split(","))


class NoFalsePositiveTests(unittest.TestCase):
    """真实缺陷不误伤（窄口径核心承诺）"""

    def test_real_defect_self_consistent_not_flagged(self):
        # adapt 真缺陷：内容真的居中留白（span=8 误配到 MD）——自引 bounds
        # 在树中且与留白声称自洽（33%>10%，自引容器两侧留白 33%>10%）→ 不触发
        tree = '[{"type": "GridCol", "bounds": "[354,285][1774,1980]"}, {"type": "Column", "bounds": "[354,309][1774,1911]"}]'
        checks = [{"intent": "SM/MD 保持全宽", "verdict": "fail",
                   "evidence": "内容区 bounds=[354,285][1774,1980] 左右各留白 354px，占比 33%，未全宽"}]
        ans = _ans(checks=checks)
        judge.audit_judgment(ans, item_id="adapt-x", screen_w=SCREEN_W,
                             layout_tree_text=tree)
        self.assertNotIn("fabricated-geometry", (ans.get("audit_warning") or "").split(","))


class RejudgeLinkageTests(unittest.TestCase):
    """fabricated-geometry 命中 → needs_rejudge 强制重判（旁路零数字规则）"""

    def test_needs_rejudge_forced_with_digits(self):
        ans = _ans()
        judge.audit_judgment(ans, item_id="adapt-f847f452eed6",
                             screen_w=SCREEN_W, layout_tree_text=TREE)
        self.assertIn("fabricated-geometry", (ans.get("audit_warning") or "").split(","))
        # reason 数字在场（354px/16.6%）仍强制重判——数字在场但与自引证据矛盾
        self.assertTrue(judge.needs_rejudge(ans))


if __name__ == "__main__":
    unittest.main()
