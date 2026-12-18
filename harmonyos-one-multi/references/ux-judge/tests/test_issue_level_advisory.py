# -*- coding: utf-8 -*-
"""v2.2.17 建议级条目传播回归（成对同批 pipeline v2.5.0「UX 修复复验模式」）。

背景（review E 项）：workflow ux_sync 按条目过滤建议级发现（issue.advisory is
True 跳过、全 advisory = 通过），而其 read_run 不转发行级 advisory 字段——判定行
issues[] 不携带 advisory 时，UX 修复复验轮的建议项（UX-H-01 留白）会全部按真
失败回写 uxIssues，advisory 终局裁决（2026-11-17「不再做」= 纯建议不拦截不污染）
在复验通道失效。本测试钉三件事：① fail+advisory 行的 issues[] 逐条带
advisory:true；② pass/skip 不传播、非 advisory 项不传播；③ R-a 改判 pass 时
行级与条目级注记一并剥净（review F5）。
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "assets" / "hypium"))
import llm_judge as judge


class IssueLevelAdvisoryPropagationTests(unittest.TestCase):
    def test_advisory_fail_propagates_to_issue_entries(self):
        ans = {"verdict": "fail", "reason": "左右留白 21.06% > sm 5% 阈值",
               "issues": [{"type": "页面留白", "description": "两侧留白 21.06%"},
                          {"type": "页面留白", "description": "底部留白 8%"}]}
        judge.apply_advisory_mark(ans, {"id": "UX-H-01", "advisory": True})
        self.assertTrue(ans["advisory"])
        self.assertTrue(all(issue.get("advisory") is True for issue in ans["issues"]))

    def test_pass_skip_and_non_advisory_do_not_propagate(self):
        for verdict in ("pass", "skip"):
            ans = {"verdict": verdict, "issues": [{"type": "x"}]}
            judge.apply_advisory_mark(ans, {"id": "UX-H-01", "advisory": True})
            self.assertNotIn("advisory", ans)
            self.assertNotIn("advisory", ans["issues"][0])
        ans = {"verdict": "fail", "issues": [{"type": "x"}]}
        judge.apply_advisory_mark(ans, {"id": "UX-H-02"})
        self.assertNotIn("advisory", ans)
        self.assertNotIn("advisory", ans["issues"][0])

    def test_non_dict_issue_entries_ignored(self):
        # v2.2.25 规范化保证 issues 为 list[dict]，此处为防御位：畸形元素不炸、不加键
        ans = {"verdict": "fail", "issues": [{"type": "ok"}, "畸形字符串", None]}
        judge.apply_advisory_mark(ans, {"id": "UX-H-01", "advisory": True})
        self.assertTrue(ans["issues"][0].get("advisory") is True)

    def test_missing_issues_key_is_safe(self):
        ans = {"verdict": "fail", "reason": "零支撑"}
        judge.apply_advisory_mark(ans, {"id": "UX-H-01", "advisory": True})
        self.assertTrue(ans["advisory"])  # 行级照常，issues 缺席不炸

    def test_reconciled_pass_strips_issue_level_marks(self):
        # review F5：R-a 采信审计链改判 pass 时，行级与条目级注记一并剥净
        ans = {"verdict": "fail", "advisory": True, "reason": "零支撑 fail",
               "audit_warning": "unsubstantiated-fail",
               "checks": [{"intent": "留白", "verdict": "skip", "evidence": "未捕获"}],
               "issues": [{"type": "页面留白", "description": "d", "advisory": True}]}
        ans2 = {"verdict": "fail", "reason": "仍零支撑",
                "audit_warning": "unsubstantiated-fail",
                "checks": [{"intent": "留白", "verdict": "pass",
                            "evidence": "List bounds 铺满屏宽"}]}
        reconciled = judge.settle_rejudge(ans, ans2)
        self.assertEqual(reconciled["verdict"], "pass")
        self.assertNotIn("advisory", reconciled)
        self.assertNotIn("advisory", reconciled["issues"][0])

    def test_is_advisory_fail_predicate_unchanged(self):
        # 谓词语义零变化（v2.2.12 契约不因传播改动）
        self.assertTrue(judge.is_advisory_fail({"verdict": "fail", "advisory": True}))
        self.assertFalse(judge.is_advisory_fail({"verdict": "fail"}))
        self.assertFalse(judge.is_advisory_fail({"verdict": "pass", "advisory": True}))


if __name__ == "__main__":
    unittest.main()
