# -*- coding: utf-8 -*-
"""unsubstantiated-pass 机械校正回归（v2.2.21）+ conclusion-mismatch 终判词矛盾。

实证标本 revalidate-b01-20261123-201922 HEALTH-681ea4bdda7a6c09 UX-H-01
（Desktop 真实判定件，fixture 拷入、原件零触碰）：单一完整 JSON 三重矛盾——
verdict=pass / checks 逐项作业算出左 184px 右 368px 中心偏 92px、check#1 尾笔
亲书 "Final decision: Fail." / issues[] 如实记账完整缺陷。机制 = 输出契约
verdict 先行 × 自回归 write-once：结论字段在作业之前只能靠目视先验猜，发射后
不可撤回。正确结局 = fail + advisory:true → advised=1「通过(附建议)」→ 建议修改项；
实际 = pass → 真缺陷蒸发。用户定性：非常严重的漏报型误判（golden 2.20，与 2.17
凑双向判例）。

守卫语义（与 aggregate_checks 同教义、同接线位）：
- 机械校正 audit_unsubstantiated_pass：verdict=pass 且 issues 非空（规范化后）
  → 升 fail（只升不降——升级方向机械做，降级方向经重判二次举证）、reason 前缀
  留痕、audit_warning 落 unsubstantiated-pass
- conclusion-mismatch（audit_judgment）：check.evidence 尾窗（尾约 300 字）终判词
  与该 check 自身 verdict 矛盾（双向）→ 标警 + 强制 A6 重判（不机械改判——issues
  为空时缺陷只活在推演文本，改判证据不足）
- 防互踩：已校正判定（fail+checks 全 pass+issues 非空）不再被 unsubstantiated-fail
  扫进重判；unsubstantiated-pass 在场时 conclusion-mismatch 只留痕不触发
"""

import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("usp_judge", ROOT / "assets/hypium/llm_judge.py")
judge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(judge)

SPECIMEN = ROOT / "tests" / "fixtures" / "specimens" / "revalidate-b01-UX-H-01.json"
PROMPTS = ROOT / "assets" / "hypium" / "ux_judge_prompts.json"


def _check(intent="意图", verdict="pass", evidence="证据 100px<200px"):
    return {"intent": intent, "verdict": verdict, "evidence": evidence}


def _issue(description="缺陷描述"):
    return {"type": "布局", "location": "页面", "description": description,
            "screenshot": "screenshots/observations.jpeg"}


def _advisory_item():
    data = json.loads(PROMPTS.read_text(encoding="utf-8"))
    return next(it for it in data["items"] if it.get("id") == "UX-H-01")


class SpecimenReplayTests(unittest.TestCase):
    """标本全链重放（判定件在线重走审计链，几何输入按离线重放惯例置空）。"""

    @staticmethod
    def _replay():
        ans = json.loads(SPECIMEN.read_text(encoding="utf-8"))
        # 接线序复刻 judge_item（llm_judge.py L1893 起）：规范化 → aggregate →
        # unsubstantiated-pass → audit_judgment → advisory 盖章
        for k in ("issues", "checks"):
            v = ans.get(k)
            ans[k] = [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []
        judge.aggregate_checks(ans)
        judge.audit_unsubstantiated_pass(ans)
        judge.audit_judgment(ans, item_id="UX-H-01")
        judge.apply_advisory_mark(ans, _advisory_item())
        return ans

    def test_specimen_on_disk_is_the_pass_side_contradiction(self):
        # fixture 完整性：盘上原件即三重矛盾形态（verdict=pass / issues 记账 / 尾笔 Fail）
        raw = json.loads(SPECIMEN.read_text(encoding="utf-8"))
        self.assertEqual(raw["verdict"], "pass")
        self.assertEqual(len(raw["issues"]), 1)
        self.assertTrue(str(raw["checks"][1]["evidence"]).endswith("Final decision: Fail."))
        self.assertEqual(raw["checks"][1]["verdict"], "pass")

    def test_specimen_upgrades_to_fail_with_advisory_chain(self):
        # 机械升 fail → advisory:true → issues 条目传播 → 汇总口径 advised=1
        ans = self._replay()
        self.assertEqual(ans["verdict"], "fail")
        self.assertTrue(ans["advisory"])
        self.assertTrue(all(isinstance(i, dict) and i.get("advisory")
                            for i in ans["issues"]))
        self.assertTrue(judge.is_advisory_fail(ans))   # 汇总单列 advised（L2228 同款谓词）
        self.assertEqual((ans.get("audit_warning") or ""),
                         "unsubstantiated-pass,conclusion-mismatch")   # 双命中留痕

    def test_specimen_correction_prefix_and_rejudge_exempt(self):
        # reason 前缀留校正痕（模型原文保留在后）；已机械校正 → 豁免重判
        ans = self._replay()
        self.assertTrue(ans["reason"].startswith(
            "issues 已记录缺陷但总体声明为 pass，已按 issues 审计链校正："))
        self.assertIn("184", ans["reason"])           # 模型原文数字保留
        self.assertFalse(judge.needs_rejudge(ans))


class MechanicalUpgradeTests(unittest.TestCase):
    def test_non_advisory_pass_with_issues_counts_failed(self):
        # 非 advisory 项 pass+issues → 升 fail 计入 failed、不盖 advisory 注记
        ans = {"verdict": "pass", "reason": "TabBar 遮挡内容底部 48px",
               "issues": [_issue("TabBar 遮挡列表底部 48px")],
               "checks": [_check("遮挡", "pass", "遮挡高度 48px<100px")]}
        judge.aggregate_checks(ans)
        judge.audit_unsubstantiated_pass(ans)
        judge.apply_advisory_mark(ans, {"id": "UX-H-06"})
        self.assertEqual(ans["verdict"], "fail")
        self.assertFalse(ans.get("advisory"))
        self.assertFalse(judge.is_advisory_fail(ans))   # 剔出 advised、计入 failed

    def test_pass_with_null_or_empty_issues_untouched(self):
        # issues=null / [] / 全非 dict（规范化后为空）→ 不动（正常 pass 53/53 形态）
        for issues in (None, [], [None, "x"]):
            ans = {"verdict": "pass", "reason": "标题 W/N=72.5px<105px 达标",
                   "issues": issues, "checks": [_check("标题")]}
            for k in ("issues", "checks"):
                v = ans.get(k)
                ans[k] = [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []
            judge.audit_unsubstantiated_pass(ans)
            self.assertEqual(ans["verdict"], "pass")
            self.assertFalse(ans.get("audit_warning"))

    def test_fail_with_issues_untouched(self):
        # 已是 fail → 校正不触发（issues 记账与结论一致）
        ans = {"verdict": "fail", "reason": "图高 1300px>1221px 超标",
               "issues": [_issue("图高 1300px 超标")], "checks": [_check("图高", "fail", "1300px>1221px")]}
        judge.audit_unsubstantiated_pass(ans)
        self.assertEqual(ans["verdict"], "fail")
        self.assertFalse(ans.get("audit_warning"))


class CrossGuardExemptionTests(unittest.TestCase):
    def test_upgraded_fail_not_flagged_unsubstantiated_fail(self):
        # 防互踩：升级后形态（fail+checks 全 pass+issues 非空）不被 unsubstantiated-fail
        # 扫进重判——其审计链支撑 = issues 记账本身
        ans = {"verdict": "pass", "reason": "留白 184px(8.32%)<10% 阈值",
               "issues": [_issue("md 档内容列中心偏 92px")],
               "checks": [_check("留白", "pass", "左 184px 右 368px")]}
        judge.audit_unsubstantiated_pass(ans)
        judge.audit_judgment(ans, item_id="UX-H-01")
        warnings = (ans.get("audit_warning") or "").split(",")
        self.assertIn("unsubstantiated-pass", warnings)
        self.assertNotIn("unsubstantiated-fail", warnings)
        self.assertFalse(judge.needs_rejudge(ans))

    def test_uncorrected_unsupported_fail_still_flags(self):
        # 对照（零扰动）：原始 fail + checks 无 fail 支撑 → unsubstantiated-fail 照旧触发
        ans = {"verdict": "fail", "reason": "图高 810px<1221px 全部达标",
               "checks": [_check("图高")]}
        judge.audit_judgment(ans)
        self.assertIn("unsubstantiated-fail", (ans.get("audit_warning") or "").split(","))
        self.assertTrue(judge.needs_rejudge(ans))


class ConclusionMismatchTests(unittest.TestCase):
    def test_tail_word_contradicts_own_verdict_flags(self):
        # 正例：check verdict=pass 而 evidence 尾笔 "Final decision: Fail."（标本 check#1 同款）
        ans = {"verdict": "fail", "reason": "存在缺陷",
               "checks": [{"intent": "留白", "verdict": "pass",
                           "evidence": "左 184px 右 368px，不对称差 8.33%>3%。\nFinal decision: Fail."}]}
        judge.audit_judgment(ans)
        self.assertIn("conclusion-mismatch", (ans.get("audit_warning") or "").split(","))

    def test_reverse_direction_flags(self):
        # 双向：check verdict=fail 而 evidence 尾笔 "Final decision: Pass."
        ans = {"verdict": "fail", "reason": "判定失败",
               "checks": [{"intent": "字号", "verdict": "fail",
                           "evidence": "W/N=72.5px<105px 未超标。Final decision: Pass."}]}
        judge.audit_judgment(ans)
        self.assertIn("conclusion-mismatch", (ans.get("audit_warning") or "").split(","))

    def test_tail_word_matching_verdict_not_flagged(self):
        ans = {"verdict": "pass", "reason": "全部达标",
               "checks": [{"intent": "留白", "verdict": "pass",
                           "evidence": "左 100px 右 100px 对称。\nFinal decision: Pass."}]}
        judge.audit_judgment(ans)
        self.assertFalse(ans.get("audit_warning"))

    def test_check_tail_pass_with_overall_fail_not_flagged(self):
        # 误伤收紧（工单 §2）：某 check 尾词 pass 而整体 fail 是合法场景（另一 check
        # 挂了）——对比对象只限 check 自身 verdict，不比对整体
        ans = {"verdict": "fail", "reason": "图高 1300px>1221px 超标",
               "checks": [{"intent": "标题", "verdict": "pass",
                           "evidence": "72.5px<105px。Final decision: Pass."},
                          {"intent": "图高", "verdict": "fail", "evidence": "1300px>1221px 超标"}]}
        judge.audit_judgment(ans)
        self.assertFalse(ans.get("audit_warning"))

    def test_final_word_outside_tail_window_ignored(self):
        # 尾窗（尾约 300 字）外的终判词不参与——终判 = 最后说的算
        pad = "x" * 400
        ans = {"verdict": "pass", "reason": "全部达标",
               "checks": [{"intent": "留白", "verdict": "pass",
                           "evidence": "Final decision: Fail." + pad + " 左 100px 右 100px 对称"}]}
        judge.audit_judgment(ans)
        self.assertFalse(ans.get("audit_warning"))

    def test_last_final_word_wins(self):
        # 尾窗内多次终判：最后一次说了算（前文自我更正不触发）
        ans = {"verdict": "pass", "reason": "全部达标",
               "checks": [{"intent": "留白", "verdict": "pass",
                           "evidence": "初判 Final decision: Fail. 复核更正：Final decision: Pass."}]}
        judge.audit_judgment(ans)
        self.assertFalse(ans.get("audit_warning"))

    def test_chinese_keyword_detected(self):
        ans = {"verdict": "pass", "reason": "全部达标",
               "checks": [{"intent": "留白", "verdict": "pass",
                           "evidence": "各项指标均未超标。最终结论：fail"}]}
        judge.audit_judgment(ans)
        self.assertIn("conclusion-mismatch", (ans.get("audit_warning") or "").split(","))

    def test_skip_checks_ignored(self):
        # skip 不是建议载体：skip check 的尾判词不参与矛盾比对
        ans = {"verdict": "pass", "reason": "弹窗页面豁免",
               "checks": [{"intent": "留白", "verdict": "skip",
                           "evidence": "弹窗遮挡。Final decision: Fail."}]}
        judge.audit_judgment(ans)
        self.assertFalse(ans.get("audit_warning"))


class RejudgeExemptionTests(unittest.TestCase):
    def test_conclusion_mismatch_forces_rejudge_with_digits(self):
        # 强制集合：数字在场也须复核（旁路零数字规则，同 fabricated-geometry 同位）
        ans = {"verdict": "fail", "reason": "中心偏 92px 超阈值",
               "checks": [{"intent": "留白", "verdict": "pass",
                           "evidence": "Final decision: Fail."}],
               "audit_warning": "conclusion-mismatch"}
        self.assertTrue(judge.needs_rejudge(ans))

    def test_mechanically_corrected_exempted_from_rejudge(self):
        # 已机械校正（unsubstantiated-pass 在场）→ conclusion-mismatch 只留痕不触发
        ans = {"verdict": "fail", "reason": "中心偏 92px 超阈值",
               "checks": [{"intent": "留白", "verdict": "pass",
                           "evidence": "Final decision: Fail."}],
               "audit_warning": "unsubstantiated-pass,conclusion-mismatch"}
        self.assertFalse(judge.needs_rejudge(ans))

    def test_unsubstantiated_pass_alone_never_rejudges(self):
        # 机械校正自身不触发重判（升级方向机械做，非重判场景）
        ans = {"verdict": "fail", "reason": "中心偏 92px 超阈值",
               "audit_warning": "unsubstantiated-pass"}
        self.assertFalse(judge.needs_rejudge(ans))


class RejudgeDirectiveTests(unittest.TestCase):
    def test_cm_addendum_demands_check_level_consistency(self):
        self.assertIn("一致", judge.CM_REJUDGE_ADDENDUM)
        self.assertIn("pass", judge.CM_REJUDGE_ADDENDUM)
        self.assertIn("fail", judge.CM_REJUDGE_ADDENDUM)
        self.assertIn("check", judge.CM_REJUDGE_ADDENDUM)


class ConfigContractTests(unittest.TestCase):
    def test_prompts_untouched_runner_only_release(self):
        # v2.2.21 runner-only 发布（2.2.19 先例）：prompts 契约与版本零触碰，
        # audit_rule 契约文案随下版 prompt 发布随动
        data = json.loads(PROMPTS.read_text(encoding="utf-8"))
        self.assertEqual(data["version"], "2.2.23")
        advisory_items = [it for it in data["items"] if it.get("advisory")]
        self.assertEqual(len(advisory_items), 1)      # UX-H-01 全库唯一 advisory 检测项
        self.assertEqual(advisory_items[0]["id"], "UX-H-01")


if __name__ == "__main__":
    unittest.main()
