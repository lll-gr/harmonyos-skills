"""v2.4.4 判定后固定去向（fail 不改道）纪律锚点。

起因 = RecipesOrigin 会话（2026-11-13T01-50-13）B05 实证：r1 判定
2 PASS + 2 FAIL + 1 skip 后直切修复（改 SettingsPage/MemberCenter），
r2 判定 UI-003 仍 FAIL 后再切修复——两轮 test-input.json 均绑
isHealth=true，却未跑 health_batch（UX检测）、未跑 report_builder
（04 html）、未 read 进账本；对照组 B04-r1 同会话完整收尾（UX检测 +
04 + read round 1）。同规不同行证明「判定 fail 后先收尾再修复」的
时序未被钉住——bot 遵守了测试职责边界的「修复跨 run」半边（开新
run），跳过「完成本次 run」半边。磁盘实况：r1/r2 无 04-ux-report.html、
无 health-phase.json、0 个 HEALTH 用例；r3/r4/r5 齐全。本测试钉关键
句在场，防未来编辑静默丢纪律。

v2.4.7 增补 = CaseAdaptiveLayoutStretch5 会话（2026-11-16T06-32-06）
实证：轮 1 判定 10 PASS + 4 skip 零 FAIL，bot 从 pass 用例 reason 的
数据（签到/秒杀卡 sm 390/555 差 42%、md 955/1120 差 15%）认定「本批
修改引入的视觉回归」，自主改源码并显式 --case-ids 复验 pass 用例发起
轮 2——用户连续两次追问「判 pass 为什么修第二轮」。修复触发无明文 =
自由裁量（同 B05「无明文 = 违反」铁律）；pass 的语义必须唯一：有问题
第一轮就 fail，pass 就是没问题。
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'SKILL.md'
REGRESSION = ROOT / 'references' / 'regression.md'


class RunFinalizationDisciplineTests(unittest.TestCase):
    """判定 fail 不改道：阶段 4/5 收尾是每个 run 的固定去向。"""

    def test_fixed_successor_after_verdict(self):
        # 判定终态后的固定去向 + 修复时序
        text = SKILL.read_text(encoding='utf-8')
        self.assertIn('fail 不改道', text)
        self.assertIn('报告落盘前 run 不算终结', text)
        self.assertIn('修复只能发生在 run 终结之后', text)

    def test_ishealth_per_run(self):
        # isHealth 契约对每个 run 独立生效，封死「将被替代」豁免
        text = SKILL.read_text(encoding='utf-8')
        self.assertIn('`isHealth` 契约对每个 run 独立生效', text)
        self.assertIn('不得以「本 run 将被修复轮替代」为由跳过收尾', text)

    def test_boundary_termination_definition(self):
        # 职责边界段终结定义收紧
        text = SKILL.read_text(encoding='utf-8')
        self.assertIn('run 终结 = 阶段 5 报告产物落盘', text)
        self.assertIn('判定完成不等于终结', text)
        self.assertIn('`isHealth=true` 则 UX检测必跑、报告必出', text)

    def test_pass_is_terminal_state(self):
        # v2.4.7：修复触发是且仅是 fail；pass 证据疑点不得当修复触发
        text = SKILL.read_text(encoding='utf-8')
        self.assertIn('pass 即终态（v2.4.7）', text)
        self.assertIn('发起依据是且仅是本轮判定终态为', text)
        self.assertIn('不得据此自主发起修复、修改源码或发起复验 run', text)
        self.assertIn('pass 的判定结果优先于对其证据的再解读', text)
        self.assertIn('不构成修复触发', text)
        self.assertIn('prompt-maintenance.md', text)
        # 用户裁决优先于本条（不架空用户主权）
        self.assertIn('用户裁决优先于本条', text)
        self.assertIn('注明系用户指令', text)

    def test_regression_case_ids_scope_discipline(self):
        # v2.4.7：显式 --case-ids 用途白名单 + 与 SKILL「pass 即终态」互指
        text = REGRESSION.read_text(encoding='utf-8')
        self.assertIn('修复改动可合理影响的同 Issue 兄弟用例', text)
        self.assertIn('skip 用例补测、用户指令的定向复验', text)
        self.assertIn('纯 pass 证据不得作为修复触发', text)
        self.assertIn('中性提示不阻断', text)


if __name__ == '__main__':
    unittest.main()
