# -*- coding: utf-8 -*-
"""unsubstantiated-fail 守卫回归（v2.2.1）+ settle_rejudge 终态（v2.2.7）

实证来源 run-20261023-182708 HEALTH-38f5d2 UX-H-03（大图大字）：
两轮判定（原始 + --rejudge）均为 verdict 字段 fail、checks 5/5 pass、
reason 以「Verdict 应为 pass」结尾——fail 结论无任何审计链支撑，
原版本无守卫捕获，复核层只能 uncertain 保留 fail。

守卫语义（与 fabricated-geometry 同型：标警不否决 + 强制 A6 重判）：
- 触发：verdict=fail 且 checks 非空且无任何 verdict=fail 的检查项
- 不触发：checks 含 fail（有支撑）；pass；checks 为空（归 no-checks）；skip
- needs_rejudge 对该警告旁路零数字规则（reason 数字在场也强制重判）

v2.2.7 扩展（run-20261104-123913-3ecf1d3c HEALTH-afac55d6c5842310 同型复发驱动）：
settle_rejudge 采信审计链终态——R-a 两轮零支撑改判 pass / R-b 零支撑+重判
pass 采纳 / 全 skip 与单侧 usf 不改判 / 有支撑翻转仍 rejudge_conflict，
另 USF_REJUDGE_ADDENDUM 分守卫一致性指令（见 SettleRejudgeTests）。
"""

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("usf_judge", ROOT / "assets/hypium/llm_judge.py")
judge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(judge)


def _check(intent="意图", verdict="pass", evidence="证据 100px<200px"):
    return {"intent": intent, "verdict": verdict, "evidence": evidence}


class GuardTriggerTests(unittest.TestCase):
    def test_fail_with_all_pass_checks_flags(self):
        # 案例 1 核心形态：fail + checks 全 pass
        ans = {"verdict": "fail",
               "reason": "标题 W/N=72.5px < 105px，图高 810px<1221px。结论：所有指标均未超标。Verdict 应为 pass。",
               "checks": [_check("标题字号"), _check("图高")]}
        judge.audit_judgment(ans, item_id="UX-H-03")
        self.assertIn("unsubstantiated-fail", (ans.get("audit_warning") or "").split(","))

    def test_fail_with_all_skip_checks_flags(self):
        # 全 skip 同样无 fail 支撑
        ans = {"verdict": "fail", "reason": "存在布局问题",
               "checks": [_check("a", "skip"), _check("b", "skip")]}
        judge.audit_judgment(ans)
        self.assertIn("unsubstantiated-fail", (ans.get("audit_warning") or "").split(","))

    def test_case1_replica_end_to_end(self):
        # run-20261023-182708 UX-H-03 复刻：5/5 pass checks + 自认 pass 的 reason
        ans = {"verdict": "fail",
               "reason": ("轮播图高度 810px 占 33.2%<50%；'首页' W/N=72.5<105。"
                          "结论：所有指标均未超标。Verdict 应为 pass。"),
               "checks": [_check("标题"), _check("分类文字"), _check("轮播高度"),
                          _check("卡片图高度"), _check("布局错乱")]}
        judge.audit_judgment(ans, item_id="UX-H-03")
        warnings = (ans.get("audit_warning") or "").split(",")
        self.assertIn("unsubstantiated-fail", warnings)
        # 数字在场仍须强制重判（旁路零数字规则）
        self.assertTrue(judge.needs_rejudge(ans))


class GuardNonTriggerTests(unittest.TestCase):
    def test_fail_with_fail_check_not_flagged(self):
        # checks 含 fail → fail 有支撑，不触发
        ans = {"verdict": "fail", "reason": "图高 1300px > 1221px 超标",
               "checks": [_check("标题"), _check("图高", "fail", "1300px>1221px")]}
        judge.audit_judgment(ans)
        self.assertNotIn("unsubstantiated-fail", (ans.get("audit_warning") or "").split(","))

    def test_pass_not_flagged(self):
        ans = {"verdict": "pass", "reason": "全部达标 72.5<105",
               "checks": [_check("标题"), _check("图高")]}
        judge.audit_judgment(ans)
        self.assertFalse(ans.get("audit_warning"))

    def test_empty_checks_goes_to_no_checks_not_usf(self):
        # checks 为空走既有 no-checks，不叠 unsubstantiated-fail
        ans = {"verdict": "fail", "reason": "存在布局问题 100px", "checks": []}
        judge.audit_judgment(ans)
        warnings = (ans.get("audit_warning") or "").split(",")
        self.assertIn("no-checks", warnings)
        self.assertNotIn("unsubstantiated-fail", warnings)

    def test_skip_verdict_untouched(self):
        ans = {"verdict": "skip", "reason": "弹窗页面豁免",
               "checks": [_check("a", "skip")]}
        judge.audit_judgment(ans)
        self.assertFalse(ans.get("audit_warning"))


class RejudgeBypassTests(unittest.TestCase):
    def test_bypasses_zero_digit_rule(self):
        # 复核旁路：数字在场也必须重判（与 bg_exempt/fabricated-geometry 同型）
        ans = {"verdict": "fail",
               "reason": "W/N=72.5px、810px<1221px 全部达标，无 fail 依据",
               "checks": [_check("标题")],
               "audit_warning": "unsubstantiated-fail"}
        self.assertTrue(judge.needs_rejudge(ans))

    def test_no_checks_warning_with_digits_still_no_rejudge(self):
        # 对照：no-checks 警告 + reason 有数字 → 不触发重判（既有行为不变）
        ans = {"verdict": "fail", "reason": "问题尺寸 100px",
               "audit_warning": "no-checks"}
        self.assertFalse(judge.needs_rejudge(ans))

    def test_backward_compatible_signature(self):
        # 旧签名调用不炸（默认参数）
        ans = {"verdict": "fail", "reason": "r", "checks": [_check("a")]}
        judge.audit_judgment(ans)
        self.assertIn("unsubstantiated-fail", (ans.get("audit_warning") or "").split(","))


class SettleRejudgeTests(unittest.TestCase):
    """v2.2.7 A6 终态：unsubstantiated-fail 采信审计链（R-a/R-b）。

    实证形态复刻 run-20261104-123913-3ecf1d3c HEALTH-afac55d6c5842310 UX-H-03：
    两轮 verdict 字段均 fail、checks 全 pass、reason 自认「修正结论为 pass」。
    """

    @staticmethod
    def _usf_ans():
        return {"verdict": "fail",
                "reason": "标题 56px<105px，图高 587px<1221px。修正结论为 pass。",
                "checks": [_check("标题字号"), _check("图高")],
                "audit_warning": "unsubstantiated-fail"}

    def test_r_a_both_rounds_unsupported_reconciles_to_pass(self):
        # R-a：两轮零支撑 → 采信 checks 审计链改判 pass，留痕，reason 保持模型原文
        ans = self._usf_ans()
        out = judge.settle_rejudge(ans, self._usf_ans())
        self.assertEqual(out["verdict"], "pass")
        self.assertTrue(out["rejudged"])
        self.assertIn("unsubstantiated-fail", out["verdict_reconciled"])
        self.assertEqual(out["reason"], ans["reason"])

    def test_r_a_all_skip_rejudged_checks_not_reconciled(self):
        # 重判 checks 全 skip：没检查≠通过，不采信改判，维持 rejudge_attempted
        ans = self._usf_ans()
        ans2 = self._usf_ans()
        ans2["checks"] = [_check("a", "skip")]
        out = judge.settle_rejudge(ans, ans2)
        self.assertEqual(out["verdict"], "fail")
        self.assertTrue(out["rejudge_attempted"])
        self.assertNotIn("verdict_reconciled", out)

    def test_r_a_second_round_substantiated_fail_stands(self):
        # 重判把缺陷编进 checks → fail 成立（既有同判采纳分支，语义零变化）
        ans = self._usf_ans()
        ans2 = {"verdict": "fail", "reason": "图高 1300px>1221px 超标",
                "checks": [_check("标题字号"), _check("图高", "fail", "1300px>1221px")]}
        judge.audit_judgment(ans2)  # checks 含 fail → 无 usf 警告（有支撑）
        out = judge.settle_rejudge(ans, ans2)
        self.assertEqual(out["verdict"], "fail")
        self.assertTrue(out.get("rejudged"))
        self.assertIs(out, ans2)

    def test_r_a_only_second_round_usf_keeps_attempted(self):
        # 边界：仅重判侧 usf（原判为泛化零数字触发）→ 不满足 R-a 双侧条件，保原判
        ans = {"verdict": "fail", "reason": "布局存在问题",
               "checks": [_check("图高")], "audit_warning": "generic-reason"}
        out = judge.settle_rejudge(ans, self._usf_ans())
        self.assertEqual(out["verdict"], "fail")
        self.assertTrue(out["rejudge_attempted"])

    def test_r_b_orig_unsupported_rejudged_pass_adopted(self):
        # R-b：原判零支撑 + 重判翻 pass → 采纳 pass，不计 rejudge_conflict
        ans = self._usf_ans()
        ans2 = {"verdict": "pass", "reason": "图高 587px<1221px 全部达标",
                "checks": [_check("图高")]}
        out = judge.settle_rejudge(ans, ans2)
        self.assertEqual(out["verdict"], "pass")
        self.assertIs(out, ans2)
        self.assertNotIn("rejudge_conflict", out)
        self.assertIn("unsubstantiated-fail", out["verdict_reconciled"])

    def test_generic_flip_keeps_conflict(self):
        # 对照：原判有支撑的实质翻转 → 保原判标 rejudge_conflict（既有语义不变）
        ans = {"verdict": "fail", "reason": "图高 1300px>1221px 超标",
               "checks": [_check("图高", "fail", "1300px>1221px")],
               "audit_warning": "generic-reason"}
        ans2 = {"verdict": "pass", "reason": "复核后实测 900px<1221px",
                "checks": [_check("图高")]}
        out = judge.settle_rejudge(ans, ans2)
        self.assertEqual(out["verdict"], "fail")
        self.assertIn("orig=fail", out["rejudge_conflict"])


class RejudgeDirectiveTests(unittest.TestCase):
    def test_usf_addendum_demands_consistency(self):
        # 分守卫指令：usf 场景要求 verdict 与 checks/reason 一致（替代错药「补证据」）
        self.assertIn("一致", judge.USF_REJUDGE_ADDENDUM)
        self.assertIn("pass", judge.USF_REJUDGE_ADDENDUM)
        self.assertIn("fail", judge.USF_REJUDGE_ADDENDUM)


class ConfigContractTests(unittest.TestCase):
    def test_audit_rule_documents_warning(self):
        import json
        data = json.loads((ROOT / "assets/hypium/ux_judge_prompts.json").read_text(encoding="utf-8"))
        rule = data["aggregation"]["audit_rule"]
        self.assertIn("unsubstantiated-fail", rule)
        # v2.2.7 终态语义已入 prompt 契约文案
        self.assertIn("verdict_reconciled", rule)
        self.assertEqual(data["version"], "2.2.23")


if __name__ == "__main__":
    unittest.main()
