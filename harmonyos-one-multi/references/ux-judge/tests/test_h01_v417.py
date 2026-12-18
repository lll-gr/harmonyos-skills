# -*- coding: utf-8 -*-
"""UX-H-01 v4.15/v4.17/v4.19 迁移回归（ux-judge 迁移 P1）

覆盖五层：
1. 规则契约——prompts/UX-H-01.md 与 assets/agent_ux_health.md 基线同步携带
   对称性（>3% 屏宽 fail）+ 断点分档（sm 5% / md 10% / lg·xl 20%，各侧独立
   非合计）+ 弹窗豁免 + chrome 排除 + 数值先行九环数字链；
2. MINE-009 golden（run-20261009-171131）——同故障双形态在 v4.17 口径下
   双 fail（v4.4 时代 FOLD-CLOSE 42.1% 被「卡片式内边距」定性豁免误 pass）；
3. 编造留白审计（老线 v2.2.86）——SET-001-FOLD-LAND 签名：留白声称 >10% 而
   自引宽体容器 bounds 算出两侧 ≤10% → fabricated-geometry，旁路零数字
   规则触发 A6 重判；
4. v4.19（v2.2.12 起，v2.2.18 判定层纯化）——断点豁免废止（全档检测）纯判定
   语义锚 + 呈现层词汇判定提示词零容忍（golden 2.17 advisory 泄漏误报实证）
   + 人侧标准（agent_ux_health.md）保留锚；
5. 量口径四钉（v2.2.18，golden 2.18）——扣除后唯一比对量 + 屏宽基 +
   侧栏 worked example + 反锚句（侧边导航栏折算左空白换全屏基误报实证）。
"""

import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("h01_judge", ROOT / "assets/hypium/llm_judge.py")
judge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(judge)

PROMPT = (ROOT / "assets/hypium/prompts/UX-H-01.md").read_text(encoding="utf-8")
BASELINE = (ROOT / "assets/agent_ux_health.md").read_text(encoding="utf-8")
SYSTEM = (ROOT / "assets/hypium/prompts/system.md").read_text(encoding="utf-8")


class H01PromptContractTests(unittest.TestCase):
    def test_prompt_carries_dual_dimension_rules(self):
        # 规则一：对称性 3% 差
        self.assertIn("3% 屏宽", PROMPT)
        self.assertIn("不对称", PROMPT)
        # 规则二：断点分档（v4.17 收紧阈值，各侧独立非合计）
        self.assertIn("[320,600)vp", PROMPT)
        self.assertIn("[600,840)vp", PROMPT)
        self.assertIn("[840,1440)vp", PROMPT)
        self.assertIn("两侧各 ≤5%", PROMPT)
        self.assertIn("两侧各 ≤10%", PROMPT)
        self.assertIn("两侧各 ≤20%", PROMPT)
        self.assertIn("非左右合计", PROMPT)

    def test_prompt_carries_exemptions_and_container_rules(self):
        self.assertIn("弹窗页面豁免", PROMPT)
        self.assertIn("左右留白不检测", PROMPT)
        self.assertIn("chrome 不计入", PROMPT)
        self.assertIn("数值先行", PROMPT)
        self.assertIn("断点定档", PROMPT)
        self.assertIn("填充比例 ≥ 95%", PROMPT)

    def test_prompt_v419_full_tier_and_pure_judgment_semantics(self):
        # v4.19（用户裁决 2026-11-09）：v4.18 断点豁免废止——sm/md/lg/xl 全档
        # 检测。v2.2.18（golden 2.17 实证）重写为纯判定语义——阈值内一律
        # pass、档位阈值是唯一量判依据；呈现层机制（建议修改/advisory/
        # 重分类）退役到 agent_ux_health.md（人侧标准）。
        self.assertNotIn("md/lg/xl 不检测留白", PROMPT)
        self.assertNotIn("仅在 sm 档检测", PROMPT)
        self.assertIn("v4.19", PROMPT)
        self.assertIn("全档", PROMPT)
        self.assertIn("两侧各 ≤ 档位阈值且对称 → pass", PROMPT)
        self.assertIn("档位阈值是唯一量判依据", PROMPT)

    def test_prompt_free_of_presentation_layer_vocabulary(self):
        # 判定层卫生（v2.2.18）：load_prompt_library 全文送达——模型看到的
        # 每个词都是判定依据候选；golden 2.17 = 「建议修改不构成失败」+
        # 「判定侧仍输出 fail 以触发报告层重分类」倒推出 fail 上报通道。
        # 卫生约束及于全部 prompts/*.md（system.md 与各 UX-H 检测项 prompt
        # 同送判定请求；句内「分类重测复核」为流程语义保留，不在负锚）。
        banned = ("建议修改", "advisory", "重分类", "不构成失败", "供人工复核", "宁可 fail")
        for word in banned:
            self.assertNotIn(word, PROMPT)
        for prompt_file in sorted((ROOT / "assets/hypium/prompts").glob("*.md")):
            text = prompt_file.read_text(encoding="utf-8")
            for word in banned:
                self.assertNotIn(word, text, msg=f"{prompt_file.name} 含呈现层词汇「{word}」")
        self.assertNotIn("宁可 fail", SYSTEM)

    def test_baseline_keeps_v419_presentation_ruling(self):
        # 人侧标准零改动（v2.2.18）：呈现层机制说明的退役目的地已在场
        # （agent_ux_health.md L155），防手术顺手删；旧豁免负锚同守。
        self.assertNotIn("md/lg/xl 不检测留白", BASELINE)
        self.assertNotIn("仅在 sm 档检测", BASELINE)
        for word in ("v4.19", "建议修改", "全档", "advisory", "verdict 不改写"):
            self.assertIn(word, BASELINE)

    def test_prompt_pins_measurement_caliber_and_screen_width_base(self):
        # 量口径四钉（v2.2.18，golden 2.18 实证）：侧边导航栏被折算为左
        # 空白换全屏基制造不对称——①尾句改写（旧「只影响量多少，不参与
        # 门槛」双轨读法封死，扣除后留白量是唯一比对量）；②屏宽基钉死；
        # ③侧栏 worked example；④反锚句。
        self.assertNotIn("不参与 pass/fail 门槛", PROMPT)
        self.assertIn("唯一参与规则一/规则二比对的量", PROMPT)
        self.assertIn("不得另立全屏基重算对称性", PROMPT)
        self.assertIn("左留白从侧栏带右缘起量", PROMPT)
        self.assertIn("「内容区起点到屏幕左缘的总距离」不是左留白", PROMPT)
        self.assertIn("771 - 288 = 483px", PROMPT)
        self.assertIn("一律以屏宽为基", PROMPT)
        self.assertIn("侧边导航栏", PROMPT)

    def test_baseline_doc_synced_with_prompt(self):
        # 基线（agent_ux_health.md）与 prompt 同步——prompt-maintenance 纪律
        self.assertIn("对称性", BASELINE)
        self.assertIn("断点分档", BASELINE)
        self.assertIn("sm 10%→5%、md 20%→10%、lg·xl 40%→20%", BASELINE)
        self.assertIn("v4.15", BASELINE)
        self.assertIn("v4.17", BASELINE)


class Mine009GoldenTests(unittest.TestCase):
    """MINE-009（run-20261009-171131）：「我的页」内容列定宽 525px 居中预埋故障。
    v4.4 时代 FOLD-PORT 76.4% 判 fail 而 FOLD-CLOSE 42.1% 被定性豁免误 pass——
    v4.15/v4.17 双维口径下两形态均应 fail（对称居中 → 按断点档各侧独立判定）。"""

    # v4.17 分档阈值（与 prompt 契约测试互为绑定）
    TIERS = {"sm": 5.0, "md": 10.0, "lg": 20.0, "xl": 20.0}

    @staticmethod
    def _side_margin_pct(screen_px, container_px):
        return (screen_px - container_px) / 2 / screen_px * 100

    @staticmethod
    def _vp(px, density_dpi):
        return px * 160 / density_dpi

    def test_fold_port_fails_md_tier(self):
        # 折叠内屏 2224px（@480dpi → 741vp ∈ md [600,840)）
        vp = self._vp(2224, 480)
        self.assertGreaterEqual(vp, 600)
        self.assertLess(vp, 840)
        side = self._side_margin_pct(2224, 525)  # ≈38.19%
        self.assertAlmostEqual(side, 38.19, delta=0.01)
        self.assertGreater(side, self.TIERS["md"])  # 任一侧 >10% → fail

    def test_fold_close_fails_sm_tier(self):
        # 折叠外屏 1080px（@480dpi → 360vp ∈ sm [320,600)），合计留白 42.1%
        vp = self._vp(1080, 480)
        self.assertGreaterEqual(vp, 320)
        self.assertLess(vp, 600)
        side = self._side_margin_pct(1080, 625)  # (1080-625)/2 → 21.06% ≈ 合计 42.1%
        self.assertAlmostEqual(side * 2, 42.1, delta=0.1)
        self.assertGreater(side, self.TIERS["sm"])  # 任一侧 >5% → fail


class FabricatedMarginAuditTests(unittest.TestCase):
    """编造留白审计（老线 v2.2.86，SET-001-FOLD-LAND 签名）。"""

    SCREEN_W = 2584  # 折叠内屏横屏

    def _set001_answer(self):
        # 事故签名：check 自引 List bounds[44,321][2540,608]（两侧留白 88px/3.4%），
        # reason 却凭「目视」报 1060px/41.0% 判 fail
        return {
            "verdict": "fail",
            "reason": "页面未全屏：左右留白合计约 1060px（41.0%），内容列未铺满屏幕",
            "checks": [{
                "intent": "两侧留白比例",
                "verdict": "fail",
                "evidence": "DOM List bounds[44,321][2540,608]，自算留白 88px/3.4%，"
                            "但目视测量卡片边缘远大于此",
            }],
        }

    def test_set001_signature_detected(self):
        self.assertTrue(judge._h01_fabricated_margin(self._set001_answer(), self.SCREEN_W))

    def test_consistent_fail_not_flagged(self):
        ans = self._set001_answer()
        # 自引容器与 41% 声称一致（窄容器 → 两侧留白 >10%）→ 不属编造
        ans["checks"][0]["evidence"] = "DOM List bounds[44,321][1611,608]，两侧留白 1017px/39.4%"
        self.assertFalse(judge._h01_fabricated_margin(ans, self.SCREEN_W))

    def test_small_claim_not_flagged(self):
        ans = self._set001_answer()
        ans["reason"] = "左右留白合计约 88px/3.4%，处于阈值内"
        ans["verdict"] = "pass"
        self.assertFalse(judge._h01_fabricated_margin(ans, self.SCREEN_W))

    def test_audit_judgment_flags_h01_fail(self):
        ans = self._set001_answer()
        judge.audit_judgment(ans, item_id="UX-H-01", screen_w=self.SCREEN_W)
        self.assertIn("fabricated-geometry", ans.get("audit_warning", ""))

    def test_audit_judgment_covers_other_items(self):
        # v2.2.4 放开 item 限定：同签名在非 UX-H-01 检测项（含 adapt 栅格类）
        # 同样标警——run-20261030-120407-f99c5392 adapt 误判实证回灌
        # （原审计因 item_id 限定静默漏过；旧断言「ignores_other_items」废弃）
        ans = self._set001_answer()
        judge.audit_judgment(ans, item_id="UX-H-03", screen_w=self.SCREEN_W)
        self.assertIn("fabricated-geometry", ans.get("audit_warning", ""))

    def test_audit_judgment_zero_screen_skips(self):
        ans = self._set001_answer()
        judge.audit_judgment(ans, item_id="UX-H-01", screen_w=0)
        self.assertNotIn("fabricated-geometry", ans.get("audit_warning", ""))

    def test_audit_judgment_backward_compatible(self):
        ans = {"verdict": "pass", "reason": "整体正常", "checks": []}
        judge.audit_judgment(ans)  # 旧签名（无 kwargs）不崩
        self.assertIn("no-checks", ans.get("audit_warning", ""))
        self.assertIn("generic-reason", ans.get("audit_warning", ""))

    def test_needs_rejudge_bypasses_zero_digit_rule(self):
        # fabricated-geometry 在场：reason 有数字（41.0%）也必须复核（数字在场但错误）
        ans = {"verdict": "fail", "reason": "留白约 1060px/41.0%",
               "audit_warning": "fabricated-geometry"}
        self.assertTrue(judge.needs_rejudge(ans))
        # 对照：无该警告时，有数字的 reason 不触发泛化重判
        ans2 = {"verdict": "fail", "reason": "留白约 1060px/41.0%",
                "audit_warning": "no-checks"}
        self.assertFalse(judge.needs_rejudge(ans2))


class AdvisoryMarkTests(unittest.TestCase):
    """v2.2.12 建议级注记（v4.19）：advisory 检测项（UX-H-01）fail 判定加
    advisory:true——verdict 不改写（检测事实保留）；pass/skip 与非 advisory
    检测项不注记；谓词双条件对 pass+残留注记免疫。"""

    def test_advisory_fail_marked_verdict_untouched(self):
        ans = {"verdict": "fail", "reason": "左右留白 21.06% > sm 5% 阈值"}
        judge.apply_advisory_mark(ans, {"id": "UX-H-01", "advisory": True})
        self.assertTrue(ans["advisory"])
        self.assertEqual(ans["verdict"], "fail")  # 检测事实不改写

    def test_advisory_pass_and_skip_not_marked(self):
        for verdict in ("pass", "skip"):
            ans = {"verdict": verdict, "reason": "..."}
            judge.apply_advisory_mark(ans, {"id": "UX-H-01", "advisory": True})
            self.assertNotIn("advisory", ans)

    def test_non_advisory_item_fail_not_marked(self):
        ans = {"verdict": "fail", "reason": "..."}
        judge.apply_advisory_mark(ans, {"id": "UX-H-02"})
        self.assertNotIn("advisory", ans)

    def test_is_advisory_fail_predicate(self):
        self.assertTrue(judge.is_advisory_fail({"verdict": "fail", "advisory": True}))
        self.assertFalse(judge.is_advisory_fail({"verdict": "fail"}))
        self.assertFalse(judge.is_advisory_fail({"verdict": "pass", "advisory": True}))
        self.assertFalse(judge.is_advisory_fail({"verdict": "skip"}))
        self.assertFalse(judge.is_advisory_fail({}))

    def test_settle_rejudge_reconciled_pass_strips_mark(self):
        # R-a 采信审计链改判 pass 时剥除建议级注记（fail 才是建议载体）
        ans = {"verdict": "fail", "advisory": True, "reason": "零支撑 fail",
               "audit_warning": "unsubstantiated-fail",
               "checks": [{"intent": "留白", "verdict": "skip", "evidence": "未捕获"}]}
        ans2 = {"verdict": "fail", "reason": "仍零支撑",
                "audit_warning": "unsubstantiated-fail",
                "checks": [{"intent": "留白", "verdict": "pass",
                            "evidence": "List bounds 铺满屏宽"}]}
        out = judge.settle_rejudge(ans, ans2)
        self.assertEqual(out["verdict"], "pass")
        self.assertNotIn("advisory", out)
        self.assertTrue(out["rejudged"])


class AdvisoryConfigTests(unittest.TestCase):
    """v2.2.12：UX-H-01 检测项配置 advisory:true（单一事实源）；其余检测项不带。"""

    def test_uxh01_is_advisory_others_not(self):
        data = json.loads(
            (ROOT / "assets/hypium/ux_judge_prompts.json").read_text(encoding="utf-8"))
        items = {i["id"]: i for i in data["items"]}
        self.assertTrue(items["UX-H-01"].get("advisory"))
        for iid, cfg in items.items():
            if iid != "UX-H-01":
                self.assertFalse(cfg.get("advisory"), f"{iid} 不应携带 advisory")


if __name__ == "__main__":
    unittest.main()
